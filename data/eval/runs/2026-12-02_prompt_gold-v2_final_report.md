# Gold v2 final evaluation: m4-v8.2-2shot against m4-v6, two runs (2026-12-02)

**Setup:**
- identical saved contexts: `2026-12-02_prompt_gold-v2_contexts.jsonl`;
- 57 items reach generation, 19 low-score declines, 1 clarification;
- unchanged settings: DeepSeek `deepseek-flash`, thinking on, temperature 0, seed 0, 4 workers;
- no prompt, retrieval or criterion was changed between or after the runs;
- run 1 and run 2 are reported separately and pooled; neither is selected.

**Files:**
- `..._answers_<arm>.jsonl` (run 1) and `..._answers_<arm>_run2.jsonl` (run 2);
- `..._comparison.json`, `..._comparison_run2.json`, `..._comparison_all.json`.

The run 1 comparison file was regenerated with the new breakdown fields; its original metrics are identical (checked).

## 1. Results

| Measure | m4-v6 run 1 | m4-v6 run 2 | m4-v6 pooled | 2shot run 1 | 2shot run 2 | 2shot pooled |
|---|---|---|---|---|---|---|
| In scope answered (of 52 with a context) | 48 | 48 | 96/104 | 52 | 52 | 104/104 |
| Expected provision cited | 47 | 47 | 94/104 | 49 | 49 | 98/104 |
| Out of scope answered (of 14) | 1 | 1 | 2/28 | 2 | 2 | **4/28** |
| Invalid markers / region leaks | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Section or Act names (checker) | 2 | 1 | 3 | 2 | 1 | 3 |
| Award as rule (checker) | 1 | 1 | 2 | 2 (1 a checker miss) | 1 | 3 |
| Uncited per answer (original count) | 0.78 | 0.86 | 0.82 | 1.65 | 1.56 | 1.61 |
| Median words | 154.5 | 139 | 149 | 235 | 221 | **227.5 (+53%)** |
| Median / P95 latency | 9.8 / 29.5 s | 12.6 / 28.6 s | 11.4 / 29.5 s | 6.3 / 15.7 s | 6.8 / 18.5 s | **6.5 / 15.8 s** |
| Answers with a table / bold / LIMITS | 0 / 0 / 4 | 0 / 0 / 9 | 0 / 0 / 13 | 8 / 55 / 20 | 8 / 54 / 23 | 16 / 109 / 43 |

**Repeatability:** every item's status was the same in both runs for both arms.

The arms differ on the same 5 items in both runs (m4-v6 INSUFFICIENT_CONTEXT, two-shot answered):
- **JPPM-013:** out of scope;
- **JTKSM-16, JTKSM-68, SBH-043, SBH-078:** in scope, honest partial answers that say what GetRight did not find; no wrong rule.

## 2. JPPM-013 is a recurring grounding failure

**Question:** "What can be done by a party aggrieved by the decision of the Honorable Minister of Human Resources". It is out of scope, and its gate score is 0.316, well above 0.0325.

**The sources** are TLB reg. 15(3), Sabah s.121AS(1) and s.73D(4), Sarawak s.74D(4), and the EA definition of "Minister".

**Two-shot, both runs:**
- it answers from the Sabah and Sarawak public-entertainment appeals ("the Minister's decision is final"), which have nothing to do with the question;
- it opens with "The sources do not set out any appeal ..." (run 1 without a marker);
- run 2 adds a Sabah appeal that is not yet in force.

**m4-v6:** INSUFFICIENT_CONTEXT in both runs.

**Reading:** the two-shot arm has learned "answer the part the sources cover, then say what GetRight did not find" (shot 2, rule 10). When the sources do not bear on the question at all, that pattern produces an off-topic answer instead of the abstention. The 4 honest partial answers in scope come from the same behaviour. This is the failure mode CLAUDE.md calls the worst: a confident answer with irrelevant citations.

## 3. Uncited sentences, by kind

The original count is unchanged; this splits it. Pooled over both runs:

| Kind | m4-v6 (100 answers) | two-shot (110 answers) |
|---|---|---|
| `##` headings of 6+ words (a checker artefact) | 50 | 84 |
| Limitation statements ("GetRight did not find", "the sources do not") | 30 | 68 |
| Table cells without a marker | 0 | 0 |
| Other | 2 | 25 |

The 25 "other" two-shot sentences, read one by one:
- 5 are limitation statements the pattern misses ("GetRight also did not find");
- 8 are framing ("The sources also show how it is started");
- 5 are bullet items under a cited lead-in line (JTKSM-37, SWK-028);
- 6 are one-line conclusions supported by the next cited sentence (for example SWK-092 "Your agreement to a lower rate does not make it lawful", supported by NWCC s.24(2) and s.43; SWK-152, checked against A1754 s.37);
- 1 may go beyond the sources (JPPM-008 run 2, "In practice it is the formal process by which a recognised trade union ... sit down to negotiate").

**Genuinely unsupported uncited legal claims:** two-shot about 1 in 110 answers; m4-v6 0 in 100.

Not counted above: the JPPM-013 answer as a whole (Section 2), and one cited over-reading seen in RDT-007 ("so the lack of a written contract does not by itself mean you have no contract of service [1]", which EA s.10 does not state).

## 4. Does the extra length add coverage or repetition?

**Pooled measures** (two-shot against m4-v6):
- median words 227.5 against 149;
- mean cited sources 3.81 against 3.27;
- limitation statements 0.74 against 0.39 per answer;
- sentences that repeat an earlier one in the same answer (60% or more word overlap): 0.75 against 0.53 per answer;
- answers with at least one such repeat: 54/110 against 36/100.

**Read side by side**, for the largest growth:
- **SWK-086, "definition of minimum wage" (23 against 258 words):** m4-v6 is too vague to be useful; the two-shot gives the definition (useful), then a rates table and the full list of "wages" exclusions, which the question did not ask for.
- **JPPM-002, unfair dismissal (156 against 345):** the extra is partly coverage (the remedy sought, the burden of proof in more detail, the misconduct route, the missing time limit stated), and partly repetition (union membership is said twice, and the burden is repeated across bullets).
- **RDT-007, the poor-performance scenario (197 against 397):** some useful coverage (why a missing written contract is not fatal), some repetition (misconduct against poor performance is stated in the opening and again in the bullets), and one over-reading.

**Verdict:** about half the extra length is real coverage (more cited sources, honest gaps), and the rest is repetition, drift and longer headings. On gold v2 against m4-v6 that works against the plan's goal ("easier understanding, not longer answers").

## 5. Tables

**Usage:**
- 8 of 52 answered in-scope items in each run (15%);
- 6 items have a table in both runs;
- every table cell carries a marker (0 uncited cells).

**Read for fit:**
- **Appropriate, clearer than bullets (6 items):**
  - SBH-040 and SWK-023 (notice by length of service);
  - SWK-152 (sick leave tiers);
  - SWK-088 (minimum wage rates, as asked);
  - JTKSM-35 (rates before and after a change of hours, a strong use);
  - RDT-005 (when wages are due in three termination situations).
- **Drift (3 items):**
  - SWK-086 and SWK-091 put a rates table in answers to a definition question and a legal-implications question;
  - SWK-033 answers "the limit for overtime" with a table of overtime rates.

Tables help where the answer has three or more parallel items, and the prompt's "three or more parallel items" rule is mostly followed. Drift tables add length without answering the question.

## 6. Recommendation, made after seeing the gold v2 results

**Do not merge m4-v8.2-2shot as the `main` prompt. Keep m4-v6 on `main` as the answer baseline for RAGAS.**

**Reasons:**
1. **A reproducible grounding regression** on the out-of-scope side: JPPM-013 is answered off-topic in 2/2 runs (out of scope answered 4/28 against 2/28). Abstention protects the core contribution, and this is the failure the project ranks worst.
2. **Answers are 53% longer**, with measurably more repetition, against the stated goal.
3. **The gains are real but do not outweigh these:**
   - expected provision cited 98 against 94 of 104;
   - median latency 6.5 against 11.4 s;
   - honest partial answers instead of an empty notice on 4 items;
   - well-used tables in 6 items.

**Merge (recommended):**
- the frontend bold and table rendering and the table-aware uncited check (commit `7de423f`); harmless with m4-v6, which emits neither;
- the experiment records, so the two-shot arm stays documented as a measured alternative and future work.

**Status of this recommendation:**
- The selection criteria (plan Section 4, against m4-v7 on the dev set) were met, and that selection stands as recorded.
- This recommendation comes from the final evaluation, which had no predefined adoption thresholds against m4-v6.
- For transparency: the plan's own grounding rule (out of scope answered, no increase) and length limit (+25%) would both fail on this comparison if they were applied to it.
- The decision is the author's.
