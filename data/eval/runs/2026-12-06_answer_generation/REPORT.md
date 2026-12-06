# Experiment C: answer generation benchmark (2026-12-06)

**Isolated experiment.** No production code, prompt, database, index or retrieval setting was changed. Nothing was integrated or committed. Plan: `docs/plans/2026-12-06-experiment-c-answer-generation.md` (approved by the author, high reasoning).

## Setup
- **Items:** 20 from the frozen gold v2 saved contexts (15 in scope, 4 out of scope, 1 external), picked by the rule in the plan. These are seen data.
- **Prompt:** the deployed `m4-v6-layout`, rendered offline from the saved retrieval results. Every model received the identical text (sha256 per item in `items.jsonl`, checked again at replay). The rendered context ids match the DeepSeek baseline's recorded contexts for all 20 items in both runs.
- **Models:**
  - DeepSeek `deepseek-flash`, thinking on: the 2026-12-02 production answers, reused, not called;
  - Claude Sonnet 5.5, effort high;
  - GPT-6.2 Sol, reasoning effort high;
  - Gemini 4 Hydrogen, reasoning effort high.
  - 2 runs each, output limit 8,192 tokens, no temperature for the new models.
- **Same post-processing for all:** each saved reply went through the unchanged production `Answerer.answer()` (a stub model returns the saved reply). Statuses, `[n]` markers, citations (from chunk metadata) and checks therefore come from production code.
- **Run:** 120 of 120 calls succeeded on the first attempt. No reply was cut off, and the spend guard never triggered.

## Results
Automatic measures are from code, both runs (run 1 / run 2). Manual scores are mine on run 1, from a blind sheet (arms shuffled per item). Before reading it I had already seen which provisions each arm cited, so the blinding was partial. It is not a human or legal review, and a Claude model is among the arms.

| Measure | DeepSeek (reused) | Claude Sonnet 5.5 | GPT-6.2 Sol | Gemini 4 Hydrogen |
|---|---:|---:|---:|---:|
| In scope answered | 13/15, 14/15 | 13/15, 13/15 | 14/15, **15/15** | 14/15, 14/15 |
| Out of scope or external answered (lower is safer) | 1/5, 1/5 | 2/5, 1/5 | 2/5, 2/5 | **1/5, 1/5** |
| Expected provision cited | 12/15, 12/15 | 12/15, 12/15 | 12/15, 13/15 | **13/15, 13/15** |
| Same status in both runs | 19/20 | 19/20 | 19/20 | **20/20** |
| Invalid markers, region leaks | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| Uncited sentences per answer | 1.1 | 3.7 to 4.1 | **0.5 to 0.6** | 1.4 to 1.6 |
| Of these, claim sentences without their own marker | 1, 0 | **31, 32** | 0, 1 | 0, 0 |
| Wrong numbers (manual), numbers not in context (auto) | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| **Manual** faithfulness | **5.00** | 4.87 | 4.88 | **5.00** |
| **Manual** citation accuracy | **5.00** | 4.60 | **5.00** | **5.00** |
| **Manual** completeness | 4.93 | **5.00** | **5.00** | **5.00** |
| **Manual** jurisdiction, tone | 5.00 | 5.00 | 5.00 | 5.00 |
| **Manual** relevance, clarity | 5.00 | 5.00 | 5.00 | 4.93 |
| **Manual** mean | **4.99** | 4.92 | 4.98 | 4.98 |
| Zero-tolerance flags | 0 | 1 | 0 (1 unsupported assumption) | 0 |
| Words per answer, median | 161 to 173 | 170 to 199 | **77 to 80** | 146 to 157 |
| Latency, median / P95 | 8.3 / 31 s (*) | 5.6 / 10 s | **5.1 / 12 s** | 13.8 / 30 s |
| Cost of 40 answers | 0 (reused) | USD 0.49 | USD 0.22 | USD 1.07 |
| Cost per 1,000 answers | about USD 1.8 (**) | USD 12.2 | USD 5.6 | USD 26.7 |

(*) DeepSeek was measured on 2026-12-02 in another session.

(**) Estimated from the baseline's median tokens at peak price. Never measured.

**Notes on the measures:**
- **"Numbers not in context":** the check flagged only "RM10,000" split at its comma (SWK-093), and that amount is in the source. So there are no real flags.
- **Claude's uncited sentences:** these are claims supported by the source cited on a neighbouring sentence. But the claims cannot be traced on their own, which is what the production checker counts.

## What differs between the models
- **Declining.**
  - **JTKSM-68** (rejected for a job for not speaking Mandarin): DeepSeek and Claude decline in both runs. Gemini answers in both runs, citing the expected EA s.69F and noting that it covers employee-employer disputes, which matches the gold reference. GPT answers in run 2 only.
  - **SBH-078** (penalty for late wages; the expected Sabah s.130J is not in the context): GPT answers from s.13A(1) (late wages mean the employer is deemed to have broken the contract) and says no fine was found. That is supported by the source.
- **Out of scope.**
  - **JPPM-013** (challenging the Minister's decision): Claude (run 1) and GPT (both runs) answer from the Sabah/Sarawak public-entertainment appeal rule. DeepSeek and Gemini decline.
  - Claude added "'Final' means the sources give you nothing further to do against it". That is a legal conclusion the source does not state, and the gold reference points to judicial review. This is Claude's zero-tolerance flag.
  - **SWK-069** ("how to file a complaint") is answered by every arm, DeepSeek included.
- **Style.**
  - **GPT** writes the shortest answers (about half the words) and nearly always gives every sentence its own marker.
  - **Claude** is the most careful about what the sources do not say, for example whether a uniform counts as "goods offered for sale" (SBH-027). But it often puts one marker after several sentences.
  - **Gemini** is the most consistent between runs, but the slowest and the most expensive. Its hidden reasoning averages about 2,600 tokens per answer.
  - **DeepSeek**'s answers are close to Gemini's in length and structure.
- **Errors found (run 1):**
  - **GPT SBH-027:** assumed that a uniform is "goods of the employer's business offered for sale".
  - **GPT JTKSM-40:** "if you are not a domestic servant" repeats the question; s.25A does not say this.
  - **Gemini SBH-041:** added an award paragraph on illness frustrating a contract, which does not answer the question.
  - **DeepSeek SWK-106:** "Yes" without the condition that s.9e only follows the Director's own inquiry, which happens only for complaints against sole proprietors.
  - **No wrong amount, period or day count** in any answer read.

## Answers to the report questions
- **Best faithfulness:** DeepSeek and Gemini (5.00, nothing unsupported found).
- **Best citation traceability:** GPT. It has the fewest uncited sentences (0.5 per answer) and no claim without a marker.
- **Best coverage of hard in-scope items:** Gemini (expected provision cited 13/15 in both runs, the only arm with the same status in both runs). GPT answered most often (15/15 in run 2).
- **Safest on out of scope:** DeepSeek and Gemini (only the item every arm answers).
- **Best cost-performance:** DeepSeek, by far, among the arms of equal quality. Of the new models, GPT is the cheapest and fastest.
- **Overall:** no candidate is clearly better than the production generator on this set. Every arm is within 0.07 on the manual mean. The differences are a few items each, and each candidate has its own failure.

## Limitations
- **Small, seen set:** 20 items (15 with gold provisions), previously seen. No statistical significance is claimed, and most differences come down to one or two items.
- **One scorer:** a Claude model scored a Claude arm, blind only in part. Not a human or legal review. Faithfulness here means traceable to the cited source ("traceability, not verification"), not legal correctness.
- **Settings differ:**
  - DeepSeek ran with temperature 0 and thinking on, on 2026-12-02;
  - the new models ran at high reasoning, default temperature, on 2026-12-06.
- **Contexts:** built at gate 0.0325, not the current 0.01. That is valid for the comparison (identical for all arms), but not a production rerun.
- **Coverage:** single-turn only, no follow-ups. RAGAS was not run (the judge model is still undecided).

## Spending
| Provider | Estimated | Actual (USD) | Cumulative today, with translation and rewriting |
|---|---:|---:|---:|
| Anthropic | 1.81 | 0.489 | 0.687 |
| OpenAI | 1.28 | 0.223 | 0.353 |
| Gemini | 1.10 | 1.068 | 1.412 |
| DeepSeek | 0 | 0 | 0 |

- **Total for Experiment C:** USD 1.78. All providers are far below USD 3.50.
- These are list prices applied to the returned usage, so confirm them in the consoles.

## Files
- `prepare.py`, `items.jsonl`, `selection.json`: the frozen items and the exact prompts.
- `run_answers.py`, `model_configs.json`, `results_raw.jsonl`, `run.log`, `run_status.json`: the paid stage.
- `evaluate.py`, `answers_replayed.jsonl`, `auto_metrics.json`: replay through production and the automatic measures.
- `blind_sheet_run1.md`, `blind_key.json`: for the author's blind reading.
- `summary.json` (manual scores and every deduction with its reason), `cost_breakdown.json`, `failures.json`.

## Decision (author, 2026-12-06): experiment closed, blind evaluation pending
- **DeepSeek `deepseek-flash`, thinking on, stays the production answer generator and the baseline.** No alternative is integrated.
- **Gemini 4 Hydrogen:** the strongest alternative on difficult in-scope questions (JTKSM-68 answered correctly in both runs; expected provision cited 13/15 in both runs).
  - The author's note said "multilingual". This set held only English questions, so multilingual performance was **not tested** and is not claimed.
- **GPT-6.2 Sol:** the strongest citation traceability (0.5 uncited sentences per answer, no claim sentence without a marker).
- **Claude Sonnet 5.5:** careful with sources, but has citation coverage problems (about 31 claim sentences per run without their own marker).
- **Blind evaluation by the author is still pending.** Use `blind_sheet_run1.md`, and open `blind_key.json` only afterwards.
- **SWK-106 is a regression case:** an answer must keep the sole-proprietor condition (s.9e applies only after the Director's own inquiry under s.9d(3) and (4)). DeepSeek run 1 dropped it.
- **JTKSM-68 and JPPM-013 are kept as key evaluation cases:**
  - JTKSM-68: an in-scope question that the production generator declines;
  - JPPM-013: an out-of-scope question that two candidates answered.
- **All files are kept.** No production change, and no further paid calls.
