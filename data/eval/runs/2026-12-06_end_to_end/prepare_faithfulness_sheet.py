"""Experiment D, measure F: the author's 20-item faithfulness sheet (offline, no API). Blind: no judge score appears.
Items (fixed rule): the 55 J1 items (answered in-scope gold v2 items of R1, R1 order), positions round(i * 55 / 20), i = 0..19.
Each answer is split into claim lines: prose by sentence, every bullet and table row as one line; headings are dropped.
The sources are shown as the generator saw them (production src.generation.prompt._block), so the author judges against
the same text; each source is numbered as the answer's markers number it (x1, x2 ... = shown but not cited). Outputs: author_faithfulness_sheet.md (to fill in) and author_faithfulness_key.json (item and claim ids,
used later to compare with the judge's faithfulness scores).
Run: docker compose run --rm -T -e PYTHONPATH=/app ml python data/eval/runs/2026-12-06_end_to_end/prepare_faithfulness_sheet.py
"""
import json
import re
from pathlib import Path

from src.generation.prompt import _block
from src.retrieval.schema import RetrievedChunk

HERE = Path("/app/data/eval/runs/2026-12-06_end_to_end")


def claims(answer):
    out = []
    for line in answer.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or re.fullmatch(r"\|?[\s:|-]+\|?", line):
            continue
        if line.startswith(("-", "|")):
            out.append(line.lstrip("- ").strip())
        else:
            out += [s.strip() for s in re.split(r"(?<=[.?!\]])\s+(?=[A-Z*])", line) if s.strip()]
    return out


def main():
    store = {c["chunk_id"]: c for f in ("chunks", "award_chunks") for c in map(json.loads, open(f"/app/data/processed/{f}.jsonl", encoding="utf-8"))}
    rows = {r["id"]: r for r in map(json.loads, open(HERE / "records_run1.jsonl", encoding="utf-8"))}
    j1 = sorted((json.loads(l) for l in open(HERE / "ragas_scores.jsonl", encoding="utf-8")), key=lambda r: r["order"])
    assert len(j1) == 55
    chosen = [j1[round(i * 55 / 20)]["id"] for i in range(20)]
    assert len(set(chosen)) == 20
    md = ["# Faithfulness sheet for the author (Experiment D, measure F)\n\n",
          "**Blind:** no judge score is shown. Fill in every claim line: **S** = supported by the sources shown, **P** = partly supported, "
          "**U** = unsupported (not in the sources, or contradicted), **N** = not a claim about the law (e.g. 'GetRight did not find ...', a question back). "
          "Judge only against the numbered sources below the answer (exactly what the generator saw), not against your own legal knowledge. "
          "Items: the 55 judged gold v2 answers (run 1), every 2.75th by a fixed rule. 2026-12-06.\n\n"]
    key = []
    for n, iid in enumerate(chosen, 1):
        r = rows[iid]
        chunks = [RetrievedChunk(**store[c], added_because=why) for c, why in r["retrieval"]["chunks"]]
        # Label each source as the answer does: its citation number if cited, else x1, x2 ... (not cited).
        cited = {c["chunk_id"]: c["number"] for c in r["answer"]["citations"]}
        uncited = [c.chunk_id for c in chunks if c.chunk_id not in cited]
        pos = {**cited, **{cid: f"x{k}" for k, cid in enumerate(uncited, 1)}}
        chunks.sort(key=lambda c: (c.chunk_id not in cited, cited.get(c.chunk_id, 0), uncited.index(c.chunk_id) if c.chunk_id in uncited else 0))
        cl = claims(r["answer"]["answer"])
        key.append({"sheet_no": n, "id": iid, "claims": cl})
        md.append(f"---\n\n## {n}. {iid} (region: {r['region'] or 'not given'})\n\n**Question:** {r['question']}\n\n")
        md.append("| # | Claim (as written; markers [n] point to the sources below) | S / P / U / N | Note |\n|---|---|---|---|\n")
        md += [f"| {n}.{k} | {c.replace('|', '/')} |  |  |\n" for k, c in enumerate(cl, 1)]
        md.append("\n<details><summary>Sources shown to the generator ([n] = the answer's marker; x = shown but not cited)</summary>\n\n")
        md += [f"```\n{_block(pos[c.chunk_id], c, pos)}\n```\n\n" for c in chunks]
        md.append("</details>\n\n")
    (HERE / "author_faithfulness_sheet.md").write_text("".join(md), encoding="utf-8")
    (HERE / "author_faithfulness_key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False), encoding="utf-8")
    print(chosen, sum(len(k["claims"]) for k in key), "claims")


main()
