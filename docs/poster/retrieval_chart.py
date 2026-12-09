"""Retrieval mode comparison bar chart for the GetRight poster.

Usage: python retrieval_chart.py <retrieval report json> <out png>
Data: data/eval/runs/2026-11-30_retrieval_report_gold-v2.json (gold v2, 60 in-scope questions,
index 043b2e106d76, the running index). Same numbers as docs/system-guide.md Section 6.6.
"""
import json
import sys

import matplotlib.pyplot as plt
import numpy as np

report, out = json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]

metrics = [("hit@1", "hit@1"), ("hit@5", "hit@5"), ("mrr", "MRR")]
names = {"dense": "Dense (bge-m3)", "hybrid": "Hybrid (dense + BM25)", "hybrid_rerank": "Hybrid + rerank"}
overall = {m: report["modes"][m]["retrieval"]["overall"] for m in names}
n_items = overall["hybrid_rerank"]["n"]
modes = {names[m]: [overall[m][k] for k, _ in metrics] for m in names}
# Sequential blue ramp (steps 250 / 400 / 600): the modes are ordered pipeline stages.
colors = ["#84b9f3", "#338ced", "#1757ac"]
text_primary, text_secondary, grid = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13})
fig, ax = plt.subplots(figsize=(9, 5.6), dpi=300)
fig.patch.set_facecolor("white")

x = np.arange(len(metrics))
n = len(modes)
group_w = 0.78
bar_w = group_w / n
gap = 0.012  # thin surface gap between adjacent bars

for i, ((name, vals), c) in enumerate(zip(modes.items(), colors)):
    pos = x - group_w / 2 + bar_w * (i + 0.5)
    bars = ax.bar(pos, vals, width=bar_w - gap, color=c, label=name, zorder=3)
    for b, v in zip(bars, vals):
        best = i == n - 1
        ax.text(b.get_x() + b.get_width() / 2, v + 0.012, f"{v:.3f}",
                ha="center", va="bottom", fontsize=11,
                color=text_primary, fontweight="bold" if best else "normal")

ax.set_xticks(x, [label for _, label in metrics], fontsize=14, color=text_primary)
ax.set_ylim(0, 1.0)
ax.set_yticks(np.arange(0, 1.01, 0.2))
ax.tick_params(axis="y", colors=text_secondary, length=0)
ax.tick_params(axis="x", length=0)
ax.yaxis.grid(True, color=grid, linewidth=1, zorder=0)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#bdbdbd")
ax.set_ylabel("Score (higher is better)", color=text_secondary)

ax.set_title("Retrieval mode comparison", loc="left", fontsize=17,
             fontweight="bold", color=text_primary, pad=34)
ax.text(0, 1.035, f"Gold set v2 (development set), {n_items} in-scope questions. Reranker: bge-reranker-large.",
        transform=ax.transAxes, fontsize=11.5, color=text_secondary)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3,
          frameon=False, fontsize=12, handlelength=1.2, labelcolor=text_primary)

fig.tight_layout()
fig.savefig(out, dpi=300, facecolor="white")
fig.savefig(out.replace(".png", ".svg"), facecolor="white")
print("saved", out, {k: v for k, v in modes.items()})
