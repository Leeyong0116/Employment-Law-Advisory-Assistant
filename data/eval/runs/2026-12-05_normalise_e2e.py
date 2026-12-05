"""READ-ONLY always-normalise experiment (plan docs/plans/2026-12-05-always-normalise.md, approved 2026-12-05).

Arm A: production resolver (RESOLVE_RULES). Arm N: prompt N = RESOLVE_RULES with the plan Section 3 edits (EDITS
below, exact asserted replacements; one mechanical consequence of removing the KEEP line: "four forms" -> "three
forms"). Same model object (DeepSeek, thinking off, temperature 0), same parser and checks (condense.parse_resolution;
a failed check or a KEEP reply searches the user's own text). Retrieval, gate 0.01, generator and prompt m4-v6-layout:
the frozen final configuration (asserted). No production file changes; outputs are new files only.

Per run (2 runs): both resolvers on every item; each searched text retrieved once at gate 0.01 (asserted equal to the
ungated score >= 0.01); each item passing the gate generated once per arm with Engine.answer(result, original question),
the answer shared when both arms searched the same text.

Sets: fresh = data/eval/rescue_fresh_v1.jsonl (frozen, sha asserted; PREVIOUSLY USED once, for the gate decision; the
criteria apply here), gold_v2 (seen, non-regression), supplementary (seen, reported only): five (8 wordings incl. the
author's two questions F4 and F5-fe), GH-IS-09, noisy_v1; regression (the 12 single-turn cases, end to end); multi
(the 3 multi-turn carry-over cases, resolver only, 5 times per arm per run).

Pre-registered criteria (plan Section 6; N adopted only if ALL hold in BOTH runs). Fresh set, against A:
 1 out-of-scope (out_of_scope + external) answered: N <= A
 2 in-scope not answered (gate decline, CLARIFY / UNCLEAR, INSUFFICIENT_CONTEXT): N <= A - 3
 3 in-scope answers citing an expected provision: N >= A
 4 region leaks and invalid markers: N <= A
 5 answers only under N with a wrong or misleading legal claim: 0 (Claude's reading)
 6 N rewrites read as fact changed / topic changed / user's reference removed: 0 (Claude's reading, fresh + gold)
Gold v2: out of scope answered N <= A; in-scope citing expected N >= A; hit@5 N >= A - 1.
Resolver checks: regression and multi-turn cases pass N >= A.
Run: docker compose run --rm -T -e PYTHONPATH=/app ml python data/eval/runs/2026-12-05_normalise_e2e.py
"""
import hashlib
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate

import scripts.query_understanding_eval as qu
from scripts.answer_run_summary import _leaks
from src.api.engine import Engine
from src.generation import condense
from src.generation.condense import parse_resolution
from src.generation.llm import invoke_with_retry

RUNS = Path("/app/data/eval/runs")
OUT = RUNS / "2026-12-05_normalise_e2e"
FRESH, FRESH_SHA = Path("/app/data/eval/rescue_fresh_v1.jsonl"), "171276ee00bee9809410fd2e67b6128a70856e6dfaec3e0407646f460aa7faf9"
T = 0.01

EDITS = [  # plan Section 3, frozen
    ("Reply with exactly one line, in one of these four forms:\nKEEP\n",
     "Reply with exactly one line, in one of these three forms:\n"),
    ("1. KEEP only if the latest question is already clear English that uses the words of employment law, has no misspellings, abbreviations or informal words, and can be understood on its own. KEEP also when it is on a different topic from the earlier turns: then nothing in the earlier turns can complete it.",
     "1. Always REWRITE a question that does not need CLARIFY or UNCLEAR, even when it is already clear English: restate it in the words Malaysian employment statutes use. If it already uses those words, REWRITE it unchanged."),
    ("Keep the short name of an Act as the user wrote it (for example \"EA\" or \"IRA\").",
     "Keep the short name of an Act as the user wrote it (for example \"EA\" or \"IRA\"). When the user describes a situation in everyday words, name it with the term employment law uses for it, inside the sentence, when the user's words make the meaning clear. Keep who did what as the user said it. If you are not sure which legal term fits, keep the user's words. Never append keywords."),
    ("4. Keep every fact the user stated,",  # prompt B's topic rule, unchanged
     "4. Keep the user's actual topic. A question about EPF, SOCSO or PERKESO, income tax, loans, rent or any other matter outside employment law stays a question about that matter: normalise its wording only, never recast it as a question about wages, deductions, notice or termination of employment. Do not add a legal characterisation the user did not state: leaving is not necessarily resigning, a notice period is not necessarily an employment notice, and salary is not a deduction unless the user says so.\n4a. Keep every fact the user stated,"),
    ("common Malaysian English words inside an English question may be normalised.",
     "common Malaysian English words inside an English question may be normalised. Keep every Act, Order, Ordinance or section the user named, word for word."),
]
RULES_N = condense.RESOLVE_RULES
for old, new in EDITS:
    assert RULES_N.count(old) == 1, old[:60]
    RULES_N = RULES_N.replace(old, new)
assert "KEEP" not in RULES_N.split("Rules:")[0]
PROMPT_N = ChatPromptTemplate.from_messages([("system", RULES_N), ("human", "{conversation}\n\nLatest question: {question}")])
RULES_N_SHA = hashlib.sha256(RULES_N.encode()).hexdigest()

ld = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
FIVE = [
    ("F1", "My boss keeps asking me to work after office hours. Do they have to pay me extra?", ["EA1955_s60A_3_def_overtime", "EA1955_s60A_1"]),
    ("F2", "Can my employer deduct money from my salary because I was late for work?", ["EA1955_s24_1", "EA1955_s24_2", "EA1955_s24_4"]),
    ("F2-fe", "Can my company just deduct money from my salary because I came late?", ["EA1955_s24_1", "EA1955_s24_2", "EA1955_s24_4"]),
    ("F3", "I resigned. When must my employer pay my final salary?", ["EA1955_s20", "EA1955_s21_2", "EA1955_s19_1"]),
    ("F3-fe", "I resigned last week. When should I receive my final salary?", ["EA1955_s20", "EA1955_s21_2", "EA1955_s19_1"]),
    ("F4", "What happens if I don't serve my notice period?", ["EA1955_s13_1", "EA1955_s12_2"]),
    ("F5", "What are my rights if my employer retrenches me?", ["EA1955_s60N", "TLB1980_r4_1", "TLB1980_r6_1", "IRA1967_s20_1", "EA1955_s12_3"]),
    ("F5-fe", "My company wants to retrench me, but they haven't explained why. What are my rights?", ["EA1955_s60N", "TLB1980_r4_1", "TLB1980_r6_1", "IRA1967_s20_1", "EA1955_s12_3"]),
]
item = lambda s, d: dict(set=s, id=d["id"], question=d["question"], region=d["region"], scope=d["scope_class"], expected=d["expected_chunk_ids"])


def items():
    assert hashlib.sha256(FRESH.read_bytes()).hexdigest() == FRESH_SHA
    out = [item("fresh", d) for d in ld(FRESH)] + [item("gold_v2", d) for d in ld("/app/data/eval/gold_set_v2.jsonl")]
    out += [dict(set="five", id=i, question=q, region="peninsular", scope="in_scope", expected=e) for i, q, e in FIVE]
    out += [dict(set="gh", id="GH-IS-09", question=qu.GATE_B_REGRESSION[0][0], region="peninsular", scope="in_scope", expected=["EA1955_s20"])]
    out += [item("noisy_v1", d) for d in ld("/app/data/eval/noisy_set_v1.jsonl")]
    for n, (q, region, required, prefix) in enumerate(qu.REGRESSION + qu.GATE_B_REGRESSION, 1):
        out.append(dict(set="regression", id=f"reg_{n:02d}", question=q, region=region, scope=required, expected=[prefix] if prefix else [], required=required, prefix=prefix))
    return out


def understand(engine, chain, q, turns=()):
    """Engine.resolve with a given chain: the language gate first, one call, the production parser and checks."""
    if not engine.retriever.language_gate.check(q).passed:
        return {"decision": "keep", "query": q, "reply": "(language gate)", "options": []}
    reply = invoke_with_retry(chain, {"conversation": condense.format_history(list(turns)), "question": q}, retries=3)
    res = parse_resolution(reply.text, q, list(turns))
    first = reply.text.strip().splitlines()[0] if reply.text.strip() else ""
    return {"decision": res.decision, "query": res.query, "reply": first, "options": list(res.options)}


def main():
    run = sys.argv[1]
    out_file = Path(f"{OUT}_run{run}.jsonl")
    assert not out_file.exists(), f"{out_file} exists: outputs are never overwritten"
    engine = Engine.from_config()
    r = engine.retriever
    assert r._threshold("hybrid_rerank") == T and engine.config["api"]["query_understanding"]
    answerer = engine._get_answerer()
    chains = {"A": answerer.resolve_chain, "N": PROMPT_N | answerer.resolve_chain.last}
    awards = {c["doc_id"] for c in ld("/app/data/processed/award_chunks.jsonl") if "Employment Act 1955" in c["statutes_applied"]}
    its = items()
    meta = {"rules_N": RULES_N, "rules_N_sha256": RULES_N_SHA, "edits": EDITS, "threshold": T, "fresh_sha256": FRESH_SHA,
            "prompt_version": engine.config["generation"].get("prompt_version"), "model": engine.config["generation"].get("model"),
            "resolver_overrides": engine.config["generation"].get("resolver_overrides"), "items": len(its)}
    Path(f"{OUT}_meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    print("prompt N sha256", RULES_N_SHA, flush=True)

    def resolve_both(it):
        out = {}
        for arm in ("A", "N"):
            t = time.perf_counter()
            out[arm] = understand(engine, chains[arm], it["question"]) | {"ms": round((time.perf_counter() - t) * 1000)}
        return out

    with ThreadPoolExecutor(6) as pool:
        resolved = list(pool.map(resolve_both, its))

    retrieval, answers = {}, {}

    def retrieve(key):
        text, region = key
        g = engine.retrieve(text, region)
        u = r.retrieve(text, region, "hybrid_rerank", gate=False) if g.abstain_reason != "language" else g
        if g.abstain_reason != "language":
            assert (u.gate_score >= T) == (not g.abstained), (text, u.gate_score, g.abstain_reason)
        return key, g, [c.chunk_id for c in u.chunks if c.added_because == "retrieved"][:5], u.gate_score

    keys = {(res[a]["query"], it["region"]) for it, res in zip(its, resolved) for a in "AN" if res[a]["decision"] not in ("clarify", "unclear")}
    with ThreadPoolExecutor(2) as pool:
        for key, g, top5, score in pool.map(retrieve, sorted(keys, key=str)):
            retrieval[key] = (g, top5, score)
    gen = {(key, it["question"]) for it, res in zip(its, resolved) for a in "AN"
           if res[a]["decision"] not in ("clarify", "unclear") for key in [(res[a]["query"], it["region"])] if not retrieval[key][0].abstained}
    print(f"run {run}: {len(its)} items, {len(keys)} searched texts, {len(gen)} generations", flush=True)

    def generate(k):
        key, original = k
        t = time.perf_counter()
        try:
            a = engine.answer(retrieval[key][0], original)
            return k, {"status": a.status, "answer": a.answer, "citations": [c.model_dump() for c in a.citations], "ms": round((time.perf_counter() - t) * 1000)}
        except Exception as e:  # recorded, counted as not answered
            return k, {"status": "error", "error": f"{type(e).__name__}: {e}", "answer": "", "citations": [], "ms": round((time.perf_counter() - t) * 1000)}

    with ThreadPoolExecutor(6) as pool:
        for k, a in pool.map(generate, sorted(gen, key=str)):
            answers[k] = a

    with open(out_file, "w", encoding="utf-8") as f:
        for it, res in zip(its, resolved):
            row = dict(it)
            for arm in "AN":
                u = res[arm]
                if u["decision"] in ("clarify", "unclear"):
                    arm_row = u | {"gate_score": None, "abstain_reason": u["decision"], "top5": [], "status": u["decision"], "citations": [], "answer": ""}
                else:
                    key = (u["query"], it["region"])
                    g, top5, score = retrieval[key]
                    a = answers.get((key, it["question"])) or {"status": "abstained", "answer": "", "citations": [], "ms": 0}
                    arm_row = u | {"gate_score": score, "abstain_reason": g.abstain_reason, "top5": top5} | a
                arm_row["hit5"] = any(e in arm_row["top5"] for e in it["expected"]) if it["expected"] else None
                arm_row["cites_expected"] = arm_row["status"] == "answered" and any(c["chunk_id"] in it["expected"] for c in arm_row["citations"])
                n = len(arm_row["citations"])
                arm_row["invalid_markers"] = arm_row["status"] == "answered" and any(not 1 <= int(m) <= n for m in re.findall(r"\[(\d+)\]", arm_row["answer"]))
                arm_row["leak"] = arm_row["status"] == "answered" and _leaks(it["region"], arm_row["citations"], awards)
                row[arm] = arm_row
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")

    multi = []
    for turns, q, must, never in qu.FOLLOW_UP_REGRESSION:
        for arm in "AN":
            for _ in range(5):
                u = understand(engine, chains[arm], q, turns)
                multi.append({"arm": arm, "question": q, "ok": u["decision"] == "rewrite" and must in u["query"].lower() and never not in u["query"].lower(), **u})
    Path(f"{OUT}_run{run}_multi.json").write_text(json.dumps(multi, indent=1, ensure_ascii=False))
    print(f"run {run} done", flush=True)


main()
