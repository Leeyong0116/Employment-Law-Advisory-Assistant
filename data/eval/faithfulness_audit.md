# Faithfulness audit of the 127 claim lines (Experiment D, measure F)

Date 2026-12-06. Audited file: `author_faithfulness_sheet_completed_first_pass.md`. The labels were checked only against the numbered sources under each answer (cited [n] and shown-but-not-cited x), with no outside legal knowledge. No production code, data or API was touched.

**Read this first:**
- The first pass says in its own header that it was assistant-prepared. This audit is also by an AI (Claude). So the result is an AI check of AI labels, not the human author's judgement that measure F was meant to provide, and it is not a legal review.
- The audit was **not blind to the judge**. Earlier in this session I read the J1 judge's flags for JTKSM-35 and SWK-008, and two of my five changes (6.2, 14.3) are on those items.

## Result

| | S | P | U | N | Faithfulness S / (S + P + U) |
|---|---:|---:|---:|---:|---:|
| First pass | 107 | 2 | 0 | 18 | 98.2% |
| **Audited (final)** | **102** | **7** | **0** | **18** | **93.6%** (102 / 109) |

- **Five labels changed, all from S to P.** Each one is a qualifier or exception that the source has and the claim leaves out:
  - 6.2: "approved" incentive scheme;
  - 12.6: "subject to any express prohibition";
  - 14.3: the narrower set of gazetted public holidays;
  - 17.4 and 17.6: a daily limit stated without the s.105(5) and shift-work exceptions.
- **The other 122 labels are agreed.** Five of them have an extra remark in the table: 4.1, 5.2, 6.11, 10.1, 17.1.
- **No claim is unsupported (U).** No claim contradicts its sources, and every number checked (98 days, 30 days, RM1,700, RM8.72, RM50,000, 45 hours and so on) matches.
- **Sensitivity:**
  - counting P as half supported gives 96.8%;
  - counting P as supported gives 100%;
  - the N lines are left out of every figure. Mixed N lines such as 6.11 and 10.1 also hold a supported clause, so counting them as S would raise the score slightly.
- **Pattern:** all 7 P lines are wider than their source (a qualifier dropped, or a general rule given without its listed exceptions). None adds a fact from outside the sources. This matches the kinds the J1 judge found (devlog, J1 section).

## Per item (audited)

| # | Item | S | P | N |
|---|---|---:|---:|---:|
| 1 | JPPM-002 | 4 | 0 | 0 |
| 2 | JPPM-008 | 6 | 0 | 0 |
| 3 | JTKSM-05 | 3 | 0 | 1 |
| 4 | JTKSM-11 | 5 | 0 | 1 |
| 5 | JTKSM-19 | 5 | 1 | 0 |
| 6 | JTKSM-35 | 8 | 1 | 2 |
| 7 | JTKSM-40 | 2 | 0 | 1 |
| 8 | JTKSM-68 | 3 | 0 | 2 |
| 9 | RDT-005 | 5 | 0 | 3 |
| 10 | RDT-008 | 5 | 0 | 3 |
| 11 | SBH-026 | 2 | 0 | 0 |
| 12 | SBH-038 | 6 | 1 | 0 |
| 13 | SBH-046 | 6 | 0 | 0 |
| 14 | SWK-008 | 4 | 1 | 1 |
| 15 | SWK-028 | 5 | 0 | 0 |
| 16 | SWK-106 | 4 | 0 | 0 |
| 17 | SWK-145 | 4 | 3 | 1 |
| 18 | SWK-165 | 3 | 0 | 0 |
| 19 | SWK-088 | 10 | 0 | 1 |
| 20 | SWK-091 | 12 | 0 | 2 |

## All 127 lines

Claims longer than 140 characters are shortened here; the full text is in the audited sheet.

| # | Claim | First pass | Audited | | Reason (changes, and remarks on agreed labels) |
|---|---|---|---|---|---|
| 1.1 | You can make written representations to the Director General asking to be reinstated in your former employment if you consider that you w... | S | **S** | agree |  |
| 1.2 | You may do this whether or not you are a trade union member, and you can file the representations at the Director General’s office neares... | S | **S** | agree |  |
| 1.3 | In one unfair dismissal case, the Industrial Court held that the burden of proof lies with the employer, which must produce convincing ev... | S | **S** | agree |  |
| 1.4 | In that case the court also said the employer must prove that the dismissal process followed proper procedures and that the employee was ... | S | **S** | agree |  |
| 2.1 | Collective bargaining means **negotiating with a view to the conclusion of a collective agreement** [1]. | S | **S** | agree |  |
| 2.2 | Where a trade union of workmen has been accorded recognition by an employer or a trade union of employers, the union may invite the emplo... | S | **S** | agree |  |
| 2.3 | The amendment that would limit this to a "sole" trade union, and the related amendment about a decision of the trade unions of workmen or... | S | **S** | agree |  |
| 2.4 | The party receiving the invitation must reply **in writing within fourteen days** of receiving it, notifying acceptance or otherwise [3]. | S | **S** | agree |  |
| 2.5 | Where acceptance has been notified, the parties must commence collective bargaining **within thirty days from the date of receipt of the ... | S | **S** | agree |  |
| 2.6 | A proposal for a collective agreement may provide for training to enhance the skills and knowledge of workmen, an annual review of the wa... | S | **S** | agree |  |
| 3.1 | No. | S | **S** | agree |  |
| 3.2 | The Act in these sources applies to **Peninsular Malaysia only**, and it has been extended to the Federal Territory of Labuan; the source... | S | **S** | agree |  |
| 3.3 | The territorial scope stated is Peninsular Malaysia, with the extension to Labuan taking effect from **1 November 2000** [1]. | S | **S** | agree |  |
| 3.4 | GetRight did not find a provision in these sources extending this Act to Sabah or Sarawak [1]. | N | **N** | agree |  |
| 4.1 | No. | S | **S** | agree | Agree S. 'No' is an inference, not stated in the sources: the early return is the employee's option (s.37(1)(aa)), and failing to grant the leave is an offence (s.94(a)). |
| 4.2 | The source allows a female employee who is entitled to maternity leave to **commence work early during the eligible period only with her ... | S | **S** | agree |  |
| 4.3 | It does not say an employer may instruct or require her to return early; GetRight did not find a provision on that point. | N | **N** | agree |  |
| 4.4 | Maternity leave is for an eligible period of **not less than 98 consecutive days** [1]. | S | **S** | agree |  |
| 4.5 | Early return is framed as the employee’s option, subject to **employer consent** and **medical certification of fitness** [1]. | S | **S** | agree |  |
| 4.6 | If an employer fails to grant maternity leave to an entitled female employee, that is an offence, and on conviction the court must order ... | S | **S** | agree |  |
| 5.1 | In Peninsular Malaysia and Labuan, paternity leave is **seven consecutive days** of paid leave at your ordinary rate of pay for each conf... | S | **S** | agree |  |
| 5.2 | The sources do not fix the exact date it must start, and because the leave is expressed as consecutive days, it is not taken intermittent... | P | **P** | agree | Agree P. 'Consecutive days' supports 'not intermittent'. But the source does not say whether employer and employee may agree to split the leave, so the categorical wording goes further than the text. |
| 5.3 | You must be a married male employee [1][2]. | S | **S** | agree |  |
| 5.4 | You must have been employed by the same employer for at least **12 months** immediately before the paternity leave starts [2]. | S | **S** | agree |  |
| 5.5 | You must notify your employer of your spouse’s pregnancy at least **30 days** from the expected confinement, or as early as possible afte... | S | **S** | agree |  |
| 5.6 | The entitlement is limited to **five confinements**, regardless of the number of spouses [3]. | S | **S** | agree |  |
| 6.1 | If your ORP stays the same while your agreed normal hours fall from 8 to 7.5, your HRP—and therefore the minimum overtime rate of **1.5 ×... | S | **S** | agree |  |
| 6.2 | ORP is wages for your normal hours of work for one day, but excludes incentive-scheme payments and rest-day or gazetted-public-holiday pa... | S | **P** | **changed** | Drops 'approved': s.60I(1)(a) excludes only payments under an *approved* incentive payment scheme. The first-pass note quotes 'approved', but the claim does not say it. |
| 6.3 | / Pay basis / ORP calculation / Effect of the 7.5-hour change on ORP / | N | **N** | agree |  |
| 6.4 | / Monthly / **monthly rate ÷ 26** [3] / No change from the daily-hours change alone if the monthly rate is unchanged [3] / | S | **S** | agree |  |
| 6.5 | / Weekly / **weekly rate ÷ 6** [4] / No change from the daily-hours change alone if the weekly rate is unchanged [4] / | S | **S** | agree |  |
| 6.6 | / Daily, hourly or piece rate / total wages in the preceding wage period, excluding specified incentive and rest-day/public-holiday payme... | S | **S** | agree |  |
| 6.7 | HRP is ORP divided by your normal hours of work [1]. | S | **S** | agree |  |
| 6.8 | Normal hours means the usual daily hours agreed in your contract, subject to the prescribed limits [2]. | S | **S** | agree |  |
| 6.9 | If your agreed normal hours become 7.5, HRP is ORP ÷ 7.5 rather than ORP ÷ 8; overtime is paid at not less than **1.5 × hourly rate** [2]... | S | **S** | agree |  |
| 6.10 | Overtime means hours worked beyond your normal hours per day; work after the 10-hour spread-over is treated as overtime from the end of t... | S | **S** | agree |  |
| 6.11 | GetRight did not find a provision in the sources stating the 45-hour weekly figure; the sources say agreed normal hours must not exceed t... | N | **N** | agree | Agree N (mostly a 'did not find' statement). Its second clause is a supported claim; counting it S changes little (see sensitivity). |
| 7.1 | Yes—where an employee makes a written request, your employer must obtain **approval from the Director General** to pay wages in legal ten... | S | **S** | agree |  |
| 7.2 | The Director General may impose any conditions he considers fit on that approval. [3] | S | **S** | agree |  |
| 7.3 | The sources do not mention domestic servants, so GetRight did not find a provision on whether those employees are excluded. | N | **N** | agree |  |
| 8.1 | The sources cover discrimination disputes between an **employee and their employer**, which the Director General may inquire into and dec... | S | **S** | agree |  |
| 8.2 | They do not deal with a person who was only applying for a job, so GetRight did not find a provision on whether being rejected at intervi... | N | **N** | agree |  |
| 8.3 | The Director General may inquire into and decide a dispute between an employee and their employer about any matter relating to discrimina... | S | **S** | agree |  |
| 8.4 | An employer who fails to comply with that order commits an offence, and on conviction can be fined up to **RM50,000**, plus a daily fine ... | S | **S** | agree |  |
| 8.5 | GetRight did not find a provision in these sources setting out what counts as discrimination in employment, or saying whether a language ... | N | **N** | agree |  |
| 9.1 | The sources do not set out a step-by-step response to a boss asking for a resignation letter. | N | **N** | agree |  |
| 9.2 | In Peninsular Malaysia and Labuan, a no-notice dismissal for misconduct requires a due inquiry first [1], and a no-notice termination cov... | S | **S** | agree |  |
| 9.3 | Your employer may dismiss you without notice on misconduct inconsistent with your service conditions only **after due inquiry** [1]. | S | **S** | agree |  |
| 9.4 | The same source also allows a downgrade or any other lesser punishment, and suspension without wages cannot exceed **two weeks** [1]. | S | **S** | agree |  |
| 9.5 | In Peninsular Malaysia and Labuan, if you leave before the expiry of notice your employer has given you without your employer’s prior con... | S | **S** | agree |  |
| 9.6 | If you terminate without notice under the provisions described in the Peninsular Malaysia/Labuan source, your wages up to the day before ... | S | **S** | agree |  |
| 9.7 | For Sabah, source [5] deals with an employee terminating without notice; GetRight did not find a Sabah source on the employer’s payment o... | N | **N** | agree |  |
| 9.8 | GetRight did not find a provision on whether a warning letter or termination letter must be given, on a **one-month salary** payment, or ... | N | **N** | agree |  |
| 10.1 | The sources support a written contract fixing the notice period, but they do not establish whether a separate penalty of one month’s sala... | N | **N** | agree | Agree N. It mixes a supported clause with a statement of what the sources do not cover. |
| 10.2 | In Sabah, the notice period must be the same for employer and employee and is set by a written contract term; if the contract is silent, ... | S | **S** | agree |  |
| 10.3 | In Sabah, if you leave without giving the required notice, the source permits termination without notice, or without waiting for notice t... | S | **S** | agree |  |
| 10.4 | In Peninsular Malaysia and Labuan, the same written-contract rule and the same **four-week**, **six-week** and **eight-week** minimums ap... | S | **S** | agree |  |
| 10.5 | For Sabah, the sources set out both the notice rule [1] and an indemnity in lieu of notice [2]. | S | **S** | agree |  |
| 10.6 | For Peninsular Malaysia and Labuan, the sources set out the notice rule [3], but GetRight did not find a provision here stating an indemn... | N | **N** | agree |  |
| 10.7 | For Sarawak, the current source is about the time for payment of wages [4]; the earlier provision referring to deductions in lieu of noti... | S | **S** | agree |  |
| 10.8 | GetRight did not find a provision on probation, on a penalty of one month’s salary for every unfulfilled month of a fixed-term contract, ... | N | **N** | agree |  |
| 11.1 | Not for the full five months: if the overpayment was made by your employer’s mistake, a deduction from wages is lawful only to the extent... | S | **S** | agree |  |
| 11.2 | Deductions otherwise than in accordance with the provisions are prohibited [2], and total deductions in any one month must not exceed **5... | S | **S** | agree |  |
| 12.1 | No. | S | **S** | agree |  |
| 12.2 | In Sabah, a term or condition of your contract of service that is **less favourable** than what the Labour Ordinance (or its rules, order... | S | **S** | agree |  |
| 12.3 | This applies whether your contract was entered into before or after the Ordinance came into force [1]. | S | **S** | agree |  |
| 12.4 | The substitution is automatic to the extent of the less favourable term — the rest of your contract is not affected [1]. | S | **S** | agree |  |
| 12.5 | Where a collective agreement contains a term less favourable than, or contrary to, a written law applying to the workmen it covers, that ... | S | **S** | agree |  |
| 12.6 | Nothing stops you and your employer agreeing to a term that is **more favourable** to you than the Ordinance, and such a term is not inva... | S | **P** | **changed** | Drops the opening of s.9A, 'Subject to any express prohibition under this Ordinance', and widens 'nothing in section 9 shall be construed as preventing' to 'nothing stops you'. The 'unless expressly prohibited' qualifier appears only in the next line (12.7, collective agreements and awards). |
| 12.7 | The same goes for a more favourable term in a collective agreement or in an Industrial Court award, unless the Ordinance expressly prohib... | S | **S** | agree |  |
| 13.1 | In Sabah, maternity leave normally cannot start earlier than **30 days** immediately before your confinement or later than the day immedi... | S | **S** | agree |  |
| 13.2 | If a medical officer or your employer’s appointed registered medical practitioner certifies that your advanced pregnancy means you cannot... | S | **S** | agree |  |
| 13.3 | If you stop work earlier than the 30-day period, those extra days are not maternity leave and no maternity allowance is payable for them ... | S | **S** | agree |  |
| 13.4 | The eligible period is maternity leave of not less than **98 consecutive days** [3]. | S | **S** | agree |  |
| 13.5 | With your employer’s consent, you may commence work at any time during the eligible period if a registered medical practitioner certifies... | S | **S** | agree |  |
| 13.6 | If you are on paid annual leave and become entitled to maternity leave, the maternity leave must be granted, and the annual leave is trea... | S | **S** | agree |  |
| 14.1 | In Sarawak, wages must be paid **not later than the seventh day after the last day of the wage period** [1]. | S | **S** | agree |  |
| 14.2 | A wage period cannot be longer than one month, and if your contract does not specify one, it is treated as one month [2][3]. | S | **S** | agree |  |
| 14.3 | That pay must be paid **not later than the last day of the next wage period** [1]. | S | **P** | **changed** | 'That pay' refers to the heading 'rest-day, public-holiday or overtime work' (the sheet drops headings). The new s.109(2) covers only a *gazetted* public holiday *referred to in s.104(1)(a) and (b)*, so the claim is wider than the source. |
| 14.4 | The Director may, on your employer’s application, extend the time of payment by the number of days the Director thinks fit [1]. | S | **S** | agree |  |
| 14.5 | The termination-specific payment rules in the sources are superseded, so they are not the current rule [4][5][6][7]. | S | **S** | agree |  |
| 14.6 | GetRight did not find a current separate final-payment deadline in the sources; the general deadline above is the rule shown [1]. | N | **N** | agree |  |
| 15.1 | In Sarawak, a female employee is entitled to maternity leave for an eligible period of **not less than 98 consecutive days** for each con... | S | **S** | agree |  |
| 15.2 | Maternity allowance is payable for that eligible period only if the employment-duration conditions are met [2]. | S | **S** | agree |  |
| 15.3 | You are entitled to maternity allowance for the eligible period if you were employed by your employer at any time in the four months imme... | S | **S** | agree |  |
| 15.4 | If you start maternity leave earlier than **30 days** before confinement, the days beyond that 30-day period are not treated as maternity... | S | **S** | agree |  |
| 15.5 | Entitlement to the maternity leave itself does not depend on meeting the maternity-allowance conditions [1]. | S | **S** | agree |  |
| 16.1 | Yes, where the Director decides that sexual harassment is proven, you as the complainant may terminate your contract of service without n... | S | **S** | agree |  |
| 16.2 | If you terminate on that basis, you are entitled to wages as if you had given the notice of termination, and to termination benefits and ... | S | **S** | agree |  |
| 16.3 | The Director makes that decision after inquiring himself into a complaint made against an employer who is a sole proprietor [2]. | S | **S** | agree |  |
| 16.4 | For complaints where that sole-proprietor route does not apply, the Director may direct the employer to inquire into the complaint, and t... | S | **S** | agree |  |
| 17.1 | Potentially yes, but not by a unilateral roster change: in Sarawak a five-day week of **9 hours** a day can be required only if it is agr... | P | **P** | agree | Agree P. Another reason besides the 'unilateral roster change' wording: whether the two days off count as days of 'less than eight' hours is not settled by the sources (the answer says so itself in 17.7), so 'can be required only if agreed' assumes the exception applies. |
| 17.2 | Five days at 9 hours totals **45 hours**, which fits the amended weekly maximum, but the move from **8** to **9** hours a day depends on ... | S | **S** | agree |  |
| 17.3 | The weekly maximum is now **45 hours**, because the amendment replaces **48** with **45** wherever it appeared in the hours provision [2]. | S | **S** | agree |  |
| 17.4 | The ordinary daily limit is **8 hours**; a **9-hour** day is allowed only under the exception, and outside the listed circumstances no em... | S | **P** | **changed** | 'A 9-hour day is allowed only under the exception' is wider than the source: s.105(1) opens 'Except as provided in this section', and s.105(5) (shown as x1) lets the employer require hours beyond the subsection (1) limits in the listed cases. The answer itself cites the shift-work exception in 17.8. |
| 17.5 | It applies where, by agreement under the contract of service, one or more days of the week have less than **8 hours**, and then the remai... | S | **S** | agree |  |
| 17.6 | Without that agreement, your employer cannot require you to work more than **8 hours** in a day [1]. | S | **P** | **changed** | Same problem as 17.4: 'your employer cannot require you to work more than 8 hours in a day' without the agreement leaves out s.105(5) (x1) and the shift-work rule (s.105A, cited in 17.8). |
| 17.7 | The sources do not expressly say whether the two non-working days in a five-day week count as days with less than **8 hours** for this ex... | N | **N** | agree |  |
| 17.8 | If you are engaged in shift work, a different rule applies: your employer may require more than **8 hours** in a day or **45 hours** in a... | S | **S** | agree |  |
| 18.1 | Yes. | S | **S** | agree |  |
| 18.2 | In Sarawak, an employer must pay wages for work done on a rest day, a gazetted public holiday covered by the rule, and overtime **not lat... | S | **S** | agree |  |
| 18.3 | Ordinary wages for the wage period itself must still be paid **not later than the seventh day after the last day of that wage period** [1]. | S | **S** | agree |  |
| 19.1 | The minimum wage is **RM1,700 a month** [1][2]. | S | **S** | agree |  |
| 19.2 | These are Malaysia-wide rates, so they apply in Sarawak [1][2]. | S | **S** | agree |  |
| 19.3 | / Pay basis / Minimum rate / | N | **N** | agree |  |
| 19.4 | / Monthly / **RM1,700** [1][2] / | S | **S** | agree |  |
| 19.5 | / Daily — 6 working days a week / **RM65.38** [1][2] / | S | **S** | agree |  |
| 19.6 | / Daily — 5 working days a week / **RM78.46** [1][2] / | S | **S** | agree |  |
| 19.7 | / Daily — 4 working days a week / **RM98.08** [1][2] / | S | **S** | agree |  |
| 19.8 | / Hourly / **RM8.72** [1][2] / | S | **S** | agree |  |
| 19.9 | / Paid only by piece rate, tonnage, task, trip or commission / monthly wages not less than **RM1,700** [1][2] / | S | **S** | agree |  |
| 19.10 | For an employer with five or more employees, and for any employer carrying out a professional activity classified under MASCO regardless ... | S | **S** | agree |  |
| 19.11 | For an employer with fewer than five employees (other than an employer covered by the professional-activity rule), these rates apply from... | S | **S** | agree |  |
| 20.1 | Once gazetted, the Minimum Wages Order 2024 is cited by that name and, apart from two later provisions, comes into operation on **1 Febru... | S | **S** | agree |  |
| 20.2 | The two later provisions have effect from **1 February to 31 July 2025** and from **1 August 2025**, and the Order revokes the Minimum Wa... | S | **S** | agree |  |
| 20.3 | / Pay basis / Minimum rate from **1 August 2025** [3] / | N | **N** | agree |  |
| 20.4 | / Monthly / **RM1,700** [3] / | S | **S** | agree |  |
| 20.5 | / Daily — 6 working days/week / **RM65.38** [3] / | S | **S** | agree |  |
| 20.6 | / Daily — 5 working days/week / **RM78.46** [3] / | S | **S** | agree |  |
| 20.7 | / Daily — 4 working days/week / **RM98.08** [3] / | S | **S** | agree |  |
| 20.8 | / Hourly / **RM8.72** [3] / | S | **S** | agree |  |
| 20.9 | An employee who is not paid basic wages but is paid based only on piece rate, tonnage, task, trip or commission must have monthly wages o... | S | **S** | agree |  |
| 20.10 | The source states that this rate provision applies to an employee employed by an employer who employs fewer than five employees, except a... | S | **S** | agree |  |
| 20.11 | It does not apply to a domestic servant as defined in the relevant employment legislation for Peninsular Malaysia, Sabah or Sarawak [4]. | S | **S** | agree |  |
| 20.12 | In Sarawak, the domestic-servant exclusion is tied to the Sarawak employment legislation definition [4]. | S | **S** | agree |  |
| 20.13 | The source on the making of minimum wages orders says that where the Government agrees with the Council’s recommendation or determines th... | S | **S** | agree |  |
| 20.14 | GetRight did not find a provision setting out the content of the provision that has effect from **1 February to 31 July 2025**; the sourc... | N | **N** | agree |  |
