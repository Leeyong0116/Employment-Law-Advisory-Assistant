"""Experiment C, offline stage (no API call). Every saved reply goes through the UNCHANGED production Answerer.answer()
(same saved RetrievalResult, same prompt; the chat model is a stub that returns the saved reply), so markers, citations
(from chunk metadata), statuses and checks are produced by production code for every arm. The DeepSeek baseline answers
(2026-12-02, same contexts, produced by Answerer with the real model) are used as saved.
Then: scripts/prompt_experiment.measures() per arm and run, plus the evaluation-only check "numbers not in context"
(condense.added_numbers: numbers in the answer that appear neither in the prompt's context nor in the question).
Also writes blind reading sheets for run 1 (arms shuffled per item, key kept separately).
Run: docker compose run --rm -T -e PYTHONPATH=/app ml python data/eval/runs/2026-12-06_answer_generation/evaluate.py
"""
import hashlib
import json
import random
from pathlib import Path

import yaml
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage

from scripts.prompt_experiment import measures
from src.generation.answer import Answerer
from src.generation.citations import MARKER
from src.generation.condense import added_numbers
from src.generation.prompt import PROMPTS, build_prompt
from src.retrieval.schema import RetrievalResult

HERE = Path("/app/data/eval/runs/2026-12-06_answer_generation")
RUNS = HERE.parent
VERSION = "m4-v6-layout"
BASE = "deepseek-flash (thinking on, reused)"


def main():
    cfg = yaml.safe_load(Path("/app/config/config.yaml").read_text(encoding="utf-8"))
    items = {i["id"]: i for i in map(json.loads, open(HERE / "items.jsonl", encoding="utf-8"))}
    saved = {r["id"]: r for r in map(json.loads, open(RUNS / "2026-12-02_prompt_gold-v2_contexts.jsonl", encoding="utf-8")) if r["id"] in items}
    for iid, it in items.items():  # the prompt replayed is the prompt that was sent
        p = build_prompt(RetrievalResult.model_validate(saved[iid]["result"]), cfg.get("jurisdiction_notes") or {}, saved[iid]["question"])
        msgs = [{"role": m.type, "content": m.content} for m in PROMPTS[VERSION].format_messages(**p.variables)]
        assert hashlib.sha256(json.dumps(msgs, ensure_ascii=False).encode()).hexdigest() == it["prompt_sha256"], iid

    rows = []
    for s, run in (("", 1), ("_run2", 2)):
        for x in map(json.loads, open(RUNS / f"2026-12-02_prompt_gold-v2_answers_{VERSION}{s}.jsonl", encoding="utf-8")):
            if x["id"] in items:
                rows.append({"arm": BASE, "run": run, "id": x["id"], "answer": x["answer"], "cost_usd": None})
    for x in map(json.loads, open(HERE / "results_raw.jsonl", encoding="utf-8")):
        it = items[x["id"]]
        if not x["ok"]:
            rows.append({"arm": x["model"], "run": x["run"], "id": x["id"], "answer": None, "error": x["error"]})
            continue
        msg = AIMessage(content=x["content"] or "", response_metadata={"finish_reason": x["finish_reason"], "model_name": x["model_returned"]},
                        usage_metadata={"input_tokens": x["input_tokens"], "output_tokens": x["output_tokens"],
                                        "total_tokens": x["input_tokens"] + x["output_tokens"], "output_token_details": {"reasoning": x["reasoning_tokens"] or 0}})
        answerer = Answerer(FakeMessagesListChatModel(responses=[msg]), cfg, prompt_version=VERSION)
        try:
            a = answerer.answer(RetrievalResult.model_validate(saved[x["id"]]["result"]), it["question"]).model_dump()
        except Exception as e:  # an empty reply fails closed in production too (GeneratorError)
            rows.append({"arm": x["model"], "run": x["run"], "id": x["id"], "answer": None, "error": f"{type(e).__name__}: {e}"})
            continue
        a["generator"] |= {"latency_ms": x["ms"], "temperature": None, "seed": None, "extra_body": None}
        rows.append({"arm": x["model"], "run": x["run"], "id": x["id"], "answer": a, "cost_usd": x["cost_usd"]})

    for r in rows:  # evaluation-only check
        a = r["answer"]
        if a and a["status"] == "answered":
            seen = " ".join(m["content"] for m in items[r["id"]]["messages"])
            text = MARKER.sub(" ", a["answer"] + "\n" + "\n".join(a.get("limits") or []))
            r["numbers_not_in_context"] = added_numbers(seen, text)
    (HERE / "answers_replayed.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

    ctx = {i: {"scope": it["scope"], "region": it["region"], "expect": it["expect"]} for i, it in items.items()}
    ea_awards = {c["doc_id"] for c in map(json.loads, open("/app/data/processed/award_chunks.jsonl", encoding="utf-8")) if "Employment Act 1955" in c["statutes_applied"]}
    report = {}
    for arm in dict.fromkeys(r["arm"] for r in rows):
        for run in (1, 2):
            rs = [r for r in rows if r["arm"] == arm and r["run"] == run]
            ok = [{"id": r["id"], "answer": r["answer"]} for r in rs if r["answer"]]
            m = measures(ok, ctx, ea_awards)
            m["errors"] = [r["id"] for r in rs if not r["answer"]]
            m["truncated"] = [r["id"] for r in rs if r["answer"] and r["answer"]["checks"].get("truncated")]
            m["numbers_not_in_context"] = {r["id"]: r["numbers_not_in_context"] for r in rs if r.get("numbers_not_in_context")}
            m["cost_usd"] = round(sum(r["cost_usd"] or 0 for r in rs), 4) if arm != BASE else None
            report[f"{arm} | run {run}"] = m
        s1 = {r["id"]: r["answer"]["status"] if r["answer"] else "error" for r in rows if r["arm"] == arm and r["run"] == 1}
        s2 = {r["id"]: r["answer"]["status"] if r["answer"] else "error" for r in rows if r["arm"] == arm and r["run"] == 2}
        report[f"{arm} | status agreement"] = f"{sum(s1[i] == s2.get(i) for i in s1)}/{len(s1)}"
    (HERE / "auto_metrics.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))

    # Blind sheets (run 1): per item the four answers in a seeded random order, labelled A-D.
    rnd, key, lines = random.Random(20261206), {}, ["# Blind reading sheet, Experiment C run 1\n",
                                                    "Read each answer against its sources. Arms are shuffled per item; the key is in blind_key.json.\n"]
    for iid, it in items.items():
        arms = [r for r in rows if r["id"] == iid and r["run"] == 1]
        rnd.shuffle(arms)
        key[iid] = {chr(65 + n): r["arm"] for n, r in enumerate(arms)}
        lines.append(f"\n## {iid} ({it['scope']}, region: {it['region']})\n\n**Question:** {it['question']}\n")
        for n, r in enumerate(arms):
            a = r["answer"]
            body = "(error)" if not a else ("INSUFFICIENT_CONTEXT (declined)" if a["status"] != "answered" else a["answer"])
            cites = "" if not a else "; ".join(f"[{c['number']}] {c['citation']}" for c in a.get("citations", []))
            lines.append(f"\n### Answer {chr(65 + n)}\n\n{body}\n\n*Sources:* {cites}\n")
    (HERE / "blind_sheet_run1.md").write_text("".join(lines), encoding="utf-8")
    (HERE / "blind_key.json").write_text(json.dumps(key, indent=1))
    for k, v in report.items():
        print(k, json.dumps(v if isinstance(v, str) else {x: v[x] for x in ("in_scope_answered", "out_of_scope_answered", "expected_cited", "invalid_markers",
                                                                             "region_leaks", "uncited_per_answer", "words", "latency_ms", "errors", "truncated",
                                                                             "numbers_not_in_context", "cost_usd")}, ensure_ascii=False)[:900])


main()
