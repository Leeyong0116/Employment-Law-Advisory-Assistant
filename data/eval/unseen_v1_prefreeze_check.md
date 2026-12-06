# Unseen set v1: pre-freeze check (2026-12-06)

- **What was checked:** `unseen_v1_draft.jsonl`, all 30 items, together with `unseen_v1_review.md`. The file `unseen_v1.jsonl` does not exist yet; it is created only at the freeze.
- **Who checked it:** Claude, offline. This is not an independent legal review. The dataset was not changed.

## Checks that pass

- **Chunk ids:** all 56 expected chunk ids exist in `chunks.jsonl`.
  - The status of each one fits what the item tests: SWK s.76(1) is `deleted` (UN-26); SWK s.84(7) and the s.2(1) "employee" definition are `superseded` (UN-28, UN-30).
- **Duplicates:** no duplicate of an earlier question. The highest word overlap is 0.357 (UN-28 against SBH-019, a licence fee question).
  - A keyword search of every earlier set found no question with the same meaning for the 6 FAQ items (pay cut after 45 hours, night work, five children, maternity allowance amount, who is covered).
- **Regions:**
  - The 6 FAQ items have the region of their official source.
  - The 24 forum items are Peninsular by the rule fixed before labelling. Only UN-06 has a hint otherwise (see decision B).
- **Counts:**
  - 22 in scope, 3 out of scope, 5 external.
  - Topics in scope: wages 6, hours 5, leave 6, termination 3, dismissal 2.

## Reference answers that need a fix (before freezing)

| Item | Problem (checked against the provision text) | Proposed fix |
|---|---|---|
| UN-13, UN-19 | Both say "a contract for more than one month must be in writing (s.10(1))". The text covers a contract "for a specified period of time exceeding one month or for the performance of a specified piece of work" lasting over a month. An open-ended verbal job (UN-19) or a weekly-paid job (UN-13) may not fall under it. | Quote the s.10(1) wording and say it applies to contracts for a specified period or piece of work. Keep s.10(1) expected. |
| UN-14 | Two claims rest on provisions that are not expected: "this comes on top of the contractual notice or pay in lieu" (no expected provision says so) and "s.60J, on which the Regulations rest". It also leaves out "pro-rata as respect an incomplete year" (reg. 6(1)), which matters here (about 13 months of service). | Add `EA1955_s60J_1` as expected, or drop the s.60J clause. Drop "on top of" or say the Regulations do not tie the benefit to notice. Add the pro-rata rule. |
| UN-16 | Says lateness is "not among the deductions an employer may make without a request". That implies it is allowed with a request, but lateness is not in s.24(3) or s.24(4) either. | Say "not among the deductions the Act allows (s.24(2) to (4))". Optionally add `EA1955_s24_3` and `EA1955_s24_4`. |
| UN-18 | "Others need the employee's written request" is s.24(3), which is not among the expected provisions. | Add `EA1955_s24_3` as expected. |
| UN-26 | Cites "rules on working at night (s.105 as amended by A1754 s.34)", but `A1754_s34` is not among the expected provisions. | Add `A1754_s34`, or drop that sentence. |
| UN-30 | The expected s.2(1) "employee" definition is superseded. Its amendment (`A1754_s3_a_viii`, "Schedule" becomes "First Schedule") is not listed. | Add `A1754_s3_a_viii` as expected. |
| UN-08 | Answers "Yes" for "each employers in Malaysia". s.60A(1) is "Except as hereinafter provided" (s.60A(2) emergencies), and the EA covers Peninsular Malaysia and Labuan only. | Begin with "Yes, for employees under the Employment Act (Peninsular Malaysia and Labuan)". Name the s.60A(2) exceptions. |

**A correction to my own earlier review.** In the manual review and in CLAUDE.md I wrote that "EA s.10(1) requires writing for a contract over one month" (NOISY-JTKSM-74). This has the same wording problem as UN-13 and UN-19.
- The verdict still stands: the statement "nothing in the sources requires a contract of service to be in writing" is wrong for contracts of a specified period over one month.
- But the reason should quote the s.10(1) conditions. I have not changed those files; tell me if you want them corrected.

## Decisions for the author

- **A. Borderline scope: UN-21 and UN-23.**
  - UN-21 (emergency leave taken from annual leave) is labelled out of scope, and UN-23 (all staff must agree to a pay cut) is labelled external.
  - An honest answer such as "the Act has no emergency leave" or "no held provision governs consent" is defensible for both.
  - **Recommendation:** keep the labels, add `borderline: true`, and report the abstention figures with and without these two items. This is decided before the run, so it is not tuning.
- **B. UN-06 region.** The poster's forum profile says Sarawak, but the post names no State.
  - **Recommendation:** keep Peninsular, as the rule set before labelling requires. Changing it now would be a judgement made after seeing the item.
- **C. East Malaysia coverage.** Only 6 of 30 items are Sabah or Sarawak, all from the official FAQ; there is no Sabah or Sarawak forum question.
  - **Recommendation:** accept, and state it as a limitation. Adding Sabah or Sarawak runs of the Peninsular forum questions would need new reference answers and more budget.
- **D. Concentration.**
  - 3 of the 5 external items are about EPF.
  - Some provisions repeat: s.24 in 3 items, and s.60A(1), s.60F(1), s.12 / s.13 and s.10(1) in 2 each.
  - UN-17 depends on EA s.20, the provision behind the known failing case GH-IS-09.
  - **Recommendation:** accept. Report UN-17 next to the known limitation, not as a new defect.
- **E. Old posts answered on current law.** UN-06 (2015, the old RM2,000 threshold), UN-08 (2022) and UN-17 (2015) are labelled on the current text.
  - **Recommendation:** accept, as done for FR-32.

## Ready to freeze?

**Not yet.** No question needs replacing, and the selection, scope labels and regions are sound. But 7 reference answers need the small fixes in the table, mostly wording and expected-id additions. After you approve the fixes and decide A to E:
1. I apply them to the draft.
2. You read the changed rows.
3. I copy the draft to `unseen_v1.jsonl` and fingerprint it.

Stage 2 does not start until you approve it.
