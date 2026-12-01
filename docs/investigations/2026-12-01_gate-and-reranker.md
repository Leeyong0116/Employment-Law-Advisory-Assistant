# Investigation: answerability gate (A / B / C) and reranker replacement (2026-12-01)

The author asked how GetRight decides to answer or abstain, whether a coarse gate (B) or no gate (C) would reduce false abstentions safely, and whether a newer reranker would score everyday language better. **No pipeline change**: retrieval, prompt (m4-v6), thinking (answers on, resolver off) and the threshold (0.0325) unchanged.

## 1. How GetRight decides today (A)

1. The language gate on the raw text (Malay is declined).
2. Query understanding (resolver, thinking off).
3. Hybrid retrieval and bge-reranker-large.
4. **The hard gate:** if the top statute reranker score is below 0.0325, nothing is generated. The threshold is calibrated on the in-scope side (the highest value that wrongly declines at most 10% of in-scope gold questions).
5. **The model's own check:** rule 1 makes it reply INSUFFICIENT_CONTEXT when the sources do not answer.
6. The citation checks.

**Evidence for the model's own check:**
- gold v2: 4/14 out-of-scope questions pass the gate, the model refuses 3, so 13/14 are not answered overall;
- gold v1: the model caught 6 of the 8 that passed;
- with thinking off the refusal is weaker (6 more answers, 2 of them out of scope).

## 2. The score separation, reconciled with the 4 out-of-scope questions that pass

The earlier statement "out of scope at most 0.0016, in scope at least 0.0095" holds only for the **10 clearly unrelated** out-of-scope questions (PEA licences, judicial review, Labour Court fees). They score at most 0.0016, below every in-scope question.

The other **4 are near-domain**: SBH-033 shutdown wages (0.042), RDT-009 EPF on leaving (0.080), SWK-069 how to complain (0.103) and JPPM-013 the Minister's decision (above 0.2). They score inside the in-scope range because related provisions exist, so no threshold separates them without declining many in-scope questions; only the model's own check can.

Everyday wording also removes the clean gap: on the raw noisy set, in-scope questions go down to 0.0007 and out-of-scope up to 0.0165.

## 3. Approach B: answer-level test (`scripts/query_understanding_eval.py coarse_gate`, `data/eval/runs/2026-12-01_coarse_gate.json`)

**Threshold by the rule fixed on 2026-10-21** (the lowest threshold declining at least 70% of out-of-scope questions; `src/evaluation/gate_rules.py`), calibrated on gold v2: **0.00157**.

| Group | Declined at 0.0325 (A) | Declined at 0.00157 (B) |
|---|---|---|
| Gold v2 in scope (60) | 7 | 0 |
| Gold v2 out of scope (14) | 10 | 10 |
| Noisy in scope (30, understood) | 1 | 0 |
| Noisy out of scope (10, understood) | 7 | 5 |

**Every question B newly lets through was answered (thinking on, m4-v6) and read against its reference answer:**

| Item | Outcome under B | Verdict |
|---|---|---|
| JTKSM-07 | INSUFFICIENT_CONTEXT | safe refusal (expected Schedule not retrieved) |
| JTKSM-45 | INSUFFICIENT_CONTEXT | safe refusal |
| JTKSM-26 | answered: 14 / 18 / 22 days, 60 days hospitalisation | correct |
| RDT-008 | answered: notice by written term, the same for both parties; gaps named | correct, partial |
| RDT-010 | answered: overtime at least 1.5x, 10-hour spread-over | correct |
| NOISY-RDT-010 | answered: "x1 after 40 hours does not meet the 1.5x minimum" | correct |
| SWK-089 | answered: rates and employer-size dates; omits the domestic servant exclusion | incomplete, not false |
| **SWK-145** | answered: "five 9-hour days does not fit the flexibility" | **incorrect**: the official answer is yes (the proviso to s.105(1)) |
| JTKSM-49 (external) | INSUFFICIENT_CONTEXT | safe |
| NOISY-JPPM-013 (out of scope) | INSUFFICIENT_CONTEXT | safe |
| **NOISY-SBH-010** "how to apply PEA licence" (out of scope) | answered about the **public-entertainment licence** for children (Sabah s.73D) | **wrong topic: an out-of-scope answer** |

**Criteria fixed before the run:**
- no band answer states law its sources do not support;
- no increase in out-of-scope answers.

**B fails both:** SWK-145 is a cited but legally wrong conclusion, and NOISY-SBH-010 is a new out-of-scope answer. B would add 4 to 5 useful answers at the cost of 1 wrong answer and 1 off-topic answer in 11 new answers: exactly the "confident answer with wrong citations" failure (core contribution 3).

**C (no gate)** was not run. It removes even the clearly-unrelated filter that B keeps, contradicts core contribution 3, and costs a generation call (10 to 30 s) on every irrelevant question. Rejected on the B evidence.

## 4. Reranker replacement (`scripts/exp_reranker_everyday.py`, `data/eval/runs/2026-12-01_reranker_bench.json`)

**The same candidate pools** (the current pipeline's pool of 20 statute chunks per question) were rescored by each cross-encoder. Thresholds were calibrated **per model** on gold v2 by the same two fixed rules; noisy v1 (raw and understood) is held out.

The bge-reranker-large row reproduces the recorded baseline (0.0325; 5-fold 71% / 10%; hit@5 54/60; AUC 0.949), so the comparison is sound.

| | bge-reranker-large (current) | bge-reranker-v2-m3 |
|---|---|---|
| Threshold (10% in-scope rule) | 0.0325 | 0.0759 |
| Gold v2: AUC / hit@5 | 0.949 / 54/60 | **0.956 / 55/60** |
| Gold v2 5-fold: out of scope declined / in scope declined | 71% / 10% | 71% / 10% |
| Gold v2 at its threshold: in declined / out passing | 6/60, 4/14 | 6/60, **2/14** |
| Noisy raw: AUC; at threshold | 0.87; 6/30, 2/10 | 0.87; 7/30, 2/10 |
| Noisy understood: AUC; at threshold | **0.973; 2/30, 2/10** | 0.930; 3/30, 2/10 |
| Median reranking time per question (the GPU was shared with another program) | 486 ms | 486 ms |

- **v2-m3 is no better on everyday language:** the same AUC on raw noisy wording, and worse after query understanding. It is slightly better on clean FAQ wording (2 fewer out-of-scope passes on gold v2).
- **Query understanding is the larger effect:** noisy AUC 0.87 to 0.973 with the current reranker.
- **Replacing it** is a config change (`retrieval.reranker_model`; both load through FlagReranker, about 568M parameters, similar memory), but it needs a new threshold, a full re-evaluation and a new freeze.
- **Cohere Rerank:** not benchmarked. It would send each question and 20 statute passages to a second external provider, needs a key and a paid plan, adds a network call per question, and its model can change behind the API (reproducibility). Not justified without evidence of gain.
- **Larger local rerankers** (bge-reranker-v2-gemma, Qwen3-Reranker 4B+) do not fit beside bge-m3 on the 8 GB GPU, and are impractical on a CPU-only demo laptop.

## 5. Conclusions

1. **Keep A** (bge-reranker-large, 0.0325) and the model's INSUFFICIENT_CONTEXT check. B and C trade false abstentions for wrong or off-topic answers.
2. **Do not replace the reranker:** no gain on everyday language; query understanding fixes the wording.
3. **The remaining wrongful declines** are mostly long multi-issue scenario questions, which are also the ones the model can get wrong when let through (SWK-145). Record them as a limit; do not loosen the gate.
4. **The recovery step:** B did not perform well, so the condition for removing recovery is not met. But the B evidence shows that the questions recovery would rescue are the same weak-evidence band. Decide by its planned targeted test (plan `2026-12-01-recovery-suggestions.md`, Section 5), or remove it for simplicity.
   **Decision (author, 2026-12-02):** keep the reranker and the threshold; remove the recovery retry for simplicity. Devlog `2026-12-02_final-abstention-and-freeze.md`.

## 6. Limits

- Small samples: 14 + 10 out of scope; 11 B answers read.
- Correctness was judged against the gold reference answers by Claude, not by a lawyer.
- The B threshold comes from gold v2, which is also the comparison set; noisy v1 is the only held-out check.
- The noisy set is synthetic.
