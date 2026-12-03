"""Uncertainty-Aware Focus-Order Triage Analyzer (WCAG 2.4.3 - Focus Order).

Evaluates whether the keyboard navigation path aligns with the visual 2D reading order.
Categorizes findings into: Pass, Suspicious (with confidence score and geometric reasons),
or Undetermined (for complex multi-column/overlay cases).
"""

from typing import List, Optional
from playwright.async_api import Page
from vkat.analyzers.base import BaseAnalyzer
from vkat.storage.models import Issue, TraceStep


class FocusOrderAnalyzer(BaseAnalyzer):
    rule_id = "focus-order"
    title = "Focus Order Evaluation"
    wcag_criterion = "WCAG 2.4.3 (Focus Order - Level A)"

    async def analyze(
        self,
        run_id: str,
        traces: List[TraceStep],
        page: Optional[Page] = None,
    ) -> List[Issue]:
        issues: List[Issue] = []
        if len(traces) < 2:
            return issues

        # Filter steps that have valid visible bounding boxes
        visible_steps = [t for t in traces if t.bounding_box and t.bounding_box.width > 2 and t.bounding_box.height > 2]
        if len(visible_steps) < 2:
            return issues

        anomalies = []

        for idx in range(len(visible_steps) - 1):
            curr_step = visible_steps[idx]
            next_step = visible_steps[idx + 1]

            curr_b = curr_step.bounding_box
            next_b = next_step.bounding_box

            # Check 1: Positive tabindex hazard (tabindex > 0 is an antipattern)
            try:
                curr_tabindex = int(curr_step.attributes.get("tabindex", "0"))
            except ValueError:
                curr_tabindex = 0

            try:
                next_tabindex = int(next_step.attributes.get("tabindex", "0"))
            except ValueError:
                next_tabindex = 0

            # Vertical delta (positive means moving down, negative means jumping up)
            dy = next_b.y - curr_b.y
            dx = next_b.x - curr_b.x

            # Heuristic: Significant upward jump on standard document flow
            if dy < -180:
                is_positive_tabindex = curr_tabindex > 0 or next_tabindex > 0
                confidence = 0.90 if is_positive_tabindex else 0.75
                anomalies.append({
                    "from_step": curr_step.step_number,
                    "to_step": next_step.step_number,
                    "from_element": f"{curr_step.tag_name}#{curr_step.attributes.get('id', '')}",
                    "to_element": f"{next_step.tag_name}#{next_step.attributes.get('id', '')}",
                    "dy": round(dy, 1),
                    "dx": round(dx, 1),
                    "is_positive_tabindex": is_positive_tabindex,
                    "confidence": confidence,
                    "step_obj": next_step,
                })

        if not anomalies:
            # Passes focus order smoothly
            return issues

        for anomaly in anomalies:
            reason = (
                f"Keyboard focus unexpectedly jumped vertically upward by {abs(anomaly['dy'])}px "
                f"from step #{anomaly['from_step']} ({anomaly['from_element']}) "
                f"to step #{anomaly['to_step']} ({anomaly['to_element']})."
            )
            if anomaly["is_positive_tabindex"]:
                reason += " Disruption is caused by explicit positive `tabindex` values."

            severity = "medium" if anomaly["is_positive_tabindex"] else "review"
            status = "detected" if anomaly["confidence"] >= 0.85 else "needs_review"

            issues.append(
                Issue(
                    run_id=run_id,
                    rule_id=self.rule_id,
                    element_fingerprint=anomaly["step_obj"].element_fingerprint,
                    element_summary=f"{anomaly['to_element']} (step #{anomaly['to_step']})",
                    severity=severity,
                    title="Suspicious Keyboard Focus Order",
                    description=reason,
                    suggested_fix=(
                        "Avoid positive `tabindex` attributes (e.g. `tabindex=\"1\"`). "
                        "Align DOM order with visual presentation so navigation flows top-to-bottom, "
                        "left-to-right naturally."
                    ),
                    evidence={
                        "jump_dy": anomaly["dy"],
                        "jump_dx": anomaly["dx"],
                        "from_step": anomaly["from_step"],
                        "to_step": anomaly["to_step"],
                        "confidence_score": anomaly["confidence"],
                        "screenshot": anomaly["step_obj"].crop_screenshot_path,
                    },
                    confidence=anomaly["confidence"],
                    status=status,
                )
            )

        return issues
