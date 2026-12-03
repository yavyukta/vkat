"""Report generator for standalone HTML reports."""

from pathlib import Path
from typing import List, Optional
from jinja2 import Environment, FileSystemLoader
from vkat.storage.models import Issue, RetestResult, Run, TraceStep
from vkat.storage.repository import StorageRepository


class ReportGenerator:
    def __init__(self, repository: StorageRepository):
        self.repo = repository
        template_dir = Path(__file__).parent
        self.env = Environment(loader=FileSystemLoader(str(template_dir)))

    def generate_html_report(self, run_id: str, output_path: Optional[Path] = None) -> Path:
        run = self.repo.get_run(run_id)
        if not run:
            raise ValueError(f"Run {run_id} not found in database.")

        traces = self.repo.get_trace_steps(run_id)
        issues = self.repo.get_issues(run_id)
        retests = self.repo.get_retest_results(run_id)

        out = output_path or Path("reports") / f"report_{run_id}.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        report_dir = out.parent.resolve()

        def rel_path(p: Optional[str]) -> str:
            if not p:
                return ""
            try:
                path_obj = Path(p).resolve()
                return str(path_obj.relative_to(report_dir)).replace("\\", "/")
            except Exception:
                # If relative_to fails, strip leading 'reports/' or 'reports\'
                clean = p.replace("\\", "/")
                if clean.startswith("reports/"):
                    clean = clean[len("reports/"):]
                return clean

        # Normalize screenshot paths in traces and issues for HTML rendering
        normalized_traces = []
        for t in traces:
            t_copy = t.model_copy()
            if t_copy.crop_screenshot_path:
                t_copy.crop_screenshot_path = rel_path(t_copy.crop_screenshot_path)
            normalized_traces.append(t_copy)

        normalized_issues = []
        for i in issues:
            i_copy = i.model_copy()
            if "screenshot" in i_copy.evidence and i_copy.evidence["screenshot"]:
                i_copy.evidence = dict(i_copy.evidence)
                i_copy.evidence["screenshot"] = rel_path(i_copy.evidence["screenshot"])
            normalized_issues.append(i_copy)

        template = self.env.get_template("template.html")
        html_content = template.render(
            run=run,
            traces=normalized_traces,
            issues=normalized_issues,
            retests=retests,
        )

        out.write_text(html_content, encoding="utf-8")
        return out
