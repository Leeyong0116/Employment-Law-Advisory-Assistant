# Plan: answer readability, flexible formatting and two-shot prompting (2026-12-02)

Status: **approved by the author 2026-12-02, with the adjustments below.** Branch `prompt-m4-v7`.

**Prompt baselines:** **m4-v6** is the `main` baseline (the adopted prompt). **m4-v7** is the experiment baseline (the author's draft, reviewed, committed `9b124be`, never adopted).

## 0. The author's adjustments (2026-12-02)

1. **Frontend:** Claude implements bold and tables, keeping the existing design and the citation interactions.
2. **Both variants:** m4-v8 zero-shot and m4-v8-2shot are built.
3. **Copy check:** the 8-word copy check is a **warning** that needs manual verification (legal terms can overlap). Real demonstration leakage stays unacceptable.
4. **Shot 2:** it must not include s.24(8) without its s.24(9) exceptions. Its sources are s.24(1) and (2) only.
5. **Table citations:** citation validation checks each legal claim in a table cell, not just whether the row has a marker.
6. **Prompt selection on the development set:**
   - the three arms run on the development set (the 25 dev questions and the 11 single-turn regression cases), with the blind reading there;
   - gold v2 is the final evaluation of the selected prompt against m4-v6;
   - if gold v2 is ever used for selection, that limitation is stated.
7. **m4-v6 vs m4-v7:** always named apart: m4-v6 is the `main` baseline, m4-v7 the experiment baseline.
8. **Blind reading:** Claude does it; the author independently reviews 15 random pairs **before** seeing Claude's judgments.
9. **The goal:** easier understanding of grounded information, not longer or more visual answers.

Out of scope, unchanged: retrieval, reranker, gate 0.0325, query understanding, the API contract (the answer stays one string; citations, LIMITS and FOLLOW-UPS are unchanged).

## 1. Findings from the code

| Area | Now | Consequence |
|---|---|---|
| Renderer (`frontend/src/lib/answerText.ts`, `AnswerView.tsx`) | headings, lists and paragraphs only; `**` is removed; tables are not parsed | bold has no effect; a table shows as raw `|` lines |
| Citations | markers close a statement; a clicked marker highlights its statement | works inside any line, so inside table cells too |
| Uncited-sentence check (`src/generation/citations.py`) | counts every line without a marker | a table header row would count as an unsupported sentence |
| Citation resolver | any `[n]` in the text maps to retrieved block n | a demonstration sentence copied with its marker would become a wrong but valid-looking citation |
| Development data | `data/eval/dev_questions.jsonl`: 15 in scope, 10 out of scope, separate from gold | the place to develop prompts |
| Gold v2 expected provisions | EA s.60E (annual leave) and s.24 (deductions) are expected by no gold item | usable for the demonstrations |

**Evidence check:**
- **m4-v7 has not been measured.** "Too text-heavy" comes from the author's testing; m4-v5 measured 165 words against 196 for m4-v4.
- **Part of the weakness is retrieval.** The m4-v7 unpaid-wages answer lacked the payment deadline and the complaint route because they were not retrieved. The evaluation must keep "worse writing" apart from "missing evidence".

## 2. Changes

**A. Frontend (small, inside the existing renderer):**
- **Bold:** `**text**` becomes `<strong>`. Statement text keeps the asterisks and the renderer splits them, so stray asterisks are shown as plain text.
- **Tables:** consecutive lines starting with `|` become a `table` block.
  - The separator row is skipped; the first row is the header.
  - Each cell goes through `parseInline`, so markers, citation chips and highlighting work in cells.
  - The table sits in an `overflow-x-auto` wrapper for mobile, uses small text and light borders, and gets no new components.
- **Tests:** `answerText.test.ts` (table, bold, markers in cells, stray `**`, a malformed table falls back to paragraphs) and one `AnswerView` test.

**B. Backend check:**
- `_uncited_sentences` skips table separator and header rows, but still counts data rows without a marker. Unit test.
- **Demonstration-copy check (evaluation only):** any 8-word sequence from a demonstration answer appearing in a real answer is counted.

**C. Prompt m4-v8 (improved zero-shot):** m4-v7 plus:
- **Formatting:** the model chooses the format. A table only when comparing three or more parallel items (notice periods, leave by service length). Bold only for a few key entitlements, amounts, conditions or deadlines.
- **Plain English for legal terms:** keep the legal term and explain it in plain words, never replace it.
- **Synthesis:** synthesise across sources; state each rule once.
- **No false exclusivity:** never present a condition in a source as the only permitted situation unless the source says so ("only", "no ... otherwise than").
- **Removed:** "No bold text and no tables" and "at most three short sections" give way to "keep simple answers short; give enough detail for complex questions without repetition".
- **Unchanged:** every grounding, jurisdiction, abstention and marker rule.

**D. Prompt m4-v8-2shot:** the same system rules, plus two demonstrations as earlier human/assistant turns before the real question.
- **Labelling:** each demonstration is labelled "EXAMPLE (not the user's question; its sources are not your sources)", and its sources are shown in the same block format.
- **Development only:** the demonstrations are written on development questions only, from real corpus text (checked against `chunks.jsonl`).
- **Shot 1, complete evidence:** "How much annual leave do I get, and what happens to it if I resign?" (Peninsular). Sources EA s.60E(1), (2), (2A) and (3A).
  - It shows a direct answer and a table of 8 / 12 / 16 days by length of service.
  - Condition: leave not taken within 12 months lapses, unless paid in lieu by written agreement.
  - On termination: take the leave first, or be paid the ordinary rate.
  - Exception: no payment after a dismissal under s.14(1)(a).
  - Accurate markers throughout.
- **Shot 2, incomplete evidence:** "Can my employer deduct my pay because I came late?" (Peninsular). Sources EA s.24(1), (2) and (8), but not (4) or (7).
  - It answers what is supported: deductions only as the Act permits, and the listed lawful deductions do not mention lateness.
  - It must not conclude that a lateness deduction is unlawful, because other subsections that can permit deductions are not among the sources. It says what GetRight could not establish and invents no remedy.
- **Switch:** `generation.few_shot: false | true` (one config key; default false). The prompt version is recorded as `m4-v8` or `m4-v8-2shot` in every answer.

## 3. Experiment

**Development** (prompt wording and demonstrations; gold never used): the 25 dev questions and the 11 regression cases, read by Claude. At most two revisions, each recorded.

**Comparison, run once, no prompt change afterwards:** gold v2 (77) through three arms.
- **Arms:** m4-v7 (baseline), m4-v8 and m4-v8-2shot.
- **Identical inputs:** each item's retrieval result is built once and saved, then every arm answers the same saved context. Query understanding uses the 2026-12-02 understood questions (`2026-12-02_qu_retrieval.jsonl`).
- **Fixed settings:** model, thinking on, temperature and seed.
- **About** 3 × 77 DeepSeek calls.

**Measured per arm:**
- **Automatic:**
  - in-scope answered, out-of-scope answered, expected provision cited;
  - invalid markers, region leaks, section names in prose, award stated as a rule;
  - uncited sentences (table-aware), demonstration copies;
  - words, input / output / reasoning tokens, median and P95 latency.
- **Blind pairwise reading** (arm labels hidden, order shuffled) of every item answered by all arms. Each pair is judged on clarity, relevance to the concern, completeness relative to the sources, repetition, and the handling of conditions, exceptions and missing evidence. Claude reads all pairs; the author reads 15 random pairs as a check.
- **Citation reading:** 20 random answers per arm, each cited sentence checked against its block (supported / not supported).
- **RAGAS faithfulness** comes later with the chosen judge model, for the adopted arm against the baseline.

## 4. Adoption criteria (fixed before any run)

**Grounding, all required for any arm, against m4-v7:**
- **Answer rates:**
  - out of scope answered: no increase;
  - in scope answered: not lower by more than 2;
  - expected provision cited: not lower by more than 2.
- **Must be 0:** invalid markers, region leaks, section names in prose, award stated as a rule, demonstration copies.
- **Uncited sentences per answer:** at most the baseline + 0.3.
- **Citation reading:** no more unsupported cited sentences than the baseline.

**m4-v8 adopted over m4-v7 if:**
- the grounding criteria hold;
- it is preferred in at least 60% of decided pairs;
- median latency rises by at most 3 s;
- median words rise by at most 25% (unless the preference is at least 70%).

**m4-v8-2shot adopted over m4-v8 only if:**
- the grounding criteria hold;
- it is preferred in at least 60% of decided pairs against m4-v8;
- median latency rises by at most 2 s more.

Otherwise the simpler prompt wins. The adopted arm's gold v2 run becomes the final answer baseline for RAGAS.

## 5. Order (TDD)

1. Commit m4-v7 on the branch (it is the baseline arm).
2. Frontend bold and tables with tests; backend table-aware check and copy check with tests.
3. m4-v8 and the demonstrations: developed on the dev set, unit tests for the switch, the labels and the version strings.
4. The experiment script (`scripts/prompt_experiment.py`: contexts, arms, compare).
5. One run; blind reading; decision under Section 4; devlog. Merge only after the author agrees.

## 6. Risks

| Risk | Handling |
|---|---|
| A demonstration sentence copied with its marker becomes a wrong citation | labels, demonstration topics outside the gold expectations, an 8-word copy check, adoption blocked by any copy |
| Two-shot anchors format (tables everywhere) | the table rule needs three or more parallel items; the pairwise reading judges fit |
| "Plain English" changes a legal meaning | keep the term and explain it; citation reading |
| Longer answers, slower replies | word and latency criteria |
| Judging bias (Claude wrote the prompts) | blind labels and shuffled order; the author checks 15 pairs; small sample stated |
| Tuning on gold | development on dev questions only; gold run once |

## 7. Progress notes (2026-12-02, second session)

- Step 2 done (`7de423f`): bold and tables in the frontend; uncited count is table-aware per value cell; the demonstration-copy check (`src/evaluation/copy_check.py`).
- Step 3 done (`bc0de02`): m4-v8 and m4-v8-2shot, switch `generation.few_shot` (default false). Rules 1 to 10 are shared word for word with m4-v7; m4-v7 is rebuilt from the same pieces and checked identical to `9b124be`. m4-v8 adds rule 11 (no false exclusivity). Shot 2 shows s.24(1) and (2) only.
- Step 4: `scripts/prompt_experiment.py` (contexts, answers, compare, blind). Contexts saved once: `data/eval/runs/2026-12-02_prompt_dev_contexts.jsonl` (36 items: 22 reach generation, 10 low-score declines, 2 clarify, 1 language, 1 judicial review decline).
- **Dev set notes:**
  - `dev_out_03` (current minimum wage) is labelled out of scope, but the Minimum Wages Order 2024 has been in the corpus since 2026-11-30, so it now passes the gate. The label is kept; an answer to it is correct, and the "out of scope answered" check reads it that way.
  - **Demonstration topics in the dev set:** `dev_in_01` and `reg_03` are both "How many days of annual leave am I entitled to?" (Peninsular), the shot 1 topic. The two-shot arm has a worked answer for them, so the comparison reports every measure with and without them. `dev_in_08` and `reg_01` (pay cut, near shot 2) get a clarification and are never generated.
- **Revisions and the deviation (author's decision 2026-12-02):** both allowed revisions were used (m4-v8.1, m4-v8.2; devlog `docs/devlog/2026-12-02_answer-readability-two-shot.md`). m4-v8.2 fails the grounding criteria against m4-v7 (uncited 2.00 per answer against a limit of 1.39). m4-v8.2-2shot passes every automatic grounding check against m4-v7. **Deviation:** the two-shot arm is compared directly against m4-v7 (blind pairs and the Section 4 thresholds unchanged: at least 60% of decided pairs, words at most +25% unless the preference is at least 70%, latency at most +3 s), not against m4-v8.
- **Blinding limit:** the labels are hidden, but m4-v7 never uses bold or tables and the two-shot arm uses bold in every answer, so the arm can be recognised from the format. The reading compares content, but it is not truly blind; the report must say so.
- **Decision (2026-12-02):** m4-v8.2-2shot adopted on the branch under the unchanged Section 4 thresholds. The preference evaluation was AI-assisted: ChatGPT read 15 pairs (67%) and Claude 22 (75%). Record: `data/eval/runs/2026-12-02_prompt_dev_decision.md`. Next: the gold v2 final run against m4-v6. The merge into `main` needs the author's approval.
