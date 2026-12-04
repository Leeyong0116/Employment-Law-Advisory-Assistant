# Devlog 2026-12-05: resolver prompt revision experiment (read-only)

No production file changed; nothing committed; frozen baseline, threshold 0.0325 and config untouched. Prompt B was built inside the experiment script from the production `RESOLVE_RULES` by three exact replacements, run through the same model object (DeepSeek, thinking off, temperature 0) and the same parser and checks (`condense.parse_resolution`). Each arm ran twice per question.

Files: `data/eval/runs/2026-12-05_resolver_prompt_exp_results.json`, `..._script.py`, `2026-12-05_resolver_prompt_B_rules.txt` (prompt B in full).

## Why the current resolver keeps fluent everyday English
- Rule 1 allows KEEP for "clear English ... no misspellings, abbreviations or informal words": a well-written sentence with "salary" or "after office hours" meets it, and rule 2 ("even when it is spelled correctly") comes second.
- Rule 2 maps single words (boss: employer), never an everyday description to the legal concept (after office hours: overtime).
- No rejected rewrite became KEEP on the frontend or dev questions: the model itself chose KEEP.

## Prompt B (three edits)
1. Rule 1: KEEP only if every word naming the matter is already the legal word; fluent English is not enough.
2. Rule 2: name the legal matter an everyday description clearly refers to, in the sentence; never append keywords.
3. New rule 4: keep the actual topic (EPF, SOCSO, PERKESO, tax, loans, rent); no characterisation the user did not state.

## Results (run 1; run 2 the same except where noted)

| Set (development data, previously seen) | In scope passing A to B | Passing with the right provision in top 5 | Out of scope passing A to B |
|---|---|---|---|
| dev30 (Claude-authored) | 14/20 to 18/20 | 14 to 17 | 0/10 to **1/10** (EPF) |
| the five frontend failures, 8 wordings | 2/8 to 3/8 | 2 to 3 | - |
| gold v2 | 53/60 to 53/60 | 50 to 50 | 4/14 to 4/14 |
| noisy v1 | 28/30 to 28/30 | 26 to 26 | 2/10 to **3/10** (shutdown wages) |

- KEEP / REWRITE: dev30 24/6 to 11/19 (run 2: 8/22); five 7/1 to 6/2; gold v2 71/6 to 66/11.
- Hit@5 / MRR: dev30 17 to 18 / 0.597 to 0.671; gold v2 54 to 54 / 0.773 to 0.762; noisy 27 to 27 / 0.783 to 0.783.
- Helped: GH-IS-03 (damage deduction, now passes at rank 1), IS-07 (rest day, rank 3 to 1), IS-19 (maternity), F3-fe (salary to wages, 0.022 to 0.038).
- Harmed: GH-OS-01 EPF and NOISY-SBH-033 shutdown wages now pass (topic kept, but "wages" lifts the s.24 / Sabah scores over 0.0325); NOISY-SBH-027 (uniform deduction) now CLARIFY in both runs; GH-IS-11 passes without s.13(1) anywhere in the top 20.
- Unchanged: CLARIFY cases 3/3 per arm, multi-turn carry-over 9/9 per arm.
- The five frontend failures stay KEEP under B in 5 of 8 wordings: the strengthened rule does not change the model's decision on them.

## Conclusion
Not worth implementing. It does not fix the failures that motivated it (1 of 5 frontend wordings, F3-fe, which passes only just), and across all labelled sets it adds 4 in-scope passes for 2 new out-of-scope passes. Recorded as a limitation: fluent everyday English that the resolver keeps scores low on the reranker, and normalising out-of-scope questions towards statutory words can lift them over the gate.
