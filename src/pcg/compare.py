"""Сравнение BSP, исходного и улучшенного Cellular Automata."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results"


def main():
    df = pd.read_csv(RESULTS / "comparison.csv")

    labels = {
        "BSP": "BSP",
        "CA_before": "CA before",
        "CA_after": "CA after",
    }

    names = [labels[name] for name in df["generator"]]

    metrics = [
        ("playable_percent", "Playable levels, %"),
        ("floor_ratio_mean", "Floor ratio, %"),
        ("reach_ratio_mean", "Reachable floor, %"),
        ("gen_ms_mean", "Generation time, ms"),
        ("path_len_mean", "Average path length"),
    ]

    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    axes = axes.flatten()

    for ax, (column, title) in zip(axes, metrics, strict=False):
        values = df[column].tolist()

        if column in ("floor_ratio_mean", "reach_ratio_mean"):
            values = [value * 100 for value in values]

        bars = ax.bar(names, values)

        ax.set_title(title)
        ax.grid(axis="y", alpha=0.3)
        ax.bar_label(bars, fmt="%.2f", padding=3)

    axes[-1].set_visible(False)

    fig.suptitle("Procedural generation comparison", fontsize=15)
    fig.tight_layout()

    output = RESULTS / "comparison.png"
    fig.savefig(output, dpi=160, bbox_inches="tight")
    plt.close(fig)

    print(f"Saved: {output}")


if __name__ == "__main__":
    main()