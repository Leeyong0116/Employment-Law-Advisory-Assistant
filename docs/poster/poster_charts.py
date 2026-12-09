"""Poster charts 2 and 3: abstention gate dot plot, answer outcome stat tiles.

Usage: python poster_charts.py <repo data/eval dir> <out dir>
Data (the final FYP configuration, checked 2026-12-09):
- chart 2: gold_set_v2.jsonl + runs/2026-11-30_retrieval_records_gold-v2.jsonl (hybrid_rerank, the
  running index 043b2e106d76). Final gate 0.01 (author 2026-12-05); 0.0325 is the earlier
  calibrated value, drawn for comparison. Out of scope = out of scope + external (17), as in
  Experiment D.
- chart 3: runs/2026-12-06_end_to_end/eval_run1.json and eval_run2.json (Experiment D: prompt
  m4-v6-layout, gate 0.01, query understanding, DeepSeek).
Gold v2 is the development set (the gate was set on it); the unseen-set results are in the report.
"""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

eval_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
IN_C, OUT_C = "#257de0", "#f47230"  # categorical slots 1 and 2
THRESHOLD, EARLIER = 0.01, 0.0325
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
assert len(ins) == 60 and len(outs) == 17

out_declined = int((outs < THRESHOLD).sum())
in_declined = int((ins < THRESHOLD).sum())
in_declined_before = int((ins < EARLIER).sum())
out_declined_before = int((outs < EARLIER).sum())
# AUC of the plotted points: chance that an in-scope question outscores an out-of-scope one.
auc = float(np.mean([(i > o) + 0.5 * (i == o) for i in ins for o in outs]))
print(f"0.01: out declined {out_declined}/{len(outs)}, in wrongly declined {in_declined}/{len(ins)}; "
      f"0.0325: {out_declined_before}/{len(outs)}, {in_declined_before}/{len(ins)}; AUC {auc:.3f}")

rng = np.random.default_rng(7)
fig, ax = plt.subplots(figsize=(10, 4.8), dpi=300)
fig.patch.set_facecolor("white")
xmin, xmax = 5e-5, 2
ax.axvspan(xmin, THRESHOLD, color="#f3f3f3", zorder=0)
rows = [(1, ins, IN_C, f"In scope ({len(ins)})"), (0, outs, OUT_C, f"Out of scope ({len(outs)})")]
for y, vals, c, _ in rows:
    jitter = rng.uniform(-0.22, 0.22, len(vals))
    ax.scatter(vals, y + jitter, s=58, color=c, edgecolor="white", linewidth=1.2, zorder=3)
ax.axvline(EARLIER, color=TEXT2, linewidth=1.2, linestyle=(0, (1, 2.5)), zorder=2)
ax.axvline(THRESHOLD, color=TEXT, linewidth=1.5, linestyle=(0, (4, 3)), zorder=2)
ax.text(THRESHOLD / 1.15, 0.5, "Final gate 0.01", fontsize=11.5, color=TEXT, va="center", ha="right",
        fontweight="bold")
ax.text(EARLIER * 1.15, 0.5, f"Earlier 0.0325:\n{in_declined_before}/{len(ins)} in scope declined",
        fontsize=10.5, color=TEXT2, va="center", ha="left")
ax.text(np.sqrt(xmin * THRESHOLD), 1.47, "Declined: \"No matching provision found\"", fontsize=11.5,
        color=TEXT2, ha="center", va="center")
ax.text(0.25, 1.47, "Passed to the answer step", fontsize=11.5, color=TEXT2, ha="center", va="center")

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
             fontweight="bold", color=TEXT, pad=72)
ax.text(0, 1.06,
        f"Final gate 0.01: {out_declined}/{len(outs)} out-of-scope declined ({out_declined/len(outs):.0%}), "
        f"{in_declined}/{len(ins)} in-scope wrongly declined ({in_declined/len(ins):.0%}).\n"
        f"Earlier calibrated gate 0.0325: {in_declined_before}/{len(ins)} in-scope wrongly declined, "
        f"out-of-scope the same ({out_declined_before}/{len(outs)}).\n"
        f"AUC {auc:.3f}. Gold set v2 (development set), hybrid + rerank.",
        transform=ax.transAxes, fontsize=11.5, color=TEXT2)
fig.tight_layout()
fig.savefig(out_dir / "abstention_gate.png", dpi=300, facecolor="white")
fig.savefig(out_dir / "abstention_gate.svg", facecolor="white")
plt.close(fig)

# ---------- Chart 3: answer outcome stat tiles ----------


def outcomes(run: int) -> list[str]:
    g = json.load((eval_dir / f"runs/2026-12-06_end_to_end/eval_run{run}.json").open(encoding="utf-8"))["gold_v2"]
    a, c = g["A_abstention"], g["C_generation"]
    return [f"{a['in_scope_answered']}/{a['in_scope']}",
            c["expected_cited (answered items with expected ids)"],
            f"{a['out_of_scope'] - len(a['out_of_scope_answered'])}/{a['out_of_scope']}",
            str(len(c["region_leaks"])), str(len(c["invalid_markers"]))]


run1, run2 = outcomes(1), outcomes(2)
print("run 1", run1, "run 2", run2)
labels = ["in-scope questions\nanswered", "answers cite the\nexpected provision",
          "out-of-scope questions\nnot answered", "region leaks\n(no EA citation for\nSabah or Sarawak)",
          "invalid citation\nmarkers"]
fig = plt.figure(figsize=(15, 3.0), dpi=300)
fig.patch.set_facecolor("white")
n = len(labels)
pad, top_h = 0.015, 0.80
w = (1 - pad * (n + 1)) / n
for i, (big, small) in enumerate(zip(run1, labels)):
    x0 = pad + i * (w + pad)
    ax = fig.add_axes([x0, 0.04, w, top_h])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor="#f5f8fd", edgecolor="#d6e2f5", linewidth=1.2))
    ax.add_patch(plt.Rectangle((0, 0.965), 1, 0.035, facecolor=IN_C, edgecolor="none"))
    ax.text(0.5, 0.66, big, ha="center", va="center", fontsize=40, fontweight="bold", color=TEXT)
    ax.text(0.5, 0.32, small, ha="center", va="center", fontsize=12.5, color=TEXT2, linespacing=1.3)
    if run2[i] != big:
        ax.text(0.5, 0.08, f"run 2: {run2[i]}", ha="center", va="center", fontsize=11, color=TEXT2)
fig.text(pad, 0.93, "Answer checks: citation traceability and jurisdiction",
         fontsize=17, fontweight="bold", color=TEXT, va="center")
fig.text(1 - pad, 0.93, "Final system, gold set v2 (77 questions, development set), DeepSeek, run 1 of 2",
         fontsize=11.5, color=TEXT2, va="center", ha="right")
fig.savefig(out_dir / "answer_outcomes.png", dpi=300, facecolor="white")
fig.savefig(out_dir / "answer_outcomes.svg", facecolor="white")
print("saved")
