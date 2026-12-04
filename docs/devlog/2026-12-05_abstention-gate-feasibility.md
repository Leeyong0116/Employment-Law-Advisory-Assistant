# Devlog 2026-12-05: abstention gate feasibility (read-only)

No production file, setting, threshold or index changed; no model added; nothing committed; no LLM call (recorded resolver outputs reused). Signals for every labelled item, computed with the frozen ranking and asserted equal to production `retrieve()` (gate decision, top 5); top scores match the recorded runs (no drift).

Files: `data/eval/runs/2026-12-05_gate_feasibility_script.py` (signals), `..._analysis.py` (tables), `..._signals.json`.

## Data (155 items, 1 CLARIFY skipped)
| Set | In scope pass / declined | Out of scope declined / pass | Note |
|---|---|---|---|
| gold v2 | 53 / 6 (+1 CLARIFY) | 10 / 4 | externally sourced; 3 "external" items reported separately |
| noisy v1 | 29 / 1 | 8 / 2 | synthetic everyday wording of gold items |
| dev30 | 14 / 6 | 10 / 0 | Claude-authored, previously seen |
| five (8 wordings) | 2 / 6 | - | frontend failures, previously seen |
Totals: in scope 98 pass / 19 declined; out of scope 28 declined / 6 pass. Searched text = recorded resolver output (gold / noisy 2026-12-04, dev30 / five A1 of 2026-12-05). Gold v2 here is 4/14 out of scope passing (the 2026-12-02 final check had 3/14: resolver variance on JPPM-013).

## 1. Top reranker score (s1) distribution
| Group | n | min | q1 | median | q3 | max |
|---|---|---|---|---|---|---|
| In scope passed | 98 | 0.034 | 0.265 | 0.759 | 0.972 | 1.000 |
| In scope declined | 19 | 0.0003 | 0.013 | 0.019 | 0.027 | 0.0325 |
| Out of scope declined | 28 | 0.0001 | 0.0002 | 0.0005 | 0.004 | 0.029 |
| Out of scope passed | 6 | 0.042, 0.050, 0.062, 0.080, 0.116, 0.316 (all) |
- Gold v2 alone: in-scope declines 0.013 to 0.0325, out-of-scope declines at most 0.0016: separated (n 6 vs 10). Gold's out-of-scope questions are mostly far from the corpus.
- The band 0.002 to 0.0325 is shared once near-domain questions are included: 10 near-domain out-of-scope declines (dev30 EPF, SOCSO, tax, PERKESO, retirement; noisy JPPM-013 0.017, SBH-033 0.029, SBH-010) sit among the 19 in-scope declines.
- Out-of-scope passes (0.042 to 0.316) overlap the lower quarter of in-scope passes (min 0.034, q1 0.265).

## 2. Other signals (AUC, in scope vs out of scope; 0.5 = no information)
| Signal | All (117 / 34) | Declined only (19 / 28) | Passed only (98 / 6) |
|---|---|---|---|
| s1 | 0.940 | 0.893 | 0.887 |
| s1 minus s2 | 0.903 | 0.838 | 0.721 |
| s1 / s2 | 0.552 | 0.545 | 0.434 |
| top dense cosine | 0.895 | 0.904 | 0.741 |
| dense rank of reranker top 1 | 0.714 | 0.483 | 0.760 |
| RRF rank of reranker top 1 | 0.682 | 0.417 | 0.755 |
| reranker top 1 = dense top 1 | 0.694 | 0.490 | 0.738 |
| another top-5 chunk from the same section | 0.685 | 0.674 | 0.692 |
- Rank agreement signals carry no information where it matters (declined items, AUC 0.42 to 0.50). The margin follows s1 (small s1, small margin). The ratio is noise.
- Dense cosine is the only extra signal with separation among declined items (0.904), but against the 10 near-domain out-of-scope declines it falls to 0.774 (s1 0.747), and the 6 out-of-scope passes have cosines 0.605 to 0.645, inside the in-scope range.
- Relevant first vs irrelevant first among the 19 in-scope declines: a labelled provision is top 1 in 7, in the top 5 in 13, absent from the top 5 in 6. No signal separates them (AUC 0.62 to 0.79 on 7 vs 12).

## 3. Simple rules, parameter-free (nothing tuned)
Rescue a declined item if the rule holds (in scope rescued of 19 / out of scope rescued of 28):
- R1 reranker top 1 = dense top 1: 3 (2 relevant top 1) / 5
- R2 reranker top 1 = RRF top 1: 3 (1) / 6
- R3 both: 2 (1) / 3
- R4 another top-5 chunk from the same section: 10 (4) / 5
- R5 R3 and R4: 2 (1) / 1 (GH-OS-03 income tax)
As a veto on passed items (decline if the rule fails): each blocks 5 or 6 of the 6 out-of-scope passes but also 35 to 73 of the 98 in-scope passes (16 to 47 with a labelled provision first).
- Every rule adds out-of-scope passes or blocks large numbers of correct answers. None improves false abstention without more false passes.

## 4. The earlier two-signal rule, checked out of sample
The 2026-12-01 over-abstention investigation recorded: answer if s1 >= threshold OR top dense cosine > the highest out-of-scope cosine in gold v2. That cut (0.6454, from SWK-069; 0.661 if the external items count) is fixed by the rule, not tuned here.
- gold v2: rescues 3 of 6 in-scope declines (RDT-008, SWK-145 relevant; RDT-010 with a wrong top 1), 0 out of scope: reproduces the earlier result (in-sample).
- noisy v1, dev30, the five: rescues **0 of 13** in-scope declines, 0 out of scope. The closest out-of-scope item is 0.0013 below the cut (NOISY-SWK-069), and GH-OS-08 (tax on overtime) is 0.008 below.
- It helps long gold scenarios, not the everyday-wording failures, and its margin rests on one item. The author placed the two-signal gate out of scope on 2026-12-02.

## Conclusion
No signal already in the pipeline separates "right provision first, low score" from near-domain out of scope reliably: rank agreement is uninformative, the margin repeats s1, dense cosine overlaps for near-domain questions and its one defined rule does not generalise beyond gold v2. Keep the current gate. Limits: small groups (19 / 6 / 10 near-domain), dev30 and the five are Claude-authored and seen, noisy is derived from gold, one resolver run per item.
