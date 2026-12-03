"""Tab-walk engine: simulates sequential keyboard navigation and records traces."""

import asyncio
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from playwright.async_api import Page
from vkat.core.fingerprint import compute_element_fingerprint
from vkat.storage.models import BoundingBox, TraceStep


JS_ELEMENT_INSPECTOR = """
() => {
    const el = document.activeElement;
    if (!el || el === document.body || el === document.documentElement) {
        return {
            is_body: true,
            tag_name: el ? el.tagName.toLowerCase() : 'body',
            dom_path: 'body',
            attributes: {},
            bounding_box: null,
            computed_styles: {},
            is_in_dialog: false,
            accessible_name: '',
            role: '',
            text_content: ''
        };
    }

    const rect = el.getBoundingClientRect();
    const style = window.getComputedStyle(el);
    const dialog = el.closest('dialog, [role="dialog"], [aria-modal="true"]');

    // Occlusion check
    let isOccluded = false;
    if (rect.width > 0 && rect.height > 0) {
        const centerX = rect.left + rect.width / 2;
        const centerY = rect.top + rect.height / 2;
        if (centerX >= 0 && centerX <= window.innerWidth && centerY >= 0 && centerY <= window.innerHeight) {
            const topEl = document.elementFromPoint(centerX, centerY);
            if (topEl && topEl !== el && !el.contains(topEl) && !topEl.contains(el)) {
                isOccluded = true;
            }
        }
    }

    // Attributes map
    const attributes = {};
    for (let attr of el.attributes) {
        attributes[attr.name] = attr.value;
    }

    // Accessible name heuristic
    const accName = el.getAttribute('aria-label') || 
                    el.getAttribute('title') || 
                    (el.labels && el.labels[0] ? el.labels[0].innerText : '') || 
                    el.innerText || 
                    el.getAttribute('placeholder') || 
                    el.getAttribute('alt') || '';

    // Calculate a unique DOM path
    function getDomPath(element) {
        const path = [];
        while (element && element.nodeType === Node.ELEMENT_NODE && element !== document.documentElement) {
            let selector = element.nodeName.toLowerCase();
            if (element.id) {
                selector += '#' + element.id;
                path.unshift(selector);
                break;
            } else {
                let sibling = element;
                let nth = 1;
                while (sibling = sibling.previousElementSibling) {
                    if (sibling.nodeName.toLowerCase() === selector) nth++;
                }
                if (nth > 1) selector += `:nth-of-type(${nth})`;
            }
            path.unshift(selector);
            element = element.parentNode;
        }
        return path.join(' > ');
    }

    return {
        is_body: false,
        tag_name: el.tagName.toLowerCase(),
        dom_path: getDomPath(el),
        attributes: attributes,
        bounding_box: {
            x: rect.x + window.scrollX,
            y: rect.y + window.scrollY,
            width: rect.width,
            height: rect.height
        },
        computed_styles: {
            outlineStyle: style.outlineStyle,
            outlineWidth: style.outlineWidth,
            outlineColor: style.outlineColor,
            boxShadow: style.boxShadow,
            borderStyle: style.borderStyle,
            borderWidth: style.borderWidth,
            borderColor: style.borderColor,
            backgroundColor: style.backgroundColor,
            color: style.color,
            visibility: style.visibility,
            opacity: style.opacity
        },
        is_in_dialog: Boolean(dialog),
        is_occluded: isOccluded,
        accessible_name: accName.trim().slice(0, 100),
        role: el.getAttribute('role') || el.tagName.toLowerCase(),
        text_content: (el.innerText || '').slice(0, 80)
    };
}
"""


class TabWalker:
    def __init__(
        self,
        page: Page,
        run_id: str,
        artifacts_dir: Path,
        step_delay_ms: int = 150,
        max_steps: int = 60,
    ):
        self.page = page
        self.run_id = run_id
        self.artifacts_dir = artifacts_dir
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)
        self.step_delay_ms = step_delay_ms
        self.max_steps = max_steps

    async def inspect_active_element(self) -> Dict[str, Any]:
        """Executes the JS inspector on document.activeElement."""
        return await self.page.evaluate(JS_ELEMENT_INSPECTOR)

    async def capture_element_crop(self, bbox: Optional[Dict[str, float]], name_prefix: str) -> Optional[str]:
        """Captures a screenshot of the bounding box region."""
        if not bbox or bbox["width"] <= 1 or bbox["height"] <= 1:
            return None
        try:
            filename = f"{name_prefix}.png"
            filepath = self.artifacts_dir / filename
            # Add padding to capture focus rings/outlines
            pad = 6
            clip_x = max(0, bbox["x"] - pad)
            clip_y = max(0, bbox["y"] - pad)
            clip_w = min(1920, bbox["width"] + pad * 2)
            clip_h = min(1080, bbox["height"] + pad * 2)

            await self.page.screenshot(
                path=str(filepath),
                clip={"x": clip_x, "y": clip_y, "width": clip_w, "height": clip_h},
            )
            return str(filepath)
        except Exception:
            return None

    async def execute_walk(self) -> List[TraceStep]:
        """Performs the tab walk, capturing traces at each step."""
        traces: List[TraceStep] = []
        consecutive_body_hits = 0

        # Initial unfocused state: reset focus cleanly to document top
        await self.page.evaluate("() => { if (document.activeElement) document.activeElement.blur(); window.scrollTo(0, 0); }")
        await asyncio.sleep(0.05)

        visited_fingerprints_in_order: List[str] = []

        for step_idx in range(1, self.max_steps + 1):
            # Send Tab
            await self.page.keyboard.press("Tab")
            await asyncio.sleep(self.step_delay_ms / 1000.0)

            # Inspect active element
            info = await self.inspect_active_element()

            if info.get("is_body"):
                consecutive_body_hits += 1
                if consecutive_body_hits >= 2 and step_idx > 3:
                    # Tab cycle reached end of page
                    break
                continue
            else:
                consecutive_body_hits = 0

            # Calculate stable fingerprint
            bbox_data = info.get("bounding_box")
            bbox = BoundingBox(**bbox_data) if bbox_data else None

            attrs = info.get("attributes", {})
            fp = compute_element_fingerprint(
                tag_name=info["tag_name"],
                role=info.get("role"),
                accessible_name=info.get("accessible_name"),
                element_id=attrs.get("id"),
                dom_path=info.get("dom_path"),
                name=attrs.get("name"),
                href=attrs.get("href"),
                text_content=info.get("text_content"),
            )

            # Check if this is a natural wrap-around to the very first focusable element of the page
            if (
                visited_fingerprints_in_order
                and fp == visited_fingerprints_in_order[0]
                and len(set(visited_fingerprints_in_order)) >= 2
                and step_idx > 2
            ):
                # We have reached full document completion and naturally wrapped to the beginning
                break

            if fp not in visited_fingerprints_in_order:
                visited_fingerprints_in_order.append(fp)

            # Capture focused crop
            crop_path = await self.capture_element_crop(
                bbox_data, f"run_{self.run_id}_step_{step_idx}_focused"
            )

            # Briefly blur to capture unfocused state for pixel diffing
            unfocused_path = None
            try:
                await self.page.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }")
                await asyncio.sleep(0.04)
                unfocused_path = await self.capture_element_crop(
                    bbox_data, f"run_{self.run_id}_step_{step_idx}_unfocused"
                )
                # Re-focus element so next Tab key flows naturally
                await self.page.evaluate(f"() => {{ const el = document.querySelector('{info.get('dom_path', '')}'); if (el) el.focus(); }}")
            except Exception:
                pass

            attrs["is_occluded"] = "true" if info.get("is_occluded") else "false"

            step = TraceStep(
                run_id=self.run_id,
                step_number=step_idx,
                key_action="Tab",
                element_fingerprint=fp,
                tag_name=info["tag_name"],
                role=info.get("role"),
                accessible_name=info.get("accessible_name"),
                dom_path=info.get("dom_path", ""),
                bounding_box=bbox,
                computed_styles=info.get("computed_styles", {}),
                crop_screenshot_path=crop_path,
                unfocused_crop_path=unfocused_path,
                url=self.page.url,
                is_in_dialog=info.get("is_in_dialog", False),
                attributes=attrs,
            )
            traces.append(step)

        return traces
