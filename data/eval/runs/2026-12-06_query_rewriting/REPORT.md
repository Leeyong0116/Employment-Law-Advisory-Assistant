# Experiment B: query rewriting benchmark (2026-12-06)

**Isolated experiment.** No production code, prompt, database, index or retrieval setting was changed. Nothing was integrated or committed.

## Setup
- **Queries:** 20 frozen items from `noisy_set_v1.jsonl` (sha256 `6226cd06…`, unchanged), selected by the rule in `selection.json`: every second in-scope item (15) and every second out-of-scope item (5), in file order.
  - Coverage: informal English, Manglish (9 items), abbreviations, typos, fragments, legal terms and one ambiguous verb ("cut salary").
  - **No pure Malay** is included, because the gold set has no labelled Malay questions.
- **Prompt:** the production rewriting prompt (`RESOLVE_RULES` in `src/generation/condense.py`, template sha256 `7a44f4f0…`, unchanged).
  - Every model received the identical system text and `No earlier conversation.\n\nLatest question: <query>`.
  - Every reply was parsed by the production parser and its checks (`parse_resolution`), exactly as production does.
- **Models** (settings in `model_configs.json`):
  - **DeepSeek `deepseek-flash`:** reused, not called. These are the production resolver runs of 2026-12-05 (normalise experiment, arm A: thinking off, temperature 0, 2 runs).
    - Re-running DeepSeek's stored rewrites today gave the same top 5 for all 38 searched queries, so the baseline is fully comparable.
  - **Claude `claude-sonnet-5-5`:** thinking `between_tools`, effort `low`.
  - **GPT `gpt-6.2-sol`:** `reasoning_effort: low`.
  - **Gemini `gemini-4-hydrogen`:** `reasoning_effort: low`, through the OpenAI-compatible endpoint.
  - For all three new models: output limit 1,024 tokens, and no temperature (unsupported).
- **Retrieval:** the existing production pipeline, unchanged:
  - bge-m3 dense plus BM25, then RRF, then `BAAI/bge-reranker-large`;
  - the existing index, gate 0.01, and the reranked top 5.
  - The original queries and every rewrite went through the same function (`evaluate.py`).
  - Metrics are at K = 5 against the gold `expected_chunk_ids` of the 15 in-scope items.
  - CLARIFY means nothing is searched, as in production: the user is shown options instead.
- **Run:**
  - **Main run:** 120 of 120 calls succeeded, with no retries and no failures.
  - **Earlier, aborted run:** 8 calls made before your pause, kept in `aborted_prestop_results_raw.jsonl` (you said this is fine).

## Results
**Manual scoring.** I scored the run-1 outputs and read the run-2 differences, on a 1 to 5 scale where 5 is the default and every deduction has a stated reason.
- Not a human review.
- A Claude model is among the arms, so self-preference is possible.
- The automatic metrics come from the pipeline and are separate from my scores.

| Measure | Original query | DeepSeek (reused) | Claude Sonnet 5.5 | GPT-6.2 Sol | Gemini 4 Hydrogen |
|---|---:|---:|---:|---:|---:|
| **Manual** meaning preservation | n/a | **5.00** | 4.90 | **5.00** | 4.85 |
| **Manual** legal terminology | n/a | 5.00 | 5.00 | 5.00 | 5.00 |
| **Manual** retrieval intent | n/a | 4.95 | **5.00** | 4.95 | 4.95 |
| **Manual** clarity | n/a | 4.95 | **5.00** | **5.00** | **5.00** |
| **Manual** completeness | n/a | 4.95 | **5.00** | **5.00** | 4.90 |
| **Manual** mean | n/a | 4.97 | 4.98 | **4.99** | 4.94 |
| Unsupported legal assumptions | n/a | **0** | 1 | **0** | 1 |
| Changed facts or invented terms | n/a | **0** | **0** | **0** | 1 |
| Format compliance (both runs) | n/a | 20/20, 20/20 | 20/20, 20/20 | 20/20, 20/20 | 20/20, 20/20 |
| Rewrites rejected by production checks | n/a | 0 | 1 per run | 0 | 0 |
| Decisions per run (keep / rewrite / clarify) | n/a | 1 / 18 / 1 | 1 / 19 / 0 | 0 / 19 / 1 | 0 / 20 / 0 |
| **Auto** Recall@5 | 0.833 | 0.833 | **0.900** | **0.900** | **0.900** |
| **Auto** Precision@5 | 0.200 | 0.200 | **0.213** | **0.213** | **0.213** |
| **Auto** MRR@5 | **0.783** | 0.744 | 0.767 | 0.767 | 0.767 (run 2: 0.756) |
| **Auto** nDCG@5 | 0.793 | 0.763 | **0.796** | **0.796** | **0.796** (run 2: 0.787) |
| **Auto** Hit@5 | 0.867 | 0.867 | **0.933** | **0.933** | **0.933** |
| In scope, passing the gate | 14/15 | 14/15 | **15/15** | **15/15** | **15/15** |
| Out of scope, passing the gate (lower is safer) | 1/5 | 2/5 | 2/5 | **0/5** (run 2: 1/5) | 2/5 |
| Identical text in both runs | n/a | 16/20 | 11/20 | 10/20 | 6/20 |
| Latency, median / P95 | n/a | not comparable (*) | 1.8 / 2.4 s | 1.7 / 2.6 s | 2.4 / 3.9 s |
| Cost of 40 calls | n/a | 0 (reused) | USD 0.115 | USD 0.079 | USD 0.119 |
| Cost per 1,000 rewrites | n/a | about USD 0.3 (**) | USD 2.88 | USD 1.98 | USD 2.98 |

(*) The 2026-12-05 DeepSeek latencies were measured with 6 parallel workers and two arms at once, so they can't be compared with these.

(**) Estimated: about 850 input and 30 output tokens per call at peak price. Never measured.

## Answers to the report questions
- **Best rewriting quality:** GPT-6.2 Sol (manual mean 4.99). It changed no facts and made no unsupported assumption; its only deduction is one CLARIFY. Claude (4.98) and DeepSeek (4.97) are within one item of it.
- **Best actual retrieval:** a tie between Claude, GPT and Gemini (Recall@5 0.900, Hit@5 0.933, 15/15 passing the gate). GPT is also the only model that let no out-of-scope query through the gate in run 1.
- **Best meaning preservation:** DeepSeek and GPT (5.00).
- **Best legal terminology:** all four map the everyday words correctly: boss to employer, sacked to dismissed, maid to domestic servant, "PEA" to private employment agency. The exception is DeepSeek, which kept "PEA" as written.
  - Claude is the most legalistic. For example, it rewrote "unfairly sacked" as "dismissed without just cause or excuse", the IRA s.20 wording. That wording is accurate, but it is not the user's.
- **Best cost-performance:** DeepSeek, at almost no cost, with no meaning errors and the same retrieval on 19 of 20 items. GPT is the cheapest of the new three (USD 1.98 per 1,000) and the cleanest.

**Does rewriting improve retrieval over the original query?** Barely, on this set.
- 19 of 20 items retrieve the same correct provision with or without rewriting.
- **The whole Recall and Hit gain comes from one item:** SBH-027, "can boss cut salary for uniform or room rent?".
  - The original query fails the gate.
  - The three new models rewrote it as a wage deduction and found the provision.
  - DeepSeek answered CLARIFY. That is a designed production behaviour (the user picks a meaning, which is then searched), not a retrieval failure. But the prompt's own rule 0 names uniforms as a deduction example, so the new models followed the rule more closely.
- **Rewriting slightly lowers the rank of the right provision on two items,** so MRR is highest for the original query (0.783):
  - JTKSM-34: from rank 1 to rank 2 or 3;
  - SWK-092: from rank 2 to rank 3 for Claude and Gemini.
- **Rewriting lets more out-of-scope questions through the gate.** SBH-033, "company shutdown, monthly salary staff still get paid?", passes the gate once rewritten by DeepSeek, Claude or Gemini. GPT answered CLARIFY instead.

## Failure cases and examples
- **Gemini, NOISY-RDT-006, run 1: changed a fact.** "offer letter say i must give 1 month notice" became "My **employment contract** states...", twice. Run 2 kept "offer letter".
- **Claude (both runs) and Gemini (run 1), NOISY-RDT-009: narrowed "leaving" to "resigning".** The prompt says not to narrow the question.
- **Claude, NOISY-SWK-092: changed a number.** "if workers agree" became "if **an employee** agrees", turning the plural into a singular.
- **Gemini, NOISY-JTKSM-44: dropped a detail.** "JTKSM DG" became "Director General of Labour", losing JTKSM.
- **DeepSeek, NOISY-SBH-022: dropped a word.** "latest when must boss pay salary" became "When must an employer pay wages?", losing "latest".
- **DeepSeek, NOISY-SBH-010: kept an abbreviation.** "how to apply PEA licence" was kept as written (KEEP), against rule 2.
- **GPT, NOISY-SBH-033: unnecessary CLARIFY (both runs).** It asked "temporary shutdown or permanent closure?", a distinction the user did not raise.
- **Claude, NOISY-JTKSM-19: rewrite rejected by the production check.** Its rewrite ("…instead of one continuous period") added the word "one", so production searched the user's own text instead. Retrieval was unaffected.
- **No legal conclusions.** No model stated a legal conclusion, such as saying the employer acted unlawfully.

## Limitations
- **Small, previously seen set:** 20 queries (15 with gold labels), all from a set used in earlier experiments. No statistical significance is claimed; most differences come down to one item.
- **One scorer:** the manual scores are mine, not a human's or a lawyer's, and a Claude model is among the arms.
- **Settings differ between arms:**
  - DeepSeek ran with thinking off at temperature 0;
  - the new models ran at their lowest reasoning setting and default temperature, and their wording varies between runs (6 to 11 of 20 identical).
- **No pure Malay,** and only single-turn questions: no follow-ups.
- **Retrieval metrics use the top 5 only,** with binary relevance from the gold `expected_chunk_ids`.

## Spending
| Provider | Estimated | Actual main run (USD) | Earlier 8 calls (USD) |
|---|---:|---:|---:|
| Anthropic | 0.12 | 0.1152 | 0.0089 |
| OpenAI | 0.08 | 0.0791 | 0.0038 |
| Gemini | 0.12 | 0.1192 | 0.0093 |
| DeepSeek | 0 | 0 | 0 |

- **Total for Experiment B:** USD 0.3355.
- **Cumulative today, translation plus rewriting:**

  | Provider | USD |
  |---|---:|
  | Anthropic | 0.198 |
  | OpenAI | 0.130 |
  | Gemini | 0.344 |

- All are far below USD 3.50. These are list prices worked out from the returned usage, so confirm them in the provider consoles.

## Files
- `selection.json`, `selected_queries.jsonl`: the frozen queries and the rendered prompts.
- `model_configs.json`
- `run_rewriting.py`, `results_raw.jsonl`, `run.log`, `run_status.json`: the paid stage.
- `evaluate.py`, `evaluated.jsonl`, `retrieval_metrics.json`: parsing and retrieval, offline.
- `summary.json` (with the scores and reasons), `cost_breakdown.json`, `failures.json`.
- The aborted run: `aborted_prestop_results_raw.jsonl`, `aborted_prestop.log`.
- `prepare.py`
- Left over from the expanded scope and never completed: `prepare_checks.py` (yours to delete).

## Decision (author, 2026-12-06): experiment closed
1. **The current production rewriter stays.** That is DeepSeek `deepseek-flash` through the production resolver.
   - Production runs the rewriter with thinking **off** (`generation.resolver_overrides`, since 2026-12-01), and this baseline was thinking off too.
   - The author's message said "Thinking ON". This was recorded as "keep the current production rewriter", and the setting was not changed. If thinking on was meant, that would be a configuration change for the author to decide.
2. **GPT-6.2 Sol is recorded as the strongest alternative candidate.** It is not integrated.
3. **Everything is preserved:** results, prompts, datasets, this report and the devlog. No files were deleted.
4. **Production is unchanged.** No paid calls were made after the run.
