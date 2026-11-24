# Devlog 2026-11-24: A4 award answers (prompt m4-v4) and A5 award frontend

Plan `docs/plans/2026-11-24-a4-a5-award-answers-and-frontend.md`; design `docs/superpowers/specs/2026-11-13-industrial-court-awards-design.md`, Sections 7 and 8. Follows `2026-11-24_a2-a3-award-index-and-lane.md` (Section 9: lane switched on).

## 1. Summary

Award paragraphs are now shown to the model as one Industrial Court decision, not as law, and the frontend shows them as awards. On the 10-question demo, sentences that cite an award as a general rule fell from **23 (m4-v3) to 0 (m4-v4)**, and answers citing an award rose from 6 to 8. Backend tests 595 -> 617, frontend 55 -> 61, API smoke 7/7. Retrieval, thresholds and gold v1 unchanged.

## 2. Why

With the lane on under m4-v3 (devlog A2/A3, Section 9) the model wrote award reasoning as general law: "The employer bears the onus ...", "the sources ... state Malaysia-wide rules". Two causes: no rule said an award is one case, and the block header gave awards the jurisdiction "Malaysia", which the model read as "applies everywhere".

## 3. What changed

### A4, backend
- **Prompt m4-v4** (`src/generation/prompt.py`):
  - Award block header, from metadata only: `[n] Award No. 1900 of 2025, para 32 | AWARD (Industrial Court decision on one case) | applied: Industrial Relations Act 1967`.
  - Left out of award headers: jurisdiction (the "Malaysia-wide" cause), status, the award's own heading (often "Company's Reply Submissions ..."), party names.
  - Rule 9, design wording plus one sentence: "A source marked AWARD shows how the Industrial Court decided one case on its facts. Do not state it as a general rule of law; say that in one case the court held or found ..., and cite it. Do not name the parties."
  - Statute blocks and rules 1 to 8 unchanged.
- **`Citation`** gains `doc_type` (default `statute`), `case_name`, `award_number`, `award_date`, `paragraph`, copied from block metadata like every other field.
- **`Provision`** gains `doc_type`, `case_name`, `case_number`, `award_number`, `award_date`, `chairman`, `venue`, `paragraph`, `statutes_applied`. Statute provisions keep the defaults.
- **Check `AnswerChecks.award_rule_sentences`** (`citations.award_rule_sentences`): sentences that cite an award with no case wording. Evaluation only; a count of the risk, not proof that a sentence is wrong.
- OpenAPI dumped, `frontend/src/api/schema.d.ts` regenerated.

### A5, frontend
- **Sources card:** the API label, a badge "Industrial Court award", and the case name in place of the award's own heading.
- **Chip** hover and screen-reader label: "Award No. 1900 of 2025, para 32, Industrial Court award".
- **Source panel for an award:**
  - heading: the citation; under it, the case name as published;
  - an "Award details" list: award number, case number, date handed down, chairman, venue, paragraph, statute applied;
  - the paragraph text;
  - a note: "An award is a decision on one case, not a rule that binds every employer.";
  - the traceability note, saying "paragraph" instead of "provision".
  - No status banner and no jurisdiction line.
- Statute rendering unchanged.

## 4. Tests (TDD)

Backend 595 -> 617:
- `test_prompt.py`: version m4-v4, award header, no jurisdiction / status / title / parties, no statutes applied, statute header unchanged beside an award, rule 9 text.
- `test_citations.py`: award fields copied, statute citation has none, 13 cases for the check.
- `test_api_engine.py`: award `Provision` fields; statute provision has none.
- `test_answer.py`: check filled in a full answer.

Frontend 55 -> 61:
- `AnswerView.test.tsx`: award card (badge, case name, no award heading); statute card unchanged; award chip label.
- `SourcePanel.test.tsx`: award heading and case name; details, paragraph and both notes; no banner, no "Malaysia".

Fixtures: real m4-v4 output, captured with `python -m scripts.award_lane_demo --fixtures` (DeepSeek, index `cdc071fb7d34`):
- `answer_award_m4v4.json` (X-inquiry: EA s.14(1), awards 1900 para 32 and 1807 para 21, EA s.14(2), IRA s.20(1));
- `provision_ICA2025_1900_p32.json` and `provision_ICA2025_1807_p21.json`.

Other checks: frontend typecheck clean, lint has no new warnings, build OK; API smoke 7/7.

## 5. Results: m4-v3 vs m4-v4 on the same 10 questions

`python -m scripts.award_lane_demo`; reports `data/eval/runs/2026-11-24_award_lane_demo_m4-v3.json` and `..._m4-v4.json`. The m4-v3 report is the Section 9 run of the earlier devlog, renamed. Same retrieval in both (same index, same lane settings); only the prompt differs. Generator DeepSeek: behaviour only, never reported.

| | m4-v3 | m4-v4 |
|---|---|---|
| Answered / abstained | 9 / 1 | 9 / 1 |
| Answers citing an award | 6 | 8 |
| Sentences citing an award as a general rule | **23** | **0** |
| Region leaks | 0 | 0 |
| Invalid markers | 0 | 0 |

Examples of the change:
- **Sarawak poor-performance question.** m4-v3: "The employer bears the onus of proving ...". m4-v4: "In one Industrial Court case, the court said the employer bears the onus ...". The direct answer now opens with "The sources do not set out a general statutory rule that a poor-performance dismissal must always be preceded by a warning".
- **RDT-007.** m4-v4 adds "That award shows how one case was decided on its facts; it is not a general rule of law".
- **"Malaysia-wide"** no longer appears.

Still to watch:
- **RDT-006:** m4-v4 now cites Award 1923 para 35 (0.296) as an "Industrial Court illustration": one month's salary ordered for delayed salary payments. Correctly framed as one case, but the paragraph is borderline relevant. This is the 0.2 threshold again (A6).
- **SBH-041 (Sabah):** cites Award 1809 (frustration through illness) and Award 1900, a Sabah case on a contract clause. Both are IRA-only awards, so the region rule allows them.

## 6. Problems and fixes

- **Check pattern too narrow at first.** The first run flagged 5 m4-v4 sentences. All 5 were false positives: the model used case wording I had not listed ("one Industrial Court decision stated", "the same case stated", "in Industrial Court cases", "a case on ..."). I widened `CASE_WORDING`, added each form as a test, and rescored both reports with the final pattern (field `award_rule_sentences_note` in each summary). m4-v3 went 23 -> 23, m4-v4 5 -> 0.
- **The test asked for the wrong citation in the panel.** The award citation is number 2, so the test now passes `award.number`.
- **Heading matched before load.** The panel's fallback heading equals the citation, so the case name test must await it.
- **File ownership.** Files written by the container are root-owned; I ran `chown 1000:1000` on the new reports and fixtures.
- **Leftover helper.** `scripts/_tmp_flags.py` was a one-off rescoring helper. The author can delete it; I do not delete files.

## 7. Not changed

- Retrieval and the award lane.
- The statute threshold; the award threshold stays 0.2 PROVISIONAL.
- Gold v1 and its results.
- Statute prompt text, rules 1 to 8.
- Reported M4 numbers stay m4-v2 on Qwen3-14B. m4-v4 has not been run on the gold set.

## 8. Next

- **A6:**
  - gold set v2 (award-expected items from the Q&A sources);
  - calibrate the award threshold (RDT-006 and annual leave show 0.2 lets in loosely related paragraphs) and recalibrate the statute threshold;
  - run m4-v4 on the HPC generator.
- **Decisions for the author / Dr Azam:**
  - award-only questions (constructive dismissal) are still declined by the statute gate;
  - privacy wording in the report (party names in the panel).
- The author's visual check of the award panel in the browser.
