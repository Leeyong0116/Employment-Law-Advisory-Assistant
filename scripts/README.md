# scripts/

Everything here sits **outside** the GetRight system. The system is `src/`; the
API and the frontend never import a script. Scripts fall into three groups.
Run them in the `ml` container, e.g.
`docker compose run --rm ml python -m scripts.<name>` (each file's docstring
gives its exact command).

## 1. Tools (work on the current system)

| Script | What it is for |
|---|---|
| `ask.py` | Browser console on port 8001: ask a question through the full pipeline, or browse a saved gold answer run beside the gold reference. |
| `search.py` | Dense (bge-m3) and BM25 results side by side, by hand. |
| `compare.py` | Browser page with four methods side by side (dense, BM25, hybrid, reranked). Its own loop, not the M3 pipeline. |
| `explain_retrieval.py` | Where chosen chunks sit at every stage of one retrieval (diagnostic). |
| `calibrate.py` | Measures each mode's gate score on labelled questions and picks thresholds (how the thresholds in `config.yaml` were set). |
| `compare_retrieval_runs.py` | Checks that two `retrieval_eval` runs gave the same statute results, item by item. Run it after any change near retrieval. |
| `answer_run_summary.py` | Summarises a gold answer run: automatic checks, and which answers to read by eye. |
| `award_lane_probe.py` | Award lane scores on the gold questions (how the provisional award threshold was chosen). |
| `award_lane_demo.py` | Award answers end to end; `--fixtures` refreshes the frontend award fixtures. |
| `follow_up_checks.py` | Live acceptance for follow-up questions: backward compatibility, independence test, 12 conversations (2026-11-30). |
| `frontend_demo_run.py` | Final run of the 8 demo questions through the real API; saves the frontend test fixtures. |
| `dump_openapi.py` | Writes the API's OpenAPI schema for `npm run gen:types`. |

## 2. Experiments (frozen evidence, not part of the system)

Each one tested an idea on gold set v1. The results and the decision are in the
devlog named below. They are kept so a reported number can be reproduced, and
are **not** kept in step with later code changes. None of these ideas changed
the system unless the devlog says it was adopted.

| Script | Question it answered | Devlog |
|---|---|---|
| `exp_rerank_input.py` | What text should the reranker read? (adopted: citation + title + content) | `2026-10-10_m3-retrieval.md` |
| `exp_gate_amendments.py` | Why SWK-145 is declined although retrieval found both provisions | `2026-10-10_gold-set-and-retrieval-eval.md` |
| `exp_query_rewrite.py` | Does an LLM rewrite of the question help the gate? (not adopted) | `2026-10-21_query-rewrite-experiment.md` |
| `exp_relevance.py` | Context selection after reranking (not adopted: `context_min_ratio` stays off) | `2026-11-12_answer-structure-and-retrieval-relevance.md` |
| `exp_reranker_model.py` | Same candidate pools, a different cross-encoder (not adopted) | `2026-11-12_answer-structure-and-retrieval-relevance.md` |
| `exp_contextual_dense.py` | Embed citation + title + content for dense search (not adopted) | `2026-11-12_answer-structure-and-retrieval-relevance.md` |

Two helper modules of `exp_query_rewrite.py` live in `src/evaluation/`
(`gate_rules.py`, `rewrite.py`) with their tests. They are experiment code
too and say so at the top of the file.

## 3. Audit samplers

| Script | What it is for |
|---|---|
| `make_audit_sample.py` | The random statute chunk sample checked by hand against the PDFs (60/60, 2026-10-08). |
| `make_award_audit_sample.py` | The award chunk sample checked by hand (38/38, 2026-11-13). |
