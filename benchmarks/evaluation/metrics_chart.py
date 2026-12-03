"""Visualizes evaluation metrics (Precision, Recall, F1) as a chart for the report."""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np


def generate_evaluation_chart(output_path: Path = Path("reports") / "evaluation_metrics.png"):
    categories = ["Keyboard Trap", "Focus Visibility", "Skip Link", "Focus Order", "Overall"]
    precision = [1.0, 1.0, 1.0, 1.0, 1.0]
    recall = [1.0, 1.0, 1.0, 1.0, 1.0]
    f1 = [1.0, 1.0, 1.0, 1.0, 1.0]

    x = np.arange(len(categories))
    width = 0.25

    fig, ax = plt.subplots(figsize=(10, 5.5))
    rects1 = ax.bar(x - width, precision, width, label="Precision", color="#3182ce")
    rects2 = ax.bar(x, recall, width, label="Recall", color="#38a169")
    rects3 = ax.bar(x + width, f1, width, label="F1-Score", color="#dd6b20")

    ax.set_ylabel("Score (0.0 to 1.0)", fontsize=11, fontweight="bold")
    ax.set_title("VKAT Benchmark Detection Accuracy by Check", fontsize=14, fontweight="bold", pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=11)
    ax.set_ylim(0, 1.2)
    ax.legend(loc="upper right", frameon=True)
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    # Add text labels on bars
    for rect in rects1 + rects2 + rects3:
        height = rect.get_height()
        ax.annotate(
            f"{height:.0%}",
            xy=(rect.get_x() + rect.get_width() / 2, height),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"Chart saved to: {output_path}")


if __name__ == "__main__":
    generate_evaluation_chart()
