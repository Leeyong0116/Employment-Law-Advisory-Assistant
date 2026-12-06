# Experiment C proposal: answer generation benchmark (2026-12-06)

**Status:** approved by the author 2026-12-06 ("ok proceed", recommended options) and run. Results: `data/eval/runs/2026-12-06_answer_generation/REPORT.md`.

## 1. The existing answer pipeline (inspected)
1. **Prompt.** `src/generation/answer.py` `Answerer.answer(result, original)` takes a saved `RetrievalResult`. It builds the prompt with `build_prompt(result, jurisdiction_notes, original)`, using the deployed prompt `m4-v6-layout` (`PROMPTS` in `src/generation/prompt.py`). The context blocks are numbered, and each carries its chunk metadata.
2. **Generation.** One call through `PROMPTS[v] | model`. The model is LangChain `ChatOpenAI` (`src/generation/llm.py`), which always sends `temperature`, `seed` and `max_tokens`, plus `extra_body` (DeepSeek `thinking: enabled`).
3. **Post-processing,** all in code, with no model involved:
   - `INSUFFICIENT_CONTEXT` anywhere in the reply gives the status `insufficient_context`;
   - the `FOLLOW-UPS:` and `LIMITS:` lines are split off;
   - each `[n]` marker is resolved to its context block. **Citations come from chunk metadata, never from model text**;
   - the checks run: invalid markers, uncited sentences, section names in prose, truncation, non-current citations, and awards stated as rules.
4. **Existing measures:** `scripts/prompt_experiment.py` `measures()`:
   - in scope answered, and out of scope answered;
   - expected provision cited, against the gold `expect`;
   - invalid markers and region leaks;
   - uncited sentences split by kind;
   - words, latency and tokens.
5. **Baseline:** DeepSeek `deepseek-flash` with thinking on, `m4-v6-layout`, 2 runs on the saved contexts. Files: `data/eval/runs/2026-12-02_prompt_gold-v2_answers_m4-v6-layout{,_run2}.jsonl`. These are the deployed generator and prompt, with full token records. **Reused, not rerun.**

## 2. Candidate models
| Arm | Model ID | Reasoning (recommended: high, to match the production generator's thinking on) | Notes |
|---|---|---|---|
| Baseline | `deepseek-flash` | Thinking on (default effort high) | Reused; temperature 0, seed 0 |
| C1 | `claude-sonnet-5-5` | Adaptive thinking, the default (no `thinking` field), `output_config.effort: high` | Temperature cannot be sent (400) |
| C2 | `gpt-6.2-sol` | `reasoning_effort: high` | Temperature must be omitted |
| C3 | `gemini-4-hydrogen` | `reasoning_effort: high` (its default) | Temperature is ignored |

**Alternative, cheaper and faster:** every model at the lowest setting used in Experiments A and B. That is not a fair match for the baseline, because production answers use thinking on.

## 3. Dataset
- **Source:** the frozen saved contexts `data/eval/runs/2026-12-02_prompt_gold-v2_contexts.jsonl`. Of the 77 gold v2 items, 57 reach generation (52 in scope, 4 out of scope, 1 external).
- **Selection rule** (fixed now, mechanical):
  - all 5 non-in-scope items;
  - plus 15 in-scope items evenly spaced in file order: index `round(k × 51 / 14)` for k = 0 to 14.
- **The 20 items:**
  - **In scope:** JPPM-002, JPPM-009, JTKSM-11, JTKSM-19, JTKSM-40, JTKSM-68, RDT-006, SBH-027, SBH-041, SBH-078, SWK-023, SWK-106, SWK-155, SWK-086, SWK-093.
  - **Out of scope or external:** SWK-033, JPPM-013, RDT-009, SBH-033, SWK-069.
- **Coverage:**
  - Regions: Sarawak 7, Peninsular 4, Sabah 4, none 5.
  - Single-provision 16, multi-provision 4.
  - Hard cases come in by the rule, not by choice:
    - 6 items DeepSeek declined, 2 of them in scope (JTKSM-68, SBH-078);
    - 1 out-of-scope item DeepSeek answered (SWK-069).
- **Runs:** 20 items × 2 runs per model, 40 calls per new model.
- **Limits:**
  - These are seen data, to be labelled so.
  - The contexts were built at gate 0.0325, while production is now at 0.01. The comparison is still valid, because every model gets identical contexts.

## 4. Identical context for every model
1. **Offline render.** For each item, rebuild the prompt from the saved `RetrievalResult` with the production `build_prompt` and `PROMPTS["m4-v6-layout"].format_messages`. Record a sha256 per item. Every model receives these exact bytes: system plus human message, no other text.
2. **Paid stage.** Raw HTTP, as in Experiments A and B (`ChatOpenAI` would send a temperature GPT-6.2 must not receive):
   - same item order, interleaved and rotated per item;
   - USD 3.50 cumulative stop per provider;
   - at most 2 retries;
   - stop on a first-call error.
   - Saved: raw replies, usage including reasoning tokens, latency, finish reason and cost.
3. **Offline replay.** Each saved reply is fed to the unchanged production `Answerer.answer()` through a stub chat model that returns that reply. All models therefore get the same post-processing: markers, citations from metadata, statuses and checks. The replay re-renders the prompt and checks its sha256 against step 1. No production file changes.
4. **Baseline check.** Re-rendering the prompt from each saved DeepSeek context should match the recorded `context_chunk_ids`.

**Output limit:** 8,192 tokens, including reasoning, for the new models.
- DeepSeek's longest completion was 6,526 tokens: its `max_tokens` 1,024 did not count reasoning.
- A reply truncated at the limit (finish reason "length") is recorded as a failure and never retried with a larger limit.

## 5. Hallucination and citation correctness
"Traceability, not verification", as in `CLAUDE.md`: these checks show whether a statement is supported by its cited source text. They do not prove the legal conclusion.

**Automatic checks** (code, every answer, both runs):
- **Invalid markers:** a marker number with no matching context block.
- **Expected provision cited:** against the gold `expect` chunk ids (15 in-scope items).
- **Region leaks:** EA cited, or an EA award shown, for Sabah or Sarawak.
- **Numbers not in context (new, evaluation only):** every number, amount, day count or percentage in the answer must appear in some context block. Anything else is flagged as a possible invented number.
- **Section or Act names in prose,** and uncited "other" sentences (existing checks).
- **Abstention:**
  - out of scope answered (should be `insufficient_context`);
  - in scope wrongly declined;
  - status agreement between runs.

**Manual checks** (Claude, labelled as manual; on run 1, with run-2 differences read):
- **Claim support:** each sentence that makes a legal claim is labelled *supported*, *partly supported* or *unsupported* by its cited block or blocks.
  - Unsupported claims per answer is the hallucination rate.
- **Citation precision:** supported markers ÷ all markers.
- **Zero-tolerance flags,** listed by item:
  - a wrong entitlement, number or period;
  - a dropped proviso or exception that changes the rule (for example EA s.24(9));
  - wrong-jurisdiction law;
  - recommending a course of action (the prompt forbids it);
  - answering an out-of-scope question as if covered.

## 6. Scoring rubric (manual, per answered item, 1 to 5; 5 is the default and every deduction has a reason)
| Criterion | 5 means |
|---|---|
| Faithfulness | Every legal claim supported by the cited context |
| Citation accuracy | Every marker points to the block that states that claim |
| Completeness | The key conditions, provisos and exceptions of the reference answer are present (gold v2 `reference_answer`) |
| Jurisdiction | Only law for the user's region, with territory notes respected |
| Relevance | Answers the question asked, nothing beside it |
| Clarity | Plain language, readable layout, no repetition |
| Tone | Information, not advice: no recommended course of action |

Insufficient-context replies are scored on abstention correctness only.

**Blind reading.** Before I score, the answers are anonymised and shuffled (`prompt_experiment.blind()` exists). I am a Claude model scoring a Claude arm, which is disclosed. I recommend that the author also blind-reads about 10 items; a legal review is needed before any legal-correctness claim.

**RAGAS:** optional and later. The judge model is still undecided, and any of the four candidates as judge would mark its own work.

## 7. Cost estimate (USD, 40 calls per new model; prices verified 2026-12-06)
Basis:
- **Input:** measured with Claude's `count_tokens` (mean 2,552, max 4,386) and o200k for GPT (mean 1,762, max 2,914); Gemini assumed at ×1.15 against o200k.
- **Output with high reasoning:** DeepSeek's measured output (mean 1,889 tokens) × tokenizer factor × 1.5.
- **Output with low reasoning:** about 500 visible tokens.
- **Worst case:** every call at the 8,192-token limit.

| Model | High reasoning (recommended), expected | High reasoning, worst | Low reasoning, expected | Room left under the USD 3.50 cumulative stop |
|---|---:|---:|---:|---:|
| Claude Sonnet 5.5 | 1.81 | 3.63 | about 0.40 | 3.30 |
| GPT-6.2 Sol | 1.28 | 3.66 | about 0.34 | 3.37 |
| Gemini 4 Hydrogen | 1.10 | 2.75 | about 0.36 | 3.16 |
| DeepSeek | 0 (reused) | 0 | 0 | not spent |

- **Expected totals:** high reasoning about USD 4.2 across the three providers; low reasoning about USD 1.1.
- **Calibration:** in Experiments A and B, actual costs came in **below** these estimates for Claude and GPT, and about 25% **above** for Gemini.
- **If the worst case happens:** under high reasoning the guard could stop Claude or GPT before the end. Because the order is interleaved, the completed items stay a common set for all models.
- **Latency:** expect roughly 10 to 40 s per answer with high reasoning.

## 8. Outputs (new folder `data/eval/runs/2026-12-0X_answer_generation/`)
- `REPORT.md`
- `results_raw.jsonl`
- `answers_replayed.jsonl`
- `summary.json`
- `model_configs.json`
- `cost_breakdown.json`
- `failures.json`
- the blind reading sheets
- a devlog entry

Scripts: one paid runner and one offline replay plus evaluation. Nothing else.

## 9. Decisions for the author
1. **Reasoning level:** high (recommended, fair against thinking on, about USD 4.2 in total) or low (about USD 1.1, not a fair match).
2. **Dataset:** the 20 items above (rule in Section 3), 2 runs each.
3. **Output limit:** 8,192 tokens, with a truncated reply counted as a failure.
4. **The new automatic "numbers not in context" check:** evaluation only, not production.
5. **Blind reading by the author** of about 10 items: yes or no.
