"""Storage repository providing clean persistence abstraction for VKAT."""

import json
from pathlib import Path
from typing import List, Optional
from vkat.storage.db import get_db_connection, init_db
from vkat.storage.models import Run, TraceStep, Issue, RetestResult, BoundingBox


class StorageRepository:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path
        init_db(self.db_path)

    def save_run(self, run: Run) -> None:
        conn = get_db_connection(self.db_path)
        with conn:
            conn.execute(
                """
                INSERT INTO runs (id, target_url, created_at, completed_at, status, total_steps, browser, issues_count, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    completed_at = excluded.completed_at,
                    status = excluded.status,
                    total_steps = excluded.total_steps,
                    issues_count = excluded.issues_count,
                    metadata_json = excluded.metadata_json
                """,
                (
                    run.id,
                    run.target_url,
                    run.created_at,
                    run.completed_at,
                    run.status,
                    run.total_steps,
                    run.browser,
                    run.issues_count,
                    json.dumps(run.metadata),
                ),
            )
        conn.close()

    def get_run(self, run_id: str) -> Optional[Run]:
        conn = get_db_connection(self.db_path)
        row = conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        conn.close()
        if not row:
            return None
        return Run(
            id=row["id"],
            target_url=row["target_url"],
            created_at=row["created_at"],
            completed_at=row["completed_at"],
            status=row["status"],
            total_steps=row["total_steps"],
            browser=row["browser"],
            issues_count=row["issues_count"],
            metadata=json.loads(row["metadata_json"] or "{}"),
        )

    def list_runs(self, limit: int = 50) -> List[Run]:
        conn = get_db_connection(self.db_path)
        rows = conn.execute(
            "SELECT * FROM runs ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        conn.close()
        return [
            Run(
                id=row["id"],
                target_url=row["target_url"],
                created_at=row["created_at"],
                completed_at=row["completed_at"],
                status=row["status"],
                total_steps=row["total_steps"],
                browser=row["browser"],
                issues_count=row["issues_count"],
                metadata=json.loads(row["metadata_json"] or "{}"),
            )
            for row in rows
        ]

    def save_trace_step(self, step: TraceStep) -> None:
        conn = get_db_connection(self.db_path)
        bbox_json = json.dumps(step.bounding_box.model_dump()) if step.bounding_box else None
        styles_json = json.dumps(step.computed_styles)
        attrs_json = json.dumps(step.attributes)
        with conn:
            conn.execute(
                """
                INSERT INTO trace_steps (
                    id, run_id, step_number, key_action, element_fingerprint,
                    tag_name, role, accessible_name, dom_path, bounding_box_json,
                    computed_styles_json, screenshot_path, crop_screenshot_path,
                    unfocused_crop_path, url, is_in_dialog, attributes_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    step.id,
                    step.run_id,
                    step.step_number,
                    step.key_action,
                    step.element_fingerprint,
                    step.tag_name,
                    step.role,
                    step.accessible_name,
                    step.dom_path,
                    bbox_json,
                    styles_json,
                    step.screenshot_path,
                    step.crop_screenshot_path,
                    step.unfocused_crop_path,
                    step.url,
                    1 if step.is_in_dialog else 0,
                    attrs_json,
                ),
            )
        conn.close()

    def get_trace_steps(self, run_id: str) -> List[TraceStep]:
        conn = get_db_connection(self.db_path)
        rows = conn.execute(
            "SELECT * FROM trace_steps WHERE run_id = ? ORDER BY step_number ASC",
            (run_id,),
        ).fetchall()
        conn.close()

        steps = []
        for r in rows:
            bbox = None
            if r["bounding_box_json"]:
                b = json.loads(r["bounding_box_json"])
                bbox = BoundingBox(**b)
            steps.append(
                TraceStep(
                    id=r["id"],
                    run_id=r["run_id"],
                    step_number=r["step_number"],
                    key_action=r["key_action"],
                    element_fingerprint=r["element_fingerprint"],
                    tag_name=r["tag_name"],
                    role=r["role"],
                    accessible_name=r["accessible_name"],
                    dom_path=r["dom_path"] or "",
                    bounding_box=bbox,
                    computed_styles=json.loads(r["computed_styles_json"] or "{}"),
                    screenshot_path=r["screenshot_path"],
                    crop_screenshot_path=r["crop_screenshot_path"],
                    unfocused_crop_path=r["unfocused_crop_path"],
                    url=r["url"] or "",
                    is_in_dialog=bool(r["is_in_dialog"]),
                    attributes=json.loads(r["attributes_json"] or "{}"),
                )
            )
        return steps

    def save_issue(self, issue: Issue) -> None:
        conn = get_db_connection(self.db_path)
        with conn:
            conn.execute(
                """
                INSERT INTO issues (
                    id, run_id, rule_id, element_fingerprint, element_summary,
                    severity, title, description, suggested_fix, evidence_json,
                    confidence, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    issue.id,
                    issue.run_id,
                    issue.rule_id,
                    issue.element_fingerprint,
                    issue.element_summary,
                    issue.severity,
                    issue.title,
                    issue.description,
                    issue.suggested_fix,
                    json.dumps(issue.evidence),
                    issue.confidence,
                    issue.status,
                ),
            )
        conn.close()

    def get_issues(self, run_id: str) -> List[Issue]:
        conn = get_db_connection(self.db_path)
        rows = conn.execute(
            "SELECT * FROM issues WHERE run_id = ?",
            (run_id,),
        ).fetchall()
        conn.close()

        issues = []
        for r in rows:
            issues.append(
                Issue(
                    id=r["id"],
                    run_id=r["run_id"],
                    rule_id=r["rule_id"],
                    element_fingerprint=r["element_fingerprint"],
                    element_summary=r["element_summary"],
                    severity=r["severity"],
                    title=r["title"],
                    description=r["description"],
                    suggested_fix=r["suggested_fix"],
                    evidence=json.loads(r["evidence_json"] or "{}"),
                    confidence=r["confidence"],
                    status=r["status"],
                )
            )
        return issues

    def save_retest_result(self, res: RetestResult) -> None:
        conn = get_db_connection(self.db_path)
        with conn:
            conn.execute(
                """
                INSERT INTO retest_results (
                    id, baseline_run_id, retest_run_id, element_fingerprint,
                    rule_id, status, explanation, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    res.id,
                    res.baseline_run_id,
                    res.retest_run_id,
                    res.element_fingerprint,
                    res.rule_id,
                    res.status,
                    res.explanation,
                    res.created_at,
                ),
            )
        conn.close()

    def get_retest_results(self, retest_run_id: str) -> List[RetestResult]:
        conn = get_db_connection(self.db_path)
        rows = conn.execute(
            "SELECT * FROM retest_results WHERE retest_run_id = ?",
            (retest_run_id,),
        ).fetchall()
        conn.close()
        return [
            RetestResult(
                id=r["id"],
                baseline_run_id=r["baseline_run_id"],
                retest_run_id=r["retest_run_id"],
                element_fingerprint=r["element_fingerprint"],
                rule_id=r["rule_id"],
                status=r["status"],
                explanation=r["explanation"],
                created_at=r["created_at"],
            )
            for r in rows
        ]
