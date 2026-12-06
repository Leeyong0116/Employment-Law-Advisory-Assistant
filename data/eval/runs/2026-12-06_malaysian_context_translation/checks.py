"""Automated checks + blinded sheets for the Malaysian context translation benchmark (rules from PREREGISTRATION.md).

Writes (prints no per-model figure, so the manual scoring stays blind):
- automated_checks.jsonl: one row per output (run, id, model) with every automated flag;
- blind_sheet.md + blind_key.json: run-1 outputs per item as X / Y / Z (seed 20261206), run 2 shown where it differs;
- human_review_sheet.csv: the same blinded outputs with empty columns for a bilingual reviewer.
Run: python3 -I data/eval/runs/2026-12-06_malaysian_context_translation/checks.py
"""
import csv
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).parent
SEED = 20261206
LEXICON = set(("saya majikan syarikat gaji potong tak boleh kena buang kerja cuti bagi masuk lagi dah nak sudah tanpa bayar kalau "
               "tapi betul sebab pun lah leh meh macam suruh hangus caruman sukarela esok paksa tukar sekarang berhenti notis "
               "pekerja hamil bersalin sakit dapat berapa jadi ke ka").split())
COMMENTARY = re.compile(r"translat|already in english|\bnote:|here is|here's the", re.I)
CJK = re.compile(r"[㐀-鿿豈-﫿]")


def kept(text, alt):
    t = re.sub(r"(?<=\d),(?=\d)", "", text.lower())
    if alt[0].isdigit():
        return re.search(rf"(?<!\d){re.escape(alt)}(?!\d)", t) is not None
    return re.search(rf"\b{re.escape(alt)}", t) is not None


def residual(text):
    return sorted({w for w in re.findall(r"[a-z]+", text.lower()) if w in LEXICON})


def check(item, out):
    text = out or ""
    flags = {
        "empty": not text.strip(),
        "missing_keep": [g for g in item["must_keep"] if not any(kept(text, a) for a in g)],
        "cjk_left": bool(CJK.search(text)),
        "residual_words": [] if item["category"] == "en-my" else residual(text),
        "commentary_pattern": bool(COMMENTARY.search(text)) and not COMMENTARY.search(item["text"]),
        "too_long": len(text) > 3 * len(item["reference_en"]),
        "qmark_expected": "question" in item["form"] or item["form"] == "request",
        "qmark_present": "?" in text,
        "unchanged_from_input": text.strip() == item["text"].strip(),
    }
    flags["qmark_mismatch"] = flags["qmark_expected"] != flags["qmark_present"]
    flags["en_exact"] = flags["unchanged_from_input"] if item["category"] == "en-my" else None
    flags["strict_fail"] = item["category"] != "en-my" and (flags["cjk_left"] or bool(flags["residual_words"]))
    return flags


def selfcheck():
    assert kept("He deducted RM300.", "300") and not kept("RM3000", "300") and kept("RM2,800", "2800")
    assert kept("Three times", "three") and not kept("RM150", "15")
    assert residual("Boss potong gaji, can or not?") == ["gaji", "potong"] and residual("Is that allowed?") == []
    assert CJK.search("我的 OT") and not CJK.search("my OT")


def main():
    selfcheck()
    items = {r["id"]: r for r in map(json.loads, open(HERE / "dataset_draft.jsonl", encoding="utf-8"))}
    rows = [json.loads(l) for l in open(HERE / "translation_outputs.jsonl", encoding="utf-8")]
    with open(HERE / "automated_checks.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            c = check(items[r["id"]], r.get("content")) if r["ok"] else {"api_failed": True}
            f.write(json.dumps({"run": r["run"], "id": r["id"], "model": r["model"], **c}, ensure_ascii=False) + "\n")
    out = {(r["run"], r["id"], r["model"]): r.get("content") for r in rows}
    models = sorted({r["model"] for r in rows})
    key, md, human = {}, ["# Blind sheet (run 1; run 2 shown only where it differs)\n"], []
    for n, (iid, it) in enumerate(items.items()):
        order = models[:]
        random.Random(SEED + n).shuffle(order)
        key[iid] = dict(zip("XYZ", order))
        md += [f"## {iid} ({it['category']}, {it['form']})", f"- **Original:** {it['text']}", f"- **Draft reference:** {it['reference_en']}",
               f"- **Traps:** {'; '.join(it['traps'])}"]
        hrow = {"id": iid, "category": it["category"], "original": it["text"], "draft_reference": it["reference_en"],
                "reference_ok (y/n)": "", "corrected_reference": ""}
        for lab, m in key[iid].items():
            r1, r2 = out.get((1, iid, m)), out.get((2, iid, m))
            md.append(f"- **{lab}:** {r1}")
            if r2 != r1:
                md.append(f"  - **{lab} run 2:** {r2}")
            hrow |= {f"{lab}_run1": r1, f"{lab}_run2": r2, f"{lab}_verdict (correct / minor / critical)": "", f"{lab}_error_type": ""}
        human.append(hrow | {"notes": ""})
        md.append("")
    (HERE / "blind_sheet.md").write_text("\n".join(md), encoding="utf-8")
    (HERE / "blind_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    with open(HERE / "human_review_sheet.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(human[0]))
        w.writeheader()
        w.writerows(human)
    print("checked", len(rows), "outputs; sheets written for", len(items), "items")


main()
