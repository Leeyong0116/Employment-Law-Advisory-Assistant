# Plan: rescue tier below the reranker gate (2026-12-05)

**Status: approved by the author 2026-12-05 (all three Section 7 recommendations). Fresh set approved and frozen 2026-12-05: `data/eval/rescue_fresh_v1.jsonl`, sha256 `171276ee00bee9809410fd2e67b6128a70856e6dfaec3e0407646f460aa7faf9` (60 items: 40 in scope, 11 external, 9 out of scope). Script with the criteria fixed in its docstring: `data/eval/runs/2026-12-05_rescue_e2e.py`.**

**Result (2026-12-05): B meets every criterion; C fails criteria 1 and 6. See the devlog `docs/devlog/2026-12-05_rescue-gate-fresh-set.md`, Section 5. **

**Final decision (author, 2026-12-05): B (0.01) adopted as the final FYP configuration; C rejected; no further threshold tuning or gate experiments. GH-IS-09 is a documented known limitation.**

Read-only experiment under the post-freeze rules: no production code, resolver, retrieval, reranker, threshold, generator or index change; no commit unless the author asks. If the experiment passes, the production change is a separate TDD plan (Section 8).

## 1. Problem

The statute gate (bge-reranker-large top score >= 0.0325) declines many in-scope questions written in everyday words. The diagnosis (`docs/devlog/2026-12-05_retrieval-failure-diagnosis.md`) found that the right provision is usually retrieved, often at rank 1, but the reranker's absolute score follows statutory vocabulary: "my boss cut my salary" scores about 0.003. No single threshold separates in scope from out of scope; for example, JPPM-013 (out of scope) scores 0.316 and GH-IS-09 (in scope) 0.00045.

## 2. The mechanism (arm C)

```
top score >= 0.0325  -> unchanged: generate
top score <  0.0325  -> rescue check (one LLM call):
                          SUFFICIENT   -> generate (the generator's INSUFFICIENT_CONTEXT check still runs)
                          INSUFFICIENT -> the existing decline (reason low_score)
                          unreadable / API error -> the existing decline (fail closed)
```

- **The rescue judge sees the original question and the statute context the generator would get:** the top 5 plus expansion (amendments, definitions), formatted by the production `_block`. Awards are not shown; they are a separate lane. This differs from the 12-05 AI gate, which saw the top 5 only and missed the A1754 amendment for SWK-152.
- **Prompt:** the exact text of the 12-05 AI gate (`data/eval/runs/2026-12-05_ai_gate_results.json`, key `rules`), unchanged, so the earlier evidence still applies. Line 2 names the governing provision; it is recorded.
- **Model:** DeepSeek `deepseek-flash`, thinking ON. Thinking off was unstable in the 12-05 run: 3 vs 6 declines on the same five items.
- **Not changed:** language gate, resolver (KEEP / REWRITE / CLARIFY / UNCLEAR), retrieval, threshold, generator, prompt m4-v6-layout. Questions above the threshold never see the judge, so nothing that passes today can be lost.

**Evidence so far (post hoc, previously seen data, gate level only):** combining the 12-05 threshold and AI gate decisions ("passes 0.0325 OR the AI says SUFFICIENT") gives in scope wrongly declined gold v2 6 to 2 /59, noisy v1 1 to 0 /30, dev30 6 to 2 or 3 /20, the five 6 to 1 /8; out of scope passing unchanged on every set (the AI rescued no out-of-scope item). End to end, the 12-05 AI gate answered GH-IS-09 wrongly in 2/2 runs (s.19 when s.20 was missing): the known risk.

## 3. Arms

| Arm | Gate | Extra cost |
|---|---|---|
| A | frozen: 0.0325 | none |
| B | threshold 0.01 (no judge) | none; deterministic |
| C | 0.0325 + rescue check | one judge call, below-threshold questions only |

B is the simpler alternative: in the 12-05 numbers it declines fewer in-scope questions (19 to 4 /117) but lets 5 more out-of-scope questions reach the generator (7 to 12 /37), so out-of-scope safety rests on the generator alone. 0.01 was read off seen data, so it is reported as such. Arm B is optional (decision 1).

## 4. Data

1. **Fresh set (the criteria apply only here):** `data/eval/rescue_fresh_v1.jsonl`, frozen before any run.
   - About 40 in scope and 20 out of scope. Out of scope: about 12 near-domain (EPF, SOCSO, income tax, medical insurance, civil service, retirement age, how or where to complain, a Minister's decision) and about 8 unrelated or general (non-employment law, small talk).
   - Questions are **sourced externally, wording kept verbatim** (light trimming only): JTKSM / JPPM / Sabah / Sarawak labour FAQs not used before, Malaysian forums (Lowyat, r/malaysia), HR sites. Every item records its source URL. Claude collects the candidates and the author approves them.
   - No overlap with gold v1 / v2, noisy v1, dev30, the five, the glossary held-out set (checked by id and near-duplicate wording).
   - Labels: scope, region, expected chunk ids, a one-line reference answer. Claude drafts them, the author checks them before freezing; sha256 recorded in this plan.
2. **Gold v2** (previously seen): non-regression only, via the saved contexts `2026-12-02_prompt_gold-v2_contexts.jsonl` as in the 12-05 end-to-end run.
3. **Supplementary, previously seen, exploratory only:** the five (8 wordings), GH-IS-09, dev30, noisy v1.

## 5. Procedure

1. Script `data/eval/runs/2026-12-0X_rescue_e2e.py`, built on `2026-12-05_e2e_gate.py`. The judge prompt and criteria go in its docstring and are fixed before any run.
2. Resolver once per fresh item, saved and shared by every arm (isolates the gate). Language gate and CLARIFY / UNCLEAR outcomes are recorded and identical across arms.
3. Per item, one ungated `retrieve(understood, region, gate=False)`; A's decision asserted equal to `retrieve(gate=True)`.
4. **Two runs.** Per run: the judge on every below-threshold item; every item that any arm passes is generated once and the answer shared, so arms differ only where their gates differ.
5. Record per item: gate score, each arm's decision, judge reply and named provision, answer, citations, tokens, latency. Model ids and the judge prompt are recorded in the output.
6. Reading: Claude reads every answer that exists only because of B or C (against the cited text and the reference answer) and marks: correct / partial / wrong or misleading. The author checks every rescued answer. This is a faithfulness reading, not legal verification.
7. Devlog `docs/devlog/2026-12-0X_rescue-gate.md` with a status line; outputs in `data/eval/runs/`.

## 6. Pre-registered criteria (an arm is adopted only if all hold, in BOTH runs)

On the fresh set, against A:
1. Out-of-scope questions **answered** (final status): arm <= A.
2. In-scope questions not answered (gate decline or generator INSUFFICIENT_CONTEXT): arm < A by at least 3.
3. In-scope answers citing an expected provision: arm >= A.
4. Region leaks and invalid markers: arm <= A.
5. Rescued / newly passed answers with a wrong or misleading legal claim: **0** (the worst failure mode).
6. (C only) judge decision agreement between runs >= 95% of the items it judges.

On gold v2 (non-regression): out of scope answered arm <= A; in-scope answers citing an expected provision arm >= A.

Reported, not criteria: median and P95 latency, tokens, the provision the judge named vs the labels, the supplementary sets.

**Decision rule:** if B and C both pass, B is preferred (simpler, deterministic, no extra call). If only one passes, that one. If neither passes, A stays and the result is recorded as a limitation with the diagnosis.

## 7. Decisions for the author before anything runs

1. **Include arm B (threshold 0.01)?** Recommendation: yes. It costs only generation calls and answers "why not just lower the threshold" with evidence.
2. **Fresh set size and sourcing:** about 40 in / 20 out, Claude collects verbatim candidates with URLs and you approve. Recommendation: yes; smaller than 20 out of scope makes criterion 1 too weak.
3. **Criterion 5 at zero tolerance:** a single wrong rescued answer fails the arm. Recommendation: keep zero (core contribution 3: a confident wrong answer is the worst failure).

## 8. If an arm is adopted (separate plan, TDD)

- B: one config value (`abstention_threshold.hybrid_rerank`), re-run smokes and record the recalibration.
- C: a rescue step after the low-score gate in the retrieval path used by both `POST /api/ask` and the stream, behind a config switch (default off until adopted); `RetrievalResult` records `rescued` and the named provision. Tests first: no call above the threshold; SUFFICIENT generates; INSUFFICIENT, unreadable and API error decline with `low_score`; the stream path matches.
- Docs: CLAUDE.md core contribution 3 ("calibrated threshold, with an evidence check below it"), `docs/system-guide.md`, and the report limits (judge non-determinism about 3%, API dependency).
