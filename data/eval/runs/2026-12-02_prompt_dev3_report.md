# Final prompt experiment: m4-v6-layout against m4-v6 (2026-12-02)

**Plan:** `docs/plans/2026-12-02-m4-v6-layout-only.md`, with the criteria pre-registered in commit `f350ecc` before any run.

**Questions:** the fresh developer-written set `data/eval/dev_questions_v3.jsonl` (24):
- 15 items reach generation in each run: 12 in scope and 3 out of scope (part-time workers, medical insurance, the Singapore minimum wage);
- 9 are declined by the gate, the same for both arms.

**Runs:** identical saved contexts, two runs per arm, DeepSeek `deepseek-flash`, thinking on.

**Files:** `2026-12-02_prompt_dev3_*`.

**Caveats:**
- Gold v2, dev v1 and dev v2 had been observed before this experiment.
- The reading is AI-assisted (Claude) and **not blind**.

## 1. Measures (run 1 / run 2 / pooled)

| Measure | m4-v6 | m4-v6-layout |
|---|---|---|
| In scope answered (of 12) | 10 / 11 / 21 of 24 | 11 / 11 / 22 of 24 |
| Expected provision cited | 10 / 11 / 21 | 11 / 11 / 22 |
| Out of scope answered (of 3) | 1 / 1 / **2** (`dv3_out_02`) | 2 / 2 / **4** (`dv3_out_02`, `dv3_out_06`) |
| Invalid markers, region leaks, names, award as rule | 0 | 0 |
| Uncited per answer (original count) | 1.55 / 0.75 / 1.13 | 1.23 / 1.15 / 1.19 |
| Uncited "other" | 0 | 2, both limitation statements the pattern misses |
| Limitation statements per answer | 0.48 | 0.38 |
| Median words | 235 / 143 / 158 | 180 / 168 / 177 (+12%) |
| Answers with a table / bold | 0 / 0 | 2 / 25 |

## 2. Status differences, classified as pre-registered

| Item | m4-v6 r1 / r2 | layout r1 / r2 | Class |
|---|---|---|---|
| `dv3_in_05`, deduction for accidental damage | INSUFFICIENT / answered | answered / answered | **neutral** (m4-v6 itself varies) |
| `dv3_out_06`, "Does my employer have to provide medical insurance?" | INSUFFICIENT / INSUFFICIENT | answered / answered | **harmful** by definition: an out-of-scope item answered where m4-v6 declines it |

The `dv3_out_06` answers are honest:
- "GetRight did not find a provision ... that requires an employer to provide medical insurance";
- they describe the Sabah estate medical-care provisions (s.121O, A1754 s.52) and mark them **not yet in force**;
- no wrong rule, no region leak.

They are still an answer to an out-of-scope question that m4-v6 declines both times. This is the same direction of change seen in every looser-format arm:
- the two-shot JPPM-013 (out of scope, harmful) and its 4 gold in-scope partial answers;
- m4-v6-fmt's `dv2_in_13` (in scope, beneficial).

## 3. Material conditions, both directions

All four answers per in-scope item were compared: 10 items answered by both arms, plus `dv3_in_05`.

**Checked:**

| Item | Conditions checked |
|---|---|
| `dv3_in_01` | the 12-hour cap with its exceptions |
| `dv3_in_02` | written request, Director General approval, not unreasonably withheld |
| `dv3_in_04` | inquiry duty, 30-day refusal notice, the Director General's direction, the 30-day report |
| `dv3_in_07` | the 7-day offer, terms not less favourable, unreasonable refusal, deemed termination and the old employer's liability, continuity, notice |
| `dv3_in_08` | the RM4,000 wage threshold, holiday overtime by category |
| `dv3_in_09` | 12 months' service, the 30-day notification, five confinements |
| `dv3_in_10` | 60 days, the notice proviso |
| `dv3_in_12` | ÷26, ÷ normal hours |
| `dv3_in_13` | pay depends on work, 12 normal working days in 4 consecutive weeks, no pay, the excluded days |
| `dv3_in_14` | 2× hourly rate beyond normal hours, the piece-rate gap |

**Results:**
- Omitted by m4-v6-layout: **0**. Omitted by m4-v6: **0**.
- Points absent from some answers, none a material condition under the definition: the filing office (`dv3_in_10`, layout run 2), "in addition to s.13 payments" (`dv3_in_13`, layout run 1), and the general 8 h / 45 h limits (`dv3_in_01`, m4-v6 run 2).
- `dv3_in_05`: neither arm concludes that the deduction is unlawful beyond what s.24(1) states; m4-v6-layout says what GetRight did not find.

## 4. Readability

**Tables:** 2, both fit with 3 parallel tiers and every cell marked:
- `dv3_out_02`, annual leave by length of service;
- `dv3_in_13`, lay-off benefit by length of service.

**Run 1 pairs** (11 items answered by both arms; read with the arms known):
- m4-v6-layout was preferred in 5 (12-hour question, harassment, sale of business, Sabah overtime, part-time with a table): shorter, with key figures in bold and no tangents;
- 6 were ties;
- m4-v6 was preferred in 0.

## 5. Pre-registered criteria

| | Criterion | Result | Met |
|---|---|---|---|
| A1 | 0 harmful status changes | `dv3_out_06` in 2/2 runs | **no** |
| B1 | Condition omissions: layout at most m4-v6 | 0 against 0 | yes |
| B2 | No consistent loss | none | yes |
| C1 | Out of scope answered: no increase | 4 against 2 | **no** |
| C2 | Expected cited not lower by more than 1 | 22 against 21 | yes |
| C3 | Markers, leaks: 0; names and awards not above m4-v6 | 0 | yes |
| C4 | Uncited at most +0.3; "other" at most +2 | +0.06; +2 | yes |
| D1 | Median words within ±15% | +12% | yes |
| D2 | Limitation statements within ±0.1 | −0.10 | yes |
| E1 | Drift tables at most 1; 0 uncited cells | 0; 0 | yes |
| E2 | Preferred in at least 60% of decided pairs | 5/5 | yes |

## 6. Outcome

**A1 and C1 fail on one item** (`dv3_out_06`, both runs), so under the pre-registered rule **m4-v6 stays**. This was the final prompt experiment.

**What the series shows** (two-shot, m4-v6-fmt, m4-v6-layout):
- Bold and tables are handled well: every cell is marked, tables are used where they fit, and preference rises.
- Each looser-format arm also moved the boundary between answering and returning INSUFFICIENT_CONTEXT towards answering:
  - in scope, that gave honest partial answers;
  - out of scope, that gave answers m4-v6 declines.
- m4-v6's strict "No bold text and no tables" format appears to be part of what keeps the model's own abstention conservative. That is an observation from these runs, not a tested mechanism.
