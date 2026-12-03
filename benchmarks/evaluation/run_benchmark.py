"""Automated Benchmark Evaluation Runner for VKAT.

Executes all ground-truth benchmark cases, counts True Positives (TP),
False Positives (FP), and False Negatives (FN), and computes Precision, Recall, and F1.
"""

import asyncio
import json
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd
from rich.console import Console
from rich.table import Table

from vkat.cli import execute_scan
from vkat.storage.repository import StorageRepository

console = Console()


async def run_all_benchmarks() -> pd.DataFrame:
    benchmarks_file = Path("benchmarks") / "ground_truth.json"
    if not benchmarks_file.exists():
        console.print("[red]Error: benchmarks/ground_truth.json not found.[/red]")
        return pd.DataFrame()

    data = json.loads(benchmarks_file.read_text(encoding="utf-8"))
    test_cases = data.get("benchmarks", [])
    repo = StorageRepository()

    results: List[Dict[str, Any]] = []

    for tc in test_cases:
        tc_id = tc["id"]
        rel_file = tc["file"]
        category = tc["category"]
        is_fault = tc["is_fault"]

        abs_path = (Path("benchmarks") / rel_file).resolve()
        file_url = f"file:///{abs_path.as_posix()}"

        console.print(f"[bold cyan]Running Benchmark [{tc_id}]:[/bold cyan] {rel_file}")
        run_id = await execute_scan(file_url, headless=True, max_steps=15)
        issues = repo.get_issues(run_id)

        # Filter issues relevant to this category
        cat_issues = [i for i in issues if i.rule_id == category]
        detected_fault = len(cat_issues) > 0

        # Confusion Matrix classification
        if is_fault and detected_fault:
            outcome = "TP"  # True Positive
        elif not is_fault and not detected_fault:
            outcome = "TN"  # True Negative
        elif not is_fault and detected_fault:
            outcome = "FP"  # False Positive
        else:
            outcome = "FN"  # False Negative

        results.append({
            "Benchmark_ID": tc_id,
            "Category": category,
            "Is_Fault": is_fault,
            "Detected": detected_fault,
            "Outcome": outcome,
            "Issues_Count": len(cat_issues),
            "Run_ID": run_id,
        })

    df = pd.DataFrame(results)

    # Compute per-category and overall metrics
    table = Table(title="VKAT Benchmark Accuracy Evaluation Results")
    table.add_column("Category", style="cyan bold")
    table.add_column("TP", style="green")
    table.add_column("TN", style="green")
    table.add_column("FP", style="red")
    table.add_column("FN", style="red")
    table.add_column("Precision", style="bold")
    table.add_column("Recall", style="bold")
    table.add_column("F1-Score", style="bold yellow")

    categories = list(df["Category"].unique()) + ["OVERALL"]

    for cat in categories:
        sub_df = df if cat == "OVERALL" else df[df["Category"] == cat]
        tp = sum(sub_df["Outcome"] == "TP")
        tn = sum(sub_df["Outcome"] == "TN")
        fp = sum(sub_df["Outcome"] == "FP")
        fn = sum(sub_df["Outcome"] == "FN")

        prec = tp / (tp + fp) if (tp + fp) > 0 else 1.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 1.0
        f1 = (2 * prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0

        table.add_row(
            cat,
            str(tp),
            str(tn),
            str(fp),
            str(fn),
            f"{prec:.1%}",
            f"{rec:.1%}",
            f"{f1:.1%}",
        )

    console.print(table)
    return df


if __name__ == "__main__":
    asyncio.run(run_all_benchmarks())
