"""Pydantic data models for VKAT (Runs, Traces, Issues, and Retest Diffs)."""

from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
import uuid


def generate_uuid() -> str:
    return str(uuid.uuid4())


def current_iso_time() -> str:
    return datetime.now(timezone.utc).isoformat()


class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float


class TraceStep(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    run_id: str
    step_number: int
    key_action: str = "Tab"  # Tab, Shift+Tab, Escape, Enter
    element_fingerprint: str
    tag_name: str
    role: Optional[str] = None
    accessible_name: Optional[str] = None
    dom_path: str = ""
    bounding_box: Optional[BoundingBox] = None
    computed_styles: Dict[str, str] = Field(default_factory=dict)
    screenshot_path: Optional[str] = None
    crop_screenshot_path: Optional[str] = None
    unfocused_crop_path: Optional[str] = None
    url: str = ""
    is_in_dialog: bool = False
    attributes: Dict[str, str] = Field(default_factory=dict)


class Issue(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    run_id: str
    rule_id: str  # "keyboard-trap", "focus-visibility", "skip-link", "focus-order"
    element_fingerprint: str
    element_summary: str
    severity: str  # "critical", "high", "medium", "low", "review"
    title: str
    description: str
    suggested_fix: str
    evidence: Dict[str, Any] = Field(default_factory=dict)
    confidence: float = 1.0
    status: str = "detected"  # "detected", "needs_review", "passed"


class Run(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    target_url: str
    created_at: str = Field(default_factory=current_iso_time)
    completed_at: Optional[str] = None
    status: str = "running"  # "running", "completed", "failed"
    total_steps: int = 0
    browser: str = "chromium"
    issues_count: int = 0
    metadata: Dict[str, Any] = Field(default_factory=dict)


class RetestResult(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    baseline_run_id: str
    retest_run_id: str
    element_fingerprint: str
    rule_id: str
    status: str  # "fixed", "still_present", "new", "regressed"
    explanation: str
    created_at: str = Field(default_factory=current_iso_time)
