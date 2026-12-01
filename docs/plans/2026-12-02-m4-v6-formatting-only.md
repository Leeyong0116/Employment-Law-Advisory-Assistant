# Plan: m4-v6-fmt, a formatting-only variant of m4-v6 (2026-12-02)

Branch `prompt-m4-v6-fmt` (from `prompt-m4-v7` at `88e7be1`).

**Prompt names:**
- **m4-v6** is the `main` baseline.
- **m4-v6-fmt** is the candidate.

**What the author asked for (2026-12-02):**
- keep the visual variety of the two-shot answers without its behavioural changes;
- no demonstrations, and no change to partial-answer behaviour;
- retrieval, query understanding and the gate are unchanged.

## 0. Gold v2 has already been observed

This variant was designed after the gold v2 results of the readability experiment had been read: the two-shot arm's recurring off-topic answer (JPPM-013) and +53% length (`data/eval/runs/2026-12-02_prompt_gold-v2_final_report.md`).

Consequences:
- Gold v2 is **not** an independent test for this variant.
- Any later gold v2 run of it must be reported as **post-hoc confirmation**, not as an unbiased evaluation.
- Validation here uses a **fresh development set** only.

## 1. The change (one Format bullet)

m4-v6 is unchanged word for word, except the second Format bullet.

**m4-v6:**
> Then add at most three short sections, only for what the direct answer has not already said. For each section, start the line with "## " and a plain heading, for example ... Under each heading write short bullet points starting with "- ". Do not repeat a point you have already made. No bold text and no tables.

**m4-v6-fmt** replaces it with three bullets:
- **Layout:** add only what the direct answer has not already said, in the layout that fits it. That is up to three short sections with "## " headings, short bullet points, or short paragraphs. Keep a simple answer short. Do not repeat a point.
- **Bold:** bold (`**like this**`) for a few important amounts, deadlines and entitlements, never whole sentences. Close the bold before the marker.
- **Tables:** a Markdown table only when the answer compares several values or categories that the question needs (for example leave or notice by length of service, or rates by pay basis). It needs a header row and a separator row, and a marker in every cell that states the law.

**Unchanged:**
- the role line;
- rules 1 to 10;
- the direct-answer bullet;
- the LIMITS and FOLLOW-UPS bullets;
- the user template.

A unit test checks that the m4-v6-fmt system text equals m4-v6 with only that bullet replaced. m4-v6 stays the default on this branch: `version_for` is not changed, so this is an experiment arm only.

## 2. Fresh development set

`data/eval/dev_questions_v2.jsonl` has 24 questions:
- 16 in scope, each with an expected chunk-id prefix;
- 8 out of scope, including near-domain ones (EPF, PERKESO, compassionate leave, a High Court appeal);
- written by the developer on 2026-12-02 for this check only;
- checked against gold v2 and dev v1: three near-duplicates were reworded, and topic overlap only remains.

Several questions invite a table (overtime limit, termination benefits by service, annual leave, holiday pay rates).

## 3. Procedure

1. Contexts once through the frozen front end (language gate, query understanding, retrieval with gate 0.0325): `2026-12-02_prompt_dev2_contexts.jsonl`.
2. Both arms answer the same saved contexts: **two runs each** (DeepSeek `deepseek-flash`, thinking on, temperature 0, seed 0, 4 workers).
3. **Automatic measures:** every Section 4 measure of the readability plan, plus the uncited breakdown.
4. **Reading:**
   - every table and every pair, judged by Claude;
   - **AI-assisted, not human, and not blind**: the format shows the arm.

## 4. Criteria (fixed before any run; m4-v6-fmt against m4-v6, the same contexts, both runs)

**A. Grounding and abstention preserved. All required.**
1. **Status:** no item has a different status (answered / INSUFFICIENT_CONTEXT) between the arms in both runs. A difference in only one run counts as noise only if m4-v6 itself differs between its two runs on that item.
2. **Out of scope answered:** no increase (pooled).
3. **In scope answered:** no decrease (pooled).
4. **Expected provision cited:** not lower by more than 1 (pooled).
5. **Invalid markers and region leaks:** 0.
6. **Section or Act names in prose, and awards stated as a rule:** not above m4-v6 (pooled).
7. **Uncited per answer** (the original count): at most m4-v6 + 0.3.
8. **"Other" uncited sentences** (the breakdown): at most m4-v6 + 2 (pooled), each read by hand.

**B. No behavioural drift. All required.**

9. **Median words:** at most m4-v6 + 15% (pooled).
10. **Limitation statements per answer** ("GetRight did not find"): at most m4-v6 + 0.1. The partial-answer behaviour must not change.

**C. Visual readability improved. All required.**

11. **Tables are used only where they fit:** at most one drift table pooled (a table the question does not need).
12. **Every table value cell has a marker:** 0 uncited table cells.
13. **In the pairwise reading:** m4-v6-fmt is preferred in at least 60% of decided pairs, and **no pair** loses a condition, exception or limitation that m4-v6 states.

**Decision:**
- If A, B and C all hold, recommend m4-v6-fmt as the `main` prompt, with the frontend rendering (`7de423f`).
- Otherwise m4-v6 stays, and the failed criteria are reported.
- No further prompt revision in this experiment.
