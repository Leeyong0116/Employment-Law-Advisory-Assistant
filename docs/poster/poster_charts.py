"""Poster charts 2 and 3: abstention gate dot plot, answer outcome stat tiles.

Usage: python poster_charts.py <repo data/eval dir> <out dir>
Data: gold_set_v2.jsonl + runs/2026-11-30_retrieval_records_gold-v2.jsonl (hybrid_rerank),
answer figures from runs/2026-11-30_answers_deepseek_m4-v4_gold-v2_summary.json.
"""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

eval_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
IN_C, OUT_C = "#257de0", "#f47230"  # categorical slots 1 and 2
THRESHOLD = 0.0325
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13})

# ---------- Chart 2: abstention gate ----------
gold = {}
for line in (eval_dir / "gold_set_v2.jsonl").open(encoding="utf-8"):
    d = json.loads(line)
    gold[d["id"]] = d
recs = [json.loads(l) for l in (eval_dir / "runs/2026-11-30_retrieval_records_gold-v2.jsonl").open(encoding="utf-8")]
recs = [r for r in recs if r["mode"] == "hybrid_rerank"]
ins = np.array([r["gate_score"] for r in recs if gold[r["id"]]["in_scope"]])
outs = np.array([r["gate_score"] for r in recs if not gold[r["id"]]["in_scope"]])

out_declined = int((outs < THRESHOLD).sum())
in_declined = int((ins < THRESHOLD).sum())
print(f"out declined {out_declined}/{len(outs)}, in wrongly declined {in_declined}/{len(ins)}")

rng = np.random.default_rng(7)
fig, ax = plt.subplots(figsize=(10, 4.8), dpi=300)
fig.patch.set_facecolor("white")
xmin, xmax = 5e-5, 2
ax.axvspan(xmin, THRESHOLD, color="#f3f3f3", zorder=0)
rows = [(1, ins, IN_C, f"In scope ({len(ins)})"), (0, outs, OUT_C, f"Out of scope ({len(outs)})")]
for y, vals, c, _ in rows:
    jitter = rng.uniform(-0.22, 0.22, len(vals))
    ax.scatter(vals, y + jitter, s=58, color=c, edgecolor="white", linewidth=1.2, zorder=3)
ax.axvline(THRESHOLD, color=TEXT, linewidth=1.5, linestyle=(0, (4, 3)), zorder=2)
ax.text(THRESHOLD * 1.15, 0.5, "Gate threshold 0.0325", fontsize=11.5, color=TEXT, va="center",
        fontweight="bold")
ax.text(np.sqrt(xmin * THRESHOLD), 1.47, "Declined: \"out of scope\" notice", fontsize=11.5,
        color=TEXT2, ha="center", va="center")
ax.text(0.4, 1.47, "Answered with citations", fontsize=11.5, color=TEXT2, ha="center", va="center")

ax.set_xscale("log")
ax.set_xlim(xmin, xmax)
ax.set_ylim(-0.5, 1.65)
ax.set_yticks([1, 0], [rows[0][3], rows[1][3]], fontsize=13, color=TEXT)
ticks = [1e-4, 1e-3, 1e-2, 1e-1, 1]
ax.set_xticks(ticks, ["0.0001", "0.001", "0.01", "0.1", "1"], color=TEXT2)
ax.tick_params(length=0)
ax.xaxis.grid(True, color=GRID, zorder=0)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#bdbdbd")
ax.set_xlabel("Top reranker score per question (log scale)", color=TEXT2)
ax.set_title("Abstention gate: decline instead of guessing", loc="left", fontsize=17,
             fontweight="bold", color=TEXT, pad=52)
ax.text(0, 1.06,
        f"At this threshold: {out_declined}/{len(outs)} out-of-scope declined ({out_declined/len(outs):.0%}), "
        f"{in_declined}/{len(ins)} in-scope wrongly declined ({in_declined/len(ins):.0%}).\n"
        "5-fold cross-validated: 71% / 10%. AUC 0.949. Gold set v2, hybrid + rerank.",
        transform=ax.transAxes, fontsize=11.5, color=TEXT2)
fig.tight_layout()
fig.savefig(out_dir / "abstention_gate.png", dpi=300, facecolor="white")
fig.savefig(out_dir / "abstention_gate.svg", facecolor="white")
plt.close(fig)

# ---------- Chart 3: answer outcome stat tiles ----------
tiles = [
    ("48/49", "answers cite the\nexpected provision"),
    ("13/14", "out-of-scope questions\nnot answered"),
    ("0", "region leaks\n(no EA citation for\nSabah or Sarawak)"),
    ("0", "invalid citation\nmarkers"),
]
fig = plt.figure(figsize=(12, 3.0), dpi=300)
fig.patch.set_facecolor("white")
n = len(tiles)
pad, top_h = 0.018, 0.80
w = (1 - pad * (n + 1)) / n
for i, (big, small) in enumerate(tiles):
    x0 = pad + i * (w + pad)
    ax = fig.add_axes([x0, 0.04, w, top_h])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor="#f5f8fd", edgecolor="#d6e2f5", linewidth=1.2))
    ax.add_patch(plt.Rectangle((0, 0.965), 1, 0.035, facecolor=IN_C, edgecolor="none"))
    ax.text(0.5, 0.66, big, ha="center", va="center", fontsize=40, fontweight="bold", color=TEXT)
    ax.text(0.5, 0.32, small, ha="center", va="center", fontsize=12.5, color=TEXT2, linespacing=1.3)
fig.text(pad, 0.93, "Answer checks: citation traceability and jurisdiction",
         fontsize=17, fontweight="bold", color=TEXT, va="center")
fig.text(1 - pad, 0.93, "Gold set v2 (77 questions), DeepSeek generator", fontsize=11.5,
         color=TEXT2, va="center", ha="right")
fig.savefig(out_dir / "answer_outcomes.png", dpi=300, facecolor="white")
fig.savefig(out_dir / "answer_outcomes.svg", facecolor="white")
print("saved")
