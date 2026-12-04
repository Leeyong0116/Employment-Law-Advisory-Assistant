"""READ-ONLY retrieval failure diagnosis (2026-12-05). No repo file, prompt, threshold or index changes.

For each case and each query version (raw, production resolver output, diagnostic legal rewrite, plus the
earlier glossary text or a topic probe where relevant) it records every stage of the frozen hybrid_rerank path:
dense top 20, BM25 top 20, RRF pool of 20, reranker scores, the 0.0325 gate, and, for each expected chunk,
its full dense rank and BM25 rank in the region, the stage where it was lost, and the score the reranker
would give it if it had reached the pool (diagnostic only; production never scores it).
The ranking calls mirror Retriever._rank; each trace is checked against the production retrieve().
Run: docker compose run --rm -v <scratchpad>:/scratch -e PYTHONPATH=/app ml python /scratch/retrieval_diag.py
"""
import json

from src.api.engine import Engine
from src.chunk_text import labelled_text
from src.indexing.bm25 import tokenize
from src.retrieval.fusion import rrf
from src.retrieval.pipeline import PLACEHOLDER_RULES

THRESHOLD = 0.0325
GLOSS = {r["id"]: r["B"]["query"] for r in json.load(open("/app/data/eval/runs/2026-12-05_glossary_heldout_results.json"))["rows"]}
EA_RETRENCH = ["EA1955_s60N", "TLB1980_r4_1", "TLB1980_r6_1", "IRA1967_s20_1", "EA1955_s12_3"]
# (id, group, region, question, expected, diagnostic legal rewrite (Claude-authored, analysis only), extra arms)
CASES = [
    ("F1", "A", "peninsular", "My boss keeps asking me to work after office hours. Do they have to pay me extra?",
     ["EA1955_s60A_3_def_overtime", "EA1955_s60A_1"],
     "My employer keeps asking me to work beyond my normal hours of work. Must my employer pay me overtime?", {}),
    ("F2", "A", "peninsular", "Can my employer deduct money from my salary because I was late for work?",
     ["EA1955_s24_1", "EA1955_s24_2", "EA1955_s24_4"],
     "Can my employer make a deduction from my wages because I was late for work?", {}),
    ("F2-fe", "A", "peninsular", "Can my company just deduct money from my salary because I came late?",
     ["EA1955_s24_1", "EA1955_s24_2", "EA1955_s24_4"],
     "Can my employer make a deduction from my wages because I came late?", {}),
    ("F3", "A", "peninsular", "I resigned. When must my employer pay my final salary?",
     ["EA1955_s20", "EA1955_s21_2", "EA1955_s19_1"],
     "I resigned. When must my employer pay my wages on the termination of my contract of service?", {}),
    ("F3-fe", "A", "peninsular", "I resigned last week. When should I receive my final salary?",
     ["EA1955_s20", "EA1955_s21_2", "EA1955_s19_1"],
     "I resigned last week. When must my wages be paid on the termination of my contract of service?", {}),
    ("F4", "A", "peninsular", "What happens if I don't serve my notice period?", ["EA1955_s13_1", "EA1955_s12_2"],
     "What happens if I terminate my contract of service without giving the required notice?", {}),
    ("F5", "A", "peninsular", "What are my rights if my employer retrenches me?", EA_RETRENCH,
     "What are my rights if my employer terminates my contract of service because of retrenchment?", {}),
    ("F5-fe", "A", "peninsular", "My company wants to retrench me, but they haven't explained why. What are my rights?",
     EA_RETRENCH,
     "My employer wants to terminate my contract of service by retrenchment without explaining why. What are my rights?", {}),
    ("GH-OS-01", "B", "peninsular", "My employer deducts EPF from my salary every month but the money isn't showing up in my EPF account. What can I do?",
     [], "My employer deducts EPF contributions from my wages every month but does not pay them into my EPF account. What can I do?",
     {"glossary": GLOSS["GH-OS-01"],
      "probe_no_topic": "My employer deducts money from my wages every month. What can I do?"}),
    ("GH-OS-02", "B", "peninsular", "I only work part-time at a cafe. Does my boss still have to deduct SOCSO from my pay?",
     [], "I am a part-time employee at a cafe. Must my employer deduct SOCSO contributions from my wages?",
     {"glossary": GLOSS["GH-OS-02"]}),
    ("GH-OS-03", "B", "peninsular", "Why is so much income tax being taken from my salary every month?",
     [], "Why is so much income tax deducted from my wages every month?",
     {"glossary": GLOSS["GH-OS-03"], "probe_no_topic": "Why is so much being deducted from my wages every month?"}),
    ("GH-OS-04", "B", "peninsular", "After I resign, can I take out all the money in my EPF?",
     [], "After I terminate my contract of service by resigning, can I withdraw all my EPF savings?",
     {"glossary": GLOSS["GH-OS-04"]}),
    ("GH-OS-06", "B", "peninsular", "What's the usual notice period for ending a room rental agreement?",
     [], "What is the usual notice period to terminate a room tenancy agreement?", {"glossary": GLOSS["GH-OS-06"]}),
    ("GH-OS-09", "B", "peninsular", "If I leave my job in June, how is the tax on my final salary worked out?",
     [], "If I terminate my contract of service in June, how is income tax on my final wages calculated?",
     {"glossary": GLOSS["GH-OS-09"]}),
    ("RDT-009", "B-prod", None, "My employer has failed to pay my EPF for 6 months and I am leaving. HR says the full and final settlement will be processed within 45 days of the last working day. Will it include the unpaid EPF, should I wait for those 45 days, or should I complain to EPF?",
     [], None, {}),
    ("SBH-033", "B-prod", "sabah", "During the shutdown period, are monthly-salaried employees entitled to wages?", [], None, {}),
    ("GH-IS-16", "C", "sarawak", "I think I was sacked unfairly. How long do I have to make a claim?", ["IRA1967_s20_1A"],
     "I think I was dismissed without just cause or excuse. How long do I have to make a claim?", {"glossary": GLOSS["GH-IS-16"]}),
    ("GH-IS-05", "C", "peninsular", "My manager expects the whole team to stay back until 9pm most nights. We start at 9am. Should we be getting paid for the extra hours?",
     ["EA1955_s60A_3_def_overtime", "EA1955_s60A_1"],
     "My employer requires us to work until 9pm most nights, and we start at 9am. Must we be paid overtime for work beyond our normal hours of work?",
     {"glossary": GLOSS["GH-IS-05"]}),
    ("GH-IS-09", "C", "peninsular", "I've handed in my resignation and I'm working out my one month. Will my last pay come on the usual payday or on my last day?",
     ["EA1955_s20"],
     "I have given notice of termination and I am serving one month. Will my wages be paid on the usual payday or on my last day, on the termination of my contract of service?",
     {"glossary": GLOSS["GH-IS-09"]}),
]


def stage_trace(r, q, region, expected):
    s = r.settings
    allowed = s["regions"][region] if region else None
    v = r.embedder.encode([q])[0][0]
    excl = PLACEHOLDER_RULES if s.get("exclude_placeholders_from_dense") else None
    dense_all = r.store.dense_search(v, 5000, allowed, r.index_version, excl, doc_type="statute")
    bm25_all = r.bm25.search(q, 5000, allowed)
    dense, bm25 = dense_all[:s["top_k_dense"]], bm25_all[:s["top_k_sparse"]]
    fused = rrf([dense, bm25])
    pool = fused[:s["rerank_pool"]]
    scored = r.reranker.rerank(q, [c for c, _ in pool], r.chunks)
    gate = scored[0][1] if scored else None
    prod = r.retrieve(q, region, "hybrid_rerank", gate=True)
    passes = gate is not None and gate >= THRESHOLD
    assert passes == (not prod.abstained), (q, gate, prod.abstain_reason)
    if passes:  # the production top 5 must equal ours
        assert [c.chunk_id for c in prod.chunks if c.added_because == "retrieved"] == [c for c, _ in scored[:5]], q
    rk = lambda lst: {c: i for i, (c, _) in enumerate(lst, 1)}
    d_all, b_all, f_r, p_r = rk(dense_all), rk(bm25_all), rk(fused), rk(scored)
    qtok = [t for t in tokenize(q) if t in r.bm25._retriever.vocab_dict]
    exp = {}
    for e in expected:
        ch = r.chunks[e]
        in_region = allowed is None or ch["jurisdiction"] in allowed
        d, b = d_all.get(e), b_all.get(e)
        stage = ("region_filter" if not in_region else
                 "candidates (dense and BM25 both miss top 20)" if not ((d and d <= 20) or (b and b <= 20)) else
                 "RRF cut (pool 20)" if e not in p_r else
                 "reranker (below top 5)" if p_r[e] > 5 else
                 "gate (in top 5, top score < 0.0325)" if not passes else "kept")
        direct = dict(r.reranker.rerank(q, [e], r.chunks))[e]
        etok = set(tokenize(labelled_text(ch)))
        exp[e] = {"dense_rank": d, "cosine": round(dict(dense_all).get(e, 0), 4), "bm25_rank": b, "rrf_rank": f_r.get(e),
                  "rerank_rank": p_r.get(e), "rerank_score_direct": round(direct, 5), "lost_at": stage,
                  "query_tokens_in_chunk": [t for t in qtok if t in etok]}
    top = scored[0][0] if scored else None
    ttok = set(tokenize(labelled_text(r.chunks[top]))) if top else set()
    return {"query": q, "gate_score": round(gate, 5) if gate is not None else None, "passes": passes,
            "bm25_query_tokens": qtok,
            "dense_top5": [[c, round(x, 4)] for c, x in dense[:5]], "bm25_top5": [[c, round(x, 2)] for c, x in bm25[:5]],
            "rrf_top5": [c for c, _ in pool[:5]], "rerank_top5": [[c, round(x, 5)] for c, x in scored[:5]],
            "top1_dense_rank": d_all.get(top), "top1_bm25_rank": b_all.get(top),
            "top1_tokens_shared": [t for t in qtok if t in ttok], "expected": exp}


def main():
    engine = Engine.from_config()
    r = engine.retriever
    assert r.settings["abstention_threshold"]["hybrid_rerank"] == THRESHOLD
    out = []
    for cid, group, region, q, expected, legal, extra in CASES:
        res = engine.resolve(q, [])
        arms = {"raw": q}
        if res.decision in ("keep", "rewrite"):
            arms["resolver"] = res.query
        if legal:
            arms["legal"] = legal
        arms.update(extra)
        row = {"id": cid, "group": group, "region": region, "expected": expected, "resolver_decision": res.decision,
               "resolver_options": list(res.options), "arms": {k: stage_trace(r, t, region, expected) for k, t in arms.items()}}
        out.append(row)
        for k, t in row["arms"].items():
            print(cid, res.decision, k, t["gate_score"], t["passes"], t["rerank_top5"][0][0] if t["rerank_top5"] else None,
                  {e: (x["dense_rank"], x["bm25_rank"], x["rerank_rank"], x["rerank_score_direct"], x["lost_at"][:10])
                   for e, x in t["expected"].items()}, flush=True)
    json.dump(out, open("/scratch/retrieval_diag_results.json", "w"), indent=1, ensure_ascii=False)
    print("done")


main()
