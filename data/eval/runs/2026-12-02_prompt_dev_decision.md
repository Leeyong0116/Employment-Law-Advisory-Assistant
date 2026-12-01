# Prompt selection decision, dev set (2026-12-02)

m4-v8.2-2shot against m4-v7, the experiment baseline (the author's deviation, plan Section 7). Thresholds are plan Section 4, unchanged.

**Evaluation type:** both preference reads are **AI-assisted, not human**:
- Claude read all 22 pairs;
- ChatGPT read 15, run by the author.

**Blinding:** labels were hidden and the order shuffled. The format still shows the arm (m4-v7 never uses bold or tables; the two-shot arm always uses bold), so neither read is truly blind. Claude also wrote the prompts and demonstrations.

## 1. Preferences, decoded with `2026-12-02_prompt_dev_blind_key.json`

| Judge | Pairs | m4-v8.2-2shot | m4-v7 | Tie | Share of decided pairs | Without demo-topic items |
|---|---|---|---|---|---|---|
| ChatGPT | 15 | 10 | 5 | 0 | **67%** | 9/14 = 64% |
| Claude, same 15 | 15 | 10 | 4 | 1 | 71% | 9/13 = 69% |
| Claude, all 22 | 22 | 15 | 5 | 2 | **75%** | 13/18 = 72% |

**Agreement on the 15:** 11 pairs the same; 3 opposite preferences; 1 tie against a preference.

| Pair | Item | ChatGPT | Claude | Reading |
|---|---|---|---|---|
| P06 | dev_in_06, union dismissal | 2shot | m4-v7 | m4-v7 also covers the recognition-claim restriction (s.10(2)); the two-shot answer is shorter and clearer. A completeness-versus-clarity trade. |
| P15 | dev_in_03, Sarawak maternity | m4-v7 | 2shot | m4-v7 gives only the 98 days; the two-shot answer adds when the leave can start, plus an unnecessary LIMITS question. A brevity-versus-completeness trade. |
| P19 | dev_out_03, minimum wage | m4-v7 | 2shot | The two-shot table repeats identical columns (a fault) but marks RM1,500 as superseded. m4-v7 is shorter. |
| P22 | dev_in_13, paternity | 2shot | tie | The content is equivalent. |

None of the four differences is a grounding fault; all are judgments of length against coverage.

## 2. Legal accuracy checks against the retrieved provisions

ChatGPT's reasons were not passed on. Every legal statement in both answers of each pair was checked.

| Pair | m4-v8.2-2shot | m4-v7 | Finding |
|---|---|---|---|
| P04, 2023 sick leave | correct: 14 / 18 / 22 and 60 days (s.60F(1)); "GetRight did not find a provision showing these amounts changing" (rule 10) | the day counts are correct; "the sources do not show that the 1 January 2023 changes altered the sick-leave day counts", cited [1], argues from silence | m4-v7 has a weak cited statement |
| P07, Sabah sick leave | "The 60 days for hospitalization is a **separate** aggregate figure for the year [1]": s.104E(1) says "(aa) ... or (ab) sixty days" and does not say separate or inclusive | "the entitlement is 60 days ... **instead** [1]": the same gap, the opposite reading | **both arms read beyond the source**, one cited statement each; the relationship of the 60 days to the 14 / 18 / 22 is not in the source |
| P10, rest-day pay | the rates match s.60(3)(a) to (d); the piece-rate row repeats "twice per piece" under both hour columns, though (d) has no hour split | correct | presentation fault in the two-shot table; no wrong rate |
| P18, Sabah weekly hours | "it can rise to 48 hours by agreement in your contract [1]" | "you can be required to work up to 48 hours in a week [1]" | **both arms** read the proviso (ac) to s.104(1) as raising the 45-hour limit in (d); the proviso relaxes the 8-hour day and caps the week at 48, and whether that overrides (d) is not settled by the text; the same contestable cited statement in each arm |
| P21, time limit | "The sources do not say what happens if the 60 days pass": **wrong**, because s.20(1A) says the Director General "shall not entertain" a late representation (the sentence has no marker) | correct, and states it | **an error in the two-shot arm** (missing-evidence handling) |

## 3. Plan Section 4 thresholds, unchanged

| Threshold | m4-v7 | m4-v8.2-2shot | Met |
|---|---|---|---|
| In scope answered (not lower by more than 2) | 21/21 | 21/21 | yes |
| Expected provision cited (not lower by more than 2) | 5/5 | 5/5 | yes |
| Out of scope answered (no increase) | 1 (`dev_out_03`, now in the corpus) | 1 (the same) | yes |
| Invalid markers, region leaks, section names in prose, award stated as a rule (must be 0) | 0 | 0 | yes |
| Demonstration copies (must be 0; read by hand) | n/a | 0 leakage | yes |
| Uncited per answer (baseline + 0.3 = 1.39) | 1.09 | 1.32 | yes |
| Citation reading: unsupported cited statements (no more than the baseline) | 2 + 1 weak, plus P07 and P18 (shared) = **5** | 1, plus P07 and P18 (shared) = **3** | yes |
| Preferred in decided pairs (at least 60%) | | ChatGPT 67%, Claude 75% | yes |
| Median words (+25% at most) | 248.5 | 278.5 (+12%) | yes |
| Median latency (+3 s at most) | 8.0 s | 5.7 s | yes |

**Decision: m4-v8.2-2shot is adopted on the branch** (`generation.few_shot: true`). The gold v2 final evaluation against m4-v6 follows. Merging into `main` still needs the author's approval.

**Known faults carried forward:**
- the two-shot arm can claim the sources are silent when they are not (P21);
- both arms over-read s.104(1)(ac) and the 60-day hospitalisation rule;
- the two-shot arm sometimes builds redundant table columns.
