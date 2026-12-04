"""Read-only reproduction of the 2026-12-04 frontend test (15 questions + the RQ-06 follow-up).

Logged facts (backend log, no query text): resolver decision, turns, region, gate result, answer status.
Where the log says KEEP, the exact user text was searched: retrieval is deterministic, so the trace below
is the real one. RQ-01 was REWRITE (text not logged): the resolver is re-run 3 times, a reproduction only.
Probes are Claude-written legal wordings, diagnostic only, never searched by the system.
Run: docker compose run --rm -v <scratchpad>:/scratch -e PYTHONPATH=/app ml python /scratch/frontend15.py
"""
import json

from src.api.engine import Engine
from src.generation.condense import Turn
from src.retrieval.fusion import rrf

P, SBH, SWK = "peninsular", "sabah", "sarawak"
Q = {
    "RQ-01": "My boss keeps asking me to work after office hours. Do they have to pay me extra?",
    "RQ-02": "Can my company just deduct money from my salary because I came late?",
    "RQ-03": "I got fired without any warning. Can my employer do that?",
    "RQ-04": "My boss says I must use my annual leave when the office closes for a public holiday. Is that allowed?",
    "RQ-05": "I resigned last week. When should I receive my final salary?",
    "RQ-06": "Can they cut my pay?",
    "RQ-06-FU": "How do you report a deduction you think is unlawful?",
    "RQ-07": "How much notice do I need to give?",
    "RQ-08": "Am I entitled to leave if I'm sick?",
    "RQ-09": "What happens if I don't serve my notice period?",
    "RQ-10": "Can my employer change my working hours without asking me?",
    "RQ-11": "I've been working for the same company for two years, but they never gave me a written contract. Do I still have employment rights?",
    "RQ-12": "My employer hasn't paid my wages for the past two weeks. What can I do?",
    "RQ-13": "I was told to work on my rest day, but my employer says there is no extra payment. Is that correct?",
    "RQ-14": "My company wants to retrench me, but they haven't explained why. What are my rights?",
    "RQ-15": "I worked overtime almost every day last month, but my payslip doesn't show any overtime payment. What should I check?",
}
REGION = {k: P for k in Q} | {"RQ-12": SBH, "RQ-13": SWK}
LOGGED = {  # from the backend log, in request order
    "RQ-01": "rewrite t0 abstained", "RQ-02": "keep t1 abstained", "RQ-03": "rewrite t2 answered",
    "RQ-04": "keep t2 answered", "RQ-05": "keep t2 abstained", "RQ-06": "clarify t0",
    "RQ-06-FU": "keep t2 gate passed, insufficient_context", "RQ-07": "keep t0 answered",
    "RQ-08": "keep t0 answered", "RQ-09": "keep t0 abstained", "RQ-10": "keep t0 answered",
    "RQ-11": "keep t0 answered", "RQ-12": "keep t0 answered (sabah)", "RQ-13": "keep t0 answered (sarawak)",
    "RQ-14": "keep t0 abstained", "RQ-15": "keep t0 answered"}
EXPECTED = {
    "RQ-01": ["EA1955_s60A_3_def_overtime", "EA1955_s60A_1"],
    "RQ-02": ["EA1955_s24_1", "EA1955_s24_2", "EA1955_s24_4"],
    "RQ-05": ["EA1955_s19_1", "EA1955_s20", "EA1955_s21_2"],
    "RQ-09": ["EA1955_s13_1", "EA1955_s12_2"],
    "RQ-14": ["TLB1980_r4_1", "TLB1980_r6_1", "EA1955_s60J_1", "EA1955_s12_3", "IRA1967_s20_1"],
    "RQ-06-FU": ["EA1955_s69_1", "EA1955_s69_3", "EA1955_s79_1"],
    "RQ-04": ["EA1955_s60D_1", "EA1955_s60E_1", "EA1955_s60E_2"],
    "RQ-11": ["EA1955_s10_1", "EA1955_s2_1_def_contract_of_service", "EA1955_s12_2", "EA1955_s60E_1"],
    "RQ-12": ["SBH67_s7A_1", "SBH67_s108_1"],
}
PROBE = {
    "RQ-01": "Is my employer required to pay me for overtime work beyond my normal hours of work?",
    "RQ-02": "Can my employer make a deduction from my wages because I was late for work?",
    "RQ-05": "I resigned. When must my employer pay the wages due to me on termination of my contract of service?",
    "RQ-09": "What happens if an employee terminates the contract of service without giving the required notice?",
    "RQ-14": "What are my rights when my employer terminates my employment because of redundancy?",
    "RQ-06-FU": "How can an employee complain to the Director General about an unlawful deduction from wages?",
}
# Approximate history: questions only (the answers and their text were not logged).
HISTORY = {"RQ-02": [Turn(Q["RQ-01"])], "RQ-05": [Turn(Q["RQ-03"]), Turn(Q["RQ-04"])],
           "RQ-06-FU": [Turn("Can my employer make a deduction from my wages?"), Turn("for late to office")]}
GENERATE = {"RQ-04": 1, "RQ-11": 1, "RQ-12": 1, "RQ-06-FU": 2}


def trace(r, q, region, expected):
    out = r.retrieve(q, region, "hybrid_rerank", gate=True)
    if out.abstain_reason == "language":
        return {"query": q, "gate": "language"}
    s = r.settings
    allowed = s["regions"][region]
    v = r.embedder.encode([q])[0][0]
    dense_s = r.store.dense_search(v, s["top_k_dense"], allowed, r.index_version,
                                  ["placeholder", "range_placeholder"], doc_type="statute")
    sparse_s = r.bm25.search(q, s["top_k_sparse"], allowed)
    pool = r.reranker.rerank(q, [c for c, _ in rrf([dense_s, sparse_s])[:s["rerank_pool"]]], r.chunks)
    dense, sparse = [c for c, _ in dense_s], [c for c, _ in sparse_s]
    rank = {c: (i, round(x, 5)) for i, (c, x) in enumerate(pool, 1)}
    return {"query": q, "abstained": out.abstained, "gate_score": round(out.gate_score, 5),
            "top5": [[c, round(x, 5)] for c, x in pool[:5]], "pool": [[c, round(x, 5)] for c, x in pool],
            "expected_at": {e: {"rank": rank.get(e, (None,))[0], "score": rank.get(e, (None, None))[1],
                                "dense": e in dense, "bm25": e in sparse} for e in expected},
            "context": [c.chunk_id for c in out.chunks]}


def main():
    engine = Engine.from_config()
    r = engine.retriever
    rows = []
    for k, q in Q.items():
        reg, exp = REGION[k], EXPECTED.get(k, [])
        row = {"id": k, "question": q, "region": reg, "logged": LOGGED[k], "exact": trace(r, q, reg, exp)}
        row["resolver_no_history"] = [(x.decision, x.query, list(x.options)) for x in
                                      (engine.resolve(q, []) for _ in range(3))]
        if k in HISTORY:
            row["resolver_with_history"] = [(x.decision, x.query, list(x.options)) for x in
                                            (engine.resolve(q, HISTORY[k]) for _ in range(3))]
        seen = {q}
        row["rewrites"] = []
        for d, text, _ in row["resolver_no_history"] + row.get("resolver_with_history", []):
            if d == "rewrite" and text not in seen:
                seen.add(text)
                row["rewrites"].append(trace(r, text, reg, exp))
        if k in PROBE:
            row["probe"] = trace(r, PROBE[k], reg, exp)
        if k in GENERATE and not row["exact"].get("abstained", True):
            res = r.retrieve(q, reg, "hybrid_rerank", gate=True)
            row["answers"] = [engine.answer(res, q).model_dump(mode="json") for _ in range(GENERATE[k])]
        rows.append(row)
        print(k, row["logged"], "| repro gate", row["exact"].get("gate_score"), row["exact"].get("abstained"),
              "| resolver", [d for d, _, _ in row["resolver_no_history"]], flush=True)
    json.dump(rows, open("/scratch/frontend15_trace.json", "w"), indent=1, ensure_ascii=False)


main()
