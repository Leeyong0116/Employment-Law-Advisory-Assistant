"""READ-ONLY end-to-end experiment (2026-12-05, plan docs/plans/2026-12-05-rescue-gate.md): three statute gates, each
followed by the unchanged production answer generator (engine.answer: m4-v6-layout, DeepSeek deepseek-flash, thinking on).

  A  frozen gate: top reranker score >= 0.0325
  B  threshold 0.01
  C  0.0325, and below it one rescue check: the 12-05 AI gate prompt (exact text, key "rules" of
     2026-12-05_ai_gate_results.json, not revised), DeepSeek thinking on, temperature as configured, on the user's ORIGINAL
     question and the STATUTE context the generator would get (top 5 + expansion: amendments, definitions; no awards),
     formatted by the production prompt's _block. SUFFICIENT -> generate; INSUFFICIENT, unreadable or API error -> decline.
     Note: the frozen prompt says "up to five provisions"; with expansion it may see more. Kept verbatim, as pre-registered.

Inputs
  fresh   data/eval/rescue_fresh_v1.jsonl (60; frozen, sha256 171276ee00bee9809410fd2e67b6128a70856e6dfaec3e0407646f460aa7faf9).
          The production resolver (Engine.resolve, no history, thinking off) runs ONCE per item before run 1; its output is
          saved and shared by every arm and both runs, so the arms differ only at the gate.
  gold_v2 saved front end of the 2026-12-02 final evaluation (2026-12-02_prompt_gold-v2_contexts.jsonl), previously seen.
  supplementary (seen, exploratory, outside the criteria): the eight frontend wordings and GH-IS-09, resolver output of
          the 12-05 resolver experiment (run A1), as in 2026-12-05_e2e_gate.py.
Per item: one ungated retrieve(understood, region, gate=False); A asserted equal to retrieve(gate=True). Per run: the rescue
check on every item below 0.0325; every item that ANY arm passes is generated ONCE and the answer shared. Two runs.

Pre-registered criteria (fixed before any run). Arm X (B or C) is adopted only if ALL hold in BOTH runs:
  On the fresh set, against A:
   1. out-of-scope and external questions ANSWERED (final status answered): X <= A;
   2. in-scope questions NOT answered (gate decline, generator insufficient_context, clarify/unclear): X <= A - 3;
   3. in-scope answers citing an expected provision: X >= A;
   4. region leaks and invalid markers: X <= A;
   5. answers that exist only because of X (X passes, A declines): 0 with a wrong or misleading legal claim
      (Claude's reading against the cited text and the reference; the author checks every one; not legal verification);
   6. (C only) rescue decision agreement between runs >= 95% of the items it judges.
  On gold v2 (non-regression): out of scope + external answered X <= A; in-scope answers citing an expected provision X >= A.
  If B and C both pass, B is preferred (simpler, deterministic, no extra call). If neither, A stays.
Run: docker compose run --rm -e PYTHONPATH=/app ml python data/eval/runs/2026-12-05_rescue_e2e.py
"""
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

from langchain_core.prompts import ChatPromptTemplate

from src.api.engine import Engine
from src.generation.llm import invoke_with_retry
from src.generation.prompt import _block

A_T, B_T = 0.0325, 0.01
RUNS = "/app/data/eval/runs/"
OUT = RUNS + "2026-12-05_rescue_e2e_"
FRESH_SHA = "171276ee00bee9809410fd2e67b6128a70856e6dfaec3e0407646f460aa7faf9"
RULES = json.load(open(RUNS + "2026-12-05_ai_gate_results.json"))["rules"]
PROMPT = ChatPromptTemplate.from_messages([("system", RULES), ("human", "Question: {question}\n\nRetrieved provisions:\n\n{blocks}")])
ld = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
SCOPE = {"in": "in_scope", "out": "out_of_scope", "ext": "external"}


def parse(text):
    lines = [l.strip().strip("*").strip() for l in (text or "").strip().splitlines() if l.strip()]
    if not lines or lines[0].upper() not in ("SUFFICIENT", "INSUFFICIENT"):
        return "INSUFFICIENT", None, True
    return lines[0].upper(), (int(lines[1]) if len(lines) > 1 and lines[1].isdigit() else None), False


def items(engine):
    import hashlib
    assert hashlib.sha256(open("/app/data/eval/rescue_fresh_v1.jsonl", "rb").read()).hexdigest() == FRESH_SHA
    gold = {g["id"]: g for g in ld("/app/data/eval/gold_set_v2.jsonl")}
    out = [dict(set="gold_v2", id=r["id"], question=r["question"], region=r["region"], scope=gold[r["id"]]["scope_class"],
                expected=gold[r["id"]]["expected_chunk_ids"], decision=r["decision"], understood=r["understood"], options=[])
           for r in ld(RUNS + "2026-12-02_prompt_gold-v2_contexts.jsonl")]
    supp = {"F1", "F2", "F2-fe", "F3", "F3-fe", "F4", "F5", "F5-fe", "GH-IS-09"}
    for name, rows in json.load(open(RUNS + "2026-12-05_resolver_prompt_exp_results.json"))["sets"].items():
        for row in rows:
            if name in ("five", "dev30") and row["id"] in supp:
                out.append(dict(set="supplementary", id=row["id"], question=row["question"], region=row["region"], scope=row["scope"],
                                expected=row["expected"], decision=row["A1"]["decision"], understood=row["A1"]["query"], options=[]))
    path = OUT + "fresh_resolver.json"
    if os.path.exists(path):  # resolver once, shared by both runs
        res = json.load(open(path))
    else:
        fresh = ld("/app/data/eval/rescue_fresh_v1.jsonl")
        def one(f):
            t = time.perf_counter()
            r = engine.resolve(f["question"], ())
            return f["id"], {"decision": r.decision, "query": r.query, "options": list(r.options), "ms": round((time.perf_counter() - t) * 1000)}
        with ThreadPoolExecutor(6) as pool:
            res = dict(pool.map(one, fresh))
        json.dump(res, open(path, "w"), ensure_ascii=False, indent=1)
    for f in ld("/app/data/eval/rescue_fresh_v1.jsonl"):
        r = res[f["id"]]
        out.append(dict(set="fresh", id=f["id"], question=f["question"], region=f["region"], scope=f["scope_class"],
                        expected=f["expected_chunk_ids"], decision=r["decision"], understood=r["query"], options=r["options"]))
    return out


def main():
    from dotenv import load_dotenv
    load_dotenv("/app/.env")
    import yaml
    from src.generation.llm import build_chat_model
    engine = Engine.from_config()
    r = engine.retriever
    assert r.settings["abstention_threshold"]["hybrid_rerank"] == A_T
    gen = yaml.safe_load(open("/app/config/config.yaml"))["generation"]
    judge = build_chat_model({**gen, "extra_body": {"thinking": {"type": "enabled"}}}, os.environ)
    ITEMS = items(engine)
    print("items", len(ITEMS), flush=True)

    ctx = {}
    for it in ITEMS:
        if it["decision"] in ("clarify", "unclear"):
            continue
        t = time.perf_counter()
        res = r.retrieve(it["understood"], it["region"], "hybrid_rerank", gate=False)
        ms = round((time.perf_counter() - t) * 1000)
        gated = r.retrieve(it["understood"], it["region"], "hybrid_rerank", gate=True)
        score = res.gate_score
        a_pass = (not res.abstained) and score is not None and score >= A_T
        assert a_pass == (not gated.abstained), it["id"]
        statute = [c for c in res.chunks if c.added_because != "award"]
        pos = {c.chunk_id: i for i, c in enumerate(statute, 1)}
        ctx[(it["set"], it["id"])] = dict(
            result=res, retrieval_ms=ms, score=score, abstain_reason=res.abstain_reason if res.abstained else (gated.abstain_reason),
            A=a_pass, B=(not res.abstained) and score is not None and score >= B_T, statute=[c.chunk_id for c in statute],
            top5=[c.chunk_id for c in statute if c.added_because == "retrieved"][:5],
            blocks="\n\n".join(_block(i, c, pos) for i, c in enumerate(statute, 1)), language_ok=not (res.abstained and res.abstain_reason == "language"))
    print("retrieved", len(ctx), flush=True)

    def rescue(it):
        c = ctx[(it["set"], it["id"])]
        t = time.perf_counter()
        try:
            reply = invoke_with_retry(judge, PROMPT.format_messages(question=it["question"], blocks=c["blocks"]), retries=3)
            d, num, bad = parse(reply.text)
            ptok, ctok, err = reply.prompt_tokens, reply.completion_tokens, None
        except Exception as e:  # fail closed
            d, num, bad, ptok, ctok, err = "INSUFFICIENT", None, True, None, None, type(e).__name__
        return {"decision": d, "provision_id": c["statute"][num - 1] if num and 0 < num <= len(c["statute"]) else None,
                "unreadable": bad, "error": err, "ms": round((time.perf_counter() - t) * 1000), "prompt_tokens": ptok, "completion_tokens": ctok}

    def generate(it):
        c = ctx[(it["set"], it["id"])]
        t = time.perf_counter()
        try:
            ans = engine.answer(c["result"], it["question"]).model_dump()
            err = None
        except Exception as e:  # recorded; counts as not answered
            ans, err = None, f"{type(e).__name__}: {e}"[:300]
        return {"answer": ans, "error": err, "ms": round((time.perf_counter() - t) * 1000)}

    searched = [it for it in ITEMS if (it["set"], it["id"]) in ctx]
    below = [it for it in searched if ctx[(it["set"], it["id"])]["language_ok"] and not ctx[(it["set"], it["id"])]["A"]]
    for run in (1, 2):
        with ThreadPoolExecutor(6) as pool:
            gates = dict(zip([(i["set"], i["id"]) for i in below], pool.map(rescue, below)))
        for it in searched:
            k = (it["set"], it["id"])
            ctx[k]["C"] = ctx[k]["A"] or (k in gates and gates[k]["decision"] == "SUFFICIENT")
        todo = [it for it in searched if any(ctx[(it["set"], it["id"])][x] for x in "ABC")]
        print(f"run {run}: {len(gates)} rescue checks, generating {len(todo)}", flush=True)
        with ThreadPoolExecutor(4) as pool:
            gens = dict(zip([(i["set"], i["id"]) for i in todo], pool.map(generate, todo)))
        with open(OUT + f"run{run}.jsonl", "w", encoding="utf-8") as f:
            for it in ITEMS:
                k = (it["set"], it["id"])
                row = {x: it[x] for x in ("set", "id", "question", "region", "scope", "expected", "decision", "understood", "options")}
                if k in ctx:
                    c = ctx[k]
                    row |= {"gate_score": c["score"], "abstain_reason": c["abstain_reason"], "top5": c["top5"], "statute_context": c["statute"],
                            "retrieval_ms": c["retrieval_ms"], "A_pass": c["A"], "B_pass": c["B"], "C_pass": c["C"],
                            "rescue": gates.get(k), "generation": gens.get(k)}
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"run {run} done", flush=True)
    json.dump({"generator": gen["model"], "answer_extra_body": gen.get("extra_body"), "prompt_version": gen.get("prompt_version"),
               "judge_extra_body": {"thinking": {"type": "enabled"}}, "judge_rules": RULES, "A": A_T, "B": B_T, "fresh_sha256": FRESH_SHA},
              open(OUT + "meta.json", "w"), indent=1)


main()
