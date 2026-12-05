"""Validation of B (statute gate 0.01, branch gate-b-0.01, 2026-12-05). Read-only: writes only new files.

1. The threshold the running Retriever uses (asserted 0.01) and the `threshold` field of every RetrievalResult.
2. The single-turn regression cases of scripts/query_understanding_eval.py (11 + GH-IS-09) through Engine.ask, written
   to 2026-12-05_gateB_regression.json (the recorded 2026-12-02 file is not touched).
3. Gold v2 through the runtime path (Engine.resolve, Engine.retrieve with the configured gate, Engine.answer), i.e.
   Engine.ask item by item, recording the gate score and threshold: 2026-12-05_gateB_gold-v2.jsonl.
4. GH-IS-09: where EA s.20 is lost, on the user's text and on the resolver output (dense, BM25, RRF, reranker ranks).
Run: docker compose run --rm -e PYTHONPATH=/app ml python data/eval/runs/2026-12-05_gateB_validation.py
"""
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import scripts.query_understanding_eval as qu
from src.api.engine import Engine
from src.retrieval.fusion import rrf
from src.retrieval.pipeline import PLACEHOLDER_RULES

RUNS = Path("/app/data/eval/runs")
GH = "I've handed in my resignation and I'm working out my one month. Will my last pay come on the usual payday or on my last day?"


def trace(r, q, region, target="EA1955_s20"):
    s = r.settings
    allowed = s["regions"][region] if region else None
    v = r.embedder.encode([q])[0][0]
    excl = PLACEHOLDER_RULES if s.get("exclude_placeholders_from_dense") else None
    dense_all = r.store.dense_search(v, 5000, allowed, r.index_version, excl, doc_type="statute")
    bm25_all = r.bm25.search(q, 5000, allowed)
    pool = rrf([dense_all[:s["top_k_dense"]], bm25_all[:s["top_k_sparse"]]])[:s["rerank_pool"]]
    scored = r.reranker.rerank(q, [c for c, _ in pool], r.chunks)
    rk = lambda lst: {c: i for i, (c, _) in enumerate(lst, 1)}
    return {"query": q, "dense_rank": rk(dense_all).get(target), "bm25_rank": rk(bm25_all).get(target),
            "rrf_rank": rk(pool).get(target), "rerank_rank": rk(scored).get(target),
            "rerank_score": round(dict(scored).get(target, float("nan")), 5), "rerank_top5": [[c, round(x, 5)] for c, x in scored[:5]],
            "context": [c.chunk_id for c in r.retrieve(q, region, "hybrid_rerank", gate=False).chunks]}


def main():
    engine = Engine.from_config()
    r = engine.retriever
    runtime = r._threshold("hybrid_rerank")
    print("runtime threshold hybrid_rerank:", runtime, "| api.retrieval_mode:", engine.config["api"]["retrieval_mode"], flush=True)
    assert runtime == 0.01 and engine.config["api"]["retrieval_mode"] == "hybrid_rerank"

    # 2. regression cases, same code as query_understanding_eval.regression, our engine, a new output file
    qu.RUNS = Path("/tmp")
    qu._engine = lambda understanding: engine
    rows = qu.regression()
    (RUNS / "2026-12-05_gateB_regression.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))

    # 3. gold v2 through the runtime path
    gold = [json.loads(l) for l in open("/app/data/eval/gold_set_v2.jsonl", encoding="utf-8") if l.strip()]

    def one(g):
        t = time.perf_counter()
        res = engine.resolve(g["question"], [])
        row = {"id": g["id"], "scope": g["scope_class"], "region": g["region"], "expected": g["expected_chunk_ids"],
               "decision": res.decision, "understood": res.query}
        if res.decision in ("unclear", "clarify"):
            a = engine.unclear(g["question"], g["region"], res.options)
            row |= {"gate_score": None, "threshold": None, "abstain_reason": None}
        else:
            result = engine.retrieve(res.query, g["region"])
            row |= {"gate_score": result.gate_score, "threshold": result.threshold, "abstain_reason": result.abstain_reason}
            a = engine.interpreted(engine.answer(result, g["question"]), g["question"], res)
        row |= {"status": a.status, "abstention": a.abstention.reason if a.abstention else None,
                "citations": [c.model_dump() for c in a.citations], "checks": a.checks if hasattr(a, "checks") else None,
                "answer": a.answer, "ms": round((time.perf_counter() - t) * 1000)}
        return row

    with ThreadPoolExecutor(4) as pool:
        out = list(pool.map(one, gold))
    with open(RUNS / "2026-12-05_gateB_gold-v2.jsonl", "w", encoding="utf-8") as f:
        for row in out:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
    print("gold v2 thresholds seen:", sorted({row["threshold"] for row in out if row["threshold"] is not None}), flush=True)

    # 4. GH-IS-09: where s.20 is lost
    understood = engine.resolve(GH, []).query
    traces = [trace(r, GH, "peninsular")] + ([trace(r, understood, "peninsular")] if understood != GH else [])
    (RUNS / "2026-12-05_gateB_gh-is-09_trace.json").write_text(json.dumps(traces, indent=1, ensure_ascii=False))
    for t in traces:
        print(json.dumps({k: t[k] for k in t if k != "context"}, ensure_ascii=False), "| s.20 in context:", "EA1955_s20" in t["context"])


main()
