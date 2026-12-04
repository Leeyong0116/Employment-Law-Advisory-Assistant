"""READ-ONLY experiment (2026-12-05): a single AI evidence-sufficiency gate vs the current threshold gate.

Inputs per item: the user's ORIGINAL question and the top 5 reranked statute chunks of the frozen pipeline
(the rerank top 5 recorded in 2026-12-05_gate_feasibility_signals.json, asserted equal to production retrieve();
retrieval searched the recorded resolver output, as production does). The threshold gate result is the
production one (top reranker score >= 0.0325). Chunks are formatted by the production answer prompt's _block.
Model: the existing DeepSeek generator (deepseek-flash, temperature 0), thinking OFF and ON, two runs each.
An unreadable reply counts as INSUFFICIENT (fail closed). The prompt and criteria below were fixed before any run.

Pre-registered comparison (in-scope declined = false abstention; out-of-scope passed = false pass):
  primary: gold v2 (externally sourced). The AI gate is better only if, in BOTH runs, out-of-scope false passes
  <= the threshold gate's AND in-scope false abstentions < the threshold gate's; and over all sets combined
  out-of-scope false passes are not higher; and run-to-run agreement >= 95%.
Run: docker compose run --rm -v <scratchpad>:/scratch -e PYTHONPATH=/app ml python /scratch/ai_gate.py
"""
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

import yaml
from langchain_core.prompts import ChatPromptTemplate

from src.generation.llm import build_chat_model, invoke_with_retry
from src.generation.prompt import _block
from src.retrieval.schema import RetrievedChunk

GATE_RULES = """You check whether retrieved legal provisions are enough to answer a user's question about Malaysian employment law. You do not answer the question.

You are given the user's question, in their own words, and up to five provisions retrieved from the statutes the system holds. Decide:

SUFFICIENT: at least one provision directly governs the legal issue the user is asking about, so an answer based only on these provisions would address the core of the question. It does not need to answer every detail.

INSUFFICIENT: no provision governs the issue asked. This includes provisions that only share words with the question (such as wages, deduction, notice, termination or employer) but regulate a different matter, and questions about a matter these provisions do not regulate.

Judge what the provisions say and whom they apply to, not whether they use the same words as the question. A user may describe a matter in everyday words (salary, boss, sacked, quit) that a provision covers in legal terms.

Reply with exactly two lines:
Line 1: SUFFICIENT or INSUFFICIENT
Line 2: the number of the provision that governs the issue, or 0 if none"""
PROMPT = ChatPromptTemplate.from_messages([("system", GATE_RULES), ("human", "Question: {question}\n\nRetrieved provisions:\n\n{blocks}")])

CHUNKS = {c["chunk_id"]: c for c in map(json.loads, open("/app/data/processed/chunks.jsonl", encoding="utf-8"))}
SIG = [x for x in json.load(open("/app/data/eval/runs/2026-12-05_gate_feasibility_signals.json")) if "skipped" not in x]
ORIG = {(r["set"], r["id"]): r["question"] for r in map(json.loads, open("/app/data/eval/runs/2026-12-04_false_abstention_phase0_records.jsonl"))}
for name, rows in json.load(open("/app/data/eval/runs/2026-12-05_resolver_prompt_exp_results.json"))["sets"].items():
    for row in rows:
        ORIG.setdefault((name, row["id"]), row["question"])


def blocks(top5):
    pos = {c: i for i, c in enumerate(top5, 1)}
    return "\n\n".join(_block(i, RetrievedChunk.from_chunk(CHUNKS[c], rank=i, added_because="retrieved"), pos)
                       for i, c in enumerate(top5, 1))


def parse(text):
    lines = [l.strip().strip("*").strip() for l in text.strip().splitlines() if l.strip()]
    if not lines or lines[0].upper() not in ("SUFFICIENT", "INSUFFICIENT"):
        return "INSUFFICIENT", None, True
    num = int(lines[1]) if len(lines) > 1 and lines[1].isdigit() else None
    return lines[0].upper(), num, False


def main():
    from dotenv import load_dotenv

    load_dotenv("/app/.env")  # as answer.py does; keys stay in the environment, never printed
    gen = yaml.safe_load(open("/app/config/config.yaml"))["generation"]
    models = {"off": build_chat_model({**gen, "extra_body": {"thinking": {"type": "disabled"}}}, os.environ),
              "on": build_chat_model({**gen, "extra_body": {"thinking": {"type": "enabled"}}}, os.environ)}

    def judge(job):
        arm, run, x = job
        msgs = PROMPT.format_messages(question=ORIG[(x["set"], x["id"])], blocks=blocks(x["top5"]))
        t = time.perf_counter()
        reply = invoke_with_retry(models[arm], msgs, retries=3)
        decision, num, unreadable = parse(reply.text)
        return {"arm": arm, "run": run, "set": x["set"], "id": x["id"], "decision": decision, "provision": num,
                "provision_id": x["top5"][num - 1] if num and 0 < num <= len(x["top5"]) else None,
                "unreadable": unreadable, "reply": reply.text[:200], "ms": round((time.perf_counter() - t) * 1000),
                "prompt_tokens": reply.prompt_tokens, "completion_tokens": reply.completion_tokens}

    jobs = [(arm, run, x) for arm in ("off", "on") for run in (1, 2) for x in SIG]
    with ThreadPoolExecutor(6) as pool:
        out = []
        for i, r in enumerate(pool.map(judge, jobs), 1):
            out.append(r)
            if i % 50 == 0:
                print(i, "/", len(jobs), flush=True)
    items = [{k: x[k] for k in ("set", "id", "scope", "region", "query", "expected", "top5", "s", "passes",
                                "top1_expected", "expected_rerank_ranks")} | {"question": ORIG[(x["set"], x["id"])]} for x in SIG]
    json.dump({"rules": GATE_RULES, "items": items, "judgements": out}, open("/scratch/ai_gate_results.json", "w"),
              indent=1, ensure_ascii=False)
    print("done", len(out), "unreadable", sum(r["unreadable"] for r in out))


main()
