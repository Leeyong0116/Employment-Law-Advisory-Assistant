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
