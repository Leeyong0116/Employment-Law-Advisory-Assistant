# Run: docker compose run --rm -e PYTHONPATH=/app -v <dir>:/scratch ml python scripts/exp_reranker_everyday.py  (writes /scratch/reranker_bench.json)
"""Benchmark: same candidate pools (current pipeline, pool 20), different cross-encoders.
Thresholds calibrated per model on gold v2 by two fixed rules; noisy v1 is held out."""
import json, time, gc
from statistics import median
import torch
from src.retrieval.pipeline import Retriever
from src.retrieval.rerank import Reranker
from src.evaluation.calibration import select_threshold, roc_auc
from src.evaluation.retrieval_eval import kfold_abstention
from src.evaluation.gate_rules import select_oos_threshold
L = lambda p: [json.loads(l) for l in open(p) if l.strip()]
gold, noisy = L("data/eval/gold_set_v2.jsonl"), L("data/eval/noisy_set_v1.jsonl")
understood = {r["id"]: r["understood"] for r in L("data/eval/runs/2026-12-01_qu_retrieval.jsonl") if r["set"] == "noisy_v1"}
SETS = {"gold_v2": [(g, g["question"]) for g in gold],
        "noisy_raw": [(g, g["question"]) for g in noisy],
        "noisy_understood": [(g, understood[g["id"]]) for g in noisy]}
r = Retriever.from_config()
pools, orig = {}, r.reranker.rerank
def capture(query, ids, chunks):
    pools.setdefault(query, list(ids)); return orig(query, ids, chunks)  # first call = the statute pool; the award lane comes after
r.reranker.rerank = capture
for items in SETS.values():
    for g, q in items:
        r.retrieve(q, g["region"], "hybrid_rerank", gate=False)
chunks = r.chunks
del r; gc.collect(); torch.cuda.empty_cache()
out = {}
for model in ["BAAI/bge-reranker-large", "BAAI/bge-reranker-v2-m3"]:
    rr = Reranker(model); res = {}; times = []
    for name, items in SETS.items():
        rows = []
        for g, q in items:
            t0 = time.perf_counter(); ranked = rr.rerank(q, pools[q], chunks); times.append(time.perf_counter() - t0)
            top5 = [c for c, _ in ranked[:5]]
            rows.append({"id": g["id"], "scope": g["scope_class"], "score": ranked[0][1] if ranked else -1.0,
                         "hit5": bool(set(g["expected_chunk_ids"]) & set(top5)) if g["expected_chunk_ids"] else None})
        res[name] = rows
    cal = [(x["score"], x["scope"] == "in_scope") for x in res["gold_v2"] if x["scope"] != "external"]
    t_budget = select_threshold(cal, 0.10)
    t_oos = select_oos_threshold([s for s, ins in cal if not ins])
    cv = kfold_abstention([(x["id"], x["score"], x["scope"] == "in_scope") for x in res["gold_v2"] if x["scope"] != "external"], 0.10)
    summary = {"t_budget10": round(t_budget, 4), "t_oos70": round(t_oos, 4),
               "gold_v2_5fold": {"oos_declined": round(cv["out_of_scope_declined"], 3), "in_scope_declined": round(cv["in_scope_declined"], 3)},
               "median_ms_per_question": round(median(times) * 1000)}
    for name, rows in res.items():
        ins = [x for x in rows if x["scope"] == "in_scope"]; oos = [x for x in rows if x["scope"] == "out_of_scope"]
        hits = [x["hit5"] for x in ins if x["hit5"] is not None]
        summary[name] = {"auc": round(roc_auc([(x["score"], x["scope"] == "in_scope") for x in rows if x["scope"] != "external"]), 3),
                         "hit@5": f"{sum(hits)}/{len(hits)}",
                         **{f"at_{k}": f"in scope declined {sum(x['score'] < t for x in ins)}/{len(ins)}, out of scope passing {sum(x['score'] >= t for x in oos)}/{len(oos)}"
                            for k, t in (("budget10", t_budget), ("oos70", t_oos))}}
    out[model] = summary
    print(model, json.dumps(summary, indent=1), flush=True)
    del rr; gc.collect(); torch.cuda.empty_cache()
json.dump(out, open("/scratch/reranker_bench.json", "w"), indent=2)
