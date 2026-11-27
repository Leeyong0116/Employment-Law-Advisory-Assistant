# Devlog 2026-11-27: Sarawak superseded fix, DeepSeek repeat run, plans for s.2 definitions and gold v2

The author's list for today:
1. save;
2. plan the JTKSM-16 fix for review;
3. repeat run;
5. fix the Sarawak marking;
6. write gold v2;
7. RAGAS later.

## 1. Saved

Commit `315be08` (pushed to `m6-frontend`): the DeepSeek decision, the gold v1 DeepSeek m4-v4 run, `scripts/answer_run_summary.py`.

## 2. Plan for JTKSM-16 (s.2 definitions)

`docs/plans/2026-11-27-s2-definition-expansion.md`, waiting for the author's review.

Simulated on the 2026-11-26 gold retrieval: adding every rare s.2 term found in a retrieved chunk would change the context of 43 answered items, mostly with noise ("medical officer", "Peninsular Malaysia"). Only 2 items (JTKSM-16, SBH-043) gain an expected definition. The plan therefore scores candidate definitions with the reranker and keeps at most 2, added after all existing expansions.

## 3. DeepSeek repeat run (same retrieval, same prompt, temperature 0, seed 0)

`data/eval/runs/2026-11-27_answers_deepseek_m4-v4_repeat.jsonl`, compared with the 2026-11-26 run (`python -m scripts.answer_run_summary <first> <repeat>`; the script now lists status changes, 5 tests).

| | Run 1 (2026-11-26) | Run 2 (2026-11-27) |
|---|---|---|
| In scope answered | 43/54 | 44/54 |
| Out of scope not answered | 18/20 | 18/20 |
| Expected provision cited | 42/43 | 43/44 |
| Non-current law cited | 4 | 3 |
| Section names in the prose | 1 | 2 |
| Region leaks / invalid markers / uncited | 0 / 0 / 0 | 0 / 0 / 0 |

Repeatability:
- **Status:** 76/77 the same. JTKSM-05 went from insufficient context to answered.
- **Text:** of the 45 items answered in both runs, **0** have identical answer text.
- **Citations:** 33/45 cite the same set of provisions; 23/45 the same list in the same order.

Conclusion for the report: DeepSeek is not deterministic at temperature 0 / seed 0. The decision to answer or decline is stable (1 change in 77); the wording always differs; the cited provisions differ in about a quarter of answers. Answer-level results should be reported as one run with this repeat figure, or as the mean of several runs. Retrieval stays fully deterministic.

Earlier sign of the same thing: RDT-006 was answered in the 2026-11-24 demo and declined on 2026-11-26. It was declined in both gold runs.

## 5. Sarawak superseded marking: fixed

Investigation note `docs/investigations/2026-11-24_sarawak-superseded-chunks.md` (now marked fixed).

**Cause (confirmed).** `_split` only splits A1754 sections longer than 450 words. A short section such as A1754 s.24 is one chunk. `link()` read only its first line ("Section 84 of the Ordinance is amended—"), found no subsection, and linked every chunk of s.84.

**Fix** (`src/ingestion/amendments.py`, TDD):
- `named_targets(text)` reads the subsections the instructions name:
  - "in subsection (1)" and "by substituting for subsection (2)" count as a change;
  - "by deleting subsection (3)" counts as a deletion;
  - "in paragraph (2)(b)" and "for paragraph 8a(2)(b)" count as subsection (2).
- Quoted text is removed first: it is the new wording, so A1754 s.24(c)(i)'s quoted "subsection (1)" is not a target.
- `only_inserts(text)`: an amendment that only adds a provision ("by inserting after subsection (2) the following subsection") or only changes a marginal note changes no existing text, so it links nothing. Inserting words into existing text ("by inserting after the words “under section 8a” the words ...", A1754 s.56) is a change.
- In `link()`, for an `amend` chunk with no narrower target:
  - link only the named subsections;
  - named deletions become `deleted` with `deleted_by: "Act A1754"`;
  - if a named subsection is not in the section, keep the whole section and record it in the new `fallback_whole_section` report field (empty on the real corpus).
- Substituted or deleted whole sections are unchanged.

Tests: 9 unit tests on real A1754 wording and link behaviour, and 6 corpus tests.
- s.84: only (1), (2), (7), (11) superseded, s.84(5) in force.
- s.105: only (1) and (10) superseded.
- s.7(2) and s.3(3) deleted.
- s.127 superseded (words inserted into its text).
- s.74C, s.119A and s.101 in force: new subsections, or a marginal note only.

One mistake found while checking: the first version read A1754 s.56's word insertion as "inserting only" and freed s.127. Fixed with its own test.

**Effect on the corpus** (`python -m src.ingestion.pipeline`, validation clean):
- Superseded Cap. 76 chunks 138 -> 74.
- 61 back to in force.
- 3 now deleted: s.3(3), s.7(2), s.60(2). Deleted by A1754: 29 -> 32.
- 17 A1754 chunks have shorter `amends` lists.
- No `content` changed.
- 16 sections changed, each checked against the A1754 instruction text.

**Index:** `f31a260399bd` (was `cdc071fb7d34`). All 3,040 vectors reused, 0 embedded; index smoke 9/9, retrieval smoke 12/12.

**Gold v1 retrieval** (`python -m src.evaluation.retrieval_eval`, compared with `2026-11-24_retrieval_records_after-a3-lane-on.jsonl`):
- Ranked lists, gate scores and abstentions identical in all 231 records.
- Only `final` (the context after expansion) differs, in 21 records, all Sarawak. Unrelated amending chunks are no longer pulled in (for example SWK-155 loses A1754 s.24, SWK-184 loses three s.130O chunks).
- hit@5, MRR and recall unchanged.
- Context precision (RAGAS id precision): hybrid_rerank 0.210 -> 0.216; Sarawak 0.177 -> 0.201.

Backend tests 617 -> 640.

**Line endings.** The committed `data/processed/` files have CRLF line endings (written on Windows). The pipeline on Linux writes LF, which made git show every line as changed. The two changed files were converted back to CRLF, and the byte-identical `toc_inventory.jsonl` was restored from git, so the commit shows only real changes (166 lines in `chunks.jsonl`, 5 in the report).

Still to do after this fix:
- The answer runs (gold v1 DeepSeek) used the old context. Re-run the Sarawak items, or the whole set, when the s.2 definition change is also in, so one re-run covers both.
- Not changed by this fix: the citation label issue for EA s.37(1); the empty `cross_references_external` on empowering sections.

## 6. Gold set v2: plan, not written

`docs/plans/2026-11-27-gold-set-v2.md`. The official FAQ candidates hold 41 unused dismissal and termination questions, but none on constructive dismissal, domestic inquiry, poor performance or burden of proof, the topics the 19 awards cover best. They give about 14 usable items, mostly statute-only: too few award-expected items to calibrate the award threshold. The plan proposes adding forum and HR Q&A sources (verbatim, with URL and access date) and labelling award paragraphs by keyword search and reading, not by the award lane, to avoid circularity. Four decisions for the author (plan Section 5).

## Files

- New: `docs/plans/2026-11-27-s2-definition-expansion.md`, `docs/plans/2026-11-27-gold-set-v2.md`, this devlog.
- Runs: `data/eval/runs/2026-11-27_answers_deepseek_m4-v4_repeat.jsonl` (+ `_summary.json`), `2026-11-27_retrieval_records.jsonl`, `2026-11-27_retrieval_report.json`, `2026-11-26_answers_deepseek_m4-v4_summary.json` (updated).
- Changed: `src/ingestion/amendments.py`, `tests/unit/test_amendments.py`, `scripts/answer_run_summary.py`, `tests/unit/test_answer_run_summary.py`, `data/processed/chunks.jsonl`, `data/processed/ingestion_report.json`, CLAUDE.md, the investigation note.
