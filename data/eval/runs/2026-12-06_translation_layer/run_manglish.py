"""Manglish check (plan docs/plans/2026-12-06-translation-layer.md, Addendum 2026-12-07).

The 30 Manglish items of the benchmark dataset (seen, draft_unverified, no expected provisions),
2 runs, through Engine.ask: the path on branch translation-layer (Manglish passes the gate, so it
goes to the resolver, not the translator). Copied from run_check.py; records the searched text.
Region peninsular. DeepSeek guard USD 0.40 at peak list prices (answer tokens recorded per answer;
translation and resolver calls estimated at USD 0.0003 each, from the benchmark).
Run: docker compose run --rm -e PYTHONPATH=/app ml python data/eval/runs/2026-12-06_translation_layer/run_manglish.py
"""
import json
import os
import re
import time
from pathlib import Path

import httpx
import yaml

HERE = Path(__file__).parent
BENCH = HERE.parent / "2026-12-06_malaysian_context_translation"
from src.api.engine import Engine  # noqa: E402
from src.generation.translate import CJK, RESIDUAL  # noqa: E402


def kept(text, alt):
    """The benchmark's digit-aware must_keep match (checks.py there), copied: importing checks.py runs it."""
    t = re.sub(r"(?<=\d),(?=\d)", "", text.lower())
    if alt[0].isdigit():
        return re.search(rf"(?<!\d){re.escape(alt)}(?!\d)", t) is not None
    return re.search(rf"\b{re.escape(alt)}", t) is not None

REGION, RUNS, GUARD = "peninsular", 2, 0.40
PRICE_IN, PRICE_OUT, SMALL_CALL = 0.30 / 1e6, 1.20 / 1e6, 0.0003  # DeepSeek peak, USD


def balance():
    base = os.environ["DEEPSEEK_BASE_URL"].rstrip("/").removesuffix("/v1")
    r = httpx.get(f"{base}/user/balance", headers={"Authorization": f"Bearer {os.environ['DEEPSEEK_API_KEY']}"}, timeout=30)
    return r.json().get("balance_infos") if r.status_code == 200 else f"HTTP {r.status_code}"


def main():
    from dotenv import load_dotenv
    load_dotenv()
    config = yaml.safe_load(Path("config/config.yaml").read_text(encoding="utf-8"))
    assert config["api"]["translation"] is True  # ran with the switch on; committed default is false: set true to re-run and config["api"]["query_understanding"] is True
    allowed = set(config["retrieval"]["regions"][REGION])
    items = [r for r in map(json.loads, open(BENCH / "dataset_draft.jsonl", encoding="utf-8")) if r["category"] == "manglish"]
    assert len(items) == 30
    engine = Engine.from_config()
    answerer = engine._get_answerer()
    translate, translator_calls = answerer.translate, []
    answerer.translate = lambda q: translator_calls.append(1) or translate(q)
    gate = engine.retriever.language_gate
    status = {"balance_before": balance(), "started": time.strftime("%Y-%m-%d %H:%M:%S")}
    spent, rows = 0.0, []
    with open(HERE / "records_manglish.jsonl", "w", encoding="utf-8") as out:
        for run in range(1, RUNS + 1):
            for item in items:
                if spent >= GUARD:
                    status["stopped"] = f"guard reached at USD {spent:.3f}"
                    break
                start = time.perf_counter()
                calls_before = len(translator_calls)
                a = engine.ask(item["text"], REGION)
                g = a.generator
                spent += 2 * SMALL_CALL + ((g.prompt_tokens or 0) * PRICE_IN + (g.completion_tokens or 0) * PRICE_OUT if g else 0)
                searched = a.interpreted_as or item["text"]  # KEEP searches the user's exact text
                english = searched
                text = a.answer or ""
                row = {
                    "run": run, "id": item["id"], "category": item["category"], "question": item["text"],
                    "gate_stopped_raw": not gate.check(item["text"]).passed,
                    "translator_called": len(translator_calls) > calls_before, "scope": item["scope"],
                    "interpreted_as": a.interpreted_as, "searched": searched, "reference_en": item["reference_en"],
                    "malay_in_question": sorted({w for w in re.findall(r"[a-z]+", item["text"].lower()) if w in RESIDUAL}),
                    "malay_in_searched": sorted({w for w in re.findall(r"[a-z]+", searched.lower()) if w in RESIDUAL}),
                    "status": a.status, "abstain_reason": a.abstention.reason if a.abstention else None,
                    "missing_keep": [grp for grp in item["must_keep"] if not any(kept(english, alt) for alt in grp)],
                    "answer_non_english": bool(text) and (bool(CJK.search(text)) or not gate.check(text).passed),
                    "answer_residual_words": sorted({w for w in re.findall(r"[a-z]+", text.lower()) if w in RESIDUAL}),
                    "invalid_markers": a.checks.invalid_markers,
                    "region_leaks": [c.citation for c in a.citations if c.jurisdiction not in allowed],
                    "citations": [c.citation for c in a.citations], "answer": a.answer,
                    "ms": round((time.perf_counter() - start) * 1000),
                }
                rows.append(row)
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
                out.flush()
                print(run, item["id"], a.status, row["abstain_reason"], "|", english[:90], flush=True)
    status.update(balance_after=balance(), estimated_usd_peak=round(spent, 4), records=len(rows))
    (HERE / "run_status_manglish.json").write_text(json.dumps(status, indent=1), encoding="utf-8")
    print(json.dumps(status, indent=1))


main()
