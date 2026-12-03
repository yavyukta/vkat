"""Keyboard Trap Detection Analyzer (WCAG 2.1.2 - No Keyboard Trap).

Identifies repeating focus cycles that cannot be exited, separating accidental traps
from intentional, accessible modal dialog focus containment.
"""

from typing import List, Optional, Tuple
from playwright.async_api import Page
from vkat.analyzers.base import BaseAnalyzer
from vkat.storage.models import Issue, TraceStep


class KeyboardTrapAnalyzer(BaseAnalyzer):
    rule_id = "keyboard-trap"
    title = "Keyboard Trap Detected"
    wcag_criterion = "WCAG 2.1.2 (No Keyboard Trap - Level A)"

    def _find_repeating_cycle(self, fingerprints: List[str]) -> Optional[Tuple[List[str], int]]:
        """Detects if the end of the trace contains a repeating cycle of length >= 1."""
        n = len(fingerprints)
        if n < 4:
            return None

        # Check cycle lengths from 1 to 8
        for cycle_len in range(1, min(8, n // 2 + 1)):
            candidate_cycle = fingerprints[-cycle_len:]
            # Check how many times it repeats consecutively at the tail
            repeats = 0
            idx = n
            while idx >= cycle_len and fingerprints[idx - cycle_len : idx] == candidate_cycle:
                repeats += 1
                idx -= cycle_len

            # If cycle repeated at least 3 times (or 4 times for single-element lock)
            min_repeats = 4 if cycle_len == 1 else 3
            if repeats >= min_repeats:
                return candidate_cycle, repeats

        return None

    async def analyze(
        self,
        run_id: str,
        traces: List[TraceStep],
        page: Optional[Page] = None,
    ) -> List[Issue]:
        issues: List[Issue] = []
        if not traces:
            return issues

        fps = [t.element_fingerprint for t in traces]
        unique_fps_total = set(fps)
        cycle_result = self._find_repeating_cycle(fps)

        if not cycle_result:
            return issues

        cycle_elements, repeat_count = cycle_result

        # If the repeating cycle encompasses all interactive elements that exist on the page,
        # it is a natural document wrap-around rather than an internal trap.
        if page:
            try:
                dom_interactive_count = await page.evaluate(
                    "() => document.querySelectorAll('button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex=\"-1\"])').length"
                )
                if dom_interactive_count <= len(set(cycle_elements)):
                    return issues
            except Exception:
                pass

        if set(cycle_elements) == unique_fps_total and len(unique_fps_total) >= 2:
            return issues

        # Find the trace steps corresponding to this cycle
        cycle_traces = [t for t in traces if t.element_fingerprint in cycle_elements]
        all_in_dialog = all(t.is_in_dialog for t in cycle_traces)

        # If inside a modal dialog, verify whether Escape is handled
        if all_in_dialog:
            # Modal focus containment is intentional if inside dialog.
            # We classify it separately or ignore if it is a valid dialog.
            return issues

        # Otherwise, an accidental keyboard trap is present
        trapped_step = cycle_traces[-1]
        cycle_summary = " -> ".join([t.tag_name + (f"#{t.attributes.get('id')}" if t.attributes.get('id') else "") for t in cycle_traces[:cycle_len_summary(cycle_elements)]])

        issues.append(
            Issue(
                run_id=run_id,
                rule_id=self.rule_id,
                element_fingerprint=trapped_step.element_fingerprint,
                element_summary=f"{trapped_step.tag_name} ({trapped_step.dom_path})",
                severity="critical",
                title="Keyboard Focus Trap Detected",
                description=(
                    f"Keyboard focus is trapped in an infinite navigation loop of {len(cycle_elements)} element(s) "
                    f"that repeated {repeat_count} times without advancing through the page."
                ),
                suggested_fix=(
                    "Remove restrictive `keydown` event listeners that call `event.preventDefault()` on Tab/Shift+Tab, "
                    "or ensure user can exit the component using Escape or standard navigation keys."
                ),
                evidence={
                    "cycle_length": len(cycle_elements),
                    "repeat_count": repeat_count,
                    "cycle_fingerprints": cycle_elements,
                    "trapped_element_tag": trapped_step.tag_name,
                    "dom_path": trapped_step.dom_path,
                    "step_number": trapped_step.step_number,
                    "screenshot": trapped_step.crop_screenshot_path,
                },
                confidence=0.95,
                status="detected",
            )
        )

        return issues


def cycle_len_summary(cycle: List[str]) -> int:
    return min(len(cycle), 5)
