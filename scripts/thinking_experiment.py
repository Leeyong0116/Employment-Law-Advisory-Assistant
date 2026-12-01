# Run: docker compose run --rm ml python -m scripts.thinking_experiment answers on|off
#      docker compose run --rm ml python -m scripts.thinking_experiment resolver
#      docker compose run --rm ml python -m scripts.thinking_experiment compare
"""DeepSeek thinking on vs off (2026-12-01). Only generation.extra_body changes; the gold v2
retrieval file, prompt version, model and every other setting stay as in config/config.yaml.

answers on|off: gold v2 answers -> data/eval/runs/2026-12-01_answers_deepseek_m4-v5_gold-v2_think-<on|off>.jsonl
resolver:       follow-up resolver with thinking on and off on the same inputs: the independence
                test (each gold v2 question after an unrelated answered turn, seed 42, as in
                scripts/follow_up_checks.py) and the 12 live conversations (first turns answered once)
                -> data/eval/runs/2026-12-01_resolver_thinking.json
compare:        both answer runs side by side (plus the 2026-11-30 m4-v5 run, thinking on by default,
                as a repeat for DeepSeek's run-to-run noise) -> data/eval/runs/2026-12-01_thinking_comparison.json
Cost uses DeepSeek's V4-Flash list price as published (USD per million tokens, cache misses only, so an
upper bound): PRICE below. Reasoning tokens are billed as output.
"""
import json, os, random, sys, time
from pathlib import Path

import yaml
from dotenv import load_dotenv

from src.generation.answer import Answerer, resolver_settings
from src.generation.condense import resolve, RESOLVE_PROMPT, Turn
from src.generation.llm import build_chat_model
from src.generation.run import run

RUNS = Path("data/eval/runs")
# The 12 live conversations of scripts/follow_up_checks.py (C), copied: that script runs on import.
CONVERSATIONS = [
    ("peninsular", "How many days of annual leave do I get?", "What if I have worked there for 6 years?"),
    ("sarawak", "What is the minimum wage?", "Does it apply to my maid?"),
    ("peninsular", "When must my employer pay my wages?", "Can you explain the second one?"),
    ("peninsular", "What is the overtime rate on a normal working day?", "And on a public holiday?"),
    ("sabah", "How many days of paid sick leave am I entitled to?", "What if I am hospitalised?"),
    ("peninsular", "How long is maternity leave?", "Can my employer deduct money from my salary for uniforms?"),
    ("peninsular", "My employer has 3 workers. What is the minimum wage he must pay?", "What if the company has 10 workers instead?"),
    ("peninsular", "What is the minimum wage?", "And my EPF?"),
    ("sabah", "How many days of annual leave do I get?", "Berapa hari cuti sakit?"),
    ("peninsular", "Can my employer terminate a pregnant employee?", "What does that mean for me?"),
    ("sarawak", "How long is maternity leave?", "Is it paid?"),
    ("peninsular", "What does the law say about rest days?", "Explain the third one"),
]
PRICE = {"input": 0.14, "output": 0.28}
THINK = {"on": {"thinking": {"type": "enabled"}}, "off": {"thinking": {"type": "disabled"}}}
load_dotenv()
config = yaml.safe_load(Path("config/config.yaml").read_text(encoding="utf-8"))


def answers(mode: str) -> None:
    config["generation"]["extra_body"] = THINK[mode]
    items = [json.loads(l) for l in open(RUNS / "2026-11-30_retrieval_gold-v2.jsonl")]
    out = RUNS / f"2026-12-01_answers_deepseek_m4-v5_gold-v2_think-{mode}.jsonl"
    run(items, Answerer(build_chat_model(config["generation"], os.environ), config), out)
    print("->", out)


def resolver() -> None:
    from src.api.engine import Engine
    gold = [json.loads(l) for l in open("data/eval/gold_set_v2.jsonl")]
    baseline = {json.loads(l)["id"]: json.loads(l)["answer"] for l in open(RUNS / "2026-11-30_answers_deepseek_m4-v4_gold-v2.jsonl")}
    chains = {m: RESOLVE_PROMPT | build_chat_model(resolver_settings({**config["generation"], "resolver_overrides": {"extra_body": b}}), os.environ)
              for m, b in THINK.items()}

    def both(question, turns):
        row = {}
        for m, chain in chains.items():
            t = time.perf_counter()
            r = resolve(chain, question, turns, retries=3)
            row[m] = {"decision": r.decision, "query": r.query, "ms": round((time.perf_counter() - t) * 1000)}
        return row

    rng = random.Random(42)  # the same donor choice as scripts/follow_up_checks.py (B)
    donors = [g for g in gold if baseline[g["id"]]["status"] == "answered"]
    independence = []
    for it in gold:
        donor = rng.choice([d for d in donors if d["topic"] != it["topic"] and d["id"] != it["id"]])
        a = baseline[donor["id"]]
        turns = [Turn(donor["question"], (a["answer"] or "")[:1000] or None, [f"[{c['number']}] {c['citation']}" for c in a["citations"][:10]])]
        independence.append({"id": it["id"], "question": it["question"], **both(it["question"], turns)})
        print(it["id"], independence[-1]["on"]["decision"], independence[-1]["off"]["decision"], flush=True)

    engine = Engine.from_config()
    conversations = []
    for region, q1, q2 in CONVERSATIONS:
        a1 = engine.ask(q1, region)
        turns = [Turn(a1.interpreted_as or q1, (a1.answer or "")[:1000] or None, [f"[{c.number}] {c.citation}" for c in a1.citations[:10]])]
        if not engine.retriever.language_gate.check(q2).passed:
            conversations.append({"q1": q1, "q2": q2, "note": "language gate: no resolver call"}); continue
        conversations.append({"region": region, "q1": q1, "a1_status": a1.status, "q2": q2, **both(q2, turns)})
        print(conversations[-1], flush=True)
    out = RUNS / "2026-12-01_resolver_thinking.json"
    json.dump({"independence": independence, "conversations": conversations}, open(out, "w"), indent=2, ensure_ascii=False)
    print("->", out)


def _pct(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, round(q * (len(values) - 1)))] if values else None


def _measures(rows, gold, ea_awards):
    import re
    from statistics import median
    from scripts.answer_run_summary import _leaks, summarise
    s = summarise(rows, gold, ea_awards)
    gens = [r["answer"]["generator"] for r in rows if r["answer"].get("generator")]
    answered = [r["answer"] for r in rows if r["answer"]["status"] == "answered"]
    lat = [g["latency_ms"] for g in gens if g.get("latency_ms") is not None]
    tok = {k: [g.get(k) or 0 for g in gens] for k in ("prompt_tokens", "completion_tokens", "reasoning_tokens")}
    cost = (sum(tok["prompt_tokens"]) * PRICE["input"] + sum(tok["completion_tokens"]) * PRICE["output"]) / 1e6
    return {
        "generator_calls": len(gens),
        "latency_ms": {"median": median(lat) if lat else None, "p95": _pct(lat, 0.95), "max": max(lat) if lat else None},
        "tokens_median": {k: median(v) for k, v in tok.items()},
        "tokens_total": {k: sum(v) for k, v in tok.items()},
        "cost_usd_run": round(cost, 4), "cost_usd_per_1000_answers": round(cost / len(gens) * 1000, 3) if gens else None,
        "truncated": [r["id"] for r in rows if r["answer"]["checks"].get("truncated")],
        "in_scope_answered": s["in_scope_answered"], "out_of_scope_not_answered": s["out_of_scope_not_answered"],
        "cites_an_expected_provision": s["cites_an_expected_provision"],
        "checks": {k: len(v) for k, v in s["checks"].items()},
        "region_leaks": s["read_first"]["region_leaks"],
        "answered_without_citation": s["read_first"]["answered_without_citation"],
        "uncited_sentences_per_answer": round(sum(a["checks"].get("uncited_sentences") or 0 for a in answered) / len(answered), 2),
        "words_per_answer": round(sum(len(a["answer"].split()) for a in answered) / len(answered)),
        "limits_questions": sum(bool(a.get("limits")) for a in answered),
        "with_follow_ups": sum(bool(a.get("follow_up_questions")) for a in answered),
        "says_getright_did_not_find": sum("GetRight did not find" in a["answer"] for a in answered),
        "statuses": {r["id"]: r["answer"]["status"] for r in rows},
        "cited": {r["id"]: sorted(c["chunk_id"] for c in r["answer"]["citations"]) for r in rows},
    }


def compare() -> None:
    from scripts.answer_run_summary import _load
    gold = {g["id"]: g for g in _load(Path("data/eval/gold_set_v2.jsonl"))}
    ea_awards = {c["doc_id"] for c in _load(Path("data/processed/award_chunks.jsonl")) if "Employment Act 1955" in c["statutes_applied"]}
    runs = {"on": RUNS / "2026-12-01_answers_deepseek_m4-v5_gold-v2_think-on.jsonl",
            "off": RUNS / "2026-12-01_answers_deepseek_m4-v5_gold-v2_think-off.jsonl",
            "on_2026-11-30": RUNS / "2026-11-30_answers_deepseek_m4-v5_gold-v2.jsonl"}
    m = {k: _measures(_load(p), gold, ea_awards) for k, p in runs.items()}
    for a, b in (("on", "off"), ("on", "on_2026-11-30")):
        ids = m[a]["statuses"]
        m[f"{a}_vs_{b}"] = {
            "status_changes": {i: (m[a]["statuses"][i], m[b]["statuses"][i]) for i in ids if m[a]["statuses"][i] != m[b]["statuses"][i]},
            "same_cited_set": sum(m[a]["cited"][i] == m[b]["cited"][i] for i in ids if m[a]["statuses"][i] == m[b]["statuses"][i] == "answered"),
            "both_answered": sum(m[a]["statuses"][i] == m[b]["statuses"][i] == "answered" for i in ids)}
    out = RUNS / "2026-12-01_thinking_comparison.json"
    json.dump(m, open(out, "w"), indent=2)
    for k, v in m.items():
        print(f"\n== {k}")
        for key, val in v.items():
            if key not in ("statuses", "cited"):
                print(f"  {key}: {val}")
    print("->", out)


if __name__ == "__main__":
    {"answers": lambda: answers(sys.argv[2]), "resolver": resolver, "compare": compare}[sys.argv[1]]()
