"""Analyse Campus Route study data (Part A, within subjects).

Usage:  python analyze.py campus-route-study-*.csv [more.csv ...] [--out results]

Merges the CSV exports from all study phones, keeps participants who completed
both conditions, and compares Barrier-aware vs Baseline per participant with the
Wilcoxon signed-rank test (two-sided, alpha = .05) and the matched-pairs
rank-biserial correlation as effect size. Writes a summary table (CSV + Markdown)
and one chart.
"""
import argparse, pathlib
import numpy as np, pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MEASURES = [  # column, label, higher_is_better
    ("understanding_correct_of_4", "Route understanding (correct of 4)", True),
    ("confidence_1_7", "Confidence (1–7)", True),
    ("umux_lite_0_100", "UMUX-LITE (0–100)", True),
    ("ease_1_7", "Task ease, SEQ (1–7)", True),
    ("decision_s", "Decision time (s)", False),
    ("task_s", "Task time (s)", False),
]
# route_fits_persona is 0 in the baseline by construction (shortest route only),
# so it is reported descriptively below and not tested.

def rank_biserial(d):
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    r = stats.rankdata(np.abs(d))
    return (r[d > 0].sum() - r[d < 0].sum()) / r.sum()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(exist_ok=True)
    df = pd.concat([pd.read_csv(f) for f in a.files], ignore_index=True).drop_duplicates(["pid", "condition"], keep="last")
    complete = df.groupby("pid")["condition"].nunique()
    df = df[df.pid.isin(complete[complete == 2].index)]
    n = df.pid.nunique()
    rows = []
    for col, label, hib in MEASURES:
        w = df.pivot(index="pid", columns="condition", values=col).astype(float).dropna()
        d = (w["aware"] - w["baseline"]).to_numpy()
        try:
            res = stats.wilcoxon(w["aware"], w["baseline"], zero_method="wilcox", alternative="two-sided")
            stat, p = res.statistic, res.pvalue
        except ValueError:          # all differences zero
            stat, p = np.nan, 1.0
        ci = stats.t.interval(0.95, len(d) - 1, loc=d.mean(), scale=stats.sem(d)) if len(d) > 1 and d.std() > 0 else (np.nan, np.nan)
        rows.append({
            "measure": label, "n": len(w),
            "baseline_mean": w["baseline"].mean(), "baseline_sd": w["baseline"].std(),
            "aware_mean": w["aware"].mean(), "aware_sd": w["aware"].std(),
            "mean_diff": d.mean(), "diff_ci95_low": ci[0], "diff_ci95_high": ci[1],
            "wilcoxon_W": stat, "p": p, "rank_biserial_r": rank_biserial(d),
            "direction": "better" if (d.mean() > 0) == hib and d.mean() != 0 else ("worse" if d.mean() != 0 else "no change"),
        })
    res = pd.DataFrame(rows)
    res.to_csv(out / "summary.csv", index=False)
    with open(out / "summary.md", "w") as f:
        f.write(f"Participants with both conditions: n = {n}\n\n")
        f.write(res.round(3).to_markdown(index=False))
        fits = df.groupby("condition")["route_fits_persona"].mean()
        f.write(f"\n\nChosen route fits persona (descriptive, baseline is 0 by construction): baseline {fits.get('baseline', float('nan')):.2f}, barrier-aware {fits.get('aware', float('nan')):.2f}")
        f.write("\n\nNote: task time includes the simulated walk, and barrier-aware routes are longer, so it is not a pure measure of interface effort.")
        f.write("\n\nOrder check (mean understanding by task position):\n\n")
        f.write(df.groupby(["task", "condition"])["understanding_correct_of_4"].mean().round(2).to_frame().to_markdown())
    print(open(out / "summary.md").read())

    show = MEASURES[:4]
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.2))
    for ax, (col, label, _) in zip(axes, show):
        w = df.pivot(index="pid", columns="condition", values=col).astype(float).dropna()
        m = [w["baseline"].mean(), w["aware"].mean()]
        e = [stats.sem(w["baseline"]) * 1.96 if len(w) > 1 else 0, stats.sem(w["aware"]) * 1.96 if len(w) > 1 else 0]
        ax.bar(["Baseline", "Barrier-aware"], m, yerr=e, capsize=4, color=["#9AA5B1", "#2E658F"])
        for _, r in w.iterrows():
            ax.plot([0, 1], [r["baseline"], r["aware"]], color="#B3521A", alpha=.25, lw=1)
        ax.set_title(label, fontsize=9); ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(f"Part A, n = {n} (bars: mean ± 95% CI; lines: individual participants)", fontsize=9)
    fig.tight_layout(); fig.savefig(out / "results_chart.png", dpi=200)

if __name__ == "__main__":
    main()
