"""Retest and verification comparator: tracks issues before and after fixes."""

from typing import List, Tuple
from vkat.core.fingerprint import similarity_score
from vkat.storage.models import Issue, RetestResult, TraceStep
from vkat.storage.repository import StorageRepository


class RetestComparator:
    def __init__(self, repository: StorageRepository):
        self.repo = repository

    def compare_runs(self, baseline_run_id: str, retest_run_id: str) -> List[RetestResult]:
        """Compares baseline and retest runs, classifying each finding."""
        baseline_issues = self.repo.get_issues(baseline_run_id)
        retest_issues = self.repo.get_issues(retest_run_id)
        retest_traces = self.repo.get_trace_steps(retest_run_id)

        results: List[RetestResult] = []
        matched_retest_issue_ids = set()

        retest_visited_fps = {t.element_fingerprint for t in retest_traces}

        # Check all baseline issues
        for b_issue in baseline_issues:
            match: Tuple[Issue, float] = None
            for r_issue in retest_issues:
                if b_issue.rule_id == r_issue.rule_id:
                    score = similarity_score(b_issue.element_fingerprint, r_issue.element_fingerprint)
                    if score >= 0.8:
                        if match is None or score > match[1]:
                            match = (r_issue, score)

            if match:
                matched_r_issue = match[0]
                matched_retest_issue_ids.add(matched_r_issue.id)
                results.append(
                    RetestResult(
                        baseline_run_id=baseline_run_id,
                        retest_run_id=retest_run_id,
                        element_fingerprint=b_issue.element_fingerprint,
                        rule_id=b_issue.rule_id,
                        status="still_present",
                        explanation=(
                            f"Fault '{b_issue.rule_id}' is still present on element "
                            f"{b_issue.element_summary}."
                        ),
                    )
                )
            else:
                # Issue was not found in retest
                explanation = f"Fault '{b_issue.rule_id}' has been resolved. The element is now compliant."
                results.append(
                    RetestResult(
                        baseline_run_id=baseline_run_id,
                        retest_run_id=retest_run_id,
                        element_fingerprint=b_issue.element_fingerprint,
                        rule_id=b_issue.rule_id,
                        status="fixed",
                        explanation=explanation,
                    )
                )

        # Check for new or regressed issues in retest run
        for r_issue in retest_issues:
            if r_issue.id not in matched_retest_issue_ids:
                results.append(
                    RetestResult(
                        baseline_run_id=baseline_run_id,
                        retest_run_id=retest_run_id,
                        element_fingerprint=r_issue.element_fingerprint,
                        rule_id=r_issue.rule_id,
                        status="new",
                        explanation=(
                            f"New issue '{r_issue.rule_id}' detected on {r_issue.element_summary} "
                            "during retest."
                        ),
                    )
                )

        # Save results in repository
        for res in results:
            self.repo.save_retest_result(res)

        return results
