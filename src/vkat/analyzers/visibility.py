"""Focus Visibility Detection Analyzer (WCAG 2.4.7 - Focus Visible).

Combines computed-style inspection (outline, box-shadow) with pixel-difference
analysis between focused and unfocused bounding-box screenshots, plus an occlusion
check. Borderline cases are flagged as "needs review".
"""

from pathlib import Path
from typing import List, Optional, Tuple
from PIL import Image, ImageChops
from playwright.async_api import Page

from vkat.analyzers.base import BaseAnalyzer
from vkat.storage.models import Issue, TraceStep


class FocusVisibilityAnalyzer(BaseAnalyzer):
    rule_id = "focus-visibility"
    title = "Missing or Invisible Focus Indicator"
    wcag_criterion = "WCAG 2.4.7 (Focus Visible - Level AA)"

    def _compute_pixel_difference(
        self, focused_path: Optional[str], unfocused_path: Optional[str]
    ) -> Tuple[float, int]:
        """Calculates percentage of pixels that changed visually between states.
        
        Returns: (diff_ratio, changed_pixel_count)
        """
        if not focused_path or not unfocused_path:
            return 0.0, 0

        p1, p2 = Path(focused_path), Path(unfocused_path)
        if not p1.exists() or not p2.exists():
            return 0.0, 0

        try:
            with Image.open(p1) as img1, Image.open(p2) as img2:
                # Ensure same size
                if img1.size != img2.size:
                    img2 = img2.resize(img1.size)

                rgb1 = img1.convert("RGB")
                rgb2 = img2.convert("RGB")
                diff = ImageChops.difference(rgb1, rgb2)

                # Count pixels that changed beyond anti-aliasing threshold
                diff_data = diff.getdata()
                total_pixels = len(diff_data)
                if total_pixels == 0:
                    return 0.0, 0

                changed_count = sum(1 for r, g, b in diff_data if (r + g + b) > 30)
                return changed_count / float(total_pixels), changed_count
        except Exception:
            return 0.0, 0

    def _has_computed_focus_indicator(self, styles: dict) -> bool:
        """Checks if computed styles show an explicit focus ring."""
        outline_style = styles.get("outlineStyle", "none")
        outline_width = styles.get("outlineWidth", "0px")
        outline_color = styles.get("outlineColor", "").lower()
        box_shadow = styles.get("boxShadow", "none")

        is_transparent = outline_color in ("transparent", "rgba(0, 0, 0, 0)", "rgba(0,0,0,0)")
        has_outline = outline_style not in ("none", "hidden") and outline_width not in ("0px", "") and not is_transparent
        has_shadow = box_shadow not in ("none", "")

        return has_outline or has_shadow

    async def analyze(
        self,
        run_id: str,
        traces: List[TraceStep],
        page: Optional[Page] = None,
    ) -> List[Issue]:
        issues: List[Issue] = []

        # Deduplicate multiple tab stops on the exact same element to avoid spamming
        seen_fingerprints = set()

        for step in traces:
            fp = step.element_fingerprint
            if fp in seen_fingerprints:
                continue
            seen_fingerprints.add(fp)

            styles = step.computed_styles or {}
            attrs = step.attributes or {}
            is_occluded = attrs.get("is_occluded") == "true"

            # Check 1: Occlusion
            if is_occluded:
                issues.append(
                    Issue(
                        run_id=run_id,
                        rule_id=self.rule_id,
                        element_fingerprint=fp,
                        element_summary=f"{step.tag_name} ({step.dom_path})",
                        severity="high",
                        title="Focus Indicator Occluded by Another Element",
                        description=(
                            f"The keyboard-focused element '{step.tag_name}' is visually covered or obscured "
                            f"by an overlapping page element during keyboard navigation."
                        ),
                        suggested_fix=(
                            "Ensure active elements are scrolled completely into unobstructed view, and adjust "
                            "`z-index` or sticky header offsets."
                        ),
                        evidence={
                            "step_number": step.step_number,
                            "dom_path": step.dom_path,
                            "screenshot": step.crop_screenshot_path,
                            "is_occluded": True,
                        },
                        confidence=0.9,
                        status="detected",
                    )
                )
                continue

            # Check 2: Pixel difference + Computed styles
            diff_ratio, changed_pixels = self._compute_pixel_difference(
                step.crop_screenshot_path, step.unfocused_crop_path
            )
            has_computed_ring = self._has_computed_focus_indicator(styles)

            # Heuristic decision
            if has_computed_ring or diff_ratio >= 0.015:
                # Passes focus visibility
                continue
            elif 0.003 <= diff_ratio < 0.015:
                # Borderline subtle visual difference -> Needs human review
                issues.append(
                    Issue(
                        run_id=run_id,
                        rule_id=self.rule_id,
                        element_fingerprint=fp,
                        element_summary=f"{step.tag_name} ({step.dom_path})",
                        severity="review",
                        title="Borderline Focus Indicator (Needs Review)",
                        description=(
                            f"Element visual change when focused is subtle ({diff_ratio:.2%} pixel delta) "
                            f"with no standard CSS outline or box-shadow detected."
                        ),
                        suggested_fix=(
                            "Increase contrast or thickness of the focus indicator so it is clearly visible "
                            "against surrounding content."
                        ),
                        evidence={
                            "step_number": step.step_number,
                            "pixel_diff_ratio": f"{diff_ratio:.4f}",
                            "changed_pixels": changed_pixels,
                            "outline_style": styles.get("outlineStyle"),
                            "outline_width": styles.get("outlineWidth"),
                            "box_shadow": styles.get("boxShadow"),
                            "screenshot": step.crop_screenshot_path,
                        },
                        confidence=0.7,
                        status="needs_review",
                    )
                )
            else:
                # Missing / invisible focus indicator
                issues.append(
                    Issue(
                        run_id=run_id,
                        rule_id=self.rule_id,
                        element_fingerprint=fp,
                        element_summary=f"{step.tag_name} ({step.dom_path})",
                        severity="high",
                        title="Invisible Focus Indicator",
                        description=(
                            f"The element has no visible keyboard focus ring (0% visual pixel difference detected, "
                            f"outline: {styles.get('outlineStyle', 'none')})."
                        ),
                        suggested_fix=(
                            "Add an accessible focus indicator in CSS, such as:\n"
                            ":focus-visible {\n"
                            "  outline: 2px solid #2563eb;\n"
                            "  outline-offset: 2px;\n"
                            "}"
                        ),
                        evidence={
                            "step_number": step.step_number,
                            "pixel_diff_ratio": f"{diff_ratio:.4f}",
                            "outline_style": styles.get("outlineStyle"),
                            "box_shadow": styles.get("boxShadow"),
                            "screenshot": step.crop_screenshot_path,
                        },
                        confidence=0.95,
                        status="detected",
                    )
                )

        return issues
