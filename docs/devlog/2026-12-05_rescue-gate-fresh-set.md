# Devlog 2026-12-05: rescue gate plan and fresh set v1 (draft)

**Status: final. The author adopted B (threshold 0.01) as the final FYP configuration and rejected C (2026-12-05). GH-IS-09 is a known limitation, not fixed. Applied on branch `gate-b-0.01` (Sections 6 and 7); not committed or pushed.**

## 1. Why
Many in-scope questions in everyday wording are declined at the statute gate. The 12-05 diagnosis traced this to the reranker's absolute score, which follows statutory vocabulary. No single threshold separates the two groups. On the 12-05 sets (117 in / 37 out of scope, seen data):

| Threshold | In scope declined | Out of scope passing |
|---|---|---|
| 0.0325 | 19 | 7 |
| 0.01 | 4 | 12 |
| 0.002 | 1 | 18 |

A post hoc combination of the 12-05 runs ("passes 0.0325 OR the AI gate says SUFFICIENT", thinking on, 2 runs) gave these in-scope declines:
- gold v2: 6 to 2;
- noisy v1: 1 to 0;
- dev30: 6 to 2 or 3;
- the five: 6 to 1 of 8.

Out of scope passing was unchanged on every set.

## 2. Plan
`docs/plans/2026-12-05-rescue-gate.md`. Arms:
- **A:** frozen.
- **B:** threshold 0.01.
- **C:** 0.0325, plus a rescue check below it. The check uses the unchanged 12-05 AI gate prompt, sees the generator's statute context, and fails closed.

Pre-registered criteria apply on a fresh set, over 2 runs end to end. Zero wrong rescued answers are allowed. If B and C both pass, B wins.

The author approved all three decisions on 2026-12-05: include B, about 40 in / 20 out from external sources, zero tolerance.

## 3. Fresh set v1 (draft)
Files:
- `data/eval/rescue_fresh_v1_draft.jsonl`: 60 items.
- `data/eval/rescue_fresh_v1_review.md`: the review tables.

Composition:
- **35 in scope + 20 out of scope from Lowyat Forum threads.** No earlier set used Lowyat.
  - Each question is the poster's own words: title and/or sentences of the first post, joined verbatim.
  - A build script asserts every piece occurs in the downloaded post. The full post is stored in `source_text`.
  - Pages were fetched with curl because the web fetch tool limits verbatim quotes to 125 characters.
- **5 in scope from unused JTK Sabah / Sarawak FAQ items.** Forum users rarely name a State.
  - Three first picks (SBH-050, SBH-070, SWK-153) were replaced. They repeated gold v2 questions for the other State, with word overlap 0.71 to 0.88.
- **Out of scope:**
  - 11 near-domain, statute not held: EPF, SOCSO, EIS, tax, retirement age, contracts;
  - 3 not statutory or policy-why;
  - 6 unrelated: tenancy, traffic summons, motor insurance.
- **Highest word overlap with any earlier set:** 0.33.
- **Region:** `peninsular` is assumed where the post names no State, and recorded per item.

**Labels:** Claude chose the expected chunk ids and wrote the forum reference answers from the provision text before any run. The items flagged for the author's judgement are listed in the review file: FR-03, FR-16, FR-18, FR-24, FR-28, FR-32, RO-05, RO-08, RO-10, RO-14.

## 4. Next
1. The author reviews the draft.
2. Freeze: rename to `rescue_fresh_v1.jsonl` and record its sha256 in the plan.
3. Write the experiment script with the criteria in its docstring.
4. Run twice.

Scratch tools used: an extractor and a builder in the session scratchpad. They are not in the repo. Copy them into `data/eval/runs/` at freeze time if the author wants them kept.

## 5. Experiment run (same day, after the author approved and froze the set)
The fresh set was frozen as `data/eval/rescue_fresh_v1.jsonl` (sha256 `171276ee…aa7faf9`). The draft file is left in place for the author to delete.

Files:
- script: `data/eval/runs/2026-12-05_rescue_e2e.py` (criteria in the docstring);
- outputs: `..._fresh_resolver.json`, `..._run1.jsonl`, `..._run2.jsonl`, `..._meta.json`;
- analysis: `2026-12-05_rescue_analysis.py`;
- every B-only and C-only answer: `2026-12-05_rescue_reading.md`.

Setup: one shared resolver pass, 146 items. In each run, 52 rescue checks (0 unreadable, 0 errors, median 0.95 s) and 117 / 119 answers generated.

### Fresh set (the criteria apply here), run 1 / run 2
| | A (0.0325) | B (0.01) | C (rescue) |
|---|---|---|---|
| In scope not answered (of 40) | 12 / 14 | 9 / 10 | 6 / 9 |
| In scope answered citing an expected provision | 21 / 21 | 24 / 24 | 27 / 26 |
| Out of scope passing the gate (of 20) | 4 / 4 | 8 / 8 | 4 / 6 |
| **Out of scope answered** | 0 / 1 (RO-14) | 0 / 1 (RO-14) | 0 / **3** (RO-08, RO-10, RO-14) |
| Region leaks, invalid markers | 0 | 0 | 0 |
| Median latency per question | 2.6 / 3.1 s | 4.8 / 4.8 s | 6.7 / 6.1 s |

Notes:
- RO-14 (why Sarawak has no Deepavali holiday) was answered by all three arms in run 2. The answer honestly says no reason was found and then lists the Sarawak holiday rules.
- The generator refused every one of B's 8 out-of-scope gate passes.

### Gold v2 (non-regression), run 1 / run 2
| | A | B | C |
|---|---|---|---|
| In scope answered | 49 / 49 | 54 / 54 | 53 / 53 |
| Citing an expected provision | 48 / 48 | 51 / 52 | 51 / 51 |
| Out of scope answered | 2 / 1 | 2 / 1 | 2 / 1 |

The out-of-scope answers are the same items in every arm: SWK-033 and SWK-069.

Supplementary (seen, outside the criteria), in scope answered of 9: A 2, B 6, C 8.

### Pre-registered verdict
- **B: meets every criterion in both runs.** Criterion 5 reading of the fresh answers that exist only because of B:
  - FR-25, FR-26 and FR-28 (both runs): accurate against the cited text.
  - FR-10 (run 2): partial. It lists only when termination benefits are not payable and does not say the employer is liable. No wrong claim.
- **C: fails.**
  - Criterion 1 in run 2: RO-08 (EIS) and RO-10 (retirement) were rescued and answered from TLB reg. 3(1) and EA s.12(2).
  - Criterion 6: rescue agreement 48/52 = 92.3%, below the 95% bar. Flips: JTKSM-45, FR-25, RO-08, RO-10.

### Important finding outside the criteria
GH-IS-09 (supplementary, previously seen) is answered wrongly by **B and C in both runs**. It asks whether final pay comes on the last day when serving notice.
- The answer says the law sets only the seven-day deadline after the wage period and that final pay need not come on the last day.
- EA s.20 requires payment not later than the day the contract ends. s.20 was not in the context (gate score 0.0297).
- This is the same failure as the 12-05 AI gate. The generator turns "not found" into a confident negative, against rule 10.
- A avoids it only by declining.

Other B-only answers on seen data:
- JTKSM-26, RDT-010, SWK-145, F2-fe, F3-fe: correct.
- JTKSM-45, SWK-089: partial.
- F5: a misleading lead. It names only s.60N and says no benefit amount was found.

Claude's reading, not legal verification. The author decides.

## 6. B applied for validation (author's decision 2026-12-05: adopt B, reject C)
This is on branch `gate-b-0.01`, not committed, and nothing is merged into `main`.

Changes:
- `config/config.yaml`: `abstention_threshold.hybrid_rerank` 0.0325 to 0.01, with a comment giving A's value for revert.
- `scripts/query_understanding_eval.py`: GH-IS-09 added as `GATE_B_REGRESSION`, run by `regression()`. It is kept out of `REGRESSION` so the recorded prompt-experiment item set stays at 36.

Validation script: `data/eval/runs/2026-12-05_gateB_validation.py`. Outputs:
- `2026-12-05_gateB_regression.json`;
- `2026-12-05_gateB_gold-v2.jsonl`;
- `2026-12-05_gateB_gh-is-09_trace.json`.

Results:
- **Runtime threshold:** 0.01 (`Retriever._threshold`). It was also recorded on every gold v2 `RetrievalResult`.
- **Tests:**
  - backend 744 passed, 0 failed;
  - smokes: index 9/9, retrieval 16/16, API 6/7 (the known stream flake: the two DeepSeek calls differ by `SWK76_s84_1`).
- **Regression:** 11/12. The original 11 all pass. GH-IS-09 fails: it is answered from s.19(1) and s.19(2) without s.20.
- **Gold v2 (live resolver, live generation):**
  - in scope answered 54/60, citing expected 51/54;
  - out of scope answered JPPM-013 and SWK-069;
  - 0 region leaks and 0 invalid markers.
- **Against the recorded B runs:** the gate decision is identical on every item whose resolver output matched.
  - Two resolver differences, both above 0.0325 (so not caused by B): JTKSM-05 (CLARIFY then, now KEEP, answered correctly) and JPPM-013 (REWRITE then, now KEEP, gate 0.2195, answered "did not find" plus adjacent Minister-appeal provisions).
  - The other status differences (JTKSM-68, SWK-033, RDT-008, JTKSM-45) are generator variance at scores the gate passes either way.

### GH-IS-09 root cause
| Stage | s.20 rank |
|---|---|
| dense | 1 |
| BM25 | 179 |
| RRF | 7 |
| reranker | 13 (score 0.00045) |

- The context is the reranker top 5: s.19(1) 0.0297, s.19(2), s.59(3), TLB r.12(1), TLB r.6(1).
- The top score 0.0297 lies between 0.01 and 0.0325, so B now passes the question to the generator.
- No cross-reference links s.19 to s.20, so expansion cannot add it.
- The resolver KEEPs the wording, so the "last pay" vocabulary never meets the "termination" wording of s.20.
- The generator then states a negative ("does not have to pay on your last day"), which breaks rule 10.

## 7. Final decision (author, 2026-12-05)
- **Adopted:** B, threshold 0.01, as the final FYP configuration.
- **Rejected:** C, the rescue check.
- **Not allowed from now on:** further threshold tuning, A/B/C experiments, retrieval changes and generator changes.
- **Preserved:** every dataset, label and result.
- **GH-IS-09:** stays a known-failing regression case with its expected provision (EA s.20) unchanged.

Documented in:
- `docs/system-guide.md`: the Section 4 threshold table, the Section 5 config row, Section 6.5 (the justification) and Section 9 (the limits);
- `docs/HANDOVER.md`;
- `CLAUDE.md`;
- the plan.

The 5-fold rates in the system guide belong to the 0.0325 calibration rule. 0.01 is reported with the fresh-set numbers.
