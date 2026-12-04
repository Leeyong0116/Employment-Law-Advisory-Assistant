# Devlog 2026-12-05: sibling subsection expansion feasibility (read-only, exploratory)

**Status: exploratory, not adopted; waiting for the author.** No production file, index, threshold, resolver, reranker or generator changed; nothing committed. Gold v2 is previously seen and the rules were written after SBH-043 was known; noisy v1, dev30 and the frontend five are seen / Claude-authored. Not independent validation.

Files (`data/eval/runs/2026-12-05_sibling_*`): `rules.py` (eligibility, B and C, self-tested), `trace_script.py` (top-20 traces, asserted equal to production), `phase1_script.py` / `phase1_inventory.json`, `contexts_script.py` / `contexts.json` (A, B, C contexts per item), `e2e_script.py` (pre-registered criteria in the docstring), `e2e_run1.jsonl` / `e2e_run2.jsonl` (every answer), `analysis.py`.

## Phase 1: inventory (gold v2, 52 in-scope items passing the gate, 4 saved m4-v6-layout runs)
- **Strict pattern (decisive subsection outside the top 5, sibling in the top 5, generator refuses): 0.** SBH-043 looked like one (s.83(1) at rank 8, four s.83 siblings in the top 5), but the number of days (98) is in the s.2 definition of "eligible period" (rank 14), not in s.83(1). With s.83(1) added it is still refused in 4/4 C and B answers. It is the s.2 definition gap (same as JTKSM-16; plan `docs/plans/2026-11-27-s2-definition-expansion.md`).
- Sibling missing but answered with an expected provision in 4/4 runs: JPPM-003 (IRA s.20(3), not in the top 20), JPPM-011 (IRA s.17(2), rank 7).
- Correct section absent or lexical false match: SBH-078 (NWCC s.43 first, Sabah s.130J rank 6: a different section, so no sibling rule reaches it), SWK-093 (NWCC s.44 rank 6), SWK-091 (s.24(2) rank 9), RDT-006 (expected not in the pool), JTKSM-10 (First Schedule not in the pool).
- Legislation does not directly answer: JTKSM-68. Low-score abstentions: 7 (the gate runs before expansion, so expansion cannot help).
- Seen sets, retrieval only: NOISY-JPPM-008 (s.13(4) rank 8), GH-IS-05 (s.60A(1) rank 7), F2 (s.24(1), (4) not in the pool), NOISY-JPPM-003.

## Phase 2: variants (rules fixed before generation)
Eligible sibling: same document and section, not s.2, no amending-Act chunks, region-allowed, in force; a superseded Sarawak subsection only together with its in-force A1754 amendment (deleted, omitted and not-yet-in-force skipped, e.g. Sabah's 123 not-yet-in-force chunks). B: all siblings of every top-5 section, no cap. C: only a section with >= 2 chunks in the top 5, pool-ranked first, total statute context <= 12 (production cap). Siblings after the existing expansion, before awards; citations from chunk metadata as usual.
Gold v2 items passing the gate whose context changes: B 53/57 (median +8 chunks, max +36), C 28/57 (median +4, max +7).

## Phase 3: end to end (A rerun fresh; 2 runs; m4-v6-layout, deepseek-flash, thinking on)
| On C's 28 gold items | A run 1 / 2 | C run 1 / 2 |
|---|---|---|
| In scope not answered | 1 / 2 | 2 / 2 |
| In scope citing an expected provision | 24 / 23 | 23 / 23 |
| Out of scope / external answered | SWK-033 / SWK-033 | SWK-033 / none |
| Invalid markers, region leaks | 0 | 0 |

B on 53 items: in scope not answered 2/3 (A) vs 4/4 (B); JPPM-013 (out of scope, Minister's decision) **answered in 2/2 B runs**, citing added Sabah / Sarawak s.73D(5) / s.74D(5) siblings; SBH-078 refused in B (A answered with "no specific penalty").
Pre-registered criteria for C: 1 fails (SBH-043 refused), 2 fails in run 1 (JTKSM-16, which A also refuses in run 2), 4 fails in run 1; 3 and 5 pass. **C does not meet the criteria.**
Reading every sentence that cites an added sibling (both runs): accurate paraphrases, no wrong legal claim found. Several answers gain material conditions: F2 run 2 gives the 50% cap with the s.24(9) exceptions (the limit recorded 2026-12-02), SWK-028 adds the five-surviving-children allowance bar (s.84(5), checked not amended by A1754 s.24), RDT-007 / SBH-041 the suspension-pay rule, JTKSM-40 / SBH-027 / SWK-040 the remaining procedure. Claude's reading, not legal verification. A's own status or cited set differs between its two runs in 18/57 items, so single flips are within noise.
Cost (paired, same items): C +520 prompt tokens median (+33%), +1.4 s median latency; B +928 (+54%), +1.3 s median, up to +4,092 tokens.

## Conclusion
Sibling expansion does not fix the motivating case: SBH-043 needs an s.2 definition, which the s.2 definition plan covers. In gold v2 there is no case where a sibling subsection was the missing decisive evidence and the generator refused. It does make answered questions more complete (more conditions and exceptions) without wrong claims in the reading, at +33% tokens; uncapped B answers an out-of-scope question. Recommendation: no separate implementation experiment now; if anything, the s.2 definition plan targets SBH-043 and JTKSM-16 directly.
