# Devlog 2026-11-30: minimum wages corpus (Act 732, Act A1748, Minimum Wages Order 2024)

Plan: `docs/plans/2026-11-28-act-732-and-a1748.md`.

Author's decisions:
- approved 1, 2, 3, 6 and 7;
- decision 4: reuse the existing status mechanism, no new status;
- decision 5: a neutral verification date, no announced rate.

Constraints:
- minimal and backward-compatible;
- existing chunk ids, metadata and embeddings preserved;
- no new chunk fields or cross-reference fields, no prompt or frontend changes;
- gold v1 unchanged, gold v2 created.

## 1. Sources (verified before use)

| Document | File used | Check |
|---|---|---|
| Act 732 | `data/raw/Act 732 National Wages Consultative Council Act 2011 (reprint 2015).pdf`, downloaded from JTKSM | **Decision 1.** Compared with the 2011 original (`20110915_AKTA 732_BI_Act 732 BI.pdf`): the text is word for word the same; the only differences are page furniture and the filled-in commencement date "[1 December 2011]". The reprint's LIST OF AMENDMENTS and LIST OF SECTIONS AMENDED both say NIL. The reprint is used: official updated text, and the AGC reprint layout the parser already reads. |
| Act A1748 | `data/raw/A1748-BI- NATIONAL WAGES CONSULTATIVE COUNCIL (AMENDMENT) ACT 2025.pdf` | Commencement **1 August 2025**: the Minister's appointment, per the Human Resources Ministry statement (Bernama, The Star, Malay Mail, 1 Aug 2025). The P.U. (B) notification itself was not located; recorded in config. |
| Minimum Wages Order 2024, P.U. (A) 376 | `data/raw/PUA 376 Minimum Wages Order 2024.pdf`, downloaded from AGC (`lom.agc.gov.my/.../PUA 376.pdf`) | **Decision 2.** The author's `" Minimum wages 2024.pdf"` is **byte-identical** (same SHA-256) to `EDARAN-1.pdf`, the PIKM circular bundle, so it is not a gazette-only copy. The AGC file is the gazette alone (9 pages: cover, Malay pages 2 to 5, English pages 6 to 9, made 5 Dec 2024). Its English and Malay pages are text-identical to the bundle's. No amendment to P.U. (A) 376 found; no replacement order gazetted when checked. |

`EDARAN-1.pdf` and `" Minimum wages 2024.pdf"` are no longer used; the author can delete them, together with the two `:Zone.Identifier` files and the 2011 original (kept only as the comparison source).

## 2. What changed in code (small, opt-in per document)

| File | Change | Effect on existing documents |
|---|---|---|
| `src/ingestion/extract.py` | `wage_table_text(rows)` and `_lines_with_wage_tables(page)` behind the registry flag `wage_tables`. A rate table is read with PyMuPDF's `find_tables()`, cut to its 5 rows (on printed page 8 the finder runs on into para 5(2)), written as one line with the values exactly as printed, and placed by page position. | None (flag off) |
| `src/ingestion/extract.py` | Running headers are learnt from pages `body_start_page` onward (`furniture_from`). On P.U. (A) 376 the Malay pages had taught the finder that "(3)" at a page top is a header, so it removed the "(2)" that opens printed page 8. | None (existing documents use 0 or no `body_start_page`) |
| `src/ingestion/sections.py` | `"para."` label (chunk id `_p`, internal references "para. 3(3)"). The registry flag `split_subsections: false`: one chunk per paragraph. The end-matter stop also accepts "Made 2 December 2024" (the attestation) and a "LAWS OF MALAYSIA" heading up to 3 lines above the amendment list (Act 732 reprint). | None: no existing chunk contained either text |
| `src/ingestion/amendments.py` | When an amending chunk has no narrower target, the definition it names is also read from its first 300 characters: in A1748 s.2 the term "contract of service" wraps to the third line, so all 13 s.2 definitions were being superseded. The last section stops at a repeated "LAWS OF MALAYSIA" title block. | None: A1754 links unchanged |
| `src/ingestion/pipeline.py` | `apply_status_overrides(chunks, doc)`: the registry `status_overrides` sets the **existing** `status`, `amended_by` and `in_force_notes` fields. An override naming no chunk is an error. | None (no overrides elsewhere) |
| `config/config.yaml` | Three registry entries, after the existing ones. Nationwide `jurisdiction_label: Malaysia` (the IRA's), so the existing region lists already allow them everywhere. dense / hybrid thresholds recalibrated (Section 5). | |
| `src/retrieval/smoke.py` | 4 checks: the current rate in each region, Act 732 s.24(2) for "pay less if I agree". | |

**The expired RM1,500 rate (decision 4).** Para 4 is `superseded`, with `amended_by: [MWO2024_p5]` and the in-force note "Paragraph 4 has effect for the period from 1 February 2025 to 31 July 2025." (the Order's own para 1(3)). This reuses everything that already exists:
- the prompt header says "SUPERSEDED, amended by MWO2024_p5";
- rule 5 tells the model to state the rule from the newer source;
- expansion brings para 5 whenever para 4 is retrieved;
- `non_current_citations` flags an answer citing para 4 without para 5;
- the source panel shows the existing banner and a link to para 5.

Trade-off: the label and the frontend banner say "amended", while para 4 in fact lapsed and para 5 took over for the same employers. The in-force note carries the exact dates.

**Link to Act 732 s.23.** No new cross-reference field. The Order's `source_version` reads "as gazetted 4 December 2024 (P.U. (A) 376), made under section 23 of the National Wages Consultative Council Act 2011", shown on every Order source, and the registry has `parent` (as for the EA regulations).

**Verification note (decision 5).** `currency_caveat`: "Minimum Wages Order 2024 [P.U. (A) 376] as gazetted on 4 December 2024, last verified on 30 November 2026. Minimum wage rates are changed by new orders; check that no later order has been gazetted." It is shown in answer notes when the Order is cited. No announced rate.

## 3. Chunks

`python -m src.ingestion.pipeline`: 2,055 chunks (was 1,897), validation clean.

New chunks:
- Act 732: 150 (61 sections; 15 definitions).
- Order: 6 (one per paragraph).
- A1748: 2.

**All 1,897 existing chunks byte-identical and in the same order** (checked line by line against HEAD). The committed files keep their CRLF line endings, so the diff is only the 158 added lines plus the report and contents inventory.

Order chunks:
- para 3 holds the RM1,700 table between "(1) ... as follows:" and "(2)", with the employer conditions (five or more employees, MASCO);
- para 4 holds RM1,500 (superseded) with "less than five employees";
- para 5 holds RM1,700 with "less than five employees";
- printed pages 6 to 9 only;
- no Malay text, no circular, no attestation.

Statuses:
- A1748 supersedes only `NWCC2011_s2_def_contract_of_service`.
- Act 732 s.24(1) ("For the purpose of this section, “contract of service” includes ...") is a same-section definition chunk, by the existing parser rule.

## 4. Index

`python -m src.indexing.build`: index **`043b2e106d76`**, 3,198 rows (2,055 statute + 1,143 award).
- **3,040 vectors reused, 158 embedded** (19.7 s); existing embeddings untouched.
- The statute BM25 index was rebuilt.
- **Award BM25 preserved:** the build rewrote it with identical search results (77/77 gold questions, top 20). `bm25s` orders its vocabulary differently on each build, so the files differed. The pre-build files were copied back, so the award index is byte-identical to before.
- Index smoke 9/9; retrieval smoke 16/16 (12 + 4 new).

## 5. Retrieval regressions and recalibration

**Gold v1** (unchanged labels, `2026-11-30_retrieval_*_gold-v1`, compared with `2026-11-27_retrieval_records.jsonl`; 59 records differ):

| hybrid + rerank | 2026-11-27 | 2026-11-30 |
|---|---|---|
| hit@5 | 0.926 | 0.907 |
| MRR | 0.793 | 0.789 |
| recall final | 0.836 | 0.817 |
| AUC | 0.918 | 0.802 |
| 5-fold out of scope declined / in scope wrongly declined | 60% / 11% | 55% / 11% |

- **One real regression: SBH-078** ("What is the punishment if an employer is late in paying wages?", Sabah).
  - Act 732 s.43 (the offence of not paying the minimum wage, nationwide) now ranks first and pushes the expected Sabah s.130J from 5th to 6th.
  - The gate still passes (0.603 to 0.895).
  - A near-miss topic, not a pipeline fault; reported, not tuned.
- **The other changes are expected:** the 6 minimum-wage items are out of scope under v1 labels but now retrieve the right law with high scores (for example SWK-092 0.059 to 0.979, SWK-088 0.001 to 0.938). That lowers v1's AUC and out-of-scope rate.
- Other changed top-5 lists are mostly out-of-scope items gaining a near-miss Act 732 chunk with gate scores still near 0.0003, or in-scope items gaining an extra chunk without losing their hit (JPPM-002, JTKSM-71, JTKSM-74).
- dense and hybrid: hit@5 unchanged.

**Gold v2** (`data/eval/gold_set_v2.jsonl`, decision 6):
- v1 with SWK-086, 088, 089, 091, 092 and 093 relabelled in scope, with expected provisions; the reference answers are the source FAQ's.
- SWK-089 is corrected (`check: corrected`): the FAQ excluded apprentices, but since 1 August 2025 A1748 points the definition at the EA, Sabah and Sarawak "contract of service", and all three include an apprenticeship contract (checked in the corpus).
- 60 in scope, 14 out of scope, 3 external.

| hybrid + rerank on gold v2 | |
|---|---|
| hit@5 / MRR / recall final | 0.900 / 0.766 / 0.794 |
| AUC | 0.949 |
| Threshold by the fixed rule (10% budget) | **0.0325, unchanged** |
| 5-fold out of scope declined / in scope wrongly declined | **71% / 10%** |
| Fold thresholds | 0.0325, 0.027, 0.0286, 0.0325, 0.0286 |
| Misses at 5 | JTKSM-07, JTKSM-45, RDT-006, SBH-043, SBH-078, SWK-089 |

dense and hybrid recalibrate to 0.5598 (was 0.5555), updated in config; their 5-fold: 64% / 12%.

SWK-089 ("Who is eligible?") is a miss in every mode: the top 5 holds s.43, s.24(4), the "minimum wages" definition and the rate paragraphs, not the "employee" definition or para 2.

## 6. Tests

Backend: **658 pass** (was 642; 15 new in `tests/unit/test_minimum_wages_corpus.py`; 3 inventory tests updated for the new documents).

New tests:
- **table extraction:** exact printed values; the table stops before 5(2); each table inside its paragraph between (1) and (2); every subparagraph marker kept.
- **page selection:** no Malay, PIKM or attestation text; printed pages 6 to 9; para 3 on 6 to 7.
- **temporal applicability:** para 4 superseded by para 5 with the dated note; the prompt header says SUPERSEDED with para 5 named; expansion brings para 5; citing para 4 alone is a non-current citation.
- **citation accuracy:** "Minimum Wages Order 2024, para. 3"; "National Wages Consultative Council Act 2011, s. 24(2)"; the A1748 link to the one definition only; jurisdiction "Malaysia"; all 61 sections; no end matter in any provision.
- **unit tests:** the table renderer and status overrides.

Live checks:
- Index smoke 9/9, retrieval smoke 16/16.
- API smoke 7/7 on a rerun. The first run failed "same question via /api/ask/stream", because two DeepSeek calls cited different sets: the known non-determinism, not this change.

## 7. Not done (by the author's constraints)

- No new chunk fields (`effective_from` etc.).
- No prompt version change.
- No frontend change.
- No `made_under` field.
- The answer-level gold run on the new corpus is not run yet: one run after the s.2 definition decision.
- Gold v2 does not yet hold award items (gold v2 plan, `2026-11-27-gold-set-v2.md`).

## 8. Audit and answer baseline (same day, before any further change)

**Chunk audit.** All 6 Order chunks and `A1748_s2` / `NWCC2011_s2_def_contract_of_service` were printed in full for the author's reading.
- The content matches the gazette text.
- Para 5(3) reads "apply to employee employed": as printed, not a parse error.
- The A1748 link is one chunk to one definition. The superseded definition still says "does not include an apprenticeship contract", which is exactly what A1748 replaced.

**Open data issue (pre-existing, not fixed: no metadata change allowed).** `cross_references_external` lists any other statute a provision names, including statutes GetRight holds.
- Existing chunks have 15 such entries (the IRA or the EA named from another statute).
- New chunks have 9 (`MWO2024_p2` names the EA; `A1748_s2` names Act 732 and the EA).
- EA s.60K(4)'s reference to Act 732 has also become stale, since Act 732 is now held.
- `answer.py` turns this field into "Part of this depends on X, which GetRight does not hold". That is wrong for a held statute: correct the wording or filter by the registry later.

**Gold v2 answer baseline**: `data/eval/runs/2026-11-30_answers_deepseek_m4-v4_gold-v2.jsonl`, index `043b2e106d76`, DeepSeek `deepseek-flash`, prompt m4-v4, award lane on. Summary: `..._gold-v2_summary.json`. Both runs are scored on gold v2 labels:

| | 2026-11-26 run (old corpus, before the Sarawak fix) | 2026-11-30 run (new corpus) |
|---|---|---|
| In scope answered | 43/60 | **49/60** |
| Out of scope not answered | 12/14 | **13/14** |
| Answered in scope citing an expected provision | 42/43 | 48/49 |
| Non-current law cited | 4 | 3 |
| Section names in prose / region leaks / invalid markers / uncited | 1 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

- The minimum-wage items: SWK-086, 088, 091, 092 and 093 answered from Act 732 and the Order. SWK-089 ("Who is eligible?") is declined by the gate (0.027 < 0.0325).
- Changes caused by the corpus: those 5 now answered, and SBH-078 (Section 9).
- Changes not caused by the corpus:
  - SWK-033: its context changed with the 2026-11-27 Sarawak fix, and it now correctly says the sources set no general overtime limit.
  - JTKSM-05, RDT-006 and JPPM-013: identical context, so DeepSeek non-determinism.
- The before run also predates the Sarawak fix, so this is a before/after for both changes. The 2026-11-30 run is the baseline for the next change.

**Targeted answer checks** (`data/eval/runs/2026-11-30_minimum_wage_answer_checks.json`, real Engine, 8 questions):

| Check | Result |
|---|---|
| Amount | RM1,700 a month, citing paras 5 and 3 |
| Employer applicability | 3-worker employer: RM1,700 under para 5, the MASCO exception named |
| Hourly rate | RM8.72 |
| Daily rate | 5 days: RM78.46 |
| Expired RM1,500 | Para 4 was in the context in 6 of 8 answers (labelled superseded) and was **never stated as the current rate**. Asked directly ("Is the minimum wage RM1,500 for small businesses?"), the answer was "No. The RM1,500 figure is from a superseded provision ... RM1,700 from 1 August 2025", citing paras 4 and 5. In real answers, not only in evaluation, the superseded mechanism works. |
| Apprentices | **Incomplete:** answered from the EA definitions of apprentice ("not expressly excluded"); A1748 and the Act 732 definition were not retrieved, so the 2025 change is not mentioned. Retrieval limit, not a parsing fault. |
| Domestic worker ("my maid", Sarawak) | **Declined by the gate:** para 2 says "domestic servant"; the informal wording scored too low. |
| Agree to lower pay | No: s.24(2) substitution, s.24(4), s.43, s.44 |

Wording side effect of reusing "superseded": some answers say "the amended rate applies from 1 August 2025" for para 5. Correct in substance; "amended" is the label's word.

## 9. Recorded regression: SBH-078 (no fix, by design)

"What is the punishment if an employer is late in paying wages?" (Sabah). Expected: Sabah s.130J.
- Before: s.130J ranked 5th.
- After: Act 732 s.43 (the offence of not paying the minimum wage, nationwide) ranks 1st and pushes s.130J to 6th.
- The gate passes (0.603 to 0.895), but the context no longer holds s.130J, so DeepSeek answers INSUFFICIENT_CONTEXT (answered on 2026-11-26).
- Cause: a semantically close nationwide penalty provision now competes with the territorial one.
- Not fixed: no hardcoded rule or retrieval change for one question (author's instruction).
- Candidates for later, measured on the whole gold set: a larger `top_k_final`, or the reranker input. Report it as a known regression of adding statutes.

## 10. API stream check: LLM non-determinism, not a bug

The API smoke's "same question via /api/ask/stream" failed once (2026-11-30). The stream answer cited `A1754_s24` and `SWK76_s84_1`; `/api/ask` cited `A1754_s24`.
- Probe: 3 more pairs of `/api/ask` and `/api/ask/stream` on the same question.
  - `context_chunk_ids` identical in all pairs;
  - the gate event and the event order correct;
  - citations identical in 3 of 3.
- The smoke rerun passed 7/7.
- So: the deterministic part (retrieval, events) is stable, and only the model's choice of citations varies. A genuine failure would show different context, a wrong event order or an error event.
- Possible later change (not made): compare `context_chunk_ids` in that check, and report citation agreement separately.

## 11. Exact configuration of the gold v2 answer baseline

The config was last saved 21:50; retrieval ran at 22:00 and answers at 22:13, all on 2026-11-30.

- **Retrieval:**
  - file `data/eval/runs/2026-11-30_retrieval_gold-v2.jsonl`, index `043b2e106d76`, mode `hybrid_rerank`, gate on, threshold 0.0325;
  - top_k_dense / top_k_sparse 20 / 20, rerank_pool 20, top_k_final 5, max_chunks 12, reverse_amendment_cap 3, `context_min_ratio` off;
  - 58 of 77 questions pass the gate.
- **Award lane ON:** enabled, top_k_dense / top_k_sparse 20 / 20, rerank_pool 10, max_awards 2, threshold 0.2 (PROVISIONAL). 6 of 77 questions had award paragraphs in their context; 4 answers cited an award.
- **Generation:** DeepSeek `deepseek-flash`, prompt `m4-v4`, temperature 0, seed 0, max_tokens 1024, retries 3, timeout 120 s; 58 model calls.
- **This run is the baseline** for the next change. DeepSeek varies between runs (2026-11-27 repeat: status 76/77 the same), so compare status changes, not wording.

**Order chunks checked against the PDF, independently of the parser** (all amounts and words of the English pages):
- All 18 RM amounts in the six chunks appear in the PDF.
- Para 4's table: monthly RM1,500; daily RM57.69 / RM69.23 / RM86.54 for 6 / 5 / 4 days; hourly RM7.21. These match the PDF table cells on printed page 7.
- Para 4(2): RM1,500.00. Para 5(2): RM1,700.00, as printed on page 8.
- The only PDF words in no chunk are expected: the paragraph titles (in `section_title`), the preamble "IN exercise of the powers conferred by section 23 ..." (recorded in `source_version`), the attestation, and the Order's own title.

## 12. For later investigation: the three non-current citations (gold v2 baseline)

`checks.non_current_citations` is non-empty for 3 answers. In each, the answer cites the provision **to say it is not current law**:

| Item | Non-current chunk cited | Status | What the answer says |
|---|---|---|---|
| JTKSM-10 (did repealing s.44A end maternity protection for all?) | `EA1955_s44A` | deleted by Act A1651 | "The deleted provision is not current law [1]" |
| SBH-027 (deductions for uniforms or rent, Sabah) | `SBH67_s121AG_1`, `SBH67_s121AG_2` | not yet in force | "marked not yet in force, so it is not the current rule [3][4]" |
| SWK-184 (rent for housing and facilities, Sarawak) | `A1754_s52_122J` | not yet in force (Part IVa) | "the provision ... is not yet in force [1]" |

The check counts any citation of a deleted, not-yet-in-force or unaccompanied superseded chunk, including a correct statement that it is not the law. These three look like false positives of the check, not wrong answers; this needs reading by the author.

Possible later refinement, not made: count only sentences that cite such a chunk without "not in force", "deleted", "not current" wording. That is the same approach as `award_rule_sentences`.

## 13. Fix: no "does not hold" warning for statutes the corpus holds

`cross_references_external` lists every other statute a provision names, held or not. `answer.py` turned it into "Part of this depends on X, which GetRight does not hold". In the gold v2 baseline that note was wrong for 2 answers: SWK-091 (the Employment Act 1955) and SWK-092 (the Industrial Relations Act 1967).

**Fix** (`src/generation/answer.py`, no chunk metadata, index or embedding change):
- `Answerer` reads the registry and drops a reference that **exactly** matches a held document's `short_name`, optionally followed by its own "[act_number]". Case and spacing are ignored.
- No substring matching: "Employment (Amendment) Act 2022" and "Employment Act 1955 [Act 999]" stay flagged.

**Test:** `test_external_dependencies_leave_out_statutes_the_corpus_holds` (held with and without act number, a lookalike name, a wrong act number, genuinely missing statutes).

**Recomputed on the baseline answers' citations:**
- SWK-091 now flags only "Minimum Wages Order 2022" (not held);
- SWK-092 flags nothing;
- JTKSM-37, SWK-124 and SWK-152 are unchanged (National Service Acts, Health Act, Dental Act, none held).

Answer text, citations and baseline counts are unaffected. Backend 659 tests.
