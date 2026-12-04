"""READ-ONLY glossary expansion experiment (2026-12-05). Nothing in the repo changes.

Arms (same index, retrieval config, reranker, threshold 0.0325, region):
  raw  the user's text, no resolver
  A    the resolver output (one call per question, reused by every arm) = frozen baseline
  B    A + safe glossary terms appended, format F1 "q (t1; t2)" and F2 "q t1, t2"
  B2   A + safe + context-dependent terms appended (F1)
Harm check: gold v2 + noisy v1, A = understood text recorded 2026-12-04, B = A + safe terms (F1),
only for items where the glossary fires (other items are unchanged by construction).
Run: docker compose run --rm -v <scratchpad>:/scratch -e PYTHONPATH=/app ml python /scratch/glossary_exp.py
"""
import json
import re

from src.api.engine import Engine
from src.retrieval.fusion import rrf

G = json.load(open("/scratch/glossary_v0.json"))
THRESHOLD = 0.0325


def compiled(group):
    return [(e, re.compile(e["pattern"], 0 if e.get("case_sensitive") else re.IGNORECASE)) for e in group]


SAFE, CONTEXT = compiled(G["safe"]), compiled(G["context_dependent"])


def terms_for(text, entries):
    out, fired = [], []
    for e, rx in entries:
        if rx.search(text):
            fired.append(e["id"])
            out += [t for t in e["terms"] if t not in out and t.lower() not in text.lower()]
    return out, fired


def expand(text, entries, fmt="F1"):
    terms, fired = terms_for(text, entries)
    if not terms:
        return text, fired
    return (f"{text} ({'; '.join(terms)})" if fmt == "F1" else f"{text} {', '.join(terms)}"), fired


PAIRS = [  # (label, question); listed wording and the earlier reported frontend wording
    ("Q1", "My boss keeps asking me to work after office hours. Do they have to pay me extra?"),
    ("Q2", "Can my employer deduct money from my salary because I was late for work?"),
    ("Q2-fe", "Can my company just deduct money from my salary because I came late?"),
    ("Q3", "I resigned. When must my employer pay my final salary?"),
    ("Q3-fe", "I resigned last week. When should I receive my final salary?"),
    ("Q4", "What happens if I don't serve my notice period?"),
    ("Q5", "What are my rights if my employer retrenches me?"),
    ("Q5-fe", "My company wants to retrench me, but they haven't explained why. What are my rights?"),
]
EXPECTED = {
    "Q1": ["EA1955_s60A_3_def_overtime", "EA1955_s60A_1"],
    "Q2": ["EA1955_s24_1", "EA1955_s24_2", "EA1955_s24_4"],
    "Q3": ["EA1955_s20", "EA1955_s21_2", "EA1955_s19_1"],
    "Q4": ["EA1955_s13_1", "EA1955_s12_2"],
    "Q5": ["EA1955_s60N", "TLB1980_r4_1", "TLB1980_r6_1", "IRA1967_s20_1", "EA1955_s12_3"],
}


def trace(r, q, region, expected):
    out = r.retrieve(q, region, "hybrid_rerank", gate=True)
    s = r.settings
    allowed = s["regions"][region] if region else None
    v = r.embedder.encode([q])[0][0]
    dense = r.store.dense_search(v, s["top_k_dense"], allowed, r.index_version, ["placeholder", "range_placeholder"],
                                 doc_type="statute")
    sparse = r.bm25.search(q, s["top_k_sparse"], allowed)
    pool = r.reranker.rerank(q, [c for c, _ in rrf([dense, sparse])[:s["rerank_pool"]]], r.chunks)
    rank = {c: i for i, (c, _) in enumerate(pool, 1)}
    exp_ranks = {e: rank.get(e) for e in expected}
    best = min([x for x in exp_ranks.values() if x], default=None)
    return {"query": q, "language_fail": out.abstain_reason == "language",
            "gate_score": round(pool[0][1], 5) if pool else None,
            "passes": (not out.abstained), "top5": [[c, round(x, 5)] for c, x in pool[:5]],
            "expected_ranks": exp_ranks, "best_expected_rank": best,
            "best_expected_score": round(dict(pool)[pool[best - 1][0]], 5) if best else None}


def main():
    engine = Engine.from_config()
    r = engine.retriever
    rows = []
    for label, q in PAIRS:
        exp = EXPECTED[label.split("-")[0]]
        res = engine.resolve(q, [])
        a = res.query
        b1, fired = expand(a, SAFE, "F1")
        b2, _ = expand(a, SAFE, "F2")
        b3, fired_all = expand(a, SAFE + CONTEXT, "F1")
        row = {"id": label, "question": q, "resolver": res.decision, "fired_safe": fired, "fired_all": fired_all,
               "raw": trace(r, q, "peninsular", exp), "A": trace(r, a, "peninsular", exp),
               "B_F1": trace(r, b1, "peninsular", exp), "B_F2": trace(r, b2, "peninsular", exp),
               "B2_F1": trace(r, b3, "peninsular", exp)}
        rows.append(row)
        print(label, res.decision, fired_all, {k: (row[k]["gate_score"], row[k]["passes"], row[k]["best_expected_rank"])
                                               for k in ("raw", "A", "B_F1", "B_F2", "B2_F1")}, flush=True)
    # Harm check on the benchmark sets (read only)
    recs = [json.loads(l) for l in open("/app/data/eval/runs/2026-12-04_false_abstention_phase0_records.jsonl")]
    harm = []
    for rec in recs:
        if rec["decision"] == "clarify":
            continue
        a = rec["understood"]
        b, fired = expand(a, SAFE, "F1")
        if b == a:
            continue
        ta, tb = trace(r, a, rec["region"], rec["expected"]), trace(r, b, rec["region"], rec["expected"])
        harm.append({"set": rec["set"], "id": rec["id"], "scope_class": rec["scope_class"], "fired": fired,
                     "A": ta, "B": tb})
        print("HARM", rec["set"], rec["id"], rec["scope_class"], fired, "|", ta["gate_score"], ta["passes"],
              ta["best_expected_rank"], "->", tb["gate_score"], tb["passes"], tb["best_expected_rank"], flush=True)
    json.dump({"glossary": G, "five": rows, "harm": harm}, open("/scratch/glossary_exp_results.json", "w"),
              indent=1, ensure_ascii=False)


main()
