"""READ-ONLY end-to-end experiment (2026-12-05): System A (threshold gate 0.0325) vs System B (AI evidence gate,
thinking on), both followed by the unchanged production answer generator (engine.answer: m4-v6-layout, thinking on).

Inputs: gold v2 through the frozen front end as saved for the final evaluation (2026-12-02_prompt_gold-v2_contexts.jsonl:
original question, region, recorded resolver output). Supplementary (previously seen, not part of the criteria): the
eight frontend wordings and GH-IS-09, with the resolver outputs of the 2026-12-05 resolver experiment (run A1).
Per item, one ungated retrieve(understood, region, gate=False): the same top 5, expansion and award lane production
uses when the gate passes. A passes if the top reranker score >= 0.0325 (asserted equal to retrieve(gate=True)).
B passes if the AI gate (exact prompt text of 2026-12-05_ai_gate_results.json, DeepSeek thinking on) says SUFFICIENT
on the top 5 with the original question. Per run, every item that A or B passes is generated ONCE and the answer is
shared: where both pass, A and B have the same answer by construction, so they differ only where the gates differ.
A declined item gets the existing rejection (status "abstained", no generation). Two runs, fresh gate and answers.

Pre-registered (fixed before any run; carried over from the gate experiment and applied to FINAL answers):
  System B replaces A only if, on gold v2, in BOTH runs:
  1. out-of-scope questions ANSWERED (final status answered): B <= A;
  2. in-scope questions NOT answered (gate decline or generator insufficient_context): B < A;
  3. in-scope answers citing an expected provision: B >= A;
  4. region leaks and invalid markers: B <= A;
  5. in the reading of every item whose final outcome differs between A and B, B has no more answers with an
     unsupported or wrong legal claim than A (Claude's reading against the cited text and the gold reference;
     not legal verification).
Run: docker compose run --rm -v <scratchpad>:/scratch -e PYTHONPATH=/app ml python /scratch/e2e_gate.py
"""
import json
import time
from concurrent.futures import ThreadPoolExecutor

from langchain_core.prompts import ChatPromptTemplate

from src.api.engine import Engine
from src.generation.llm import invoke_with_retry
from src.generation.prompt import _block

THRESHOLD = 0.0325
RUNS = "/app/data/eval/runs/"
GATE_RULES = json.load(open(RUNS + "2026-12-05_ai_gate_results.json"))["rules"]  # the exact earlier prompt
PROMPT = ChatPromptTemplate.from_messages([("system", GATE_RULES), ("human", "Question: {question}\n\nRetrieved provisions:\n\n{blocks}")])

ld = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
GOLD = {g["id"]: g for g in ld("/app/data/eval/gold_set_v2.jsonl")}
ITEMS = [dict(set="gold_v2", id=r["id"], question=r["question"], region=r["region"], scope=GOLD[r["id"]]["scope_class"],
              expected=GOLD[r["id"]]["expected_chunk_ids"], decision=r["decision"], understood=r["understood"],
              saved_outcome=r["outcome"]) for r in ld(RUNS + "2026-12-02_prompt_gold-v2_contexts.jsonl")]
SUPP = {"F1", "F2", "F2-fe", "F3", "F3-fe", "F4", "F5", "F5-fe", "GH-IS-09"}
for name, rows in json.load(open(RUNS + "2026-12-05_resolver_prompt_exp_results.json"))["sets"].items():
    for row in rows:
        if name in ("five", "dev30") and row["id"] in SUPP:
            ITEMS.append(dict(set="supplementary", id=row["id"], question=row["question"], region=row["region"],
                              scope=row["scope"], expected=row["expected"], decision=row["A1"]["decision"],
                              understood=row["A1"]["query"], saved_outcome=None))


def parse(text):
    lines = [l.strip().strip("*").strip() for l in text.strip().splitlines() if l.strip()]
    if not lines or lines[0].upper() not in ("SUFFICIENT", "INSUFFICIENT"):
        return "INSUFFICIENT", None, True
    return lines[0].upper(), (int(lines[1]) if len(lines) > 1 and lines[1].isdigit() else None), False


def main():
    from dotenv import load_dotenv

    load_dotenv("/app/.env")
    import os

    import yaml

    from src.generation.llm import build_chat_model
    engine = Engine.from_config()
    r = engine.retriever
    assert r.settings["abstention_threshold"]["hybrid_rerank"] == THRESHOLD
    gen = yaml.safe_load(open("/app/config/config.yaml"))["generation"]
    gate_model = build_chat_model({**gen, "extra_body": {"thinking": {"type": "enabled"}}}, os.environ)

    # Retrieval once (deterministic): the context both systems would pass to the generator.
    ctx = {}
    for it in ITEMS:
        if it["decision"] in ("clarify", "unclear"):
            continue
        t = time.perf_counter()
        res = r.retrieve(it["understood"], it["region"], "hybrid_rerank", gate=False)
        ms = round((time.perf_counter() - t) * 1000)
        a_pass = res.gate_score is not None and res.gate_score >= THRESHOLD
        assert a_pass == (not r.retrieve(it["understood"], it["region"], "hybrid_rerank", gate=True).abstained), it["id"]
        if it["saved_outcome"]:
            assert a_pass == (it["saved_outcome"] == "context"), (it["id"], it["saved_outcome"])
        top5 = [c for c in res.chunks if c.added_because == "retrieved"][:5]
        pos = {c.chunk_id: i for i, c in enumerate(top5, 1)}
        ctx[(it["set"], it["id"])] = dict(result=res, a_pass=a_pass, retrieval_ms=ms, top5=[c.chunk_id for c in top5],
                                          blocks="\n\n".join(_block(i, c, pos) for i, c in enumerate(top5, 1)))
    print("retrieved", len(ctx), flush=True)

    def gate(it):
        c = ctx[(it["set"], it["id"])]
        t = time.perf_counter()
        reply = invoke_with_retry(gate_model, PROMPT.format_messages(question=it["question"], blocks=c["blocks"]), retries=3)
        d, num, bad = parse(reply.text)
        return {"decision": d, "provision_id": c["top5"][num - 1] if num and 0 < num <= len(c["top5"]) else None,
                "unreadable": bad, "ms": round((time.perf_counter() - t) * 1000),
                "prompt_tokens": reply.prompt_tokens, "completion_tokens": reply.completion_tokens}

    def generate(it):
        c = ctx[(it["set"], it["id"])]
        t = time.perf_counter()
        ans = engine.answer(c["result"], it["question"])
        return {"answer": ans.model_dump(), "ms": round((time.perf_counter() - t) * 1000)}

    searched = [it for it in ITEMS if (it["set"], it["id"]) in ctx]
    for run in (1, 2):
        with ThreadPoolExecutor(6) as pool:
            gates = dict(zip([(i["set"], i["id"]) for i in searched], pool.map(gate, searched)))
        todo = [it for it in searched if ctx[(it["set"], it["id"])]["a_pass"] or gates[(it["set"], it["id"])]["decision"] == "SUFFICIENT"]
        print(f"run {run}: gates done, generating {len(todo)}", flush=True)
        with ThreadPoolExecutor(4) as pool:  # the 4 workers of scripts/prompt_experiment.py
            gens = dict(zip([(i["set"], i["id"]) for i in todo], pool.map(generate, todo)))
        rows = []
        for it in ITEMS:
            k = (it["set"], it["id"])
            row = {k2: it[k2] for k2 in ("set", "id", "question", "region", "scope", "expected", "decision", "understood")}
            if k in ctx:
                c = ctx[k]
                row |= {"gate_score": c["result"].gate_score, "top5": c["top5"], "retrieval_ms": c["retrieval_ms"],
                        "A_pass": c["a_pass"], "ai_gate": gates[k], "B_pass": gates[k]["decision"] == "SUFFICIENT",
                        "generation": gens.get(k)}
            rows.append(row)
        with open(f"/scratch/e2e_gate_run{run}.jsonl", "w", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"run {run} done", flush=True)


main()
