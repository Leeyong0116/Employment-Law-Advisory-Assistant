"""READ-ONLY held-out glossary evaluation (2026-12-05). Glossary v0, safe entries, format F1, unchanged.

Per question: one resolver call (frozen config), reused by both arms.
  A  glossary OFF: the resolver output searched as is (frozen baseline)
  B  glossary ON:  the same text + v0 safe terms appended
Also, deterministic and resolver-free: A_raw / B_raw on the user's exact text.
A CLARIFY or UNCLEAR decision searches nothing in either arm (recorded as such).
"""
import json
exec(open("/scratch/glossary_exp.py").read().split("def main():")[0])  # SAFE, expand(), trace() as in the first experiment
from src.api.engine import Engine

engine = Engine.from_config(); r = engine.retriever
assert engine.config["api"]["query_understanding"] is True and r.settings["abstention_threshold"]["hybrid_rerank"] == 0.0325
items = [json.loads(l) for l in open("/app/data/eval/glossary_heldout_v1.jsonl")]
rows = []
for it in items:
    res = engine.resolve(it["question"], [])
    row = {"id": it["id"], "question": it["question"], "region": it["region"], "scope_class": it["scope_class"],
           "expected": it["expected_chunk_ids"], "expected_entries": it["expected_entries"],
           "resolver": res.decision, "understood": res.query, "options": list(res.options)}
    for arm, text in (("", res.query), ("_raw", it["question"])):
        b, fired = expand(text, SAFE, "F1")
        row["fired" + arm] = fired
        if arm == "" and res.decision in ("clarify", "unclear"):
            row["A"] = row["B"] = {"query": text, "passes": False, "searched": False}
            continue
        row["A" + arm] = trace(r, text, it["region"], it["expected_chunk_ids"])
        row["B" + arm] = trace(r, b, it["region"], it["expected_chunk_ids"]) if b != text else dict(row["A" + arm], query=b)
    rows.append(row)
    a, b = row["A"], row["B"]
    print(it["id"], res.decision, row["fired"], "| A", a.get("gate_score"), a["passes"], a.get("best_expected_rank"),
          "| B", b.get("gate_score"), b["passes"], b.get("best_expected_rank"), flush=True)
json.dump(rows, open("/scratch/heldout_rows.json", "w"), indent=1, ensure_ascii=False)
