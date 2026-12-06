# 2026-12-06: Experiment D, stage 1 (end-to-end run 1), unseen set draft, judge trial J0

Plan: `docs/plans/2026-12-06-experiment-d-end-to-end.md` (revision 2, approved with the author's conditions). Run folder: `data/eval/runs/2026-12-06_end_to_end/`. Read-only: no production file, prompt, index, embedding or database change; nothing committed.

## What was run

- **Frozen checks:** P1, R1 and R1-restart before run 1, F before the follow-ups: all OK (`config_snapshot.json`).
- **R1:** 189 items (gold v2 77, fresh set 60, noisy set 40, regression 12) through the unchanged `Engine.ask`, 4 workers. 189/189, no errors, 337 DeepSeek calls.
- **Follow-up regression:** 3 cases x 5: **15/15** pass.
- **Run 2:** run later the same day after the author's approval (no DeepSeek cap); see "Run 2" below.

## DeepSeek spend (guard prices every call at peak)

| Part | USD at peak | Note |
|---|---:|---|
| R1 first attempt, stopped by the guard after 3 items | 0.0199 | projection from 3 items; records kept as `aborted_guard_*` |
| R1 | 0.5466 | 0.2733 at the time-of-call (off-peak) rate |
| Follow-ups, first attempt (crashed) | 0.0021 | estimated: 5 resolver calls x the most expensive run-1 resolver call; usage not captured |
| Follow-ups | 0.0048 | |
| **Total** | **0.5734** | of the USD 1.30 hard maximum |

The follow-up crash: the evaluation-only stage wrapper expected per-item thread state that only the main run sets. Fixed in `run_e2e.py` (skip stage capture when it is absent); no production code involved.

## R1 results (all three sets were seen before: no generalisation claim)

| | gold v2 | fresh v1 | noisy v1 |
|---|---|---|---|
| In scope answered | 55/60 | 33/40 | 28/30 |
| In scope not answered (where) | 4 model, 1 gate | 3 model, 4 gate | 1 model, 1 clarify |
| Out of scope answered | 3/17 (SWK-033, JPPM-013, SWK-069) | 1/20 (RO-14) | 1/10 (NOISY-SWK-069) |
| hit@5 / MRR / recall@5 | 0.900 / 0.766 / 0.769 | 0.650 / 0.463 / 0.558 | 0.900 / 0.783 / 0.839 |
| ID context recall / precision | 0.794 / 0.207 | 0.592 / 0.200 | 0.839 / 0.216 |
| Expected provision cited | 53/55 | 26/33 | 25/28 |
| Invalid markers / region leaks / truncated | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Uncited sentences per answer | 0.97 | 2.65 | 1.45 |
| Median words | 164 | 239 | 185 |
| Median cost per answered item (peak) | USD 0.0031 | 0.0048 | 0.0024 |

- **Regression cases:** 11/12. REG-12 (GH-IS-09, last pay date) answered without EA s.20: the recorded known limitation.
- **Latency:** with 4 parallel workers on one GPU; the first items include model loading (retrieve P95 up to 105 s). Not single-user latency. Gold v2 median total 11.0 s, answer stage median 6.0 s.
- Gold v2 hit@5 0.900 equals the recorded value for index `043b2e106d76`.

## Material-defect scan (code, then read by hand)

- Region leaks, invalid markers, citations outside the context: **none**.
- Numbers not in the context (18 items flagged): all read. Arithmetic on stated values (46.25 days, 9.5 h, 13 h), numbers from the question, "1.5" for "one and a half", and two from notes the check did not include (EA s.1(2) Labuan note "1 November 2000"; EA s.37 note "previously sixty"). **No wrong number found.** Checker limit: it does not read `in_force_notes`.
- **Candidate defect, NOISY-JTKSM-74:** last sentence "Nothing in the sources requires a contract of service to be in writing." EA s.10(1) requires it for contracts over one month, but only s.10(2) was retrieved. The sentence reads as law and is wrong in law (a missing source stated as missing law, against prompt rule 10).
  - *Correction (2026-12-06):* "contracts over one month" is too broad. EA s.10(1) covers a contract for a specified period of time exceeding one month, or for a specified piece of work that may take more than one month. The verdict stands for those contracts.
- **Out of scope answered (5):**
  - JPPM-013: answers with Sabah / Sarawak entertainment-licence appeals, off target (as in Experiment C);
  - SWK-069 / NOISY-SWK-069 ("how to file a complaint", Sarawak): answers with IRA s.8 and s.56 routes, off target for a Labour Department complaint;
  - SWK-033 (overtime limit, rules not held): says the sources set no general limit and does not say the limit is in rules GetRight does not hold;
  - RO-14 (why no Deepavali holiday): explains the holiday list and says no reason is given; acceptable in content.

## Watch cases

- **SWK-106:** answered; keeps the sole-proprietor condition (s.9d(3)). Pass.
- **JTKSM-68:** answered this time (declined before); says the provisions cover employees, not job applicants, matching the reference.
- **JPPM-013:** out of scope, answered off target (see above).
- **SBH-078:** INSUFFICIENT_CONTEXT, unchanged (Sabah s.130J not in the top 5).

## J0, GPT-6.2 Sol judge trial: stopped at the first call

- Items: JPPM-005 (5 context chunks), RDT-006 (6), SWK-165 (9).
- RAGAS 0.4.3 sent `temperature 0.01, top_p 0.1, max_tokens 8192`. Its reasoning-model mapping (which would send `max_completion_tokens`, temperature 1.0, no top_p) was **not applied** on this path.
- OpenAI returned 400: "Unsupported parameter: 'max_tokens' ... Use 'max_completion_tokens'". Instructor tried 3 times; all rejected.
- Temperature compatibility: **not determined**, since the request failed on `max_tokens` first. Experiment C found GPT-6.2 Sol needs temperature omitted.
- Cost USD 0.00 (rejected requests are not billed); OpenAI cumulative still USD 0.3531.
- Per the plan: stopped. No wrapper and no other settings without the author's approval.

## Unseen set (U1 to U4): draft for the author

- `data/eval/unseen_v1_draft.jsonl` (30) and `data/eval/unseen_v1_review.md`. GetRight was not run on any of them.
- Built by `build_unseen.py` (40 candidates, overlap check, fixed selection) and `label_unseen.py` (labels from the provision text).
- 22 in scope (16 forum Peninsular, 3 Sabah FAQ, 3 Sarawak FAQ), 5 out of scope, 3 external (EPF).
- The FAQ rule was revised once **before labelling** (the first rule gave the same termination questions in both regions).
- No Sabah / Sarawak forum question exists in the pool: flagged.

## Files the author may delete (test copies made while checking the evaluator)

- `data/eval/runs/2026-12-06_end_to_end/records_runtest.jsonl`
- `data/eval/runs/2026-12-06_end_to_end/eval_runtest.json`
- `data/eval/runs/2026-12-06_end_to_end/watch_runtest.md`

## Run 2 (author's approval 2026-12-06, no DeepSeek cap)

- **Setup:** the runner's USD 1.30 guard was lifted (`HARD_MAX = inf`, comment in `run_e2e.py`); HTTP 402 / 401 still stop the run. Nothing else changed: same items, workers, engine and evaluator. DeepSeek balance before: CNY 15.29 + USD 0.10.
- **Frozen checks:** R2 before and R2-after after the run: both OK.
- **Run:** 189/189, no errors, 337 calls, USD 0.532 at peak (0.266 at the time-of-call rate). Experiment D DeepSeek total **USD 1.105** at peak.
- **Files:** `records_run2.jsonl`, `run2.log`, `eval_run2.json`, `watch_run2.md`, `compare_run1_run2.json` (`compare_runs.py`).

### Run 1 vs run 2

| | gold v2 R1 / R2 | fresh v1 R1 / R2 | noisy v1 R1 / R2 |
|---|---|---|---|
| In scope answered | 55/60 / 55/60 | 33/40 / 31/40 | 28/30 / 28/30 |
| Out of scope answered | 3 / 2 (SWK-033 declined in R2) | 1 / 1 (RO-14) | 1 / 1 (NOISY-SWK-069) |
| hit@5 | 0.900 / 0.900 | 0.650 / 0.650 | 0.900 / 0.900 |
| MRR / recall@5 | 0.766, 0.769 / same | 0.463, 0.558 / 0.488, 0.546 | 0.783, 0.839 / same |
| Expected provision cited | 53/55 / 53/55 | 26/33 / 25/31 | 25/28 / 25/28 |
| Invalid markers / leaks / truncated | 0 / 0 / 0 both | 0 / 0 / 0 both | 0 / 0 / 0 both |
| Uncited per answer | 0.97 / 1.18 | 2.65 / 2.22 | 1.45 / 0.86 |
| Median words | 164 / 177 | 239 / 224 | 185 / 180 |
| Median total latency (P95), s | 11.0 (105) / 8.2 (28) | 20.6 (44) / 7.7 (29) | 12.6 (89) / 8.2 (31) |

Repeatability over all 189 items:
- **Outcome (answered / declined / clarify) the same: 184/189.** Flips:
  - JTKSM-16: insufficient_context to answered;
  - JTKSM-68: answered to insufficient_context;
  - SWK-033 (out of scope): answered to insufficient_context;
  - FR-10 and FR-32: answered to insufficient_context.
- **Resolver output the same: 157/189** (fresh set 36/60, gold 76/77, noisy 35/40). The resolver (thinking off, temperature 0) is not deterministic.
- **Retrieval is deterministic for a given query:** top 5 differs with the same searched text in 0/189 items. All top-5 changes (20/189) follow a different rewrite.
- **Cited set the same: 73/125** items answered in both runs.
- **Answer text the same: 0/125** (as recorded for DeepSeek before).
- **Regression cases:** 11/12 in both runs (REG-12 / GH-IS-09, known).
- **Latency:** both runs used 4 parallel workers. Run 1's P95 includes the first items' model loading under contention, so the run 2 figures are the better estimate; neither is single-user latency.

### Known defects and watch cases in run 2

- **NOISY-JTKSM-74:** answered; the wrong sentence ("nothing in the sources requires a contract to be in writing") is **not** repeated. The run 1 defect is intermittent, not systematic.
- **JPPM-013, SWK-069, NOISY-SWK-069:** answered off target again, same citations (JPPM-013) or nearly so; systematic.
- **SWK-033:** declined in run 2 (answered in run 1).
- **RO-14:** answered again, same content.
- **SWK-106:** answered, sole-proprietor condition kept, same citations.
- **JTKSM-68:** declined in run 2 (answered in run 1): unstable.
- **SBH-078:** declined in both.
- **New candidate defect, JTKSM-35 (run 2 only):** the answer uses sub-paragraph markers `[7(b)]`, `[2(a)]`, `[2(b)]`, `[2(c)]`. Production parses only `[n]`, so these sources are dropped from the citation list (only [1] to [3] remain), and the text shows citation-like markers that link to nothing. The claims are supported by the context (EA s.60I(1)(b) and s.60A(3)), and the uncited count rises to 7, but the `invalid_markers` check does not catch this form. 1/189 answers, run 2 only. Not fixed (evaluation only).
- **Numbers not in the context:** all run 2 flags read. They are arithmetic (13 h 15 min, 7.5 divisor), dates from the question, and note text ("sixty"). No wrong number.

## Why generation and query rewriting vary (investigation 2026-12-06, read-only, no API spend)

Evidence: `records_run1.jsonl` vs `records_run2.jsonl`, `config/config.yaml`, `src/generation/llm.py`, and the DeepSeek API docs, read 2026-12-06:
- https://api-docs.deepseek.com/guides/thinking_mode
- https://api-docs.deepseek.com/api/create-chat-completion

**Generation (thinking on): the configured `temperature: 0` and `seed: 0` do nothing.**
- What DeepSeek's documentation says:
  - "Thinking mode does not support the `temperature` ... parameters ... setting these parameters will not trigger an error but will also have no effect."
  - For `deepseek-flash` in thinking mode, `top_p` defaults to 1.0 and values below 0.95 are treated as 0.95.
  - `seed` is not among the documented request parameters.
- So every answer is sampled, not greedy. The config comment "Reproducible runs (temperature 0, seed 0)" is not true for DeepSeek with thinking on. It was true for Qwen on vLLM.
- What the two runs show:
  - With an identical rewrite and an identical context, 3 of the 5 outcome flips still happened: JTKSM-16, JTKSM-68 and SWK-033. All three are borderline contexts (gate scores 0.10 to 0.28).
  - The cited set differs in 41 of the 113 answers whose context was identical.
  - The thinking length differs by a median of 517 reasoning tokens per item.
- The run-specific defects come from this sampling:
  - NOISY-JTKSM-74: the wrong "written contract" sentence appears in run 1 only.
  - JTKSM-35: the `[7(b)]` markers appear in run 2 only.

**Query rewriting (thinking off): temperature 0 is applied, but the output is still not guaranteed identical.**
- In non-thinking mode, temperature 0 does take effect: the resolver calls had 0 reasoning tokens in all 188.
- But DeepSeek supports no `seed` and promises no reproducibility. A hosted model batches requests on shared GPUs, so tiny numerical differences can change one near-tie token. Everything after that token then differs. This is the usual cause; it is inferred, not documented by DeepSeek.
- The data fit this:
  - variation grows with length: 8/102 (under 100 characters), 11/57 (100 to 250), 13/30 (over 250);
  - 30 of 33 differences are reworded REWRITEs with the same facts (for example "2 months' early release" vs "a 2-month early release");
  - 3 are KEEP/REWRITE swaps on near-identical text.
- Retrieval is deterministic: the same rewrite always gave the same top 5 (0/189 exceptions). Retrieval changed only through a different rewrite (FR-10, FR-32).

**Not randomness (the same in both runs):**
- JPPM-013, SWK-069 and NOISY-SWK-069 are answered off target in both runs.
- Cause: the 0.01 gate lets weakly related contexts through (JPPM-013 gate score 0.22), and the deployed m4-v6-layout prompt leans towards answering rather than INSUFFICIENT_CONTEXT. That tendency was recorded on 2026-12-02.

**JTKSM-35 `[7(b)]` markers:**
- Context chunks such as EA s.60I(1) and s.60A(3) contain lettered paragraphs (a), (b).
- The prompt shows markers only as "[1] or [2][3]" and does not forbid pinpointing a paragraph.
- The marker pattern in `src/generation/citations.py` (`MARKER`) reads digits only. So `[7(b)]` is neither parsed nor flagged as invalid, and those sources drop out of the citation list.

**For the report:**
- answers are sampled at DeepSeek's default because thinking mode ignores temperature;
- repeatability is measured (outcome 184/189), not assumed;
- the "reproducible" config comment does not hold for this provider.

No fix made (evaluation only).

## Unseen set review pass (2026-12-06, before any run)

The existing draft was reused and revised, not rebuilt from new sources. GetRight was not run.
- **Duplicates:** every pair with an existing item that expects the same provision was read by hand. Two candidates asked the same question as an existing item: LY-4938707 ~ FR-13 and LY-5452678 ~ FR-34. Both were excluded (`NEAR_DUPLICATE` in `build_unseen.py`); the same rule then picked LY-1247270 (deduction for lateness) and LY-2479342 (pregnancy disclosure and protection).
- **Overlap check fixed:** it also compares against the 12 regression questions (max 0.17), and it now excludes the draft itself.
- **Labels:**
  - LY-5151202 and LY-5457342 are now `external` (they depend on the Contracts Act and the Medical Act); 3 are out of scope and 5 external.
  - FAQ items now carry their source URL.
  - The UN-05 reference now includes the s.14(2) proviso.
- **Legal review table added to `unseen_v1_review.md`:** Claude's check of every claim against the chunk text. UN-26 (Chapter XIA, night work) was also checked in the Sarawak PDF. This is not an independent legal review.
- **New file:** the Lowyat first posts are saved in `runs/2026-12-06_end_to_end/lowyat_first_posts.json`, rebuilt from `unseen_candidates.jsonl`, because the scratchpad copy was gone.
- **Composition:**
  - Peninsular 24, Sabah 3, Sarawak 3.
  - In scope 22 (wages 6, leave 6, hours 5, termination 3, dismissal 2), out of scope 3, external 5.
  - Not frozen; waiting for the author.

## J0 retry (author's approval 2026-12-06)

- **What changed:** `judge_trial.py retry` adds an evaluation-only rewrite of each RAGAS request:
  - `max_tokens` becomes `max_completion_tokens` (8192);
  - `temperature` and `top_p` are dropped;
  - `reasoning_effort` is set to "low".
  - Same 3 items, same metrics. Output `judge_trial_retry.json`; the failed `judge_trial.json` is kept.
- **Result:** 38 calls, 0 rejected, USD 0.1381 (per question 0.038 / 0.050 / 0.050). OpenAI cumulative today: USD 0.4912 of 3.50.

| Item (contexts) | Faithfulness | Answer relevancy | Context precision | Context recall |
|---|---:|---:|---:|---:|
| JPPM-005 (5) | 1.00 | 0.60 | 0.83 | 0.33 |
| RDT-006 (6) | 0.14 | 0.75 | 0.17 | 0.00 |
| SWK-165 (9) | **0.00** | 0.71 | 1.00 | 1.00 |

- **Faithfulness looks unreliable.** SWK-165's two claims are verbatim in its context: A1754 s.40, the new Sarawak s.109(1) and (2). RDT-006's deadlines are in EA s.21(2), Sabah s.108B(2) and A1754 s.40.
- **Cause not known.** The judge's statements and verdicts were not recorded, so it is unclear whether the low reasoning effort, the RAGAS prompts, or the mix of superseded and amending text causes this.
- **Projection at USD 0.046 per question:**
  - J1 (52 items) about USD 2.4;
  - stage 2 (about 18 answered of 22 in scope) about USD 0.8;
  - total about USD 3.2, against USD 3.01 left.

## J0 faithfulness diagnosis (author's approval 2026-12-06)

Script `diagnose_faithfulness.py`. Faithfulness only, on SWK-165 and RDT-006, with every request and reply saved.

| Run | SWK-165 | RDT-006 | USD | File |
|---|---:|---:|---:|---|
| Bare chunk text, effort low | 0.00 | 0.14 | 0.024 | `judge_faithfulness_diagnosis.json` |
| Bare chunk text, effort medium | 0.00 | 0.14 | 0.025 | same file |
| Production-labelled blocks, effort low | **1.00** | **0.86** | 0.026 | `judge_faithfulness_diagnosis_labelled.json` |

- **Cause: the judge was given bare chunk `content`.** The generator sees each chunk under a header: citation, section title, jurisdiction and status (`src/generation/prompt.py` `_block`). The judge's replies agreed that s.109(2) sets the deadline but gave 0 because "the context does not identify Sarawak as the jurisdiction". Every statement naming a territory failed for this reason.
- **Not the cause: reasoning effort.** Medium gave identical scores.
- **Fix (evaluation only):** give the judge the numbered blocks built by production's own `_block` from the stored chunks, exactly as the generator saw them. This applies to every context-based metric; the J0 retry scores are not valid.
- **One remaining 0 is a RAGAS limit:** "GetRight found no provision in the sources ..." cannot be supported by any context, because it states what the sources lack. Such sentences lower faithfulness although they are correct.
- **Spend:** OpenAI cumulative on 2026-12-06 is now USD 0.5657 of 3.50.

## J1: RAGAS judge on gold v2 R1 (author's approval 2026-12-06, "do what you recommend")

- **Settings:**
  - The judge sees the sources exactly as the generator did (production `_block`).
  - Context precision uses the top 5 retrieved sources; faithfulness and context recall use every source shown.
  - "GetRight did not find" sentences are kept in the score.
  - Effort low; the same compatibility rewrite as the J0 retry.
- **Scope and cost:** 55 items (every answered in-scope gold v2 item of R1; the 3 J0 items judged again). 605 calls, 0 rejected, 0 item errors. USD 2.5648; OpenAI cumulative on 2026-12-06 is USD 3.1305 of 3.50.
- **Files:** script `judge_run.py`; outputs `ragas_scores.jsonl`, `judge_raw.jsonl` (every request and reply), `j1.log`, `judge_summary.json` (from `summarise_judge.py`).

| Metric (n = 55) | Mean | Median | Min |
|---|---:|---:|---:|
| Faithfulness | 0.895 | 1.00 | 0.40 |
| Answer relevancy | 0.730 | 0.712 | 0.566 |
| Context precision (top 5, with reference) | 0.836 | 1.00 | 0.00 |
| Context recall | 0.692 | 1.00 | 0.00 |

**Faithfulness statements:** 534 judged, 61 marked unsupported.
- **36 are "did not find" / "the sources do not say" sentences** (20 items), a known RAGAS limit. Statement-level support is 88.6%, and 95.0% without those sentences. The reported score is unchanged.
- **The other 25 unsupported statements** are listed in `judge_summary.json` and read by Claude, by kind:
  - **Details added from outside the sources, correct but unsupported (8):**
    - "Director General of JTKSM" (JTKSM-40, JTKSM-44): 5 statements;
    - the A1754 date "1 May 2025" (SWK-152);
    - "applies throughout Malaysia, including Sarawak" (SWK-088);
    - JTKSM-05.
  - **A condition or qualifier dropped:** candidates for the manual check (M), not yet judged as defects:
    - JTKSM-13: "98 consecutive days" instead of "not less than 98";
    - JTKSM-35: an "approved" incentive scheme;
    - SWK-152: the SOCSO temporary-disablement limit;
    - SWK-008: only the specified gazetted holidays;
    - JTKSM-10: "employed" stated as "worked";
    - JTKSM-11: "to the extent entitled".
  - **General rules stated without their exceptions:** JTKSM-34 (s.60C shift work; 3 statements), SBH-038, SWK-124.
  - **Uniform deduction rules applied without saying which category applies:** SBH-027 (3 statements).
  - **Arithmetic on the user's own facts:** RDT-010 (not in any source by nature).
- **Budget left for J2 (stage 2):** USD 0.37 against about USD 0.8 needed (about 18 items at USD 0.047). Raise the cap by about USD 0.5, or judge about 7 items by a fixed rule. Decide when stage 2 is approved.

## Manual evaluation M (author's request 2026-12-06; no paid calls)

Full write-up: `runs/2026-12-06_end_to_end/manual_review.md`. Scorer Claude; not an independent legal review.

- **Citations (measure E): 30/30 pass** on label, text in the PDF and page (`citation_inspection.csv`).
  - Every check that was not exact was read by hand: page breaks, footnotes, page numbers inside header lines, and the MWO rate table.
- **Rubric: 51 items** (every 3rd answered R1 item of gold, fresh and noisy, plus 9 watch / defect cases; `manual_scores.json`).
  - Means over 50 scored answers: faithfulness 4.76, citation 4.98, completeness 4.10, jurisdiction 5.00, relevance 4.58, clarity 4.76, tone 5.00.
  - Verdicts: 36 correct and complete, 7 correct but incomplete (all retrieval gaps), 5 answered out of scope, 1 wrongly declined (SBH-078), 1 unsupported claim (NOISY-JTKSM-74), 1 wrong (REG-12).
  - Zero-tolerance flags, all known before: REG-12 (wrong period, EA s.20 not retrieved), and JPPM-013, SWK-069, NOISY-SWK-069 (out of scope answered as if covered).
  - No new material defect.
- **Qualifiers flagged by the judge** (JTKSM-13, JTKSM-35, SWK-152, SWK-008): all dropped while summarising, none material.
  - Run 2 kept the qualifier in all four: sampling variation, not a prompt fault.
- **The author's sheet (measure F):** `author_faithfulness_sheet.md`, 20 items, 127 claim lines, blind to the judge.
  - The first version numbered sources by context position; it is kept as `..._v0_wrong_numbering` and should not be used.
- **Scripts:** `citation_inspection.py`, `prepare_faithfulness_sheet.py` (the run folder only).
- **Slip:** a stray `rm -f /dev/null` was typed in one command; it failed ("permission denied") and changed nothing.

## Measure F: audit of the first-pass faithfulness labels (2026-12-06)

- **Input:** `data/eval/author_faithfulness_sheet_completed_first_pass.md`, 127 lines. Its header says it was assistant-prepared, not filled in by the author.
- **Audit:** Claude checked every label against the sources shown, with no outside legal knowledge. Output: `data/eval/faithfulness_audit.md`.
- **Result:** 5 labels changed, all S to P: 6.2, 12.6, 14.3, 17.4, 17.6.
  - Each is a dropped qualifier or a rule stated without its listed exceptions.
  - Final counts: S 102, P 7, U 0, N 18. Faithfulness S / (S + P + U) = **93.6%** (first pass 98.2%).
- **Caveats:**
  - This is an AI check of AI labels, not the author's human judgement, and not legal review.
  - Not blind to the judge: two of the changes are on items the J1 judge had flagged (JTKSM-35, SWK-008).

## Unseen set: pre-freeze check (2026-12-06)

File: `data/eval/unseen_v1_prefreeze_check.md`. The draft was not changed and not frozen; no API calls were made.

- **Passed:**
  - all 56 expected chunk ids exist, and their statuses fit what the items test;
  - no duplicate of an earlier question (by word overlap and by a meaning search);
  - regions follow the rule.
- **Needs a fix:** 7 reference answers.
  - UN-13 and UN-19: the s.10(1) wording.
  - UN-14: s.60J is not expected; "on top of notice" has no provision; the pro-rata rule is missing.
  - UN-16 and UN-18: the s.24(3) / (4) wording and expected ids.
  - UN-26: A1754 s.34 is cited but not expected.
  - UN-30: the A1754 s.3(a)(viii) amendment is not listed.
  - UN-08: the territory and the s.60A(2) exceptions.
- **For the author to decide:** borderline flags for UN-21 and UN-23, the UN-06 region, East Malaysia coverage, concentration, old posts.
- **Recommendation:** fix the 7 items, then freeze.
- **Correction to an earlier note:** the NOISY-JTKSM-74 reason paraphrased s.10(1) too widely (the verdict stands).

## Unseen set: author's decisions and reference corrections (2026-12-06)

- **Decisions A to E accepted by the author** (recorded in `unseen_v1_review.md`):
  - UN-21 and UN-23 are `borderline: true`; decline rates are reported with and without them;
  - UN-06 stays Peninsular;
  - East Malaysia coverage, concentration and old posts are documented as limitations.
- **8 reference answers corrected** (not 7: one table row covered UN-13 and UN-19): UN-08, UN-13, UN-14, UN-16, UN-18, UN-19, UN-26, UN-30.
  - Edited in `label_unseen.py`, then the draft and the review file were regenerated.
  - Expected ids added: `EA1955_s24_3` (UN-18), `EA1955_s60J_1` (UN-14), `A1754_s3_a_viii` (UN-30).
  - UN-26 drops its A1754 s.34 sentence instead of adding an expected id.
  - A field diff confirms questions, regions, scope labels, topics and sources are unchanged in all 30. Only the new `borderline` field and the intended fields changed.
- **NOISY-JTKSM-74:** the explanation now quotes the s.10(1) conditions, in `manual_review.md`, `manual_scores.json` and CLAUDE.md. Verdict and scores are unchanged.
- **Status:** not frozen; `unseen_v1.jsonl` not created.

## Unseen set: UN-29 evidence audit, UN-29 and UN-30 narrowed (2026-12-06)

- **Audit of UN-29**, read-only against its expected chunks: 6 claims, 2 fully and 4 partly supported. The four gaps:
  - s.2(1)(b), the Minister's order, was dropped;
  - "earning" is wider than "wages" (para. 4 defines wages);
  - "holiday work pay" is not named in the expected chunks;
  - "unless ... para. 3" implies para. 3 workers keep overtime and holiday pay, but para. 3 lists those provisions as not applicable to vessel crew and domestic employees.
- **Applied with the author's approval (option B, narrow wording):**
  - UN-29 and UN-30 now name both s.2(1) limbs, list para. 2 as in the text, and describe para. 3 as a separate category with its own exclusions.
  - No chunk ids added.
  - The field diff shows only these two `reference_answer` fields changed.
- **Lesson:** the UN-30 "unless" wording came from my own first correction; reading the whole schedule chunk caught it.

## Unseen set frozen; stage 2 started (2026-12-06)

- **UN-06 narrowed** (author's approval, after an evidence audit):
  - "unless" removed: para. 1A refers only to para. 1, and para. 2 excludes Part XII for vessels and s.60A / s.60D for domestic employees;
  - "earning" replaced by "wages";
  - the s.60D(3) pay limited to time-rated employees.
  - No chunk ids added; only this field changed.
- **Frozen:** `data/eval/unseen_v1.jsonl`, sha256 `3a7ee6bacd0944db5c52e74a0a9060e6320635e5c6b65f8e9bf6506323e767c7`.
  - 30 items (22 in scope / 3 out of scope / 5 external); borderline UN-21 and UN-23.
  - A copy of the draft, which is left in place for the author to delete.
  - The hash is recorded in plan Section 2, the review file and `frozen_check.py`.
- **The author stopped the item-by-item audits here.**
  - Reference answers changed before the freeze: 10 items (UN-06, UN-08, UN-13, UN-14, UN-16, UN-18, UN-19, UN-26, UN-29, UN-30).
  - The other 12 in-scope references had only the first legal review; this is a limitation for the report.
  - Nothing is changed after a run.
- **Stage 2 runner:** `run_e2e.py run 3` and `run 4` read the frozen file and check its hash first; ledger parts are `stage2_run3` and `stage2_run4`.
- **P3:** frozen check OK (system, prompts, config, index and all four dataset hashes).

## Stage 2: R3 and R4 on the frozen unseen set (2026-12-06)

- **Runs:** 30/30 each, 52 DeepSeek calls each, no errors.
  - Cost: USD 0.0767 (R3) and 0.0750 (R4) at peak price.
  - Experiment D DeepSeek total: USD 1.2571 (under the original 1.30).
- **Results** (`eval_run3.json`, `eval_run4.json`, `compare_run3_run4.json`):

| | R3 | R4 | Gold v2 R1 (for reference) |
|---|---|---|---|
| In scope answered | 12/22 | 12/22 | 55/60 |
| In scope not answered | 5 low score (gate), 5 insufficient context | the same | |
| Out of scope / external answered | 1/8 (UN-02) | 0/8 | 3/17 |
| The same, without borderline UN-21 and UN-23 | 1/6 | 0/6 | |
| hit@5 (22 in scope) | 0.682 | 0.636 | 0.900 |
| MRR@5 | 0.467 | 0.437 | |
| Expected provision cited (answered) | 12/12 | 11/12 | 53/55 |
| Region leaks / invalid markers / citations outside context | 0 / 0 / 0 | 0 / 0 / 0 | |

- **Main finding:** on new, real forum questions the system answers about half of the in-scope questions, against 92% on gold v2. The cause is retrieval and the gate, not generation:
  - gate declines (UN-08, UN-10, UN-17, UN-18, UN-19): best reranker score 0.001 to 0.008, below 0.01. The records keep no ranking for gate-declined items, so hit@5 counts them as misses and it is not known whether the expected provision was ranked;
  - insufficient context (UN-05, UN-13, UN-25, UN-29, UN-06 in R3).
  - UN-25 and UN-05 are "partly answered by statute" items, so a decline there is defensible.
  - UN-17 rests on EA s.20, the known GH-IS-09 limitation.
- **Where it answers, the answers hold up:**
  - the expected provision is cited in 23 of 24 answers;
  - amendment tests passed: UN-26 (night work: the old ban is stated as deleted), UN-28 (98 days), UN-30 (RM4,000, not RM2,500);
  - no material defect found in the answers read.
  - UN-02 (EPF, external) was answered in R3 only: it says no EPF provision was found and gives the minimum-wage rules. It is not presented as covered.
  - UN-06 R4 says coverage "depends on the kind of work you do, not on your salary". This is misleading, because para. 1 covers every contract of service, and the answer omits the RM4,000 exclusion of s.60D(3). Correct but incomplete.
  - The number flags (UN-07 "1.5", UN-16 "seven") are false positives: the sources write "one and half" and "seventh".
- **Repeatability:** outcome the same 27/30 (flips UN-06, UN-02, UN-16); resolver query the same 15/30; cited set the same 2/11; answer text the same 0/11.
- **Scripts:**
  - `run_e2e.py`: stage 2 mode;
  - `evaluate.py`: decline rates without the borderline items;
  - `compare_runs.py`: takes the run numbers (the stage 1 output was not regenerated).
## J2 and stage 2 manual evaluation (author's approval 2026-12-06: OpenAI cap raised to USD 3.75, J2 on R3 only)

- **J2 setup:** `judge_run.py j2`, the same metrics and contexts as J1, run on the 12 answered in-scope R3 items. Outputs go to `ragas_scores_j2.jsonl` and `judge_raw_j2.jsonl`; the J1 files are untouched.
  - Besides the per-request guard, J2 has a projected-cost stop before each item.
- **Stopped at 9 of 12.** The guard projected USD 3.805 against the 3.75 cap, so UN-27, UN-28 and UN-30 were not judged.
  - Spend USD 0.4985, 99 calls, 0 rejected calls, 0 item errors. OpenAI cumulative on 2026-12-06: **USD 3.629**.
  - The guard counted the running items at the full mean cost, which was cautious. Judging all three would still have passed the cap (about USD 0.055 each, USD 0.121 left).
- **J2 means (n = 9):** faithfulness 0.819, answer relevancy 0.689, context precision 0.710, context recall 0.657. Summary: `judge_summary_j2.json` (`summarise_judge.py j2`).
  - 26 of 141 statements were marked unsupported:
    - 14 are "did not find" sentences;
    - 4 restate the user's own facts (a RAGAS limit);
    - 8 are small qualifier drops, none material. Among them is UN-15's s.12(3), which the manual pass missed.
- **Manual (stage 2):** `manual_scores_stage2.json` (script `manual_scores_stage2.py`), written before any J2 score was read, with a write-up in `manual_review.md` Section 5.
  - All 30 R3 items have a verdict, plus R4 entries for UN-06, UN-02 and UN-16.
  - Means over the 12 answered in-scope items: faithfulness 4.92, citation 5.00, completeness 4.33, jurisdiction 5.00, relevance 4.83, clarity 4.92, tone 5.00.
  - Verdicts: 10 correct and complete, 2 correct but incomplete, 10 wrongly declined (5 gate, 2 retrieval miss, 3 partial retrieval), 7 correct declines, 1 out of scope answered (UN-02, honest).
  - No zero-tolerance flag.
- **UN-06 R4, corrected reading:** the answer is right for a vehicle operator, because para. 2 lists no exclusion for that category.
  - The framing "depends on the kind of work, not on your salary" is misleading for other workers: it leaves out para. 1 and the para. 1A RM4,000 exclusion.
  - My earlier note ("omits the RM4,000 exclusion of s.60D(3)") was too broad.
  - It is a defect candidate, not zero-tolerance.
- **REPORT.md written** (`runs/2026-12-06_end_to_end/REPORT.md`): defects first, then stage 1, stage 2, judge, manual, costs and limitations.
- **Scripts changed (run folder only):** `judge_run.py` (J2 mode), `summarise_judge.py` (the `j2` argument; new runs write the key `usd` instead of `usd_j1`) and `manual_scores_stage2.py` (new).
- **Open:**
  - whether to judge UN-27, UN-28 and UN-30;
  - the author's own measure F reading;
  - decisions on the UN-06 R4 and JTKSM-35 defect candidates.

## Waiting for the author

1. J0: approve a fix for the judge parameters or another route; nothing runs before that.
2. Review `data/eval/unseen_v1_review.md`; on approval it is frozen as `unseen_v1.jsonl` and stage 2 may run (not started).
3. Judge as material defects or not: NOISY-JTKSM-74 (R1 only), JTKSM-35 malformed markers (R2 only), and the off-target out-of-scope answers JPPM-013, SWK-069 and NOISY-SWK-069 (both runs).
