"""READ-ONLY (2026-12-05): top-20 reranker traces + production context, for the sibling expansion inventory.
gold v2: searched text = the recorded resolver output (2026-12-02 contexts file, as the final evaluation).
noisy v1 / dev30 / five: the recorded resolver outputs (structural frequency only, no answers)."""
import json
from src.api.engine import Engine
from src.retrieval.fusion import rrf
from src.retrieval.pipeline import PLACEHOLDER_RULES
RUNS = "/app/data/eval/runs/"
ld = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
GOLD = {g["id"]: g for g in ld("/app/data/eval/gold_set_v2.jsonl")}
items = [dict(set="gold_v2", id=r["id"], region=r["region"], question=r["question"], decision=r["decision"], q=r["understood"],
              scope=GOLD[r["id"]]["scope_class"], expected=GOLD[r["id"]]["expected_chunk_ids"])
         for r in ld(RUNS + "2026-12-02_prompt_gold-v2_contexts.jsonl")]
items += [dict(set=r["set"], id=r["id"], region=r["region"], question=r["question"], decision=r["decision"], q=r["understood"],
               scope=r["scope_class"], expected=r["expected"]) for r in ld(RUNS + "2026-12-04_false_abstention_phase0_records.jsonl") if r["set"] == "noisy_v1"]
for name, rows in json.load(open(RUNS + "2026-12-05_resolver_prompt_exp_results.json"))["sets"].items():
    if name in ("dev30", "five"):
        items += [dict(set=name, id=r["id"], region=r["region"], question=r["question"], decision=r["A1"]["decision"], q=r["A1"]["query"],
                       scope=r["scope"], expected=r["expected"]) for r in rows]
r = Engine.from_config().retriever
s = r.settings
out = []
for it in items:
    if it["decision"] not in ("keep", "rewrite"):
        out.append(it | {"searched": False}); continue
    allowed = s["regions"][it["region"]] if it["region"] else None
    v = r.embedder.encode([it["q"]])[0][0]
    dense = r.store.dense_search(v, s["top_k_dense"], allowed, r.index_version,
                                 PLACEHOLDER_RULES if s.get("exclude_placeholders_from_dense") else None, doc_type="statute")
    pool = rrf([dense, r.bm25.search(it["q"], s["top_k_sparse"], allowed)])[:s["rerank_pool"]]
    scored = r.reranker.rerank(it["q"], [c for c, _ in pool], r.chunks)
    res = r.retrieve(it["q"], it["region"], "hybrid_rerank", gate=False)
    top5 = [c.chunk_id for c in res.chunks if c.added_because == "retrieved"]
    assert top5 == [c for c, _ in scored[:5]], it["id"]
    out.append(it | {"searched": True, "top20": [[c, round(x, 5)] for c, x in scored], "gate": round(scored[0][1], 5),
                     "context": [[c.chunk_id, c.added_because] for c in res.chunks]})
json.dump(out, open("/scratch/sib_traces.json", "w"), indent=1, ensure_ascii=False)
print("done", len(out), sum(o["searched"] for o in out))
