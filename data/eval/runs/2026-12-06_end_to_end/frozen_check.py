"""Experiment D frozen-system check (plan Section 1). Read-only; exit code 1 on any difference.
Git has no place in the container, so the host passes GIT_HEAD, GIT_DIFF_SHA (sha256 of `git diff src/generation/prompt.py`)
and GIT_TRACKED (comma-joined paths from `git status --short`, tracked files only).
Run: docker compose run --rm -T -e PYTHONPATH=/app -e GIT_HEAD=.. -e GIT_DIFF_SHA=.. -e GIT_TRACKED=.. ml \
     python data/eval/runs/2026-12-06_end_to_end/frozen_check.py <label>
"""
import hashlib, json, os, sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

from src.generation.condense import RESOLVE_PROMPT
from src.generation.prompt import PROMPTS
from src.indexing.store import connect

FROZEN = {
    "git_head": "59b3d8bf6c1b", "prompt_py_diff_sha256_16": "4eff3f3288d3ca04", "tracked_changes": "CLAUDE.md,src/generation/prompt.py",
    "config_sha256": "93bd24e7ac2d034471852ebe747f8e82ef777b878d1e0740ee3e3eb10e897720",
    "answer_prompt_sha256": "adab5b1628cdd1abf46be51641d2b1548086eaf5fd1d9bb0f912d28c9130ef41",
    "resolver_prompt_sha256": "fa313b772ef11e359731d5426367b300884ad7e418132b34b90d474d811b992d",
    "index_version_manifest": "043b2e106d76", "index_versions_in_db": ["043b2e106d76"],
    "generation": {"model": "deepseek-flash", "prompt_version": "m4-v6-layout", "few_shot": False, "extra_body": {"thinking": {"type": "enabled"}},
                   "resolver_overrides": {"extra_body": {"thinking": {"type": "disabled"}}}, "temperature": 0, "seed": 0, "max_tokens": 1024},
    "gate_hybrid_rerank": 0.01, "query_understanding": True,
    "datasets_sha256_16": {"gold_set_v2": "1ea84f069d90afae", "rescue_fresh_v1": "171276ee00bee980", "noisy_set_v1": "6226cd0679fa4b81", "unseen_v1": "3a7ee6bacd0944db"},
}
h = lambda b: hashlib.sha256(b).hexdigest()
tmpl = lambda p: json.dumps([[m.__class__.__name__, m.prompt.template] for m in p.messages], ensure_ascii=False).encode()
cfg = yaml.safe_load(Path("config/config.yaml").read_text(encoding="utf-8"))
with connect(cfg) as conn:
    db_versions = sorted(r[0] for r in conn.execute("SELECT DISTINCT index_version FROM chunks"))
seen = {
    "git_head": os.environ.get("GIT_HEAD", "")[:12], "prompt_py_diff_sha256_16": os.environ.get("GIT_DIFF_SHA", "")[:16],
    "tracked_changes": os.environ.get("GIT_TRACKED", ""),
    "config_sha256": h(Path("config/config.yaml").read_bytes()),
    "answer_prompt_sha256": h(tmpl(PROMPTS["m4-v6-layout"])), "resolver_prompt_sha256": h(tmpl(RESOLVE_PROMPT)),
    "index_version_manifest": json.loads(Path(cfg["indexing"]["manifest_path"]).read_text())["index_version"],
    "index_versions_in_db": db_versions,
    "generation": {k: cfg["generation"].get(k) for k in FROZEN["generation"]},
    "gate_hybrid_rerank": cfg["retrieval"]["abstention_threshold"]["hybrid_rerank"],
    "query_understanding": cfg["api"]["query_understanding"],
    "datasets_sha256_16": {k: h(Path(f"data/eval/{k}.jsonl").read_bytes())[:16] for k in FROZEN["datasets_sha256_16"]},
}
diff = {k: {"frozen": FROZEN[k], "seen": seen[k]} for k in FROZEN if FROZEN[k] != seen[k]}
label = sys.argv[1] if len(sys.argv) > 1 else "check"
out = Path("data/eval/runs/2026-12-06_end_to_end/config_snapshot.json")
log = json.loads(out.read_text()) if out.exists() else []
log.append({"label": label, "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "ok": not diff, "differences": diff, "seen": seen})
out.write_text(json.dumps(log, indent=1))
print(label, "OK: frozen system unchanged" if not diff else f"STOP: {json.dumps(diff)}")
sys.exit(1 if diff else 0)
