# Devlog 2026-12-02: m4-v6-fmt, a formatting-only variant of m4-v6

Branch `prompt-m4-v6-fmt` (from `prompt-m4-v7` at `88e7be1`). Plan: `docs/plans/2026-12-02-m4-v6-formatting-only.md`. Report: `data/eval/runs/2026-12-02_prompt_dev2_report.md`.

## 1. Why

After gold v2, the author decided against the two-shot prompt (its recurring off-topic JPPM-013 answer, and +53% length), but wanted to keep the visual variety: bold, tables and adaptive layout.

**Gold v2 had been observed** before this variant was designed. It is not used here, and any later gold v2 run of this variant is post-hoc confirmation only.

## 2. Built (TDD)

- **`src/generation/prompt.py`:** `SYSTEM_RULES_V6_FMT` is m4-v6 with one Format bullet replaced (`V6_LAYOUT_BULLET` becomes `V6_FMT_LAYOUT_BULLETS`). The new bullets give:
  - adaptive layout, with sections still capped at three;
  - "Keep a simple answer short.";
  - bold for a few amounts, deadlines and entitlements;
  - tables for the comparisons the question needs, with a marker in every cell.
- **No demonstrations,** and no change to rules 1 to 10, the direct answer, LIMITS or FOLLOW-UPS.
- **Tests:** the variant equals m4-v6 with only that bullet replaced, and has no demonstrations.
- **Experiment arm only:** `version_for` is unchanged.
- **Fresh dev set:** `data/eval/dev_questions_v2.jsonl` (24, written by the developer). It was checked against gold v2 and dev v1, and three near-duplicates were reworded.
- **`scripts/prompt_experiment.py`:** a `dev2` mode, with its own files.
- **Tests:** backend 741.

## 3. Result (two runs each, identical contexts)

**Held:**
- out of scope answered 2/2 against 2/2;
- in scope answered 31 against 30 of 32;
- expected cited 31 against 30;
- no grounding flags;
- uncited 0.36 against 0.75;
- median words −13%;
- latency about 2 to 3 s lower;
- 4 tables, all appropriate, every cell marked;
- AI-assisted reading: preferred in 77% of decided pairs.

**Failed (criteria fixed in advance):**
- **A1:** one in-scope item (`dv2_in_13`) answered correctly in one m4-v6-fmt run, while m4-v6 gave INSUFFICIENT_CONTEXT in both runs.
- **C13:** in 2 of 32 in-scope answers (rest day s.59(1B); Sarawak annual leave, the 10% absence condition) the shorter m4-v6-fmt answer dropped a condition m4-v6 states. Each happened in one run of two.

**Outcome under the fixed rule:** m4-v6 stays. No revision made.

**Likely cause, untested:** the added "Keep a simple answer short." line.


## 4. The final prompt experiment: m4-v6-layout (2026-12-02)

**The author asked for a layout-only variant,** without "Keep a simple answer short.", as the final prompt experiment.

**Plan:** `docs/plans/2026-12-02-m4-v6-layout-only.md`, with criteria pre-registered in `f350ecc`:
- harmful against beneficial status changes;
- material conditions in both directions;
- drift of ±15%.

**Report:** `data/eval/runs/2026-12-02_prompt_dev3_report.md`.

**Built:**
- `m4-v6-layout` is m4-v6's layout bullet with two edits only: a short paragraph is allowed, and "No bold text and no tables." becomes the bold and table rules;
- a `generation.prompt_version` config key (`version_for`), so the API can serve any arm;
- a fresh dev set, `dev_questions_v3.jsonl` (24);
- a `dev3` mode in the script;
- tests: backend 744.

**Result (two runs each):**
- **No condition lost in either direction;** +12% words; 2 appropriate tables; preferred 5/5 decided pairs.
- **But A1 and C1 fail:** the out-of-scope `dv3_out_06` (medical insurance) is answered in both runs, honestly ("GetRight did not find"; the Sabah estate provisions are marked not yet in force), where m4-v6 declines it in both runs.

**Outcome:** under the pre-registered rule, **m4-v6 stays**. No further prompt experiments (the author's instruction).

**The running API** serves `m4-v6-layout` for manual testing (`generation.prompt_version`), checked with `/api/meta` and a live answer. Set `prompt_version: m4-v6` to serve the baseline.


## 5. The author's decision, the merge and the freeze (2026-12-02)

**Decision:**
- The author adopted **m4-v6-layout** as the deployed prompt, for the balance of usability, readability and legal reliability.
- **This is an explicit author decision overriding the pre-registered rule.** The variant did not pass all criteria: A1 and C1 failed on the medical-insurance out-of-scope question, answered in 2/2 runs.
- The samples were small, and all earlier results are kept.
- Record: `data/eval/runs/2026-12-02_prompt_final_decision.md`.

**Code:**
- `PROMPT_VERSION` = m4-v6-layout (the code default), and `generation.prompt_version: m4-v6-layout` in config;
- the other versions stay in `PROMPTS` as evaluated arms;
- 4 tests that checked m4-v7 / m4-v8 wording through the default prompt are now pinned to their own versions;
- backend 744, frontend 83, typecheck clean.

**Merge and freeze:**
- `main` was fast-forwarded to the prompt branches;
- tag `rag-freeze-final-2026-12-02`;
- the system guide, HANDOVER and CLAUDE.md are updated.

**Next:** the final evaluation on the deployed prompt (gold v2 answers, RAGAS).
