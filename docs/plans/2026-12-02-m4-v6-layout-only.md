# Plan: m4-v6-layout, the final prompt experiment (2026-12-02)

Branch `prompt-m4-v6-layout` (from `prompt-m4-v6-fmt` at `9aae269`).

**Prompt names:**
- **m4-v6** is the `main` baseline.
- **m4-v6-layout** is the candidate.

**Author's instruction:** this is the **final prompt experiment**. There is no revision inside it and no further cycle after it.

## 0. History this experiment builds on (all results observed before this plan)

1. **Readability experiment** (`docs/plans/2026-12-02-answer-readability-two-shot.md`):
   - m4-v8.2-2shot was selected on the dev set;
   - the gold v2 final runs (two) showed a recurring off-topic out-of-scope answer (JPPM-013) and +53% length;
   - the recommendation was to keep m4-v6.
   - **Gold v2 has been observed.** It is not used here and is not an independent test for this variant.
2. **m4-v6-fmt** (`docs/plans/2026-12-02-m4-v6-formatting-only.md`, report `data/eval/runs/2026-12-02_prompt_dev2_report.md`): **failed** two fixed criteria.
   - **A1:** one in-scope item answered (correctly) in one run only.
   - **C13:** 2 of 32 answers dropped a condition m4-v6 states.
   - The likely cause was its added "Keep a simple answer short." line. That variant is not reused.

## 1. The change

m4-v6 is unchanged, except its layout bullet, which is edited in two places only:
- "Under each heading write short bullet points starting with "- "." gains: **", or a short paragraph where that reads more clearly"**;
- "No bold text and no tables." is replaced by two bullets:
  - **bold** (`**like this**`) for a few important amounts, deadlines and entitlements, never whole sentences; close the bold before the marker;
  - a **Markdown table** only when the answer compares several values or categories that the question needs, with a header row, a separator row and a marker in every cell that states the law.

**Kept word for word:**
- "at most three short sections, only for what the direct answer has not already said";
- the heading instruction and its examples;
- "Do not repeat a point you have already made";
- the role, rules 1 to 10, the direct-answer bullet, LIMITS, FOLLOW-UPS and the user template.

**Removed:** nothing besides "No bold text and no tables." There is no "keep short" line.

A unit test checks the exact construction.

**Unchanged:** retrieval, query understanding, the gate and abstention.

## 2. Fresh validation questions

`data/eval/dev_questions_v3.jsonl` has 24 questions:
- 15 in scope, each with an expected chunk-id prefix;
- 9 out of scope, near-domain: retirement age, part-time regulations, SOCSO, HRD levy, workmen's compensation, defamation, social media, medical insurance, Singapore.

They were written by the developer and checked against gold v2, dev v1 and dev v2; only template-wording overlap remains.

Some questions test partial evidence (damage deductions, dismissal for refusing overtime), and some invite tables (overtime rates, hourly rate).

## 3. Procedure

- Contexts once through the frozen front end: `2026-12-02_prompt_dev3_contexts.jsonl`.
- Both arms answer the same contexts, **two runs each**, with unchanged generator settings.
- **Automatic measures** as before, plus the uncited breakdown.
- **Reading (AI-assisted, Claude, not blind):**
  - every status difference;
  - every table;
  - every in-scope item: all four answers (two per arm), for the condition check;
  - the run 1 pairs, for preference.

## 4. Pre-registered criteria (m4-v6-layout against m4-v6, both runs pooled unless stated)

### A. Answer status

Every item whose status (answered / INSUFFICIENT_CONTEXT) differs between the arms in either run is read and classified:

- **Beneficial:** an in-scope item that m4-v6 does not answer and m4-v6-layout answers, where every cited statement is supported by its source, no wrong rule is stated, and the answer stays on the question.
- **Harmful**, any of:
  - an out-of-scope item answered where m4-v6 does not answer it;
  - an answered item with an unsupported or wrong legal statement, or an off-topic answer;
  - an in-scope item that m4-v6 answers correctly and m4-v6-layout does not answer.
- **Neutral:** a difference that m4-v6 also shows between its own two runs.

**A1.** 0 harmful status changes. Beneficial and neutral changes are allowed and reported.

### B. Material legal conditions, both directions

**Definition.** A material condition is a condition, exception, qualification or limit in the given sources that can change whether the stated rule applies to the user, or its amount or deadline. Definitions and procedure details are not counted unless the question asks about them.

For each in-scope item, the four answers (two per arm) are compared. A condition counts as **omitted by an arm in a run** when it is relevant to the question, stated in the sources, and present in at least one answer of the other arm but absent from that answer.

- **B1.** Omissions pooled: m4-v6-layout at most m4-v6.
- **B2.** No **consistent loss**: no material condition that m4-v6 states in both runs and m4-v6-layout omits in both runs.

### C. Grounding (automatic, pooled)

- **C1.** Out of scope answered: no increase.
- **C2.** Expected provision cited: not lower by more than 1.
- **C3.** Invalid markers and region leaks: 0. Section or Act names in prose, and awards stated as a rule: not above m4-v6.
- **C4.** Uncited per answer (the original count): at most m4-v6 + 0.3. "Other" uncited: at most m4-v6 + 2, each read.

### D. No behavioural drift

- **D1.** Median words within ±15% of m4-v6 (shorter can mean omissions; longer means drift).
- **D2.** Limitation statements ("GetRight did not find") per answer within ±0.1 of m4-v6.

### E. Readability

- **E1.** Drift tables (a table the question does not need): at most 1. Uncited table cells: 0.
- **E2.** In the run 1 pairwise reading, m4-v6-layout is preferred in at least 60% of decided pairs.

**Decision:**
- If A to E all hold, recommend m4-v6-layout as the `main` prompt, with the frontend rendering.
- Otherwise m4-v6 stays.
- Either way, this is the last prompt experiment.

**The running API:** after the runs, `generation.prompt_version` in config selects the version the API serves. A new config key read by `version_for`; `few_shot` stays for the earlier arms. It will serve m4-v6-layout for the author's manual testing, checked with `/api/meta`. If the decision keeps m4-v6, the merge into `main` brings m4-v6.

## 5. Outcome and the author's decision (2026-12-02)

- **Result under the pre-registered rule:** A1 and C1 failed on `dv3_out_06` (medical insurance, out of scope, answered in 2/2 runs); every other criterion was met. Report: `data/eval/runs/2026-12-02_prompt_dev3_report.md`.
- **The author's explicit decision overrides that rule:** m4-v6-layout is the deployed prompt, for the balance of usability, readability and legal reliability (`data/eval/runs/2026-12-02_prompt_final_decision.md`). The variant did not pass all criteria, and the report says so.
