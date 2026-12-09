"""Lightweight HTTP Server and REST API for the VKAT Web Dashboard."""

import asyncio
import io
import json
import mimetypes
import os
import sys
import threading
import time
import uuid
import webbrowser
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from vkat.storage.repository import StorageRepository
from vkat.reporting.generator import ReportGenerator
from vkat.core.browser import BrowserManager
from vkat.core.walker import TabWalker
from vkat.analyzers.trap import KeyboardTrapAnalyzer
from vkat.analyzers.visibility import FocusVisibilityAnalyzer
from vkat.analyzers.skip_link import SkipLinkAnalyzer
from vkat.analyzers.focus_order import FocusOrderAnalyzer
from vkat.retest.comparator import RetestComparator
from vkat.storage.models import Run

# In-memory background tasks tracking
active_tasks = {}

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
STATIC_HTML_PATH = Path(__file__).resolve().parent / "dashboard.html"
REPORTS_DIR = PROJECT_ROOT / "reports"


def run_async_task(task_id: str, coro_func, *args, **kwargs):
    """Run an async coroutine in a background worker thread and capture logs."""
    active_tasks[task_id] = {
        "id": task_id,
        "status": "running",
        "logs": [],
        "result": None,
        "error": None,
        "start_time": time.time(),
    }

    def log(msg: str):
        active_tasks[task_id]["logs"].append(f"[{time.strftime('%H:%M:%S')}] {msg}")

    def worker():
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(coro_func(log, *args, **kwargs))
            active_tasks[task_id]["status"] = "done"
            active_tasks[task_id]["result"] = result
            log("Task completed successfully.")
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            active_tasks[task_id]["status"] = "error"
            active_tasks[task_id]["error"] = str(e)
            log(f"ERROR: {str(e)}\n{tb}")
        finally:
            loop.close()

    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
    return task_id


async def task_scan(log, url: str, headless: bool = True, max_steps: int = 40):
    repo = StorageRepository()
    run = Run(target_url=url, browser="chromium", status="running")
    repo.save_run(run)

    artifacts_dir = REPORTS_DIR / "artifacts" / run.id
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    log(f"Initializing Chromium (headed={not headless})...")
    log(f"Navigating to: {url}")
    browser_mgr = BrowserManager(headless=headless)

    try:
        async with browser_mgr.get_page() as page:
            await page.goto(url, wait_until="load", timeout=30000)
            log(f"Page loaded. Starting tab-walk simulation (max {max_steps} steps)...")

            walker = TabWalker(
                page=page,
                run_id=run.id,
                artifacts_dir=artifacts_dir,
                step_delay_ms=80,
                max_steps=max_steps,
            )
            traces = await walker.execute_walk()
            log(f"Tab-walk finished. Recorded {len(traces)} tab stops.")

            for step in traces:
                repo.save_trace_step(step)

            log("Running analyzers (Trap, Focus Visibility, Skip-Link, Focus Order)...")
            trap_analyzer = KeyboardTrapAnalyzer()
            visibility_analyzer = FocusVisibilityAnalyzer()
            skip_link_analyzer = SkipLinkAnalyzer()
            focus_order_analyzer = FocusOrderAnalyzer()

            trap_issues = await trap_analyzer.analyze(run.id, traces, page)
            visibility_issues = await visibility_analyzer.analyze(run.id, traces, page)
            skip_link_issues = await skip_link_analyzer.analyze(run.id, traces, page)
            focus_order_issues = await focus_order_analyzer.analyze(run.id, traces, page)

            all_issues = trap_issues + visibility_issues + skip_link_issues + focus_order_issues
            for issue in all_issues:
                repo.save_issue(issue)

            run.status = "completed"
            run.total_steps = len(traces)
            run.issues_count = len(all_issues)
            run.completed_at = datetime.now(timezone.utc).isoformat()
            repo.save_run(run)
            log(f"Detected {len(all_issues)} issues across checks.")

            reporter = ReportGenerator(repo)
            report_path = reporter.generate_html_report(run.id)
            log(f"Generated visual report: {report_path.name}")

            return {
                "run_id": run.id,
                "url": url,
                "steps_count": len(traces),
                "issues_count": len(all_issues),
                "report_file": report_path.name,
            }
    except Exception as exc:
        run.status = "failed"
        repo.save_run(run)
        raise exc


async def task_retest(log, url: str, baseline_id: str, headless: bool = True, max_steps: int = 40):
    repo = StorageRepository()
    baseline_run = repo.get_run(baseline_id)
    if not baseline_run:
        raise ValueError(f"Baseline run '{baseline_id}' not found.")

    baseline_issues = repo.get_issues(baseline_id)
    log(f"Loaded baseline run {baseline_id} with {len(baseline_issues)} issues.")

    new_run = Run(target_url=url, browser="chromium", status="running", metadata={"baseline_run_id": baseline_id})
    repo.save_run(new_run)

    artifacts_dir = REPORTS_DIR / "artifacts" / new_run.id
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    log(f"Navigating to modified URL: {url}...")
    browser_mgr = BrowserManager(headless=headless)

    try:
        async with browser_mgr.get_page() as page:
            await page.goto(url, wait_until="load", timeout=30000)
            log("Starting tab-walk simulation...")

            walker = TabWalker(
                page=page,
                run_id=new_run.id,
                artifacts_dir=artifacts_dir,
                step_delay_ms=80,
                max_steps=max_steps,
            )
            new_trace = await walker.execute_walk()
            for step in new_trace:
                repo.save_trace_step(step)

            trap_analyzer = KeyboardTrapAnalyzer()
            visibility_analyzer = FocusVisibilityAnalyzer()
            skip_link_analyzer = SkipLinkAnalyzer()
            focus_order_analyzer = FocusOrderAnalyzer()

            trap_issues = await trap_analyzer.analyze(new_run.id, new_trace, page)
            visibility_issues = await visibility_analyzer.analyze(new_run.id, new_trace, page)
            skip_link_issues = await skip_link_analyzer.analyze(new_run.id, new_trace, page)
            focus_order_issues = await focus_order_analyzer.analyze(new_run.id, new_trace, page)

            new_issues = trap_issues + visibility_issues + skip_link_issues + focus_order_issues
            for issue in new_issues:
                repo.save_issue(issue)

            log("Comparing findings against baseline element fingerprints...")
            comparator = RetestComparator(repo)
            retest_results = comparator.compare_runs(baseline_id, new_run.id)

            new_run.status = "completed"
            new_run.total_steps = len(new_trace)
            new_run.issues_count = len(new_issues)
            new_run.completed_at = datetime.now(timezone.utc).isoformat()
            repo.save_run(new_run)

            fixed = sum(1 for r in retest_results if r.status.upper() == "FIXED")
            still_present = sum(1 for r in retest_results if r.status.upper() == "STILL_PRESENT")
            new_cnt = sum(1 for r in retest_results if r.status.upper() == "NEW")

            log(f"Retest comparison done: {fixed} FIXED, {still_present} STILL PRESENT, {new_cnt} NEW.")

            reporter = ReportGenerator(repo)
            report_path = reporter.generate_html_report(new_run.id)
            log(f"Retest report generated: {report_path.name}")

            return {
                "run_id": new_run.id,
                "baseline_id": baseline_id,
                "fixed": fixed,
                "still_present": still_present,
                "new": new_cnt,
                "report_file": report_path.name,
            }
    except Exception as exc:
        new_run.status = "failed"
        repo.save_run(new_run)
        raise exc


async def task_benchmark(log, chart: bool = True):
    from benchmarks.evaluation.run_benchmark import run_all_benchmarks
    from benchmarks.evaluation.metrics_chart import generate_evaluation_chart

    log("Running 24-case benchmark suite (12 fault pages + 12 good twin controls)...")
    res = await run_all_benchmarks()
    log("Completed benchmark execution. Aggregating TP, TN, FP, FN metrics...")
    if chart:
        log("Rendering accuracy chart to reports/evaluation_metrics.png...")
        generate_evaluation_chart()
        log("Accuracy chart generated.")
    return res


async def task_compare_axe(log):
    from benchmarks.evaluation.compare_tools import compare_all_benchmarks

    log("Running comparative audit: VKAT vs. axe-core on dynamic keyboard faults...")
    res = await compare_all_benchmarks()
    log("Comparison complete! Tool comparison chart updated at reports/tool_comparison.png.")
    return res


class VKATRequestHandler(BaseHTTPRequestHandler):
    """Custom request handler for VKAT UI and API."""

    def _send_json(self, data, status=HTTPStatus.OK):
        body = json.dumps(data, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        # 1. Root / UI Dashboard
        if path in ("/", "/index.html", "/dashboard"):
            if not STATIC_HTML_PATH.exists():
                self.send_error(HTTPStatus.NOT_FOUND, "Dashboard template not found.")
                return
            content = STATIC_HTML_PATH.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        # 2. Static Reports & Artifacts
        if path.startswith("/reports/"):
            rel_file = path.replace("/reports/", "", 1)
            file_path = (REPORTS_DIR / rel_file).resolve()
            if not str(file_path).startswith(str(REPORTS_DIR.resolve())) or not file_path.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "Report or asset not found.")
                return
            mime_type, _ = mimetypes.guess_type(str(file_path))
            mime_type = mime_type or "application/octet-stream"
            content = file_path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime_type)
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        # 3. API: List Runs
        if path == "/api/runs":
            repo = StorageRepository()
            runs = repo.list_runs()
            res = []
            for r in runs:
                issues = repo.get_issues(r.id)
                retests = repo.get_retest_results(r.id)
                baseline_id = None
                if isinstance(r.metadata, dict) and r.metadata.get("baseline_run_id"):
                    baseline_id = r.metadata.get("baseline_run_id")
                elif retests:
                    baseline_id = retests[0].baseline_run_id
                res.append({
                    "id": r.id,
                    "target_url": r.target_url,
                    "timestamp": r.created_at or "",
                    "browser": r.browser,
                    "status": r.status,
                    "total_steps": r.total_steps,
                    "baseline_run_id": baseline_id,
                    "total_issues": len(issues),
                    "critical_count": sum(1 for i in issues if str(i.severity).upper() == "CRITICAL"),
                    "high_count": sum(1 for i in issues if str(i.severity).upper() == "HIGH"),
                    "medium_count": sum(1 for i in issues if str(i.severity).upper() == "MEDIUM"),
                    "review_count": sum(1 for i in issues if str(i.severity).upper() in ("LOW", "REVIEW")),
                    "retest_summary": {
                        "fixed": sum(1 for res_item in retests if str(res_item.status).upper() == "FIXED"),
                        "still_present": sum(1 for res_item in retests if str(res_item.status).upper() == "STILL_PRESENT"),
                        "new": sum(1 for res_item in retests if str(res_item.status).upper() == "NEW"),
                    } if retests else None,
                    "report_url": f"/reports/report_{r.id}.html" if (REPORTS_DIR / f"report_{r.id}.html").exists() else None,
                })
            self._send_json({"runs": res})
            return

        # 3b. API: Side-by-Side Compare Two Runs (Before vs After)
        if path == "/api/compare":
            before_id = query.get("before", [""])[0]
            after_id = query.get("after", [""])[0]
            if not before_id or not after_id:
                self._send_json({"error": "Both 'before' and 'after' run IDs are required."}, HTTPStatus.BAD_REQUEST)
                return

            repo = StorageRepository()
            before_run = repo.get_run(before_id)
            after_run = repo.get_run(after_id)
            if not before_run or not after_run:
                self.send_error(HTTPStatus.NOT_FOUND, "One or both runs not found.")
                return

            def norm_issue(issue_obj):
                d = issue_obj.model_dump()
                shot = (d.get("evidence") or {}).get("screenshot")
                if shot:
                    clean = str(shot).replace("\\", "/")
                    if clean.startswith("reports/"):
                        clean = clean[len("reports/"):]
                    d["screenshot_url"] = f"/reports/{clean}"
                else:
                    d["screenshot_url"] = None
                return d

            before_issues = [norm_issue(i) for i in repo.get_issues(before_id)]
            after_issues = [norm_issue(i) for i in repo.get_issues(after_id)]
            stored_retests = [
                r.model_dump()
                for r in repo.get_retest_results(after_id)
                if r.baseline_run_id == before_id
            ]

            if not stored_retests and (before_issues or after_issues):
                from vkat.core.fingerprint import similarity_score
                matched_after = set()
                for b in before_issues:
                    found = None
                    for a in after_issues:
                        if b["rule_id"] == a["rule_id"] and similarity_score(b["element_fingerprint"], a["element_fingerprint"]) >= 0.8:
                            found = a
                            break
                    if found:
                        matched_after.add(found["id"])
                        stored_retests.append({
                            "rule_id": b["rule_id"],
                            "element_fingerprint": b["element_fingerprint"],
                            "status": "still_present",
                            "explanation": f"Fault '{b['rule_id']}' is still present on {b['element_summary']}.",
                        })
                    else:
                        stored_retests.append({
                            "rule_id": b["rule_id"],
                            "element_fingerprint": b["element_fingerprint"],
                            "status": "fixed",
                            "explanation": f"Fault '{b['rule_id']}' on {b['element_summary']} has been resolved.",
                        })
                for a in after_issues:
                    if a["id"] not in matched_after:
                        stored_retests.append({
                            "rule_id": a["rule_id"],
                            "element_fingerprint": a["element_fingerprint"],
                            "status": "new",
                            "explanation": f"New issue '{a['rule_id']}' detected on {a['element_summary']}.",
                        })

            self._send_json({
                "before": {
                    "run": before_run.model_dump(),
                    "issues": before_issues,
                    "report_url": f"/reports/report_{before_id}.html" if (REPORTS_DIR / f"report_{before_id}.html").exists() else None,
                },
                "after": {
                    "run": after_run.model_dump(),
                    "issues": after_issues,
                    "report_url": f"/reports/report_{after_id}.html" if (REPORTS_DIR / f"report_{after_id}.html").exists() else None,
                },
                "retest_results": stored_retests,
                "summary": {
                    "fixed": sum(1 for r in stored_retests if str(r.get("status", "")).lower() == "fixed"),
                    "still_present": sum(1 for r in stored_retests if str(r.get("status", "")).lower() == "still_present"),
                    "new": sum(1 for r in stored_retests if str(r.get("status", "")).lower() == "new"),
                },
            })
            return

        # 4. API: Run Details
        if path.startswith("/api/runs/"):
            run_id = path.split("/")[-1]
            repo = StorageRepository()
            run = repo.get_run(run_id)
            if not run:
                self.send_error(HTTPStatus.NOT_FOUND, "Run not found.")
                return
            issues = repo.get_issues(run_id)
            retests = repo.get_retest_results(run_id)
            self._send_json({
                "run": run.model_dump(),
                "issues": [i.model_dump() for i in issues],
                "retest_results": [r.model_dump() for r in retests],
                "report_url": f"/reports/report_{run_id}.html" if (REPORTS_DIR / f"report_{run_id}.html").exists() else None,
            })
            return

        # 5. API: Task Status
        if path.startswith("/api/task/"):
            task_id = path.split("/")[-1]
            task = active_tasks.get(task_id)
            if not task:
                self.send_error(HTTPStatus.NOT_FOUND, "Task not found.")
                return
            self._send_json(task)
            return

        # 6. API: Metrics & Charts info
        if path == "/api/metrics":
            eval_chart = REPORTS_DIR / "evaluation_metrics.png"
            axe_chart = REPORTS_DIR / "tool_comparison.png"
            self._send_json({
                "evaluation_chart_url": "/reports/evaluation_metrics.png" if eval_chart.exists() else None,
                "tool_comparison_url": "/reports/tool_comparison.png" if axe_chart.exists() else None,
            })
            return

        # 7. API: Workspace Config & Local Presets
        if path == "/api/config":
            presets = [
                {
                    "id": "demo-buggy",
                    "label": "demo/1_buggy_site",
                    "tag": "BUGGY",
                    "url": (PROJECT_ROOT / "demo_website" / "1_buggy_site" / "index.html").resolve().as_uri(),
                },
                {
                    "id": "demo-fixed",
                    "label": "demo/2_fixed_site",
                    "tag": "FIXED",
                    "url": (PROJECT_ROOT / "demo_website" / "2_fixed_site" / "index.html").resolve().as_uri(),
                },
                {
                    "id": "samarth",
                    "label": "tezu.samarth.edu.in",
                    "tag": "LIVE",
                    "url": "https://tezu.samarth.edu.in/index.php/site/login",
                },
                {
                    "id": "bench-trap",
                    "label": "bench/trap_input_loop",
                    "tag": "2.1.2",
                    "url": (PROJECT_ROOT / "benchmarks" / "pages" / "traps" / "trap_input_loop.html").resolve().as_uri(),
                },
                {
                    "id": "bench-vis",
                    "label": "bench/invisible_outline",
                    "tag": "2.4.7",
                    "url": (PROJECT_ROOT / "benchmarks" / "pages" / "focus_visibility" / "invisible_outline_none.html").resolve().as_uri(),
                },
                {
                    "id": "bench-skip",
                    "label": "bench/missing_skip_link",
                    "tag": "2.4.1",
                    "url": (PROJECT_ROOT / "benchmarks" / "pages" / "skip_links" / "missing_skip_link.html").resolve().as_uri(),
                },
            ]
            self._send_json({
                "project_root": str(PROJECT_ROOT),
                "presets": presets,
            })
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Endpoint not found.")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        # Read JSON body
        content_len = int(self.headers.get("Content-Length", 0))
        body = {}
        if content_len > 0:
            raw_body = self.rfile.read(content_len).decode("utf-8")
            try:
                body = json.loads(raw_body)
            except Exception:
                body = {}

        # 1. API: Start Scan
        if path == "/api/scan":
            url = body.get("url")
            if not url:
                self._send_json({"error": "Missing URL"}, HTTPStatus.BAD_REQUEST)
                return
            headless = not bool(body.get("headed", False))
            steps = int(body.get("steps", 35))
            task_id = str(uuid.uuid4())
            run_async_task(task_id, task_scan, url=url, headless=headless, max_steps=steps)
            self._send_json({"task_id": task_id, "status": "running"})
            return

        # 2. API: Start Retest
        if path == "/api/retest":
            url = body.get("url")
            baseline_id = body.get("baseline")
            if not url or not baseline_id:
                self._send_json({"error": "Missing URL or baseline run ID"}, HTTPStatus.BAD_REQUEST)
                return
            headless = not bool(body.get("headed", False))
            steps = int(body.get("steps", 35))
            task_id = str(uuid.uuid4())
            run_async_task(task_id, task_retest, url=url, baseline_id=baseline_id, headless=headless, max_steps=steps)
            self._send_json({"task_id": task_id, "status": "running"})
            return

        # 3. API: Run Benchmark
        if path == "/api/benchmark":
            task_id = str(uuid.uuid4())
            run_async_task(task_id, task_benchmark, chart=True)
            self._send_json({"task_id": task_id, "status": "running"})
            return

        # 4. API: Compare axe-core
        if path == "/api/compare_axe":
            task_id = str(uuid.uuid4())
            run_async_task(task_id, task_compare_axe)
            self._send_json({"task_id": task_id, "status": "running"})
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Endpoint not found.")


def start_server(host: str = "127.0.0.1", port: int = 8765, open_browser: bool = True):
    """Start the VKAT local web server and launch browser."""
    server_address = (host, port)
    httpd = ThreadingHTTPServer(server_address, VKATRequestHandler)
    url = f"http://{host}:{port}/"
    print(f"\n=======================================================")
    print(f"  VKAT Software Dashboard running at: {url}")
    print(f"  Press Ctrl+C in this terminal to stop.")
    print(f"=======================================================\n")

    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down VKAT server...")
        httpd.shutdown()
