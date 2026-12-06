"""Experiment C, offline preparation (no API call): freeze the 20 items and render their exact prompts.

Selection (plan docs/plans/2026-12-06-experiment-c-answer-generation.md, Section 3): from the saved gold v2 contexts
(outcome "context"), all non-in-scope items plus 15 in-scope items at index round(k*51/14), k=0..14, file order.
Prompt: production build_prompt(result, jurisdiction_notes, original=question) and PROMPTS["m4-v6-layout"], as
scripts/prompt_experiment.py answers() calls Answerer.answer(result, question). sha256 per item. Check: the rendered
context block ids equal the DeepSeek baseline's recorded context_chunk_ids (both runs).
Run: docker compose run --rm -T -e PYTHONPATH=/app ml python data/eval/runs/2026-12-06_answer_generation/prepare.py
"""
import hashlib
import json
from pathlib import Path

import yaml

from src.generation.prompt import PROMPTS, build_prompt
from src.retrieval.schema import RetrievalResult

HERE = Path("/app/data/eval/runs/2026-12-06_answer_generation")
RUNS = HERE.parent
CTX = RUNS / "2026-12-02_prompt_gold-v2_contexts.jsonl"
VERSION = "m4-v6-layout"

cfg = yaml.safe_load(Path("/app/config/config.yaml").read_text(encoding="utf-8"))
notes = cfg.get("jurisdiction_notes") or {}
rows = [json.loads(l) for l in open(CTX, encoding="utf-8")]
ctx = [r for r in rows if r["outcome"] == "context"]
ins = [r for r in ctx if r["scope"] == "in"]
picked = [ins[round(k * (len(ins) - 1) / 14)] for k in range(15)] + [r for r in ctx if r["scope"] != "in"]
assert len(picked) == 20 and len({r["id"] for r in picked}) == 20
base = [{json.loads(l)["id"]: json.loads(l)["answer"] for l in open(RUNS / f"2026-12-02_prompt_gold-v2_answers_{VERSION}{s}.jsonl")}
        for s in ("", "_run2")]
out = []
for r in picked:
    p = build_prompt(RetrievalResult.model_validate(r["result"]), notes, r["question"])
    msgs = [{"role": m.type, "content": m.content} for m in PROMPTS[VERSION].format_messages(**p.variables)]
    blob = json.dumps(msgs, ensure_ascii=False)
    ids = [b.chunk_id for b in p.blocks]
    assert all(b[r["id"]]["context_chunk_ids"] == ids for b in base), r["id"]
    out.append({"id": r["id"], "scope": r["scope"], "region": r["region"], "question": r["question"], "expect": r["expect"],
                "context_chunk_ids": ids, "messages": msgs, "prompt_sha256": hashlib.sha256(blob.encode()).hexdigest()})
(HERE / "items.jsonl").write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in out), encoding="utf-8")
(HERE / "selection.json").write_text(json.dumps({"contexts_file": str(CTX), "contexts_sha256": hashlib.sha256(CTX.read_bytes()).hexdigest(),
    "prompt_version": VERSION, "rule": "all non-in-scope context items + in-scope index round(k*51/14), k=0..14",
    "ids": [o["id"] for o in out], "roles": sorted({m["role"] for o in out for m in o["messages"]}),
    "baseline_context_ids_match": True}, indent=1))
print([o["id"] for o in out], sorted({m["role"] for o in out for m in o["messages"]}))
