# Run: docker compose run --rm ml python -m scripts.follow_up_checks (writes the two 2026-11-30 follow-up run files).
"""Follow-up questions: live acceptance checks (2026-11-30). A backward compatibility,
B independence (standalone questions after an unrelated turn), C live conversations."""
import json, random
from collections import Counter
from src.api.engine import Engine
from src.api.schema import HistoryTurn

def turn_from(question, answer):
    """What the browser sends for an earlier turn (frontend/src/state/history.ts historyFor)."""
    return HistoryTurn(question=answer.interpreted_as or question,
                       answer=(answer.answer or "")[:1000] or None,
                       citations=[f"[{c.number}] {c.citation}" for c in answer.citations[:10]])

engine = Engine.from_config()
gold = [json.loads(l) for l in open("data/eval/gold_set_v2.jsonl")]
base = {json.loads(l)["id"]: json.loads(l)["result"] for l in open("data/eval/runs/2026-11-30_retrieval_gold-v2.jsonl")}
answers = {json.loads(l)["id"]: json.loads(l)["answer"] for l in open("data/eval/runs/2026-11-30_answers_deepseek_m4-v4_gold-v2.jsonl")}

def same_as_baseline(item, query):
    r = engine.retrieve(query, item["region"]); b = base[item["id"]]
    return [c.chunk_id for c in r.chunks] == [c["chunk_id"] for c in b["chunks"]] and r.abstained == b["abstained"]

# A. no history: exact string, no model call, baseline retrieval
calls = []
orig = engine._get_answerer
engine._get_answerer = lambda: calls.append(1) or orig()
a_ok = [it["id"] for it in gold if engine.resolve(it["question"], []).query == it["question"] and same_as_baseline(it, it["question"])]
engine._get_answerer = orig
print(f"A backward compatibility: {len(a_ok)}/{len(gold)} identical to the baseline; model calls during resolve: {len(calls)}")

# B. independence: an unrelated earlier turn (other topic, answered in the baseline), seed 42
rng = random.Random(42)
donors = [g for g in gold if answers[g["id"]]["status"] == "answered"]
rows = []
for it in gold:
    donor = rng.choice([d for d in donors if d["topic"] != it["topic"] and d["id"] != it["id"]])
    a = answers[donor["id"]]
    history = [HistoryTurn(question=donor["question"], answer=(a["answer"] or "")[:1000] or None,
                           citations=[f"[{c['number']}] {c['citation']}" for c in a["citations"][:10]])]
    res = engine.resolve(it["question"], history)
    row = {"id": it["id"], "donor": donor["id"], "decision": res.decision, "query": res.query}
    if res.decision == "keep":
        row["retrieval_identical"] = res.query == it["question"] and same_as_baseline(it, res.query)
    rows.append(row)
counts = Counter(r["decision"] for r in rows)
keep = [r for r in rows if r["decision"] == "keep"]
print(f"B independence: {dict(counts)}; KEEP {len(keep)}/{len(rows)} = {len(keep)/len(rows):.1%}; "
      f"KEEP retrieval identical {sum(r['retrieval_identical'] for r in keep)}/{len(keep)}")
for r in rows:
    if r["decision"] != "keep":
        q = next(g["question"] for g in gold if g["id"] == r["id"])
        print(f"   {r['id']} after {r['donor']}: {r['decision'].upper()} | {q[:90]} -> {r['query'][:110]}")
json.dump({"keep_rate": len(keep) / len(rows), "counts": counts, "rows": rows},
          open("data/eval/runs/2026-11-30_follow_up_independence.json", "w"), indent=2)

# C. live conversations through the real Engine (retrieval + DeepSeek)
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
convs = []
for region, q1, q2 in CONVERSATIONS:
    a1 = engine.ask(q1, region)
    res = engine.resolve(q2, [turn_from(q1, a1)])
    a2 = engine.ask(q2, region, [turn_from(q1, a1)])  # the real API path (resolves again: DeepSeek may differ)
    convs.append({"region": region, "q1": q1, "a1_status": a1.status, "a1_citations": [c.citation for c in a1.citations],
                  "q2": q2, "decision_probe": res.decision, "status": a2.status, "interpreted_as": a2.interpreted_as,
                  "abstain_reason": a2.abstention.reason if a2.abstention else None,
                  "citations": [c.citation for c in a2.citations], "answer": a2.answer})
    print(f"\nC [{region}] {q1}\n   -> {q2}\n   probe {res.decision} | {a2.status} | interpreted_as: {a2.interpreted_as}"
          f" | reason {convs[-1]['abstain_reason']}\n   cites {convs[-1]['citations'][:4]}\n   {(a2.answer or '')[:240]}")
json.dump(convs, open("data/eval/runs/2026-11-30_follow_up_conversations.json", "w"), indent=2, ensure_ascii=False)
