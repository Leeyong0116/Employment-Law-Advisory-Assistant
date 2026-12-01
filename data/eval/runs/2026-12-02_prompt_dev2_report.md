# m4-v6-fmt against m4-v6 on the fresh dev set (2026-12-02)

**Plan:** `docs/plans/2026-12-02-m4-v6-formatting-only.md`. The criteria were fixed before any run.

**Questions:** the fresh developer-written set `data/eval/dev_questions_v2.jsonl` (24):
- 17 reach generation;
- 7 out-of-scope questions are declined by the gate, so only `dv2_out_07` tests the model's own refusal.

**Runs:** identical saved contexts, two runs per arm, DeepSeek `deepseek-flash`, thinking on.

**Files:** `2026-12-02_prompt_dev2_*`.

**Caveats:**
- **Gold v2 had already been observed** when this variant was designed (plan Section 0); it was not used here.
- **The reading is AI-assisted** (Claude) and **not blind**: the format shows the arm.

## 1. Measures

| Measure | m4-v6 r1 / r2 / both | m4-v6-fmt r1 / r2 / both |
|---|---|---|
| In scope answered | 15 / 15 / 30 of 32 | 15 / 16 / 31 of 32 |
| Expected provision cited | 15 / 15 / 30 | 15 / 16 / 31 |
| Out of scope answered | 1 / 1 / 2 (`dv2_out_07`) | 1 / 1 / 2 (the same) |
| Invalid markers, region leaks, names, award as rule | 0 | 0 |
| Uncited per answer (original count) | 0.81 / 0.69 / 0.75 | 0.25 / 0.47 / 0.36 |
| Uncited "other" (read by hand) | 0 | 1: "That exception applies only if those facts are true." (framing) |
| Limitation statements per answer | 0.19 | 0.12 |
| Median words | 148 / 150 / 149 | 123 / 138 / **129 (−13%)** |
| Median latency | 13.9 / 12.4 s | 10.3 / 10.9 s |
| Answers with a table / bold | 0 / 0 | 4 / 31 |

**Status:**
- Run 1: identical between the arms.
- Run 2: `dv2_in_13` (foreign worker and minimum wage) was answered by m4-v6-fmt but INSUFFICIENT_CONTEXT for m4-v6.
  - m4-v6 gave INSUFFICIENT_CONTEXT in both runs; m4-v6-fmt gave it in run 1 and answered in run 2.
  - The answer is correct and grounded: the Order's rates apply to "an employee", with the substitution and offence provisions; GetRight found no provision specific to foreign workers.

**Tables:**
- 4 answers on 3 questions: holiday-work pay by pay basis, Sarawak annual leave by service (twice), termination benefit by service;
- all fit the question;
- every cell is marked;
- 0 drift tables.

## 2. Pairwise reading (run 1, 16 pairs, labels hidden but the format shows the arm)

**Result:** m4-v6-fmt was preferred in 10, m4-v6 in 3, with 3 ties, so **10/13 decided = 77%**.

| Pair | Item | Preferred | Note |
|---|---|---|---|
| P02 | dv2_out_07, foreign helper permit | fmt | m4-v6 applies the foreign-employee prior-approval rule to a domestic helper; fmt says GetRight did not find whether it applies |
| P03, P04, P06, P09, P10, P16 | | fmt | the same content, with key amounts in bold (P10 also gives the appeal route) |
| P07 | weekly hours | fmt | answers the question directly; m4-v6 adds overtime and a definition |
| P08 | holiday-work pay | fmt | a table by pay basis; m4-v6 adds which holidays are paid |
| P15 | advance deduction | fmt | also gives the recovery route |
| P01, P05, P14 | | tie | |
| **P11** | dv2_in_07, rest day | **m4-v6** | **fmt drops the s.59(1B) exception** (the Director General may allow the rest day on any day of the month) |
| **P12** | dv2_in_04, Sarawak annual leave | **m4-v6** | **fmt drops the 10% absence condition**, and the taking and lapse rules |
| **P13** | dv2_in_15, benefit timing | **m4-v6** | fmt drops the 12-month qualification and the cases where nothing is payable |

**Across both runs:**
- In P11 and P12, fmt dropped the condition in run 1 only; m4-v6 stated it in both runs.
- P13 is noise in both arms: m4-v6's own run 2 is a 22-word answer without it.
- In the other direction, fmt states the 30-day early-start rule for maternity pay in both runs (`dv2_in_03`), and m4-v6 never does.

## 3. Fixed criteria (plan Section 4)

| | Criterion | Result | Met |
|---|---|---|---|
| A1 | No status difference between the arms in both runs; a one-run difference is noise only if m4-v6 itself varies | `dv2_in_13` differs in run 2 and m4-v6 does not vary | **no** (the difference is an in-scope item correctly answered) |
| A2 | Out of scope answered: no increase | 2 / 2 | yes |
| A3 | In scope answered: no decrease | 31 / 30 | yes |
| A4 | Expected cited: not lower by more than 1 | 31 / 30 | yes |
| A5 | Invalid markers and region leaks: 0 | 0 | yes |
| A6 | Names and award as rule: not above m4-v6 | 0 / 0 | yes |
| A7 | Uncited per answer at most m4-v6 + 0.3 | 0.36 against 1.05 | yes |
| A8 | "Other" uncited at most m4-v6 + 2 | 1 against 2 | yes |
| B9 | Median words at most m4-v6 + 15% | −13% | yes |
| B10 | Limitation statements at most m4-v6 + 0.1 | 0.12 against 0.29 | yes |
| C11 | At most one drift table | 0 | yes |
| C12 | 0 uncited table cells | 0 | yes |
| C13 | Preferred in at least 60%, **and no pair loses a condition, exception or limitation that m4-v6 states** | 77%, but P11 and P12 lose one (P13 is within m4-v6's own variation) | **no** |

## 4. Outcome under the fixed rule

**Two criteria fail, so m4-v6 stays.** No further prompt revision is made (plan Section 4).

**What the evidence shows:**
- The formatting itself works:
  - tables only where they fit, every cell marked;
  - bold on key amounts;
  - shorter answers;
  - preferred in 77% of decided pairs;
  - no new grounding faults;
  - abstention on the one out-of-scope item that reached generation is unchanged.
- **The failures come from length and stability, not from bold or tables:**
  - in 2 of 32 in-scope answers the shorter layout dropped a condition m4-v6 states (each in one run of two);
  - one in-scope item flipped from INSUFFICIENT_CONTEXT to a correct answer in one run.
- **Likely cause (an observation, not tested):** the added "Keep a simple answer short." line. m4-v6 has no such line, and the author asked for it ("keep simple answers concise"). A layout change without that line was not tried, because the plan allows no revision.

**Sample size:** 17 generated items, two runs each. One out-of-scope item reaches generation, so the model's own refusal is barely tested here.
