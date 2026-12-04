"""READ-ONLY: out-of-scope / external items, glossary safe (B) and safe+context (B2), raw and understood text."""
import json, re
src = open("/scratch/glossary_exp.py").read().split("def main():")[0]
exec(src)  # glossary, expand(), trace() exactly as in the main experiment
from src.api.engine import Engine
engine = Engine.from_config(); r = engine.retriever
recs = [json.loads(l) for l in open("/app/data/eval/runs/2026-12-04_false_abstention_phase0_records.jsonl")]
out = []
for rec in recs:
    if rec["scope_class"] == "in_scope":
        continue
    for label, text in (("raw", rec["question"]), ("understood", rec["understood"])):
        b, f1 = expand(text, SAFE, "F1"); b2, f2 = expand(text, SAFE + CONTEXT, "F1")
        if b2 == text:
            continue
        a, tb, tb2 = trace(r, text, rec["region"], []), trace(r, b, rec["region"], []), trace(r, b2, rec["region"], [])
        out.append({"id": rec["id"], "text": label, "fired": f2, "A": a, "B": tb, "B2": tb2})
        print(rec["id"], label, f2, "| A", a["gate_score"], a["passes"], "| B", tb["gate_score"], tb["passes"],
              "| B2", tb2["gate_score"], tb2["passes"], [c for c, _ in tb2["top5"][:3]], flush=True)
json.dump(out, open("/scratch/glossary_oos_results.json", "w"), indent=1)
