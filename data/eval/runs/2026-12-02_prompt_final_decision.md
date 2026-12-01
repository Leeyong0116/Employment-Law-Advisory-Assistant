# Final prompt decision: m4-v6-layout deployed by the author's explicit decision (2026-12-02)

## Decision

The author adopted **m4-v6-layout** as the deployed product prompt, considering the overall balance of usability, readability and legal reliability.

**This decision overrides the pre-registered adoption rule** of the final prompt experiment (`docs/plans/2026-12-02-m4-v6-layout-only.md`, Section 4). **m4-v6-layout did not pass all criteria.**

## What failed (kept as recorded, `2026-12-02_prompt_dev3_report.md`)

- **A1 (no harmful status change) and C1 (no increase in out-of-scope answers) failed** on one item, `dv3_out_06`: "Does my employer have to provide medical insurance for me?".
  - m4-v6-layout answered it in **2 of 2 runs**; m4-v6 returned INSUFFICIENT_CONTEXT in 2 of 2.
  - The answers were honest. They say GetRight found no provision requiring medical insurance, and they mark the Sabah estate medical-care provisions as not yet in force.
  - They are still answers to an out-of-scope question that the baseline declines.
- **The same direction of change appeared in every looser-format arm:**
  - the two-shot JPPM-013 on gold v2, answered off-topic in 2/2 runs;
  - m4-v6-fmt `dv2_in_13`, an in-scope item answered correctly in one run.
  - Loosening the format moved the model from INSUFFICIENT_CONTEXT towards answering.

## What held

On the fresh dev set v3, both runs:
- no material condition lost in either direction;
- expected provision cited 22 against 21 of 24;
- 0 invalid markers, region leaks, section names or awards stated as rules;
- uncited +0.06 per answer;
- median words +12%;
- 2 tables, both appropriate, every cell marked;
- preferred in 5/5 decided pairs (6 ties).

## Limits of the evidence

- **Small samples:**
  - 15 generated items per run on dev v3, with only 3 out-of-scope items reaching generation;
  - 17 on dev v2;
  - two runs each.
- **The preference readings are AI-assisted** (Claude; ChatGPT for the two-shot check) and **not blind**: the format shows the arm.
- **Gold v2 had been observed** before the formatting variants were designed.
- **Questions:** the dev sets were written by the developer; gold v2 comes from external Q&A sources.

## All earlier results are preserved

| Experiment | Records |
|---|---|
| Readability / two-shot | `2026-12-02_prompt_dev_*` (r0, r1, r2, the blind files, the ChatGPT preferences, `..._dev_decision.md`), `2026-12-02_prompt_gold-v2_*` (two runs, `..._final_report.md`) |
| m4-v6-fmt | `2026-12-02_prompt_dev2_*`, `..._dev2_report.md` |
| m4-v6-layout | `2026-12-02_prompt_dev3_*`, `..._dev3_report.md` |

## Consequences for the final evaluation

- Every final result is reported for the **deployed m4-v6-layout**, with m4-v6 (the previous `main` prompt) beside it where it was run on the same contexts.
- The out-of-scope behaviour is a stated limitation, measured on gold v2 (14 out-of-scope items).
- No further prompt optimisation (the author's instruction).
