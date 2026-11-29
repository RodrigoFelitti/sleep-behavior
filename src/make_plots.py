import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"

GOOD = "#4c9a6b"
POOR = "#c0576a"


def to_min_after_6pm(hhmm):
    if not isinstance(hhmm, str) or ":" not in hhmm:
        return None
    h, m = map(int, hhmm.split(":"))
    if h < 18:
        h += 24
    return (h - 18) * 60 + m


def night_timeline(pred, out):
    pred = pred.copy()
    pred["short"] = pred["date"].str.slice(5)
    colors = [POOR if x == 0 else GOOD for x in pred["predicted_label"]]

    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.bar(pred["short"], pred["Sleep Duration"], color=colors)
    ax.set_ylabel("Sleep duration (h)")
    ax.set_xlabel("Night (wake date)")
    ax.set_title("Sleep duration per night (red = model flagged poor)")
    ax.tick_params(axis="x", rotation=45)
    ax.axhline(7, color="gray", ls="--", lw=1, alpha=0.6)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def agreement_scatter(df, out):
    fig, ax = plt.subplots(figsize=(6, 5))
    colors = [POOR if x == 0 else GOOD for x in df["predicted_label"]]
    ax.scatter(df["subjective_sleep_1_5"], df["predicted_proba_good"],
               c=colors, s=90, edgecolor="white", zorder=3)
    ax.axhline(0.5, color="gray", ls="--", lw=1)
    ax.set_xlabel("Subjective sleep rating (1-5)")
    ax.set_ylabel("Model probability of good sleep")
    ax.set_title("Model confidence vs how the night actually felt")
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def trigger_ranking(corr, out):
    corr = corr.copy().sort_values("corr_with_subjective")
    colors = [POOR if v < 0 else GOOD for v in corr["corr_with_subjective"]]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(corr["behaviour"], corr["corr_with_subjective"], color=colors)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlabel("Correlation with subjective sleep rating")
    ax.set_title("Behaviours ranked by association with self-rated sleep")
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", "-p", type=Path, default=ROOT / "data" / "personal" / "predictions.csv")
    ap.add_argument("--merged", "-m", type=Path, default=REPORTS / "analysis_merged.csv")
    ap.add_argument("--correlations", "-c", type=Path, default=REPORTS / "behaviour_correlations.csv")
    args = ap.parse_args()

    REPORTS.mkdir(exist_ok=True)
    pred = pd.read_csv(args.predictions)
    merged = pd.read_csv(args.merged)
    corr = pd.read_csv(args.correlations)

    night_timeline(pred, REPORTS / "night_timeline.png")
    agreement_scatter(merged, REPORTS / "agreement_scatter.png")
    trigger_ranking(corr, REPORTS / "trigger_ranking.png")
    print("wrote 3 plots to reports/")


if __name__ == "__main__":
    main()