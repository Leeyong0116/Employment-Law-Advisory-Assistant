"""Offline preparation (no API call): freeze the 20-item selection and render the production resolver prompt for each.
Selection rule (fixed before any paid call): noisy_set_v1.jsonl in file order; in-scope items at odd positions
1,3,...,29 (15) and out-of-scope items at odd positions 1,3,...,9 (5). Every item has a reusable DeepSeek baseline
(normalise experiment arm A, 2 runs); in-scope items carry gold expected_chunk_ids; out-of-scope items have none.
Run: docker compose run --rm -T -e PYTHONPATH=/app ml python data/eval/runs/2026-12-06_query_rewriting/prepare.py"""
import hashlib, json
from pathlib import Path
from src.generation.condense import RESOLVE_PROMPT, format_history
from src.retrieval.language import LanguageGate  # noqa: F401  (only to fail early if the module moved)
HERE = Path("data/eval/runs/2026-12-06_query_rewriting")
SRC = Path("data/eval/noisy_set_v1.jsonl")
SRC_SHA = "6226cd0679fa4b8137d53a0fd36945c4b6a644d82d0cda32db2c1ac21cff216a"
assert hashlib.sha256(SRC.read_bytes()).hexdigest() == SRC_SHA
rows = [json.loads(l) for l in open(SRC, encoding="utf-8")]
ins = [r for r in rows if r["in_scope"]]
outs = [r for r in rows if not r["in_scope"]]
chosen = ins[0::2] + outs[0::2]
assert len(chosen) == 20
tmpl = "\n---\n".join(f"[{m.__class__.__name__}] " + m.prompt.template for m in RESOLVE_PROMPT.messages)
out = []
for r in chosen:
    msgs = RESOLVE_PROMPT.format_messages(conversation=format_history([]), question=r["question"])
    out.append({"id": r["id"], "question": r["question"], "region": r["region"], "in_scope": r["in_scope"], "noise_types": r["noise_types"],
                "expected_chunk_ids": r["expected_chunk_ids"], "system": msgs[0].content, "user": msgs[1].content})
(HERE / "selected_queries.jsonl").write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in out), encoding="utf-8")
(HERE / "selection.json").write_text(json.dumps({"source": str(SRC), "source_sha256": SRC_SHA, "rule": __doc__.split("Selection rule")[1].split("Run:")[0].strip(),
    "resolver_template_sha256": hashlib.sha256(tmpl.encode()).hexdigest(), "ids": [o["id"] for o in out]}, indent=1))
print(hashlib.sha256(tmpl.encode()).hexdigest(), [o["id"] for o in out])
