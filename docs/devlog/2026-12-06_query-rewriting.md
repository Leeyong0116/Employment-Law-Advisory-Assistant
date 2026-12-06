# Devlog 2026-12-06: Experiment B, query rewriting benchmark (isolated)

**Status:** done. Not integrated, no production change, not committed. Experiment C has not been started.

- **Report:** `data/eval/runs/2026-12-06_query_rewriting/REPORT.md`.
- **Setup:**
  - 20 frozen `noisy_set_v1` queries (15 in scope, 5 out of scope; Manglish included, no pure Malay).
  - The production rewriting prompt and parser, unchanged.
  - The production retrieval: bge-m3 + BM25, then `bge-reranker-large`, gate 0.01, top 5.
- **Models:**
  - DeepSeek baseline: reused from 2026-12-05. Its stored rewrites re-retrieved with the same top 5 for all 38 searched queries, so it is fully comparable.
  - New models, 2 runs each at their lowest reasoning setting: Claude Sonnet 5.5, GPT-6.2 Sol, Gemini 4 Hydrogen.
- **Scope changes during the session:**
  - The author paused the expanded preparation and simplified the task.
  - 8 calls had already been made (USD 0.022); the author accepted them.
  - `prepare_checks.py` was left unfinished.
- **Results:**

  | Arm | Manual mean | Recall@5 | MRR@5 | In scope passing the gate |
  |---|---:|---:|---:|---:|
  | Original query | n/a | 0.833 | 0.783 | 14/15 |
  | DeepSeek | 4.97 | 0.833 | 0.744 | 14/15 |
  | Claude | 4.98 | 0.900 | 0.767 | 15/15 |
  | GPT | 4.99 | 0.900 | 0.767 | 15/15 |
  | Gemini | 4.94 | 0.900 | 0.767 | 15/15 |

  - **The whole retrieval gain is one item:** SBH-027 "cut salary for uniform". DeepSeek asked CLARIFY there, while the new models rewrote it as a deduction.
  - Rewriting lowered the rank of the right provision on 2 items.
  - Rewriting let one more out-of-scope question pass the gate (SBH-033), except for GPT.
- **Failures:**
  - Gemini changed "offer letter" to "employment contract" (run 1).
  - Claude and Gemini narrowed "leaving" to "resigning".
  - Claude turned "workers" (plural) into "an employee".
  - DeepSeek dropped "latest" and kept "PEA" unexpanded.
  - No model stated a legal conclusion.
- **Spending:** USD 0.3355 in total, including the 8 earlier calls: Anthropic 0.124, OpenAI 0.083, Gemini 0.128, DeepSeek 0.
- **Waiting for the author:** the decision on the rewriting model, and whether to start Experiment C.

## Closed (author's decision, 2026-12-06)
- **The production rewriter stays:** DeepSeek, production resolver, thinking off as configured. The author wrote "Thinking ON"; the setting was not changed and the point was raised with the author.
- **GPT-6.2 Sol** is recorded as the strongest alternative, not integrated.
- **All files are kept.** Production is unchanged.
