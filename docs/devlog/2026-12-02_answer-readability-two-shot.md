# Devlog 2026-12-02: answer readability, bold and tables, m4-v8 and two-shot (development set)

Branch `prompt-m4-v7`. Plan: `docs/plans/2026-12-02-answer-readability-two-shot.md` (approved with the author's adjustments, Section 0).

**Prompt names:**
- **m4-v6** is the `main` baseline (adopted).
- **m4-v7** is the experiment baseline (`9b124be`, never adopted).

Retrieval, reranker, gate 0.0325 and query understanding are unchanged. Gold v2 was not used.

## 1. Built (TDD)

- **Frontend** (`7de423f`):
  - `**bold**` renders as `<strong>`, also inside a highlighted statement;
  - a markdown table (a `|` header row followed by a separator row) renders as a `<table>` in an `overflow-x-auto` wrapper;
  - each cell goes through the existing inline rendering, so citation chips and highlighting work per cell;
  - without a separator row the lines stay paragraphs.
- **Uncited count** (`src/generation/citations.py`):
  - table-aware and checked per cell, not per row (the author's rule);
  - header and separator rows are not claims;
  - in each data row, every value cell after the row label that states something needs its own marker;
  - cells past the header width are ignored, as the frontend hides them;
  - same field, no API change.
- **Demonstration-copy check** (`src/evaluation/copy_check.py`, evaluation only):
  - each run of 8 or more words that an answer shares with a demonstration answer;
  - markers, case and punctuation are ignored.
- **Prompts** (`src/generation/prompt.py`):
  - rules 1 to 10 are one shared string;
  - m4-v7 is rebuilt from the shared pieces and checked byte-identical to `9b124be`;
  - m4-v8 adds the formatting freedom, plain explanations of legal terms, "state each rule once" and rule 11 (no false exclusivity);
  - `m4-v8-2shot` adds two demonstrations as earlier turns, labelled "EXAMPLE (not the user's question; its sources are not your sources)", built with the real block format from verbatim `chunks.jsonl` text (a test checks it);
  - shot 1 covers EA s.60E(1), (2), (2A) and (3A), with a table;
  - shot 2 covers EA s.24(1) and (2) only, and draws no conclusion on lateness.
- **Switch:**
  - `generation.few_shot` (default false);
  - `Answerer(prompt_version=...)` lets the experiment run m4-v7;
  - `/meta` reports the configured version.
- **Experiment script:** `scripts/prompt_experiment.py` (contexts, answers, compare, blind).

Tests: backend 736, frontend 83.

## 2. Development run

**Inputs:**
- 25 dev questions and 11 single-turn regression cases, run once through the frozen front end: `2026-12-02_prompt_dev_contexts.jsonl`;
- 22 items reach generation; the other 14 decline or clarify, the same for every arm;
- DeepSeek `deepseek-flash` with thinking on, 4 workers for every arm;
- one run per arm.

**Dev set notes:**
- `dev_out_03` (minimum wage) is out of date as "out of scope": the 2024 Order has been in the corpus since 2026-11-30, so every arm answers it.
- `dev_in_01` and `reg_03` are the shot-1 question (annual leave), so measures are also reported without them.

| Run | Arm | Section / Act names | Award as rule | Uncited per answer | Median words | Median latency |
|---|---|---|---|---|---|---|
| r0 | m4-v7 | 0 | 0 | 1.09 | 248.5 | 8.0 s |
| r0 | m4-v8 | 2 | 1 | 1.00 | 282.5 | 11.8 s |
| r0 | m4-v8-2shot | 3 | 1 | 1.36 | 293 | 6.1 s |
| r1 | m4-v8.1 | 2 | 1 | 1.59 | 280 | 8.8 s |
| r1 | m4-v8.1-2shot | 2 | 3 | 1.14 | 282.5 | 6.3 s |
| r2 | m4-v8.2 | 1 | 2 | 2.00 | 295 | 7.7 s |
| r2 | **m4-v8.2-2shot** | **0** | **0** | 1.32 | 278.5 | **5.7 s** |

**Results that held in every run:**
- in scope answered 21/21;
- expected provision cited 5/5;
- 0 invalid markers;
- 0 region leaks.

**Revisions (both allowed revisions used):**
- **Revision 1 (m4-v8.1):**
  - a legal term is never the name of an Act or section;
  - combining sources never turns an award into a rule;
  - no effect.
- **Revision 2 (m4-v8.2):**
  - a final "Before you reply, check that" list restating rules 3, 4 and 9;
  - this fixed the two-shot arm, but not the zero-shot one.

**What the flags were:**
- naming the section the user asked about ("Section 92");
- "Under the Employment Act 1955 ..." in an opening sentence;
- closing "So ..." sentences that generalise from awards.

One r2 award flag is the checker misreading a disclaimer ("These are decisions on their own facts, not general rules [4][5]").

**Copy warnings, read by hand (r0 and r2): no leakage.**
- Every copied run is wording of that item's own sources, with markers renumbered to the real blocks.
- m4-v7, which saw no demonstration, gets 6 such hits too (statute wording such as "2 years or more but less than 5 years").
- The demonstrations shape phrasing, not content.

**Latency:** the two-shot arm thinks less (median reasoning tokens about 480 vs 960 for m4-v7), so it is the fastest arm.

## 3. Where it stands

Under the fixed criteria (plan Section 4), m4-v8.2 is not adopted over m4-v7: its uncited count is 2.00 against a limit of 1.39, with 1 name and 2 award flags.

The plan only compares the two-shot arm against m4-v8. m4-v8.2-2shot passes every automatic grounding check against m4-v7, but it has not been read blind against it. **The author decides** whether to compare m4-v8.2-2shot directly against m4-v7 (a deviation from the plan, to be stated) or to stop with m4-v7.

Not done yet:
- the blind reading;
- the author's 15 pairs;
- the citation reading;
- the gold v2 final run against m4-v6.

**Run files** (`data/eval/runs/2026-12-02_prompt_dev_*`):
- r0 and r1 are kept under their own names;
- the r0 and r1 blind files were never read (superseded);
- the r2 blind files are the current ones.

**Limits:**
- 22 items and one run per arm;
- DeepSeek is not deterministic (earlier: cited sets the same 33/45 between runs), so differences of 1 or 2 flags are within noise.
- The checks are pattern-based (traceability, not verification).

## 4. After the author's decision (2026-12-02)

The author chose to compare m4-v8.2-2shot directly against m4-v7, as a deviation from the plan (recorded in plan Section 7).

**Blind pairs:**
- 22 pairs: `2026-12-02_prompt_dev_blind_pairs.md`, with the key in `..._blind_key.json`;
- the author's 15: `..._blind_author15.md`.
- The pairs are not truly blind: the format shows the arm.

**Claude's reading:**
- Claude read all 22 pairs and did the citation reading of every answer in both arms;
- the judgments were written before the key was opened;
- they are kept in `..._blind_claude_READ-AFTER-YOUR-REVIEW.md`, not shown until the author has judged the 15 pairs.

**Next:**
1. The author's 15 pairs.
2. Compare with Claude's judgments and decide under Section 4.
3. If adopted: the gold v2 final run of the selected prompt against m4-v6, on identical saved contexts. m4-v6 needs adding as an arm: its text is on `main`.
4. CLAUDE.md, system guide, and the merge only with the author's approval.

**The API** is running the branch code: m4-v8.2, with `few_shot: false`. Set `generation.few_shot: true` and restart to try m4-v8.2-2shot in the app.

## 5. Decision: m4-v8.2-2shot adopted on the branch (2026-12-02)

Full record: `data/eval/runs/2026-12-02_prompt_dev_decision.md`.

**AI-assisted evaluation, not human evaluation.**
- The 15-pair check was done by ChatGPT, run by the author (labels only, in `..._blind_chatgpt15.json`).
- Claude read all 22 pairs.
- The format (bold, tables) partly reveals the arm, so neither read is truly blind.

**Preferences, decoded:**
- ChatGPT: 10/15 for the two-shot arm (67%; 64% without the demonstration-topic items);
- Claude: 15/20 decided (75%; 10/14 on the same 15);
- agreement on 11 of the 15 pairs;
- the 4 differences (P06, P15, P19, P22) trade length against coverage, not grounding.

**Legal checks against the retrieved provisions:**

| Pair | Finding |
|---|---|
| P21 | The two-shot answer wrongly says the sources do not say what happens after 60 days; IRA s.20(1A) says a late representation is not entertained. |
| P07 | Both arms read beyond Sabah s.104E(1) on how the 60 hospitalisation days relate to 14 / 18 / 22: "separate" in one arm, "instead" in the other. |
| P18 | Both arms read the proviso (ac) to Sabah s.104(1) as raising the 45-hour week to 48. |
| P10 | A presentation fault in the two-shot table: the piece rate is repeated in both hour columns. |
| P04 | m4-v7 argues from silence on the 2023 changes. |

**Section 4 thresholds, unchanged, all met.** Unsupported cited statements: 3 for the two-shot arm against 5 for m4-v7.

**Result:**
- `generation.few_shot: true` on the branch;
- m4-v6 was added as an arm, copied verbatim from `main` (checked identical);
- the gold v2 final run of m4-v8.2-2shot against m4-v6 is on identical saved contexts: `2026-12-02_prompt_gold-v2_*`.

## 6. Gold v2 final evaluation: m4-v8.2-2shot against m4-v6 (2026-12-02)

**Run:**
- run once, after selection; gold v2 was never used to choose or change a prompt;
- identical saved contexts: `2026-12-02_prompt_gold-v2_contexts.jsonl`;
- 57 items reach generation, 19 low-score declines, 1 clarification;
- DeepSeek `deepseek-flash`, thinking on, one run per arm;
- files: `2026-12-02_prompt_gold-v2_answers_<arm>.jsonl` and `..._comparison.json`.

| Measure | m4-v6 (`main`) | m4-v8.2-2shot |
|---|---|---|
| In scope answered (of 52 with a context) | 48 | 52 |
| Expected provision cited | 47/52 | 49/52 |
| Out of scope answered | 1 (SWK-069) | **2** (SWK-069, JPPM-013) |
| Invalid markers / region leaks | 0 / 0 | 0 / 0 |
| Section or Act names in prose | 2 | 2 |
| Award stated as rule (checker) | 1 | 2, one a checker miss ("In that same case") |
| Uncited per answer | 0.78 | **1.65** |
| Median words | 154.5 | **235 (+52%)** |
| Median latency | 9.8 s | 6.3 s |
| Tables / bold / LIMITS | 0 / 0 / 4 | 8 / 55 / 20 |

**Read by hand:**
- **The 4 extra in-scope answers** (JTKSM-16, JTKSM-68, SBH-043, SBH-078; m4-v6 gave INSUFFICIENT_CONTEXT):
  - all are honest partial answers that say what GetRight did not find;
  - none states a wrong rule;
  - the missing evidence is retrieval: the s.2 definitions (JTKSM-16) and Sabah s.83(1) and s.130J.
- **JPPM-013 (out of scope, a Minister's decision): a regression.**
  - The answer cites Sabah and Sarawak public-entertainment appeal provisions for an unrelated question.
  - It opens with an uncited claim that "the sources do not provide any appeal".
  - This is the failure mode CLAUDE.md calls the worst.
  - It is one item in one run; DeepSeek is not deterministic, so it may be noise, but it cannot be dismissed.
- **Uncited sentences:**
  - 38 against 11 are "GetRight did not find" / "the sources do not" statements, which rule 10 asks for and which carry no marker;
  - 38 against 26 are `##` headings of six or more words (a checker artefact in both arms);
  - other unmarked sentences are 15 against 2, mostly framing ("The sources also show how it is started").
- **Copy warnings: no leakage.**
  - SWK-040 uses the shot-1 wording for Sarawak annual leave, but Sarawak s.105D(1), (2), (4) and (8) have the same text and the markers point to them.
  - SBH-027 applies the shot-2 "cannot say" pattern correctly, to uniforms only.

**Against the goal ("easier understanding, not longer answers"):**
- Against m4-v7 on the dev set, length rose 12%; against m4-v6 on gold v2 it rose 52%.
- The answers are faster and more transparent about gaps, but longer.

**No prompt change was made after this run.** Merging into `main` is the author's decision.

## 7. Gold v2 repeat and final recommendation (2026-12-02)

**The author asked for one repeat** of both arms on the identical saved contexts, with unchanged settings and no prompt change.

**What was done:**
- `scripts/prompt_experiment.py` gained a run number (new `_run2` files; run 1 is unchanged) and a pooled compare;
- an uncited breakdown (headings, limitation statements, table cells, other) sits beside the unchanged count.

Full report: `data/eval/runs/2026-12-02_prompt_gold-v2_final_report.md`.

**Results:**
- **Statuses were identical between the runs** for every item in both arms.
- **JPPM-013 is a recurring failure:** an off-topic answer in 2/2 two-shot runs, INSUFFICIENT_CONTEXT in 2/2 m4-v6 runs.
- **Pooled:**
  - expected cited 98/104 against 94/104;
  - out of scope answered 4/28 against 2/28;
  - median words 227.5 against 149;
  - median latency 6.5 against 11.4 s.
- **Uncited sentences** are mostly headings and limitation statements; genuinely unsupported uncited legal claims are about 1 in 110 answers.
- **Tables:** 8 per run; 6 items appropriate, 3 drift.

**Recommendation (made after seeing gold v2; the author decides):**
- keep m4-v6 on `main`;
- merge only the rendering and the checker (`7de423f`) plus the records;
- keep the two-shot arm as documented future work.
