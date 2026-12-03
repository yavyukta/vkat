"""VKAT Command Line Interface (CLI) entry point."""

import argparse
import asyncio
import sys
from datetime import datetime, timezone
from pathlib import Path

# Ensure current working directory is on sys.path for benchmark evaluations
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))
from rich.console import Console
from rich.table import Table

from vkat.core.browser import BrowserManager
from vkat.core.walker import TabWalker
from vkat.analyzers.trap import KeyboardTrapAnalyzer
from vkat.analyzers.visibility import FocusVisibilityAnalyzer
from vkat.analyzers.skip_link import SkipLinkAnalyzer
from vkat.analyzers.focus_order import FocusOrderAnalyzer
from vkat.retest.comparator import RetestComparator
from vkat.reporting.generator import ReportGenerator
from vkat.storage.models import Run
from vkat.storage.repository import StorageRepository


console = Console()


async def execute_scan(url: str, headless: bool = True, max_steps: int = 50) -> str:
    """Core execution logic for scanning a URL."""
    repo = StorageRepository()

    run = Run(
        target_url=url,
        browser="chromium",
        status="running",
    )
    repo.save_run(run)

    artifacts_dir = Path("reports") / "artifacts" / run.id
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    browser_mgr = BrowserManager(headless=headless)

    try:
        async with browser_mgr.get_page() as page:
            console.print(f"[dim]Navigating to {url}...[/dim]")
            await page.goto(url, wait_until="load", timeout=30000)

            walker = TabWalker(
                page=page,
                run_id=run.id,
                artifacts_dir=artifacts_dir,
                step_delay_ms=80,
                max_steps=max_steps,
            )

            console.print(f"[cyan]Simulating keyboard tab-walk (max {max_steps} steps)...[/cyan]")
            traces = await walker.execute_walk()

            for step in traces:
                repo.save_trace_step(step)

            console.print(f"[green]Captured {len(traces)} tab stops.[/green]")

            # Run analyzer modules
            console.print("[cyan]Running detection analyzers (Trap, Focus Visible, Skip-Link, Focus Order)...[/cyan]")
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
            run.completed_at = datetime.now(timezone.utc).isoformat()
            run.total_steps = len(traces)
            run.issues_count = len(all_issues)
            repo.save_run(run)

            # Auto-generate HTML report
            reporter = ReportGenerator(repo)
            report_file = reporter.generate_html_report(run.id)

            # Display summary table
            table = Table(title=f"Scan Findings: {url}")
            table.add_column("Severity", style="bold")
            table.add_column("Rule", style="cyan")
            table.add_column("Element", style="magenta")
            table.add_column("Details")

            if not all_issues:
                table.add_row("[green]PASS[/green]", "All Checks", "-", "No keyboard accessibility faults detected!")
            else:
                for issue in all_issues:
                    color = "red" if issue.severity == "critical" else "yellow"
                    table.add_row(
                        f"[{color}]{issue.severity.upper()}[/{color}]",
                        issue.rule_id,
                        issue.element_summary[:35],
                        issue.title,
                    )

            console.print(table)
            console.print(f"[bold green]Scan complete![/bold green] Run ID: [bold]{run.id}[/bold]")
            console.print(f"[blue]Report generated at:[/blue] {report_file}")
            return run.id

    except Exception as e:
        run.status = "failed"
        repo.save_run(run)
        console.print(f"[bold red]Scan failed:[/bold red] {e}")
        raise e


async def execute_retest(url: str, baseline_run_id: str, headless: bool = True, max_steps: int = 50) -> None:
    """Executes a retest scan and compares results against baseline."""
    repo = StorageRepository()
    baseline = repo.get_run(baseline_run_id)
    if not baseline:
        console.print(f"[red]Error: Baseline run ID '{baseline_run_id}' not found.[/red]")
        return

    console.print(f"[bold blue]Retesting against baseline run:[/bold blue] {baseline_run_id}")
    new_run_id = await execute_scan(url, headless=headless, max_steps=max_steps)

    comparator = RetestComparator(repo)
    retest_results = comparator.compare_runs(baseline_run_id, new_run_id)

    # Re-generate report for new run with retest comparisons included
    reporter = ReportGenerator(repo)
    report_file = reporter.generate_html_report(new_run_id)

    table = Table(title=f"Retest Verification Summary")
    table.add_column("Status", style="bold")
    table.add_column("Rule", style="cyan")
    table.add_column("Verification Details")

    for res in retest_results:
        color = "green" if res.status == "fixed" else ("red" if res.status == "still_present" else "yellow")
        table.add_row(f"[{color}]{res.status.upper()}[/{color}]", res.rule_id, res.explanation)

    console.print(table)
    console.print(f"[bold green]Retest report updated:[/bold green] {report_file}")


def main():
    parser = argparse.ArgumentParser(
        prog="vkat",
        description="Verifiable Keyboard-Accessibility Testing (VKAT)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # `scan` command
    scan_parser = subparsers.add_parser("scan", help="Scan a URL for keyboard accessibility faults")
    scan_parser.add_argument("url", help="Target URL or file path (e.g. http://localhost:8000 or file://...)")
    scan_parser.add_argument("--headful", "--headed", dest="headful", action="store_true", help="Run browser in visible UI mode")
    scan_parser.add_argument("--steps", "--max-steps", dest="steps", type=int, default=50, help="Max tab steps to simulate (default: 50)")

    # `retest` command
    retest_parser = subparsers.add_parser("retest", help="Retest a fixed page against a previous baseline run")
    retest_parser.add_argument("url", help="Target URL of the modified page")
    retest_parser.add_argument("--baseline", required=True, help="Baseline Run ID to compare against")
    retest_parser.add_argument("--headful", "--headed", dest="headful", action="store_true", help="Run browser in visible UI mode")
    retest_parser.add_argument("--steps", "--max-steps", dest="steps", type=int, default=50, help="Max tab steps to simulate")

    # `report` command
    report_parser = subparsers.add_parser("report", help="Generate HTML report for an existing run")
    report_parser.add_argument("run_id", help="Run ID to generate report for")

    # `benchmark` command
    bench_parser = subparsers.add_parser("benchmark", help="Execute the ground-truth benchmark suite")
    bench_parser.add_argument("--compare-axe", action="store_true", help="Run side-by-side comparison with axe-core")
    bench_parser.add_argument("--chart", action="store_true", help="Generate accuracy charts in reports/")

    # `export` command
    export_parser = subparsers.add_parser("export", help="Export run findings to CSV or JSON")
    export_parser.add_argument("--run", help="Specific Run ID to export (exports all runs if omitted)")
    export_parser.add_argument("--format", choices=["csv", "json"], default="csv", help="Export format (default: csv)")
    export_parser.add_argument("--output", default="vkat_export.csv", help="Output file path")

    # `ui` / `dashboard` command
    ui_parser = subparsers.add_parser("ui", help="Launch the interactive Web Dashboard & Software UI")
    ui_parser.add_argument("--port", type=int, default=8765, help="Port to run dashboard on (default: 8765)")
    ui_parser.add_argument("--no-browser", action="store_true", help="Do not automatically open the browser")

    args = parser.parse_args()

    if args.command == "scan":
        asyncio.run(execute_scan(args.url, headless=not args.headful, max_steps=args.steps))
    elif args.command == "retest":
        asyncio.run(execute_retest(args.url, args.baseline, headless=not args.headful, max_steps=args.steps))
    elif args.command == "report":
        repo = StorageRepository()
        reporter = ReportGenerator(repo)
        path = reporter.generate_html_report(args.run_id)
        console.print(f"[green]Report saved to:[/green] {path}")
    elif args.command == "benchmark":
        if args.compare_axe:
            from benchmarks.evaluation.compare_tools import compare_all_benchmarks
            asyncio.run(compare_all_benchmarks())
        else:
            from benchmarks.evaluation.run_benchmark import run_all_benchmarks
            from benchmarks.evaluation.metrics_chart import generate_evaluation_chart
            asyncio.run(run_all_benchmarks())
            if args.chart:
                generate_evaluation_chart()
    elif args.command == "export":
        repo = StorageRepository()
        import sqlite3
        conn = sqlite3.connect(repo.db_path or "vkat.db")
        if args.run:
            query = "SELECT * FROM issues WHERE run_id = ?"
            import pandas as pd
            df = pd.read_sql_query(query, conn, params=(args.run,))
        else:
            query = "SELECT * FROM issues"
            import pandas as pd
            df = pd.read_sql_query(query, conn)
        conn.close()

        out_path = Path(args.output)
        if args.format == "json":
            df.to_json(out_path, orient="records", indent=2)
        else:
            df.to_csv(out_path, index=False)
        console.print(f"[bold green]Exported {len(df)} issue records to:[/bold green] {out_path}")
    elif args.command == "ui":
        from vkat.ui.server import start_server
        start_server(port=args.port, open_browser=not args.no_browser)


if __name__ == "__main__":
    main()
