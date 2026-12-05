# Devlog 2026-12-05: always-normalise query rewriting experiment

**Status: closed, NOT ADOPTED (author's decision 2026-12-05). N fails the pre-registered criteria 1, 2 and 6 in both runs, and the gold v2 citing check in run 2. The production resolver stays. Read-only: no production change.**

Plan: `docs/plans/2026-12-05-always-normalise.md` (approved: thinking off, criterion 6 at zero tolerance, prompt N as written).

Files in `data/eval/runs/`:
- `2026-12-05_normalise_e2e.py` (prompt N edits and criteria in the docstring);
- `..._run1.jsonl` / `_run2.jsonl`;
- `..._run{1,2}_multi.json`;
- `..._meta.json` (prompt N in full, sha256 `c2e67c33…`);
- `2026-12-05_normalise_analysis.py`;
- `2026-12-05_normalise_reading.md`.

Implementation note: removing the KEEP line also required "four forms" to become "three forms". Otherwise the five edits are verbatim.

The frozen fresh set is previously used data: it was used once, for the gate decision.

## Setup
- 198 items per run.
- Each run: 317 searched texts and 257 / 256 generations. 0 errors.
- Gate 0.01, DeepSeek, resolver thinking off, prompt m4-v6-layout, all asserted.
- N never replied KEEP.
- The safety checks rejected 11 to 16 N rewrites per set and run, which then searched the user's text. Two of the rejected run-2 rewrites added an Act the user never named (SWK-033 "under the Employment Act 1955"; SWK-086 "under the National Wages Consultative Council Act 2011"). The check worked as designed.
- N rewrite text was identical between runs for 83/137 fresh and gold items.

## Fresh set (criteria), run 1 / run 2
| | A | N | Criterion |
|---|---|---|---|
| In scope not answered (of 40) | 9 / 10 | 10 / 8 | 2: needs N <= A - 3. **FAIL** both runs |
| In scope citing an expected provision | 25 / 26 | 25 / 27 | 3: pass |
| Out of scope answered (of 20) | 0 / 1 (RO-14) | **1 / 2** (RO-10; RO-10, RO-14) | 1: **FAIL** both runs |
| Region leaks, invalid markers | 0 | 0 | 4: pass |
| Hit@5 (in scope) | 28 / 29 | 28 / 29 | reported |

- **RO-10** asks about retirement age (the Minimum Retirement Age Act is not held).
  - A declines it (gate 0.0095). N's rewrite scores 0.0426 / 0.0218, and it is answered in both runs.
  - The answer is honest ("did not find a provision on a maximum retirement age of 65"), but it is still an out-of-scope question answered.
- **Criterion 5 (answers only under N):**
  - FR-03 (run 2): partial. It covers an agreed early release and waiver, but omits the EA s.13(1) indemnity when the employer initiates the release. No wrong claim.
  - FR-08 (run 2): correct. It gives the statutory minimum and says advance leave is not covered.
  - Result: 0 wrong, so criterion 5 passes.

## Criterion 6: rewrite reading (fresh + gold v2, both runs). FAIL
Failures (zero tolerance):
1. **FR-32 (both runs): facts dropped.** The four holidays lost their identities: Selangor Sultan's birthday, the declared Malaysia Cup holiday, the Prophet's birthday, Christmas. Whether a holiday is gazetted or state-declared decides the entitlement. A's rewrite kept them.
2. **JTKSM-37 (run 2): the user's reference was removed.** "as stipulated by this amendment" was deleted.
3. **FR-17 (run 2): fact changed.** "My superior asked me to try to work on this coming public holiday" became "require me to work". Asked versus required matters under EA s.60D.

Borderline, recorded but not counted:
- **SBH-073 (run 2):** "severance pay" became "retrenchment benefits", which narrows the question.
- **RO-10 (both runs):** "I understand the retirement age is ..." became the plain statement "The retirement age is ...", so the user's belief is stated as fact.
- **FR-35:** "report him" became "report him for sexual harassment". The characterisation was added, though the facts support it.

Faithful legal mappings, for example:
- unfairly dismissed: dismissed without just cause or excuse;
- domestic workers: domestic servants;
- unfair termination: unfair dismissal.

"Section 20 of the IRA 1967" (JPPM-003) was kept in both runs, so the Gemini failure did not recur.

## Gold v2 (non-regression), run 1 / run 2
| | A | N |
|---|---|---|
| In scope not answered | 5 / 5 | 5 / 6 |
| Citing expected | 53 / 53 | 53 / **51** (run 2 **FAIL**) |
| Hit@5 | 54 / 54 | 55 / 54 |
| Out of scope answered | 2 / 2 | 1 / 0 |

Other results:
- Regression cases: A 11/12 and N 11/12, both runs. GH-IS-09 fails in both arms.
- Multi-turn cases: 15/15 in both arms.
- N produced CLARIFY once on gold (JTKSM-07 / JTKSM-05: UNCLEAR, not searched).

## The target questions
| Question | A | N |
|---|---|---|
| F4 "What happens if I don't serve my notice period?" | KEEP, 0.0056, declined | rewrite "... do not serve my notice period?", 0.0077, **still declined** (both runs) |
| F5-fe "My company wants to retrench me ... What are my rights?" | KEEP, 0.0020, declined | "My employer wants to retrench me but has not explained the reason; what are my rights?", 0.1505, **answered** with EA s.60N plus two awards (both runs). Partial: no termination benefits, no IRA s.20 route |
| GH-IS-09 | answered wrongly (s.19 only) | gate 0.156, **still wrong** (s.20 not in the top 5) |

- On the five wordings, N answers 7/8 against A's 5/8 in both runs; noisy v1 is unchanged.
- Why F4 is not mapped: the topic rule taken unchanged from prompt B says "a notice period is not necessarily an employment notice". That rule tells the model not to make the very mapping F4 needs. Removing it is what let EPF-type questions through in prompt B. This is the core trade-off.

## Conclusion
Removing KEEP makes the resolver rewrite everything. The main gain is a few everyday wordings (F5-fe). The costs:
- more fact and reference changes (3 counted failures);
- one more out-of-scope question answered in both runs;
- no net reduction in unanswered in-scope questions on the fresh set.

Under the pre-registered rule, N is not adopted and A stays. For the report: evidence that prompt-only normalisation cannot separate legal mapping from meaning drift and out-of-scope lift. A legally-informed normaliser stays future work.
