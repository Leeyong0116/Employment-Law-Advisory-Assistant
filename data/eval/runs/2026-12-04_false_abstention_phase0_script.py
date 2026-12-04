"""Phase 0 diagnosis, read-only: the frozen pipeline on gold v2 and noisy v1.

Per question: resolver decision, understood query, gate decision on it (and on the raw text),
the reranked pool of 20 with scores, and where the expected chunks sit (dense / BM25 / pool / rank).
Run: docker compose run --rm -v <scratchpad>:/scratch -e PYTHONPATH=/app ml python /scratch/phase0.py
"""
import json
import time

from src.api.engine import Engine
from src.retrieval.fusion import rrf

SETS = {"gold_v2": "data/eval/gold_set_v2.jsonl", "noisy_v1": "data/eval/noisy_set_v1.jsonl"}
OUT = "/scratch/phase0_records.jsonl"


def pool(r, query, region):
    """The hybrid_rerank steps of Retriever._rank, keeping every stage (same settings, same order)."""
    s = r.settings
    allowed = s["regions"][region] if region else None
    vector = r.embedder.encode([query])[0][0]
    dense = r.store.dense_search(vector, s["top_k_dense"], allowed, r.index_version, ["placeholder", "range_placeholder"],
                                 doc_type="statute")
    sparse = r.bm25.search(query, s["top_k_sparse"], allowed)
    fused = rrf([dense, sparse])[:s["rerank_pool"]]
    reranked = r.reranker.rerank(query, [c for c, _ in fused], r.chunks)
    return [c for c, _ in dense], [c for c, _ in sparse], [[c, round(x, 5)] for c, x in reranked]


def where(expected, dense, sparse, reranked):
    ranks = {c: i for i, (c, _) in enumerate(reranked, 1)}
    return {e: {"dense": e in dense, "bm25": e in sparse, "rerank_rank": ranks.get(e),
                "rerank_score": dict(map(tuple, reranked)).get(e)} for e in expected}


def main():
    engine = Engine.from_config()
    assert engine.config["api"]["query_understanding"] is True
    r = engine.retriever
    with open(OUT, "w", encoding="utf-8") as f:
        for name, path in SETS.items():
            for item in (json.loads(l) for l in open(path, encoding="utf-8") if l.strip()):
                t = time.perf_counter()
                res = engine.resolve(item["question"], [])
                ms = round((time.perf_counter() - t) * 1000)
                row = {"set": name, "id": item["id"], "scope_class": item["scope_class"], "region": item["region"],
                       "question": item["question"], "decision": res.decision, "understood": res.query,
                       "options": list(res.options), "resolver_ms": ms, "expected": item["expected_chunk_ids"]}
                for label, q in (("on", res.query), ("off", item["question"])):
                    out = r.retrieve(q, item["region"], "hybrid_rerank", gate=True)
                    d, s, rr = pool(r, q, item["region"]) if out.abstain_reason != "language" else ([], [], [])
                    row[label] = {"abstained": out.abstained, "reason": out.abstain_reason,
                                  "gate_score": out.gate_score, "top5": rr[:5], "pool": rr,
                                  "expected_at": where(item["expected_chunk_ids"], d, s, rr)}
                # what the user sees: clarify searches nothing
                row["outcome"] = "clarify" if res.decision == "clarify" else (
                    "declined:" + row["on"]["reason"] if row["on"]["abstained"] else "passed")
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                print(name, item["id"], res.decision, row["outcome"], row["on"]["gate_score"], flush=True)


main()
