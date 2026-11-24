# Plan: A4 award answers (prompt m4-v4, citation fields, check) and A5 frontend (2026-11-24)

Status: **approved by the author ("go a4 and a5", 2026-11-24) and built the same day.** Design: `docs/superpowers/specs/2026-11-13-industrial-court-awards-design.md`, Sections 7 and 8. Devlog: `docs/devlog/2026-11-24_a4-a5-award-answers-and-frontend.md`.

## Why

The award lane is on (devlog 2026-11-24, Section 9). Under m4-v3 the model sees an award paragraph like statute text and states it as general law ("The employer bears the onus ...", "Malaysia-wide rules"). Citations show only "Award No. N of 2025, para P", and the source panel shows an award like a statute.

## A4 backend (TDD)

1. **Prompt m4-v4** (`src/generation/prompt.py`):
   - Award block header, from metadata only: `[n] Award No. 1806 of 2025, para 17 | AWARD (Industrial Court decision on one case) | applied: Industrial Relations Act 1967`. No jurisdiction ("Malaysia" read as "Malaysia-wide") and no status. No section title (award headings are often "Company's Reply Submissions ..."). No case name (the model has no use for party names; the panel shows them).
   - Rule 9 (design Section 7, wording kept): "A source marked AWARD shows how the Industrial Court decided one case on its facts. Do not state it as a general rule of law; say that in one case the court held or found ..., and cite it." Plus "Do not name the parties."
   - Statute blocks and rules 1 to 8 unchanged.
2. **Citation fields** (`src/generation/schema.py`): `doc_type` (default `statute`), `case_name`, `award_number`, `award_date`, `paragraph`, all optional. Copied from block metadata as now (`from_chunk`).
3. **Provision fields** (`src/api/schema.py`): `doc_type`, `case_name`, `case_number`, `award_number`, `award_date`, `chairman`, `venue`, `paragraph`, `statutes_applied`. Statute provisions unchanged (defaults).
4. **Check** (`AnswerChecks.award_rule_sentences`, evaluation only): sentences that cite an award with no case wording ("in one case", "the court held/found ...", "the award ..."). A count, not a block; it measures the risk, it does not prove a statement is wrong.
5. OpenAPI dumped, frontend types regenerated.

Not changed: retrieval, thresholds (award 0.2 stays PROVISIONAL), gold v1, statute prompt text.

## A5 frontend (TDD, vitest)

1. Sources card: for an award, the label from the API, badge "Industrial Court award", the case name in place of the section title.
2. Chip hover / screen-reader label: "Award No. 1806 of 2025, para 17, Industrial Court award".
3. Source panel for an award: heading = citation; under it the case name; a details list (award number, date, chairman, venue, paragraph); the paragraph text; footer (handed down date, pages); note: "An award is a decision on one case, not a rule that binds every employer." plus the traceability note. No status banner.
4. Fixtures: a real m4-v4 answer with award citations and one award provision, captured by `scripts/award_lane_demo.py --fixtures`.

## Checks

- Backend tests, frontend tests, typecheck, lint.
- `python -m scripts.award_lane_demo` again under m4-v4: compare award-as-rule wording with the m4-v3 run.
- API smoke 7/7, retrieval smoke 12/12.
- m4-v4 is not run on the gold set (generator is DeepSeek; reported M4 numbers stay m4-v2 on Qwen3-14B).
