"""READ-ONLY experiment (2026-12-05): does a Gemini query rewrite improve retrieval for GetRight?

Variants (only the searched text differs; retrieval, region filter, RRF, pool, reranker, top 5 and the 0.0325 gate are
the frozen production ones, ranking asserted equal to Retriever.retrieve):
  A  the user's original question
  B  the existing DeepSeek resolver output, reused from saved runs (gold v2 / noisy v1: 2026-12-04 records;
     dev30 and the frontend five: 2026-12-05 resolver experiment run A1). CLARIFY = nothing searched.
  C  one Gemini rewrite of the original question. Model MODEL, the prompt below (fixed before any run, no example
     taken from any set; it names the out-of-scope topics the author's specification lists), temperature 0, two runs.
Data: gold v2, noisy v1, dev30 (Claude-authored), the 8 frontend wordings: all previously seen; exploratory only.
Run (Gemini SDK in the isolated venv; project code from /app):
  docker compose run --rm -v <scratchpad>:/scratch -e PYTHONPATH=/app ml /scratch/genai-venv/bin/python /scratch/gemini_rewrite.py
"""
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

MODEL = "gemini-3.5-flash-lite"
GEMINI_RULES = """You rewrite a user's question so that a search over Malaysian employment legislation can find the most relevant provisions. You do not answer the question.

Write exactly one rewritten question that:
1. Keeps the user's meaning, facts, numbers, timing and any uncertainty or doubt exactly as stated. Do not add facts, assumptions, reasons or conclusions.
2. Uses clear, standard English: correct the spelling, expand abbreviations and slang, and replace informal words with their plain equivalent where the meaning is clear.
3. Uses the term the law uses for a matter only when the user's own words clearly describe that matter. Do not add legal concepts, rights or remedies the question does not clearly imply, and do not force the question into employment-law terms.
4. Never mentions an Act, a section, a regulation or a legal conclusion.
5. Keeps the user's actual topic. A question about EPF, SOCSO, income tax, immigration, loans, rent or any other matter stays a question about that matter; never recast it as a question about employment law.
6. If the question is already clear, returns it with minimal changes.

Reply with the rewritten question only, on one line, with no explanation."""
THRESHOLD = 0.0325
RUNS_DIR = "/app/data/eval/runs/"
CACHE = "/scratch/gemini_rewrites.json"

ld = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
ITEMS = [dict(set=r["set"], id=r["id"], scope=r["scope_class"], region=r["region"], question=r["question"],
              b_decision=r["decision"], b_query=r["understood"], expected=r["expected"])
         for r in ld(RUNS_DIR + "2026-12-04_false_abstention_phase0_records.jsonl")]
for name, rows in json.load(open(RUNS_DIR + "2026-12-05_resolver_prompt_exp_results.json"))["sets"].items():
    if name in ("dev30", "five"):
        ITEMS += [dict(set=name, id=r["id"], scope=r["scope"], region=r["region"], question=r["question"],
                       b_decision=r["A1"]["decision"], b_query=r["A1"]["query"], expected=r["expected"]) for r in rows]
key = lambda it: f"{it['set']}|{it['id']}"


def rewrites():
    """Two Gemini runs, cached and resumable (free tier: 2 workers, back off on 429 / 503)."""
    from dotenv import dotenv_values
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=dotenv_values("/app/.env")["GEMINI_API_KEY"], http_options=types.HttpOptions(timeout=60000))
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {"model": MODEL, "rules": GEMINI_RULES, "runs": {"1": {}, "2": {}}}
    assert cache["model"] == MODEL and cache["rules"] == GEMINI_RULES, "cache made with another model or prompt"

    def one(it):
        for attempt in range(7):
            t = time.perf_counter()
            try:
                r = client.interactions.create(model=MODEL, input=it["question"], system_instruction=GEMINI_RULES,
                                               generation_config={"temperature": 0})
                u = r.usage
                return {"text": " ".join(r.output_text.split()), "ms": round((time.perf_counter() - t) * 1000),
                        "input_tokens": u.total_input_tokens, "output_tokens": u.total_output_tokens,
                        "thought_tokens": u.total_thought_tokens, "attempts": attempt + 1}
            except Exception as e:  # 429 / 503 / timeout: back off and retry
                err = f"{type(e).__name__}: {str(e)[:120]}"
                time.sleep(min(60, 5 * 2 ** attempt))
        return {"error": err}

    for run in ("1", "2"):
        todo = [it for it in ITEMS if key(it) not in cache["runs"][run] or "error" in cache["runs"][run][key(it)]]
        with ThreadPoolExecutor(2) as pool:
            for it, res in zip(todo, pool.map(one, todo)):
                cache["runs"][run][key(it)] = res
                json.dump(cache, open(CACHE, "w"), indent=1, ensure_ascii=False)
        print("run", run, "errors:", sum("error" in v for v in cache["runs"][run].values()), flush=True)
    return cache


def trace(r, q, region, expected):
    from src.retrieval.fusion import rrf
    from src.retrieval.pipeline import PLACEHOLDER_RULES
    s = r.settings
    allowed = s["regions"][region] if region else None
    v = r.embedder.encode([q])[0][0]
    dense = r.store.dense_search(v, s["top_k_dense"], allowed, r.index_version,
                                 PLACEHOLDER_RULES if s.get("exclude_placeholders_from_dense") else None, doc_type="statute")
    pool = rrf([dense, r.bm25.search(q, s["top_k_sparse"], allowed)])[:s["rerank_pool"]]
    scored = r.reranker.rerank(q, [c for c, _ in pool], r.chunks)
    gate = scored[0][1] if scored else 0.0
    prod = r.retrieve(q, region, "hybrid_rerank", gate=True)
    assert (gate >= THRESHOLD) == (not prod.abstained), q
    rank = {c: i for i, (c, _) in enumerate(scored, 1)}
    best = min([rank[e] for e in expected if e in rank], default=None)
    return {"query": q, "gate_score": round(gate, 5), "passes": gate >= THRESHOLD, "best_expected_rank": best,
            "top5": [[c, round(x, 5)] for c, x in scored[:5]]}


def main():
    cache = rewrites()
    from src.api.engine import Engine
    r = Engine.from_config().retriever
    assert r.settings["abstention_threshold"]["hybrid_rerank"] == THRESHOLD
    out = []
    for it in ITEMS:
        row = dict(it)
        texts = {"A": it["question"], "B": it["b_query"] if it["b_decision"] in ("keep", "rewrite") else None}
        for run in ("1", "2"):
            c = cache["runs"][run][key(it)]
            texts["C" + run] = c.get("text")
            row["gemini_" + run] = c
        for v, q in texts.items():
            row[v] = trace(r, q, it["region"], it["expected"]) if q else {"query": None, "passes": False, "best_expected_rank": None,
                                                                         "gate_score": None, "top5": []}
        out.append(row)
        print(it["set"], it["id"], it["scope"], {v: (row[v]["gate_score"], row[v]["best_expected_rank"]) for v in texts}, flush=True)
    json.dump({"model": MODEL, "rules": GEMINI_RULES, "rows": out}, open("/scratch/gemini_rewrite_results.json", "w"),
              indent=1, ensure_ascii=False)
    print("done", len(out))


main()
