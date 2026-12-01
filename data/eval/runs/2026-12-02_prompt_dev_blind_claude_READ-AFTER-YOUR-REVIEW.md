# Claude's blind judgments and citation reading (prompt experiment, dev set, 2026-12-02)

**Author: do not open this file until you have finished your own 15 pairs** (`2026-12-02_prompt_dev_blind_author15.md`).

Comparison: m4-v8.2-2shot vs m4-v7 (the author's decision 2026-12-02, a deviation from plan Section 4). All 22 pairs read. Judgments were written before the key was opened.

**Limits:** the arm can be recognised from the format (m4-v7 never uses bold or tables), so the reading is not truly blind. Claude also wrote the demonstrations and the prompts. The sample is 22 items, one run per arm.

## Judgments

| Pair | Preferred | Why |
|---|---|---|
| P01 | B | Both handle the awards as cases; A cites the award that says an inquiry should be held [2] for the claim that its absence is not decisive (only [3] supports that). B is accurate and as clear. |
| P02 | A | A answers the unpaid-wages concern directly and honestly; B adds an irrelevant award about one claimant's unpaid months (twice) and an estate-only rule. |
| P03 | B | Same content; B's table makes the three bands easy to read and the conditions are grouped clearly. |
| P04 | B | B states the 2023 point as 'GetRight did not find' (rule 10); A says the sources 'do not show that the changes altered' the counts, a weaker claim cited to s.60F(1), and repeats the 60-day point. |
| P05 | B | Both correct; B stays on payment timing and notes the amended rule replaces the old one; A adds tangential leave-pay points. |
| P06 | A | Both correct; A also covers the pending-recognition restriction (s.10(2)), which bears on union-related dismissal; B is shorter but less complete relative to the sources. |
| P07 | A | Same coverage; A's table and grouping read more easily; B is fine. |
| P08 | A | Same coverage; A's table makes the day counts clearer; near tie. |
| P09 | A | A answers 'how many days' with a clear table including the 60 days, and covers dental certificates, exclusions and the annual-leave overlap; B is accurate but thinner. |
| P10 | A | A's table fits the two-by-three structure of the rule and it correctly notes that the over-normal-hours rule does not cover piece rates; B is clear but longer to scan. |
| P11 | A | A is honest that the referenced sections' content is not in the sources; B characterises them as 'wage, advance, deduction' provisions, which s.92's text does not support. A's 'source [1]' wording is clumsy. |
| P12 | A | Focused on the question with a clear table; B also covers taking and paying, which the question did not ask. (Demonstration-topic item.) |
| P13 | A | A includes the extra paid holiday for days appointed for that year (s.60D(1)(b)), which B omits, so B's '11 paid holidays' is incomplete. |
| P14 | B | Same content; B's table of 4 / 6 / 8 weeks and grouped notes are clearer. |
| P15 | A | B gives only the 98 days; A adds when the leave can start and the 30-day rule, which a user asking about length needs. A's LIMITS question is unnecessary. |
| P16 | B | B names the actual rates that do not apply and says what GetRight could not find; A repeats itself. |
| P17 | tie | Equivalent content. A is shorter; B is better structured but adds an uncited claim that the sources allow no other dismissal without notice (close to false exclusivity). |
| P18 | A | A answers the weekly maximum directly (45, 48, shift average); B is more complete but adds young-person and definition points that drift from the question. |
| P19 | B | B gives the rates clearly and explicitly marks the RM1,500 rate as superseded; its table repeats identical columns, a minor fault. |
| P20 | A | A answers the user ('you') with the three grounds, the burden and the other protected periods; B writes in the third person and misstates the burden ('not on those grounds' instead of not on the ground of pregnancy). |
| P21 | B | B states that the Director General cannot entertain a late representation; A wrongly says the sources do not say what happens after 60 days. |
| P22 | tie | Equivalent content and clarity. |

## Result (from the key)

- **All 22 pairs:** m4-v8.2-2shot preferred in 15, m4-v7 in 5, 2 ties, so **15/20 decided = 75%**.
- **Without the demonstration-topic items** (`dev_in_01`, `reg_03`): 13/18 = **72%**.
- **m4-v7 preferred** in `dev_in_12`, `reg_02`, `dev_in_06`, `dev_in_10` and `dev_in_14`.
  - The reasons are a wrong citation, an irrelevant award, missing coverage, drift from the question, and a wrong claim that the sources are silent.

## Citation reading (all 22 answers per arm, each cited sentence or cell against its block)

- **m4-v8.2-2shot:** 1 cited statement not supported.
  - `dev_in_12`: the award that says an inquiry ought to be held is cited for the claim that its absence is not decisive. The other cited award supports the claim.
  - Two uncited content faults:
    - `dev_in_14` says the sources do not say what happens after 60 days, but s.20(1A) says the Director General shall not entertain a late representation;
    - `reg_04` claims, without a marker, that the sources allow no other dismissal without notice (close to false exclusivity).
- **m4-v7:** 2 cited statements not supported, plus 1 weak one.
  - `dev_in_07` calls the sections that s.92 refers to "wage, advance, deduction" provisions; s.92 does not say what they cover.
  - `reg_06` misstates s.41A(2): the employer must prove the termination was "not on those grounds" instead of not on the ground of pregnancy.
  - Weak: `reg_08` says the sources "do not show" that the 2023 changes altered the counts, cited to s.60F(1).
  - Incomplete: `dev_in_09` omits s.60D(1)(b), the extra holidays appointed for the year.
- **Criterion** (no more unsupported cited sentences than the baseline): met, 1 against 2.

## Section 4 thresholds (with the deviation)

| Threshold | m4-v7 | m4-v8.2-2shot | Met |
|---|---|---|---|
| Answer rates (in scope answered, expected cited, out of scope answered) | 21/21, 5/5, 1 | 21/21, 5/5, 1 | yes, same |
| Invalid markers, region leaks, section names, award as rule | 0 | 0 | yes |
| Demonstration copies (read by hand) | | no leakage | yes |
| Uncited per answer (limit 1.39) | 1.09 | 1.32 | yes |
| Citation reading | 2 | 1 | yes |
| Preferred in decided pairs (at least 60%) | | 75% | yes |
| Median words (+25% at most) | 248.5 | 278.5 (+12%) | yes |
| Median latency (+3 s at most) | 8.0 s | 5.7 s | yes |

**Claude's recommendation:** adopt m4-v8.2-2shot for the gold v2 final run against m4-v6, if the author's 15 pairs agree.
