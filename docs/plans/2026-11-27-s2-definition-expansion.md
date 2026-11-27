# Plan: add relevant s.2 definitions to the context (2026-11-27)

Status: **draft, for the author's review.** Nothing built yet.

## Problem

Gold item JTKSM-16: "If a female employee miscarries after 22 weeks of pregnancy, is her husband eligible for 7 days of paid paternity leave?"
- Retrieval finds EA s.60FA(1): "paternity leave ... in respect of each confinement".
- The answer depends on the s.2 definition: "confinement" means parturition after at least 22 weeks of pregnancy, alive or dead (`EA1955_s2_1_def_confinement`).
- That definition is never added, so DeepSeek correctly replies "insufficient context".

Cause: expansion (`src/retrieval/expand.py`) adds definitions from the **same section** only and skips the interpretation section (s.2) on purpose, because s.2 is large (171 definitions across the five documents).

## What the data shows (simulation on the 2026-11-26 gold retrieval, read-only)

**Rule A: the term appears in a retrieved chunk (rare terms only).**
- Terms like "employee" or "wages" appear in almost every chunk, so only terms used in at most 5% of the document's chunks count (113 of 171 definitions).
- Even so, 43 answered items would get extra definitions, most of them noise: "medical officer", "Peninsular Malaysia", "guardian".
- Only 2 items gain a definition the gold set expects (JTKSM-16, SBH-043).
- Too broad on its own.

## Proposed rule (recommended): rule A, then a reranker check

1. **Candidates:** s.2 definitions of the same document whose term appears (word match, ignoring case) in a ranked statute chunk, rare terms only (5% rule above).
2. **Score each candidate with the same reranker against the question** (deterministic, as the award lane does). Keep at most **2** with score >= a definition threshold.
3. **Add them last:** after amendment, same-section and reverse expansion, inside the existing 12-chunk cap, with `added_because: "definition_for"` and the trigger chunk as `linked_from`. Every existing expansion therefore stays in place; definitions only fill free slots.
4. **Sarawak:** if an added Cap. 76 s.2 definition is `superseded`, also add its A1754 amending chunk (same rule as other superseded chunks), so an old definition never arrives without its amendment.
5. **Threshold:** chosen by a probe like `scripts/award_lane_probe.py`: print the candidate scores on the gold questions, read where on-point definitions ("confinement" for JTKSM-16) separate from noise ("medical officer"). Marked PROVISIONAL in config, like the award threshold.

What does not change:
- The gate, ranking, hit@5 and MRR: expansion runs after both.
- Awards.
- The prompt: definitions already have a block header.

Context grows by at most 2 blocks.

Cost: at most a handful of extra reranker pairs per question (about 10 to 50 ms, to be measured).

## Alternatives considered

- **Rule A alone, capped at 2:** cheap, but picks by term order rather than relevance, so it would often add "medical officer" instead of "confinement".
- **Match the question's words against the definition:** fails on JTKSM-16. The user writes "22 weeks", the Act writes "twenty-two weeks" and never uses the user's word "miscarries".
- **Index s.2 definitions higher in normal retrieval:** changes ranking and the gate for every question, so the gold v1 baseline would move. Rejected.

## Tests (TDD)

- Expander: a rare term in a retrieved chunk makes its s.2 definition a candidate; a common term (above 5%) does not; a definition from another document never does.
- Scoring: only candidates at or above the threshold are added, at most 2, highest score first.
- Order and cap: existing expansions unchanged; definitions go last; a full context (12 chunks) gets none.
- A superseded Sarawak definition brings its amending chunk.
- Regression: with the feature off (`retrieval.s2_definitions.enabled: false`), gold v1 retrieval records are identical (231/231, `scripts/compare_retrieval_runs.py`).

## Measures after the build

- Probe: candidate scores, chosen threshold, extra time.
- Gold v1 retrieval: ranked lists identical; which items gain a definition (expect JTKSM-16 and SBH-043, few others).
- Gold v1 answers on DeepSeek (summary script): JTKSM-16 should move from insufficient context to answered with s.60FA(1) and the definition cited. Check that no item loses an answer.

## Questions for the author

1. Rule A + reranker check (recommended), or rule A alone with a cap of 2?
2. Max 2 definitions per question: right number?
3. A config switch, default on after the probe?
