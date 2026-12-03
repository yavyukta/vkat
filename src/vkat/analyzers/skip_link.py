"""Skip-Link Detection and Verification Analyzer (WCAG 2.4.1 - Bypass Blocks).

Checks for the existence and functional behavior of skip-to-content links.
Verifies target anchor exists and correctly shifts keyboard focus past repeated navigation.
"""

from typing import List, Optional
from playwright.async_api import Page
from vkat.analyzers.base import BaseAnalyzer
from vkat.storage.models import Issue, TraceStep


class SkipLinkAnalyzer(BaseAnalyzer):
    rule_id = "skip-link"
    title = "Skip-to-Content Link Verification"
    wcag_criterion = "WCAG 2.4.1 (Bypass Blocks - Level A)"

    async def analyze(
        self,
        run_id: str,
        traces: List[TraceStep],
        page: Optional[Page] = None,
    ) -> List[Issue]:
        issues: List[Issue] = []
        if not traces or not page:
            return issues

        # Step 1: Detect if the page has significant repetitive navigation (>= 3 distinct links/buttons before main content)
        unique_nav_fps = {t.element_fingerprint for t in traces if t.role in ("link", "button", "a") or t.tag_name in ("a", "button")}
        if len(unique_nav_fps) < 3:
            # Simple page without repetitive blocks, skip-link not strictly mandatory
            return issues

        # Step 2: Check first 3 tab stops for candidate skip link
        first_few_steps = traces[:3]
        skip_link_step: Optional[TraceStep] = None
        target_id: Optional[str] = None

        for step in first_few_steps:
            href = step.attributes.get("href", "")
            text = (step.accessible_name or "").lower()
            if (
                href.startswith("#")
                and len(href) > 1
                and any(keyword in text or keyword in href.lower() for keyword in ("skip", "main", "content", "nav"))
            ):
                skip_link_step = step
                target_id = href[1:]  # strip leading '#'
                break

        # Case A: No skip link found on a page with repetitive navigation
        if not skip_link_step or not target_id:
            first_step = traces[0]
            issues.append(
                Issue(
                    run_id=run_id,
                    rule_id=self.rule_id,
                    element_fingerprint=first_step.element_fingerprint,
                    element_summary=f"Page header ({first_step.tag_name})",
                    severity="high",
                    title="Missing Skip-to-Content Link",
                    description=(
                        "The page contains repeated navigation links but does not provide a skip-link "
                        "among the first focusable elements to bypass navigation blocks."
                    ),
                    suggested_fix=(
                        "Add a skip link as the very first focusable element inside the <body>:\n"
                        '<a href="#main-content" class="skip-link">Skip to main content</a>\n'
                        "And ensure #main-content exists with tabindex=\"-1\"."
                    ),
                    evidence={
                        "total_nav_elements": len(unique_nav_fps),
                        "first_three_elements": [f"{s.tag_name} ({s.accessible_name})" for s in first_few_steps],
                    },
                    confidence=0.9,
                    status="detected",
                )
            )
            return issues

        # Case B: Skip link exists, verify if target anchor exists in DOM
        target_exists = await page.evaluate(
            f"() => Boolean(document.getElementById('{target_id}') || document.querySelector('[name=\"{target_id}\"]'))"
        )

        if not target_exists:
            issues.append(
                Issue(
                    run_id=run_id,
                    rule_id=self.rule_id,
                    element_fingerprint=skip_link_step.element_fingerprint,
                    element_summary=f"a#{skip_link_step.attributes.get('id', 'skip-link')}",
                    severity="high",
                    title="Broken Skip Link Target",
                    description=(
                        f"Skip link references target '#{target_id}', but no element with id='{target_id}' "
                        "exists in the DOM."
                    ),
                    suggested_fix=f"Add id=\"{target_id}\" and tabindex=\"-1\" to your <main> content container.",
                    evidence={
                        "skip_link_text": skip_link_step.accessible_name,
                        "target_id": target_id,
                        "step_number": skip_link_step.step_number,
                    },
                    confidence=0.98,
                    status="detected",
                )
            )
            return issues

        # Case C: Functional verification - test triggering Enter on the skip link
        is_functional = await page.evaluate(f"""
            () => {{
                const link = document.querySelector('a[href="#{target_id}"]');
                if (!link) return false;
                link.focus();
                // Simulate link click / activation
                link.click();
                const active = document.activeElement;
                const target = document.getElementById('{target_id}');
                return active === target || (target && target.contains(active));
            }}
        """)

        if not is_functional:
            issues.append(
                Issue(
                    run_id=run_id,
                    rule_id=self.rule_id,
                    element_fingerprint=skip_link_step.element_fingerprint,
                    element_summary=f"a#{skip_link_step.attributes.get('id', 'skip-link')}",
                    severity="medium",
                    title="Non-Functional Skip Link (Focus Does Not Shift)",
                    description=(
                        f"Skip link points to '#{target_id}', but activating it does not shift keyboard focus "
                        "to the target container."
                    ),
                    suggested_fix=f"Ensure target element has `tabindex=\"-1\"` so it can programmatically receive focus.",
                    evidence={
                        "target_id": target_id,
                        "step_number": skip_link_step.step_number,
                    },
                    confidence=0.85,
                    status="detected",
                )
            )

        return issues
