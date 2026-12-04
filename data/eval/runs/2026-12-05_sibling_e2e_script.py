"""READ-ONLY end-to-end experiment (2026-12-05): sibling subsection expansion.

Context per item = production retrieve(understood, region, gate=False) (top 5 + existing expansion + awards), asserted
equal to the context the 2026-12-02 final evaluation recorded. A: unchanged. B: + every eligible sibling of every top-5
section (no cap). C: + siblings only of a section with >= 2 chunks in the top 5, pool-ranked first, total statute
context <= 12 (production max_chunks). Siblings go after the existing statute expansion and before awards. Eligibility
(sib_rules.py, self-tested): same doc and section, not s.2, no amending-Act chunks, region-allowed, in force; a
superseded Sarawak subsection only with its in-force A1754 amendment. Rules fixed before any generation run.
Generator unchanged: engine.answer(result, original question) = m4-v6-layout, deepseek-flash, thinking on. Two runs.
Items: gold v2 passing the gate with B or C context changed (A rerun fresh for the same items); supplementary seen
items NOISY-JPPM-008, NOISY-JPPM-003, GH-IS-05, F2 (expected subsection missing, sibling in the top 5).

Pre-registered (fixed before any run). C deserves a separate implementation experiment only if, on gold v2, in BOTH runs:
 1. SBH-043 is answered citing SBH67_s83_1 (the only strict failure case in the inventory);
 2. in-scope not answered: C <= A;  3. out-of-scope answered: C <= A;  4. in-scope answers citing an expected provision: C >= A;
 5. invalid markers and region leaks: C <= A;
 6. Claude's reading of every item whose status or cited set differs between A and C finds no more unsupported or wrong
    legal claims in C than in A (a reading against the cited text and gold reference, not legal verification).
B is reported against the same checks, as the uncapped upper bound. Gold v2 is previously seen and the rule was written
after SBH-043 was known: any result is exploratory, not independent validation.
"""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/scratch")
from dotenv import load_dotenv
load_dotenv("/app/.env")
from src.api.engine import Engine
from src.retrieval.schema import RetrievedChunk

RUNS = "/app/data/eval/runs/"
T = [t for t in json.load(open("/scratch/sib_contexts.json")) if t["searched"] and t["gate"] >= 0.0325]
SUPP = {"NOISY-JPPM-008", "NOISY-JPPM-003", "GH-IS-05", "F2"}
items = [t for t in T if (t["set"] == "gold_v2" and (t["B_added"] or t["C_added"])) or t["id"] in SUPP]
saved = {json.loads(l)["id"]: json.loads(l)["answer"]["context_chunk_ids"] for l in open(RUNS + "2026-12-02_prompt_gold-v2_answers_m4-v6-layout.jsonl")}
engine = Engine.from_config(); r = engine.retriever

def contexts(t):
    base = r.retrieve(t["q"], t["region"], "hybrid_rerank", gate=False)
    ids = [c.chunk_id for c in base.chunks]
    assert ids == [c for c, _ in t["context"]], t["id"]
    if t["set"] == "gold_v2":
        assert ids == saved[t["id"]], (t["id"], ids, saved[t["id"]])
    statutes = [c for c in base.chunks if c.added_because != "award"]; awards = [c for c in base.chunks if c.added_because == "award"]
    out = {"A": base}
    for v in "BC":
        sib = [RetrievedChunk.from_chunk(r.chunks[y], added_because="definition_for").model_copy(update={"added_because": "sibling_of"})
               for y in t[v + "_added"]]
        out[v] = base.model_copy(update={"chunks": statutes + sib + awards})
    return out

CTX = {t["id"]: contexts(t) for t in items}
jobs = [(t, v) for t in items for v in "ABC" if v == "A" or t[v + "_added"]]
print("items", len(items), "jobs per run", len(jobs), flush=True)

def gen(job):
    t, v = job
    s = time.perf_counter()
    a = engine.answer(CTX[t["id"]][v], t["question"])
    return {"set": t["set"], "id": t["id"], "variant": v, "ms": round((time.perf_counter() - s) * 1000), "answer": a.model_dump()}

for run in (1, 2):
    with ThreadPoolExecutor(4) as pool:
        res = list(pool.map(gen, jobs))
    with open(f"/scratch/sib_e2e_run{run}.jsonl", "w", encoding="utf-8") as f:
        for x in res:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print("run", run, "done", flush=True)
