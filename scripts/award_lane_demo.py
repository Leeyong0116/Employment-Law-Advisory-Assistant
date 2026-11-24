"""See what the award lane does to real answers (2026-11-24, lane switched on before A4).

    docker compose run --rm ml python -m scripts.award_lane_demo [--fixtures]

Runs a few questions through the real Engine (retrieval + the configured generator, prompt
m4-v3) and records, per question: the award paragraphs the lane added (score, case), the
answer, which citations are awards, and two checks:
  - region: no award that applies the EA for a Sabah or Sarawak question (core contribution 4),
  - markers: every citation is a block the model was shown (always true by construction; kept
    as a guard).
--fixtures also saves the answer to X-inquiry and the award provisions it cites to
frontend/src/test/fixtures/ (A5 tests render the real output).

Under m4-v4 (A4) each row also counts award_rule_sentences: sentences citing an award with
no case wording (prompt rule 9). A look at behaviour, not an evaluation: the generator is DeepSeek (frontend
development setting) and the award threshold is PROVISIONAL. Never report these answers.

Writes data/eval/runs/<date>_award_lane_demo.json.
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

GOLD_IDS = ["JPPM-002", "JPPM-003", "JTKSM-13", "RDT-006", "RDT-007", "SBH-041"]
EXTRA = [
    ("X-constructive", "My employer cut my salary by half so I resigned. Is that constructive dismissal?", "peninsular"),
    ("X-inquiry", "I was fired for misconduct without a domestic inquiry. Was the dismissal valid?", "peninsular"),
    ("X-sarawak-performance", "I was dismissed for poor performance without any warning.", "sarawak"),
    ("X-annual-leave", "How many days of annual leave do I get?", "peninsular"),
]
OUT_DIR = Path("data/eval/runs")
FIXTURES = Path("frontend/src/test/fixtures")
FIXTURE_QUESTION = "X-inquiry"


def main() -> None:
    from src.api.engine import Engine

    engine = Engine.from_config()
    if not engine.retriever.award_lane:
        raise SystemExit("the award lane is off in config/config.yaml")
    docs = engine.retriever.award_docs
    ea_awards = {d for d in docs[None] if d not in docs["sabah"]}
    gold = {}
    for line in Path("data/eval/gold_set.jsonl").open(encoding="utf-8"):
        if line.strip():
            item = json.loads(line)
            gold[item["id"]] = item
    questions = [(i, gold[i]["question"], gold[i]["region"]) for i in GOLD_IDS] + EXTRA

    rows = []
    for qid, question, region in questions:
        result = engine.retrieve(question, region)
        awards = [c for c in result.chunks if c.added_because == "award"]
        answer = engine.answer(result)
        award_ids = {c.chunk_id for c in awards}
        rows.append({
            "id": qid, "region": region, "question": question, "status": answer.status,
            "awards_in_context": [{"chunk_id": c.chunk_id, "citation": c.citation, "score": round(c.score, 4),
                                   "case_name": c.case_name, "venue": c.venue} for c in awards],
            "statute_chunks": len(result.chunks) - len(awards),
            "answer": answer.answer, "limits": answer.limits,
            "citations": [{"number": c.number, "citation": c.citation, "award": c.chunk_id in award_ids}
                          for c in answer.citations],
            "awards_cited": [c.citation for c in answer.citations if c.chunk_id in award_ids],
            "region_leak": [c.chunk_id for c in awards
                            if region in ("sabah", "sarawak") and c.chunk_id.rsplit("_p", 1)[0] in ea_awards],
            "invalid_markers": answer.checks.invalid_markers,
            "provision_mentions": answer.checks.provision_mentions,
            "award_rule_sentences": answer.checks.award_rule_sentences,
            "generator": answer.generator.model if answer.generator else None,
            "prompt_version": answer.generator.prompt_version if answer.generator else None,
        })
        if "--fixtures" in sys.argv and qid == FIXTURE_QUESTION:
            _save_fixtures(engine, answer, award_ids)
        row = rows[-1]
        print(f"\n=== {qid} [{region}] {answer.status}  awards in context: {len(awards)}, cited: {len(row['awards_cited'])}")
        print(f"Q: {question}")
        for a in row["awards_in_context"]:
            print(f"   + {a['score']:.3f}  {a['citation']}  ({a['case_name']}, {a['venue']})")
        if answer.answer:
            print(answer.answer)
            for c in row["citations"]:
                print(f"   [{c['number']}] {c['citation']}{'   <- AWARD' if c['award'] else ''}")

    with_awards = [r for r in rows if r["awards_in_context"]]
    summary = {
        "questions": len(rows),
        "answered": sum(r["status"] == "answered" for r in rows),
        "with_awards_in_context": len(with_awards),
        "awards_cited_in_answer": sum(bool(r["awards_cited"]) for r in rows),
        "region_leaks": [r["id"] for r in rows if r["region_leak"]],
        "invalid_markers": [r["id"] for r in rows if r["invalid_markers"]],
        "award_rule_sentences": sum(r["award_rule_sentences"] for r in rows),
    }
    report = {"date": date.today().isoformat(), "index_version": engine.retriever.index_version,
              "lane": engine.retriever.award_lane, "summary": summary, "rows": rows}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    version = next((r["prompt_version"] for r in rows if r["prompt_version"]), "none")
    out = OUT_DIR / f"{date.today().isoformat()}_award_lane_demo_{version}.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n{json.dumps(summary)}\nreport: {out}")


def _save_fixtures(engine, answer, award_ids: set[str]) -> None:
    FIXTURES.mkdir(parents=True, exist_ok=True)
    out = FIXTURES / "answer_award_m4v4.json"
    out.write_text(answer.model_dump_json(indent=2) + "\n", encoding="utf-8")
    print(f"fixture: {out}")
    for chunk_id in sorted(award_ids & {c.chunk_id for c in answer.citations}):
        path = FIXTURES / f"provision_{chunk_id}.json"
        path.write_text(engine.provision(chunk_id).model_dump_json(indent=2) + "\n", encoding="utf-8")
        print(f"fixture: {path}")


if __name__ == "__main__":
    main()
