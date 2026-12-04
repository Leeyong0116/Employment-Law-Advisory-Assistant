"""READ-ONLY abstention gate feasibility (2026-12-05): retrieval signals per labelled item. No LLM call.

The searched text is the resolver output already recorded (gold v2 / noisy v1: 2026-12-04 records; dev30 and the
five: run A1 of the resolver prompt experiment, production prompt). CLARIFY items are skipped (nothing searched).
Ranking mirrors Retriever._rank; the gate decision and top 5 are asserted equal to production retrieve().
Run: docker compose run --rm -v <scratchpad>:/scratch -e PYTHONPATH=/app ml python /scratch/gate_signals.py
"""
import json

from src.api.engine import Engine
from src.retrieval.fusion import rrf
from src.retrieval.pipeline import PLACEHOLDER_RULES

THRESHOLD = 0.0325
items = []
for r in map(json.loads, open("/app/data/eval/runs/2026-12-04_false_abstention_phase0_records.jsonl")):
    items.append(dict(set=r["set"], id=r["id"], scope=r["scope_class"], region=r["region"], decision=r["decision"],
                      query=r["understood"], expected=r["expected"], recorded_gate=r["on"]["gate_score"]))
R = json.load(open("/app/data/eval/runs/2026-12-05_resolver_prompt_exp_results.json"))
for name in ("dev30", "five"):
    for row in R["sets"][name]:
        a = row["A1"]
        items.append(dict(set=name, id=row["id"], scope=row["scope"], region=row["region"], decision=a["decision"],
                          query=a["query"], expected=row["expected"], recorded_gate=a["retrieval"].get("gate_score")))


def signals(r, q, region, expected):
    s = r.settings
    allowed = s["regions"][region] if region else None
    v = r.embedder.encode([q])[0][0]
    excl = PLACEHOLDER_RULES if s.get("exclude_placeholders_from_dense") else None
    dense_all = r.store.dense_search(v, 5000, allowed, r.index_version, excl, doc_type="statute")
    bm25_all = r.bm25.search(q, 5000, allowed)
    fused = rrf([dense_all[:s["top_k_dense"]], bm25_all[:s["top_k_sparse"]]])[:s["rerank_pool"]]
    scored = r.reranker.rerank(q, [c for c, _ in fused], r.chunks)
    prod = r.retrieve(q, region, "hybrid_rerank", gate=True)
    passes = scored[0][1] >= THRESHOLD
    assert passes == (not prod.abstained), q
    if passes:
        assert [c.chunk_id for c in prod.chunks if c.added_because == "retrieved"] == [c for c, _ in scored[:5]], q
    rk = lambda lst: {c: i for i, (c, _) in enumerate(lst, 1)}
    d, b, f = rk(dense_all), rk(bm25_all), rk(fused)
    cos = dict(dense_all)
    sec = lambda c: (r.chunks[c]["statute"], r.chunks[c].get("section"))
    top = scored[0][0]
    exp_rr = {e: rk(scored).get(e) for e in expected}
    return {"passes": passes, "s": [round(x, 6) for _, x in scored[:5]], "top5": [c for c, _ in scored[:5]],
            "top1": top, "top1_dense_rank": d.get(top), "top1_bm25_rank": b.get(top), "top1_rrf_rank": f.get(top),
            "top1_cos": round(cos.get(top, 0), 4), "max_cos": round(dense_all[0][1], 4), "dense_top1": dense_all[0][0],
            "rrf_top1": fused[0][0], "same_section_top5": sum(sec(c) == sec(top) for c, _ in scored[1:5]),
            "same_statute_top5": sum(r.chunks[c]["statute"] == r.chunks[top]["statute"] for c, _ in scored[1:5]),
            "top1_expected": top in expected, "expected_rerank_ranks": exp_rr}


def main():
    engine = Engine.from_config()
    r = engine.retriever
    assert r.settings["abstention_threshold"]["hybrid_rerank"] == THRESHOLD
    out = []
    for it in items:
        if it["decision"] in ("clarify", "unclear"):
            out.append({**it, "skipped": it["decision"]})
            continue
        sig = signals(r, it["query"], it["region"], it["expected"])
        if it["recorded_gate"] is not None and abs(sig["s"][0] - it["recorded_gate"]) > 1e-3:
            print("DRIFT", it["set"], it["id"], it["recorded_gate"], sig["s"][0])
        out.append({**it, **sig})
        print(it["set"], it["id"], it["scope"], sig["passes"], sig["s"][0], sig["top1_expected"], flush=True)
    json.dump(out, open("/scratch/gate_signals_results.json", "w"), indent=1, ensure_ascii=False)
    print("done", len(out))


main()
