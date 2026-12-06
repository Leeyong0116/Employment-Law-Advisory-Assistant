"""Post-translation language-gate test (brief Section 8). Runs the production LanguageGate unchanged, with the production
settings (min_words 3, min_english_share 0.3), on the six case types in PREREGISTRATION.md. Writes gate_results.json.
Run: docker compose run --rm ml python data/eval/runs/2026-12-06_malaysian_context_translation/gate_check.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, ".")
from src.retrieval.language import LanguageGate  # noqa: E402

HERE = Path(__file__).parent


def partial(it):
    """First half of the English reference + second half of the original (a half-translated output)."""
    ref, orig = it["reference_en"].split(), it["text"]
    tail = orig[len(orig) // 2:] if " " not in orig.strip() else " ".join(orig.split()[len(orig.split()) // 2:])
    return " ".join(ref[: len(ref) // 2]) + " " + tail


def main():
    gate = LanguageGate(min_words=3, min_english_share=0.3)
    items = [json.loads(l) for l in open(HERE / "dataset_draft.jsonl", encoding="utf-8")]
    rows = [json.loads(l) for l in open(HERE / "translation_outputs.jsonl", encoding="utf-8")]
    verdict = lambda t: (lambda c: {"passed": c.passed, "language": c.language})(gate.check(t))
    non_en = [it for it in items if it["category"] != "en-my"]
    cases = {
        "original_unchanged": [{"id": it["id"], "category": it["category"], "text": it["text"], **verdict(it["text"])} for it in non_en],
        "english_reference": [{"id": it["id"], "text": it["reference_en"], **verdict(it["reference_en"])} for it in items],
        "partial_translation": [{"id": it["id"], "category": it["category"], "text": partial(it), **verdict(partial(it))} for it in non_en],
        "empty": [{"text": "", **verdict("")}],
        "invalid_format": [{"id": it["id"], "kind": k, "text": t, **verdict(t)} for it in non_en[::5] for k, t in (
            ("json_wrapper", json.dumps({"translation": it["reference_en"]})),
            ("commentary_prefix", "Here is the translation: " + it["reference_en"]),
            ("commentary_untranslated", "The input is already in English: " + it["text"]))],
        "real_outputs": [{"run": r["run"], "id": r["id"], "model": r["model"], **verdict(r.get("content") or "")} for r in rows if r["ok"]],
    }
    summary = {}
    for name, cs in cases.items():
        if name == "real_outputs":
            continue
        summary[name] = {"n": len(cs), "passed": sum(c["passed"] for c in cs)}
        if name in ("original_unchanged", "partial_translation"):
            summary[name]["passed_by_category"] = dict(Counter(c["category"] for c in cs if c["passed"]))
    (HERE / "gate_results.json").write_text(json.dumps({"settings": {"min_words": 3, "min_english_share": 0.3}, "summary": summary,
                                                        "cases": cases}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1))


main()
