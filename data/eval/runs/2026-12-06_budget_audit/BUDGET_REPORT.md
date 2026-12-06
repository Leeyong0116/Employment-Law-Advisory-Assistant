# Budget audit: four LLM benchmarks (2026-12-06)

**Audit only.** No paid request was made: no generation, translation, rewriting or answer call. The only network calls were:
- free model-list GETs on all five providers;
- DeepSeek `GET /user/balance`;
- Anthropic `POST /v1/messages/count_tokens`, which Anthropic documents as free.

Nothing in production, the datasets or the prompts was changed. Nothing was committed or pushed.

## 1. Executive summary
- **All four experiments fit on expected cost.** The highest is Anthropic at USD 2.98. The full plan is A 40x2, B 20x2, C 20x2, plus D 15x1 with one configuration per provider.
- **On the strict worst case, Anthropic, OpenAI and Gemini do not fit.** The strict worst case means every request uses the largest input and the full output cap. It comes to USD 6.72 for Anthropic, 6.79 for OpenAI and 5.09 for Gemini. Experiment C alone is 3.6 for Anthropic and OpenAI.
- **The Anthropic margin is thin.** If the new models reason 2.5 times as long as DeepSeek, instead of the assumed 1.5 times, Anthropic's expected cost is 4.66.
- **DeepSeek does not have USD 5.** `GET /user/balance` shows USD 0.10 plus CNY 6.82, about USD 1.05 in total. DeepSeek's own spend is tiny (expected USD 0.04, worst 0.20) because its A, B and C baselines are reused. But any spend breaks the USD 1 reserve, and the same key serves the live demo.
- **The other balances cannot be read with an API key.** Anthropic, OpenAI, Gemini and ILMU show balances only in their consoles, so their USD 5 is an unverified assumption.
- **All five requested models exist as API model IDs:** `deepseek-flash`, `claude-sonnet-5-5`, `gemini-4-hydrogen`, `gpt-6.2-sol` and `ilmu-v3.1`. None is UNVERIFIED; some settings are (Section 2).
- **Recommendation:** keep the planned sizes, but run them behind four safeguards: a hard per-provider spend guard of USD 3.50, item-interleaved order, A, B and C before D, and D sized from measured costs. If the author wants a plan that cannot exceed USD 4 without a guard, use the strict fallback in Section 10.

## 2. Verified model IDs and settings
Full detail and sources: `model_verification.json`. Every ID was confirmed in the official docs and in that provider's `/models` list for this project's key.

| Requested | API model ID | Thinking / reasoning control | Temperature | Unverified points |
|---|---|---|---|---|
| DeepSeek Thinking ON | `deepseek-flash` | `thinking: {type: enabled}` (default on) | 0 accepted | Billing of reasoning tokens as output is not stated in the docs (inferred) |
| Claude Sonnet | `claude-sonnet-5-5` | `thinking: {type: adaptive}` + `output_config.effort` (default high). `budget_tokens` is rejected (400) | With thinking: not stated | Temperature |
| Gemini Hydrogen | `gemini-4-hydrogen` (stable, Nov 2026) | `thinking_level` low / medium / high / xhigh (default high) | Not stated | Whether thinking can be turned off; whether countTokens is free; free or paid tier of this key |
| GPT-6.2 Sol | `gpt-6.2-sol` (an API ID, not only a ChatGPT name) | `reasoning_effort` low / medium / high / xhigh / max; `none` rejected | **Not supported (omit)** | Default effort for GPT-6.2; tokenizer (o200k used as a proxy) |
| ILMU v3.1 | `ilmu-v3.1` | None documented; 0 reasoning tokens observed | 0 accepted | None |

Not substituted: `gpt-6.2-sol-healthcare`, `gpt-6.2-astra`, `gemini-4-live-translate` and `claude-sonnet-5` all appear in the model lists, but none was requested.

## 3. Official pricing (per 1M tokens)
| Model | Input | Cached input | Output (reasoning included) | Billing rules |
|---|---|---|---|---|
| `deepseek-flash` | USD 0.15 off-peak / 0.30 peak (cache miss) | 0.003 / 0.006 | 0.60 / 1.20 | Peak hours: 01:00 to 04:00 and 06:00 to 10:00 UTC on weekdays, which is 09:00 to 12:00 and 14:00 to 18:00 Malaysia time. Off-peak is half price. **This audit uses peak prices.** |
| `claude-sonnet-5-5` | USD 2.00 | Read 0.10; write 2.50 (5 min) / 4.00 (1 h) | 10.00 | Batch is 50% off. Prepaid, minimum USD 5. |
| `gemini-4-hydrogen` | USD 1.50 | 0.075 (implicit caching only) | 7.50 | A free tier exists, but its data "used to improve our products". Batch is 50% off. |
| `gpt-6.2-sol` | USD 2.00 | 0.10 | 10.00 | Batch is 50% off; Fast mode costs 2x. Hard spend limits can be set per project or key. |
| `ilmu-v3.1` | RM 4.00 | None | RM 16.00 | Before 8% SST. Failed requests are not billed. Credit is valid 12 months. |

Sources:
- [DeepSeek pricing](https://api-docs.deepseek.com/quick_start/pricing)
- [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- [Gemini pricing](https://aistudio.google.com/docs/pricing)
- [OpenAI pricing](https://developers.openai.com/api/docs/pricing)
- [ILMU pricing](https://docs.ilmu.ai/docs/models/pricing.md)

## 4. Budget assumptions
| Provider | Budget in the brief | Checked | Spend cap (keep USD 1 in reserve) |
|---|---:|---|---:|
| DeepSeek | USD 5 | **About USD 1.05** (USD 0.10 + CNY 6.82; `GET /user/balance`, is_available true) | **None**: the balance is already near USD 1 |
| Anthropic | USD 5 | Not readable by API (Console only) | 4.00 (assumed) |
| OpenAI | USD 5 | Not readable by API (dashboard only) | 4.00 (assumed) |
| Gemini | USD 5 | Not readable by API | 4.00 (assumed) |
| ILMU | USD 5 (about RM 21) | Not readable by API (Console only); about RM 0.10 was spent on 2026-12-05 | 4.00 (assumed) |

**Currency rates assumed (not looked up):** USD 1 = RM 4.20 and USD 1 = CNY 7.1. The CNY rate affects only the DeepSeek balance estimate.

## 5. Inventory (details: `dataset_inventory.json`, `prompt_inventory.json`)
**Prompts.** Every prompt is used unchanged and hashed in `prompt_inventory.json`.
- **A:** the author's translation prompt (`run_benchmark.py`, SYSTEM).
- **B:** the production resolver, `RESOLVE_RULES` in `src/generation/condense.py`. It has not changed since `0eadbde`, so the 2026-12-05 DeepSeek runs used the same text.
- **C:** the deployed answer prompt `m4-v6-layout`.
- **D:** all three prompts, chained.

**Datasets** (all frozen, hashes in `dataset_inventory.json`):
- **A:** `translation_set_v1.jsonl` (40 items).
- **B:** `noisy_set_v1.jsonl`, 30 in scope and 10 out of scope, everyday wording.
- **C:** `2026-12-02_prompt_gold-v2_contexts.jsonl`. Of its 77 gold v2 items, 57 reach generation: 52 in scope, 4 out of scope and 1 external.
- **D:** candidate sources are `gold_set_v2` and `rescue_fresh_v1`, plus non-English items. **All of these sets have been seen in earlier runs, and must be labelled so.**

**Previous results with usage records:**
- **A:** the DeepSeek and ILMU translation runs (2 runs each, full token counts).
- **C:** the DeepSeek answers on the saved contexts (2 runs: prompt tokens, completion tokens, reasoning tokens and latency).
- **B:** resolver token counts were never recorded, so they are estimated here from rendered prompts.

## 6. Token estimates
**How the counts were measured.** All counts come from the real prompts, rendered offline:
- **Answer prompts:** rendered from the 57 saved contexts. The local rendering matches DeepSeek's recorded `prompt_tokens` (o200k / DeepSeek = 0.98).
- **Anthropic:** measured with the free `count_tokens` endpoint. It counts **1.42 times DeepSeek's tokens** on the same text (range 1.36 to 1.51).
- **OpenAI:** o200k is used as a proxy, factor 1.0.
- **Gemini:** an **assumed** factor of 1.15, since no free count was verified.

**Output tokens.**
- **DeepSeek:** measured.
- **New models:** expected output = DeepSeek's measured output x tokenizer factor x **1.5**, an allowance because the reasoning lengths of these models are unknown.
- **Worst case:** the proposed output caps, which include reasoning:
  - 1,024 tokens for translation and rewriting;
  - 8,192 tokens for answers. DeepSeek's longest answer was 6,526 tokens, and its 95th percentile was 5,173.
- **Cached input:** assumed 0, which is conservative.

**Per request** (input mean / max, output mean / cap, estimated reasoning, USD expected / worst):

| Stage | Provider | Input mean / max | Output mean / cap | Reasoning (estimate) | USD per request, expected / worst |
|---|---|---|---|---|---|
| Translation | Anthropic | 263 / 304 | 301 / 1,024 | 248 | 0.0035 / 0.0109 |
| Translation | OpenAI | 177 / 334 | 212 / 1,024 | 175 | 0.0025 / 0.0109 |
| Translation | Gemini | 204 / 334 | 244 / 1,024 | 201 | 0.0021 / 0.0082 |
| Rewriting | Anthropic | 1,236 / 1,269 | 301 / 1,024 | 248 | 0.0055 / 0.0128 |
| Rewriting | OpenAI | 846 / 1,396 | 212 / 1,024 | 175 | 0.0038 / 0.0130 |
| Rewriting | Gemini | 973 / 1,396 | 244 / 1,024 | 201 | 0.0033 / 0.0098 |
| Answer | Anthropic | 2,552 / 4,386 | 4,024 / 8,192 | 3,557 | 0.0454 / 0.0907 |
| Answer | OpenAI | 1,795 / 4,825 | 2,834 / 8,192 | 2,505 | 0.0319 / 0.0916 |
| Answer | Gemini | 2,064 / 4,825 | 3,259 / 8,192 | 2,881 | 0.0275 / 0.0687 |
| Answer | DeepSeek (measured) | 1,795 / 2,931 | 1,889 / 6,526 | 1,670 | about 0.0028 / 0.0107 at peak |

## 7. Cost per experiment (USD, expected / worst)
| Experiment | Requests per new model | Anthropic | OpenAI | Gemini | DeepSeek | ILMU |
|---|---:|---:|---:|---:|---:|---:|
| A: translation, 40 x 2 | 80 | 0.28 / 0.87 | 0.20 / 0.87 | 0.17 / 0.65 | 0 (reused) | 0 (reused) |
| B: rewriting, 20 x 2 | 40 | 0.22 / 0.51 | 0.15 / 0.52 | 0.13 / 0.39 | 0 (reused) | not in B |
| C: answers, 20 x 2 | 40 | 1.81 / 3.63 | 1.28 / 3.66 | 1.10 / 2.75 | 0 (reused) | not in C |
| D: end to end, 15 x 1, one configuration | 36 expected / 45 worst calls | 0.66 / 1.71 | 0.46 / 1.73 | 0.40 / 1.30 | 0.04 / 0.20 | 0.003 / 0.07 (translation only) |

**Calls in D.** One end-to-end query is 2 or 3 calls, not 1:
- translation, only for non-English queries;
- the resolver, for every query;
- generation, only when the gate passes and the resolver does not stop the query.

The expected case assumes 9 of the 15 queries need translation and 12 reach generation. The worst case assumes all 15 do both. Retrieval and the reranker run locally and cost nothing.

## 8. Cost per provider (full plan: A, B, C and one D configuration)
| Provider | Expected | Worst | Expected under USD 4 | Worst under USD 4 |
|---|---:|---:|:---:|:---:|
| DeepSeek | 0.04 | 0.20 | Yes, but the USD 1 reserve breaks (balance about 1.05) | Yes, but the reserve breaks |
| Anthropic | 2.98 | 6.72 | **Yes** (4.66 if reasoning is 2.5x DeepSeek's) | **No** |
| OpenAI | 2.09 | 6.79 | **Yes** | **No** |
| Gemini | 1.80 | 5.09 | **Yes** | **No** |
| ILMU | 0.003 | 0.07 | Yes | Yes |
| **Total** | **6.91** | **18.87** | | |

Without D: Anthropic 2.32 / 5.01, OpenAI 1.63 / 5.06, Gemini 1.40 / 3.79.

## 9. Existing results that can be reused (no cost)
- **A, DeepSeek thinking on and ILMU v3.1:** same prompt, dataset, temperature 0, max_tokens 1024 and 2 runs. Files: `2026-12-05_ilmu_translation/results_raw_deepseek.jsonl` and `results_raw.jsonl`.
- **B, DeepSeek:** the production resolver with thinking off, 2 runs, on gold v2, noisy v1 and the fresh set. Files: `2026-12-05_normalise_e2e_run{1,2}.jsonl`, arm `A`. This is valid only if B uses the production resolver prompt unchanged and draws its 20 queries from those sets.
- **C, DeepSeek:** `m4-v6-layout` with thinking on, 2 runs on the saved contexts. Files: `2026-12-02_prompt_gold-v2_answers_m4-v6-layout{,_run2}.jsonl`. Valid if the 20 C queries are drawn from the 57 saved contexts.
- **D reference:** the current production run, end to end at gate 0.01, on gold v2 (`2026-12-05_gateB_gold-v2.jsonl`).

## 10. Recommended sizes and final feasible plan
**Common sets.** Every model gets the same items, and each set is fixed by a written rule before any run:
- **A:** all 40 items x 2 runs (the full frozen set; no sampling).
- **B:** 20 items x 2 runs from `noisy_set_v1`: 15 in scope and 5 out of scope, stratified by topic. All models use the production resolver prompt, unchanged.
- **C:** 20 items x 2 runs from the 57 saved contexts:
  - all 5 out-of-scope and external items, because these test refusal;
  - 15 in-scope items, stratified by topic and difficulty.
  - Hard items stay in.
- **D:** 15 queries x 1 run, mixing English and non-English, with expected-scope and out-of-scope items. It runs only after A to C, using only shortlisted configurations, and the same 15 queries go to every configuration.

**Settings for fairness** (the author's decision; my recommendation):
- **A, C and D answers:** each model at high reasoning. That is DeepSeek thinking on (default), Claude adaptive with effort high (default), Gemini `high` (default), and GPT `reasoning_effort: high`, which must be set because GPT-6.2's default is not stated.
- **B:** each model at its lowest available reasoning, recorded per model. DeepSeek is off, as in production. Claude can omit thinking. GPT-6.2 and Gemini 4 cannot go below `low`. This asymmetry is a limitation.
- **Output caps:** identical for all models: 1,024 / 1,024 / 8,192. A truncated reply (finish reason length) is recorded as a failure and never retried with a larger cap.

**Safeguards** (these make the expected plan safe):
1. **Spend guard.** The runner adds up the cost from each response's usage at list price and stops a provider at **USD 3.50**. Where available, also set a provider-side hard limit. OpenAI documents project and key spend limits; check the Anthropic and Gemini consoles.
2. **Interleaved order.** Each item goes to every model before the next item starts. If a guard stops one provider, the completed items are still a common set for all models, so fairness holds.
3. **Phasing.** Run A, then B, then C. Re-estimate D from the measured per-request costs of C, then size D, using one common size for all configurations.
4. **DeepSeek top-up.** Top up DeepSeek manually before D, because the demo depends on the same key. This is the author's decision; nothing is recharged automatically.

**Strict fallback (fits USD 4 at worst case without relying on the guard):**
- **Sizes:** A 40x2, B 20x2, C **14x2**, no D in this budget.
- **Worst case:** Anthropic 3.92, OpenAI 3.96, Gemini 2.97.
- **Expected:** Anthropic 1.77, OpenAI 1.24, Gemini 1.07.
- Reducing C to 1 run instead does not fit: Anthropic 4.91 at worst case with D.

## 11. Missing resources
- Pre-registered 20-item subsets for B and C, and the 15-item mixed-language D set.
- Gold rewrites for B. Scoring must reuse the normalise criteria: facts kept, no added Act or number, and hit@5 after local retrieval.
- Human reference translations for A. The existing A scores are Claude's, not a bilingual reviewer's.
- A D harness. Production has no translation stage (the language gate refuses non-English input), so D needs an isolated script.
- Runner scripts for Anthropic, OpenAI and Gemini. The `.env` key names are misspelled (`ANTROPIC_API_KEY`, `OPNEAI_API_KEY`), so SDK defaults will not find them.
- Balance checks for Anthropic, OpenAI, Gemini and ILMU (consoles).
- Any LLM judge (RAGAS or scoring) is **not costed here**. The judge model is still undecided.

## 12. Risks and limitations
- **Estimates, not measurements, for the three new models:**
  - their reasoning length is unknown, hence the 1.5x allowance;
  - the Gemini tokenizer factor is assumed;
  - the GPT tokenizer is a proxy.
- **Saved C contexts:** they were built at gate 0.0325. Production is now at 0.01, so items that pass only at 0.01 are absent. The comparison is still fair, since every model gets identical contexts.
- **GPT-6.2 cannot take temperature 0, and DeepSeek is not deterministic at 0.** Reproducibility differs by model, so report run-to-run agreement for each.
- **Claude's tokenizer** produces 1.42 times DeepSeek's tokens. The same token cap therefore allows Claude less text.
- **Gemini free tier:** if this key is on the free tier, Gemini costs nothing, but its data may be used by Google. The queries are synthetic and the statutes public, so the risk is low; it is still the author's call.
- **DeepSeek peak and off-peak prices** differ by 2x. Peak was used throughout.
- **Seen data:** all candidate sets were used before. Label them as previously seen.
- **No legal-correctness claim** follows from any of these benchmarks without independent legal review.

## Files
- `BUDGET_REPORT.md`
- `cost_estimates.json`
- `model_verification.json`
- `dataset_inventory.json`
- `prompt_inventory.json`
- `token_measurements.json`
- `compute_costs.py` (reproduces `cost_estimates.json` offline)
- Devlog: `docs/devlog/2026-12-06_budget-audit.md`
