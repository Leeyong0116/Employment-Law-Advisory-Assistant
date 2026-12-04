# Gemini query rewrite cases (2026-12-05, CLOSED, exploratory)

Every case where the Gemini rewrite (`gemini-3.5-flash-lite`, runs C1 / C2) differs from the original question. A = original, B = DeepSeek resolver, C1 / C2 = Gemini. Previously seen datasets only; not independent validation. Summary and conclusion: docs/devlog/2026-12-05_gemini-query-rewrite.md.

## gold_v2 JPPM-003 (in_scope, None)
Original: Can a dismissed employee claim for compensation or other related claims when filing a case under Section 20 of the IRA 1967?
B (keep): Can a dismissed employee claim for compensation or other related claims when filing a case under Section 20 of the IRA 1967?
C1: Can a dismissed employee claim for compensation or other related claims when filing an unfair dismissal case?
C2: What compensation or other related claims can a dismissed employee claim when filing a case for dismissal without just cause or excuse?
Expected: ['IRA1967_s20_1', 'IRA1967_s20_3']
- A: gate 0.70609 PASS, expected rank 3 | IRA1967_s20_1A 0.70609, IRA1967_sch2 0.65512, IRA1967_s20_1 0.40233, IRA1967_s8_1A 0.38856, IRA1967_s30_6A 0.04185
- B: gate 0.70609 PASS, expected rank 3 | IRA1967_s20_1A 0.70609, IRA1967_sch2 0.65512, IRA1967_s20_1 0.40233, IRA1967_s8_1A 0.38856, IRA1967_s30_6A 0.04185
- C1: gate 0.02141 decline, expected rank 3 | IRA1967_s20_4 0.02141, IRA1967_s20_1A 0.01138, IRA1967_s20_1 0.00707, IRA1967_sch2 0.00571, IRA1967_s8_1A 0.00326
- C2: gate 0.80563 PASS, expected rank 2 | IRA1967_sch2 0.80563, IRA1967_s20_1 0.60842, EA1955_s14_1 0.03372, SBH67_s13_1 0.02267, SWK76_s14_1 0.01566

## gold_v2 JPPM-008 (in_scope, None)
Original: What is meant by Collective Bargaining?
B (keep): What is meant by Collective Bargaining?
C1: What is meant by collective bargaining?
C2: What is the meaning of collective bargaining?
Expected: ['IRA1967_s13_1', 'IRA1967_s13_4']
- A: gate 0.99425 PASS, expected rank 2 | IRA1967_s2_def_collective_bargaining 0.99425, IRA1967_s13_1 0.06954, IRA1967_s13_5 0.06584, IRA1967_s13_2A 0.04131, IRA1967_s13_4 0.02909
- B: gate 0.99425 PASS, expected rank 2 | IRA1967_s2_def_collective_bargaining 0.99425, IRA1967_s13_1 0.06954, IRA1967_s13_5 0.06584, IRA1967_s13_2A 0.04131, IRA1967_s13_4 0.02909
- C1: gate 0.99609 PASS, expected rank 2 | IRA1967_s2_def_collective_bargaining 0.99609, IRA1967_s13_1 0.16982, IRA1967_s13_5 0.15191, IRA1967_s13_2A 0.10613, IRA1967_s13_4 0.04435
- C2: gate 0.99707 PASS, expected rank 2 | IRA1967_s2_def_collective_bargaining 0.99707, IRA1967_s13_1 0.19575, IRA1967_s13_5 0.16845, IRA1967_s13_2A 0.16225, IRA1967_s13_6 0.03656

## gold_v2 JTKSM-07 (in_scope, peninsular)
Original: Does this mean that high-salaried employees are also eligible for overtime pay?
B (clarify): None
C1: Are high-salaried employees also eligible for overtime pay?
C2: Are employees with high salaries also eligible to receive overtime pay?
Expected: ['EA1955_sch1_1A', 'EA1955_sch1_2']
- A: gate 0.00952 decline, expected rank None | EA1955_s60A_3_def_overtime 0.00952, EA1955_s60A_4 0.00858, EA1955_s60D_3 0.00528, EA1955_s100_2 0.00452, EA1955_s60A_6 0.0021
- B: not searched
- C1: gate 0.5145 PASS, expected rank None | EA1955_s60A_1 0.5145, EA1955_s60A_2 0.05052, EA1955_s60A_3_def_overtime 0.03705, EA1955_s60A_4 0.03705, EA1955_s60D_3 0.02272
- C2: gate 0.02717 decline, expected rank None | EA1955_s60A_4 0.02717, EA1955_s60A_3_def_overtime 0.01744, EA1955_s60D_3 0.01705, EA1955_s100_2 0.01169, EA1955_s60A_6 0.00369

## gold_v2 JTKSM-11 (in_scope, peninsular)
Original: Through this act’s amendment, female employees on maternity leave are allowed to return to work early before the end of the 98-day maternity leave period. Does this mean that employers can instruct female employees on maternity leave to return to work early before the end of the 98-day maternity leave period?
B (keep): Through this act’s amendment, female employees on maternity leave are allowed to return to work early before the end of the 98-day maternity leave period. Does this mean that employers can instruct female employees on maternity leave to return to work early before the end of the 98-day maternity leave period?
C1: Does the law allow employers to instruct female employees on maternity leave to return to work early before the end of the 98-day maternity leave period?
Expected: ['EA1955_s37_1_def_children']
- A: gate 0.94133 PASS, expected rank 1 | EA1955_s37_1_def_children 0.94133, EA1955_s37_4 0.77509, EA1955_s94 0.66552, EA1955_s40_2 0.3641, EA1955_s102_2 0.26265
- B: gate 0.94133 PASS, expected rank 1 | EA1955_s37_1_def_children 0.94133, EA1955_s37_4 0.77509, EA1955_s94 0.66552, EA1955_s40_2 0.3641, EA1955_s102_2 0.26265
- C1: gate 0.96378 PASS, expected rank 1 | EA1955_s37_1_def_children 0.96378, EA1955_s37_4 0.46017, EA1955_s40_2 0.34787, EA1955_s40_1 0.21684, EA1955_s37_2 0.18639
- C2: gate 0.96378 PASS, expected rank 1 | EA1955_s37_1_def_children 0.96378, EA1955_s37_4 0.46017, EA1955_s40_2 0.34787, EA1955_s40_1 0.21684, EA1955_s37_2 0.18639

## gold_v2 JTKSM-15 (in_scope, peninsular)
Original: What are the requirements to enable a male employee to qualify for 7 days of paid paternity leave?
B (keep): What are the requirements to enable a male employee to qualify for 7 days of paid paternity leave?
C1: What are the requirements for a male employee to qualify for 7 days of paid paternity leave?
C2: What are the requirements to enable a male employee to qualify for 7 days of paid paternity leave?
Expected: ['EA1955_s60FA_1', 'EA1955_s60FA_2', 'EA1955_s60FA_3']
- A: gate 0.98544 PASS, expected rank 1 | EA1955_s60FA_1 0.98544, EA1955_s60FA_3 0.93755, EA1955_s60FA_2 0.00571, EA1955_s40_4 0.00263, EA1955_s59_1 0.00103
- B: gate 0.98544 PASS, expected rank 1 | EA1955_s60FA_1 0.98544, EA1955_s60FA_3 0.93755, EA1955_s60FA_2 0.00571, EA1955_s40_4 0.00263, EA1955_s59_1 0.00103
- C1: gate 0.98926 PASS, expected rank 1 | EA1955_s60FA_1 0.98926, EA1955_s60FA_3 0.94314, EA1955_s60FA_2 0.00564, EA1955_s40_4 0.00465, EA1955_s59_1 0.00185
- C2: gate 0.98544 PASS, expected rank 1 | EA1955_s60FA_1 0.98544, EA1955_s60FA_3 0.93755, EA1955_s60FA_2 0.00571, EA1955_s40_4 0.00263, EA1955_s59_1 0.00103

## gold_v2 JTKSM-26 (in_scope, peninsular)
Original: What are the new eligibility durations for sick leave and hospitalization leave effective from January 1, 2023 ?
B (keep): What are the new eligibility durations for sick leave and hospitalization leave effective from January 1, 2023 ?
C1: What are the new eligibility durations for sick leave and hospitalization leave effective from January 1, 2023?
Expected: ['EA1955_s60F_1']
- A: gate 0.03247 decline, expected rank 1 | EA1955_s60F_1 0.03247, EA1955_s60F_4 0.00426, EA1955_s60E_1B 0.00325, EA1955_s60F_2 0.00269, EA1955_s60D_1B 0.00172
- B: gate 0.03247 decline, expected rank 1 | EA1955_s60F_1 0.03247, EA1955_s60F_4 0.00426, EA1955_s60E_1B 0.00325, EA1955_s60F_2 0.00269, EA1955_s60D_1B 0.00172
- C1: gate 0.03378 PASS, expected rank 1 | EA1955_s60F_1 0.03378, EA1955_s60F_4 0.0044, EA1955_s60E_1B 0.00331, EA1955_s60F_2 0.00282, EA1955_s60D_1B 0.00175
- C2: gate 0.03378 PASS, expected rank 1 | EA1955_s60F_1 0.03378, EA1955_s60F_4 0.0044, EA1955_s60E_1B 0.00331, EA1955_s60F_2 0.00282, EA1955_s60D_1B 0.00175

## gold_v2 JTKSM-34 (in_scope, peninsular)
Original: Company A practices an 8-hour workday with 6 working days per week. To implement the reduction of working hours from 48 hours per week to 45 hours per week, can Company A reduce the working days to 5 days per week and extend the daily working hours to 9 hours?
B (keep): Company A practices an 8-hour workday with 6 working days per week. To implement the reduction of working hours from 48 hours per week to 45 hours per week, can Company A reduce the working days to 5 days per week and extend the daily working hours to 9 hours?
C1: Can a company with an 8-hour workday and 6 working days per week reduce the total working hours from 48 hours per week to 45 hours per week by reducing the working days to 5 days per week and extending the daily working hours to 9 hours?
C2: Can Company A reduce the working days from 6 days per week to 5 days per week and extend the daily working hours to 9 hours to implement the reduction of working hours from 48 hours per week to 45 hours per week, while practicing an 8-hour workday with 6 working days per week?
Expected: ['EA1955_s60A_1']
- A: gate 0.03372 PASS, expected rank 2 | EA1955_s60P_1 0.03372, EA1955_s60A_1 0.02045, EA1955_s60C_1 0.0201, EA1955_s60A_7 0.01953, EA1955_s60C_2 0.01348
- B: gate 0.03372 PASS, expected rank 2 | EA1955_s60P_1 0.03372, EA1955_s60A_1 0.02045, EA1955_s60C_1 0.0201, EA1955_s60A_7 0.01953, EA1955_s60C_2 0.01348
- C1: gate 0.01724 decline, expected rank 1 | EA1955_s60A_1 0.01724, EA1955_s60C_1 0.01192, EA1955_s60P_1 0.01013, EA1955_s60A_7 0.00664, EA1955_s60A_5 0.00485
- C2: gate 0.0145 decline, expected rank 9 | EA1955_s60P_1 0.0145, EA1955_s60A_7 0.00573, EA1955_s60A_5 0.00485, EA1955_s60C_2 0.00463, EA1955_s60A_9_def_hours_of_work 0.00413

## gold_v2 JTKSM-35 (in_scope, peninsular)
Original: If an employer practicing a 6-day workweek reduces the daily working hours from 8 hours to 7.5 hours to meet the 45-hour weekly working requirement, how will the calculation of Ordinary Rate of Pay (ORP) and Hourly Rate of Pay (HRP) for overtime payment purposes be affected?
B (keep): If an employer practicing a 6-day workweek reduces the daily working hours from 8 hours to 7.5 hours to meet the 45-hour weekly working requirement, how will the calculation of Ordinary Rate of Pay (ORP) and Hourly Rate of Pay (HRP) for overtime payment purposes be affected?
C1: If an employer practicing a 6-day workweek reduces the daily working hours from 8 hours to 7.5 hours to meet the 45-hour weekly working requirement, how will the calculation of Ordinary Rate of Pay and Hourly Rate of Pay for overtime payment purposes be affected?
Expected: ['EA1955_s60I_1A', 'EA1955_s60I_1_def_ordinary_rate_of_pay']
- A: gate 0.11576 PASS, expected rank 5 | EA1955_s60A_6 0.11576, EA1955_s60A_3_def_overtime 0.02641, EA1955_s60I_1B 0.02566, EA1955_s60I_1C 0.00543, EA1955_s60I_1A 0.00522
- B: gate 0.11576 PASS, expected rank 5 | EA1955_s60A_6 0.11576, EA1955_s60A_3_def_overtime 0.02641, EA1955_s60I_1B 0.02566, EA1955_s60I_1C 0.00543, EA1955_s60I_1A 0.00522
- C1: gate 0.06009 PASS, expected rank 5 | EA1955_s60A_6 0.06009, EA1955_s60I_1B 0.05185, EA1955_s60A_3_def_overtime 0.02289, EA1955_s60I_1C 0.01628, EA1955_s60I_1_def_ordinary_rate_of_pay 0.01037
- C2: gate 0.06009 PASS, expected rank 5 | EA1955_s60A_6 0.06009, EA1955_s60I_1B 0.05185, EA1955_s60A_3_def_overtime 0.02289, EA1955_s60I_1C 0.01628, EA1955_s60I_1_def_ordinary_rate_of_pay 0.01037

## gold_v2 JTKSM-40 (in_scope, peninsular)
Original: Does this amendment require prior approval from the Director General of JTKSM for salary payments by check or cash to employees other than domestic servants?
B (keep): Does this amendment require prior approval from the Director General of JTKSM for salary payments by check or cash to employees other than domestic servants?
C1: Does this amendment require prior approval from the Director General of the Department of Labour Peninsular Malaysia for salary payments by check or cash to employees other than domestic servants?
Expected: ['EA1955_s25A_1', 'EA1955_s25A_2']
- A: gate 0.54168 PASS, expected rank 1 | EA1955_s25A_2 0.54168, EA1955_s60K_1 0.10503, EA1955_s69_1 0.01358, EA1955_s25A_2A 0.01112, EA1955_s25A_1 0.0056
- B: gate 0.54168 PASS, expected rank 1 | EA1955_s25A_2 0.54168, EA1955_s60K_1 0.10503, EA1955_s69_1 0.01358, EA1955_s25A_2A 0.01112, EA1955_s25A_1 0.0056
- C1: gate 0.48877 PASS, expected rank 1 | EA1955_s25A_2 0.48877, EA1955_s60K_1 0.21984, EA1955_s25A_2A 0.01479, EA1955_s69_1 0.00864, MWO2024_p2 0.00755
- C2: gate 0.48877 PASS, expected rank 1 | EA1955_s25A_2 0.48877, EA1955_s60K_1 0.21984, EA1955_s25A_2A 0.01479, EA1955_s69_1 0.00864, MWO2024_p2 0.00755

## gold_v2 JTKSM-44 (in_scope, peninsular)
Original: Is the employer also responsible for reporting to the Director General of JTKSM when a foreign worker terminates their own service or absconds from their place of employment?
B (keep): Is the employer also responsible for reporting to the Director General of JTKSM when a foreign worker terminates their own service or absconds from their place of employment?
C1: Is the employer also responsible for reporting to the Director General of the Department of Labour Peninsular Malaysia when a foreign worker terminates their own service or absconds from their place of employment?
Expected: ['EA1955_s60KA_2']
- A: gate 0.99643 PASS, expected rank 1 | EA1955_s60KA_2 0.99643, EA1955_s57B_2 0.9457, EA1955_s57B_1 0.7345, EA1955_s60KA_1 0.69118, EA1955_s57B_3 0.41259
- B: gate 0.99643 PASS, expected rank 1 | EA1955_s60KA_2 0.99643, EA1955_s57B_2 0.9457, EA1955_s57B_1 0.7345, EA1955_s60KA_1 0.69118, EA1955_s57B_3 0.41259
- C1: gate 0.998 PASS, expected rank 1 | EA1955_s60KA_2 0.998, EA1955_s57B_1 0.98544, EA1955_s60KA_1 0.98499, EA1955_s57B_2 0.93033, EA1955_s57B_3 0.50792
- C2: gate 0.998 PASS, expected rank 1 | EA1955_s60KA_2 0.998, EA1955_s57B_1 0.98544, EA1955_s60KA_1 0.98499, EA1955_s57B_2 0.93033, EA1955_s57B_3 0.50792

## gold_v2 JTKSM-45 (in_scope, peninsular)
Original: Does the abolition of Part VIII (Employment of Women) of this act mean that, effective from January 1, 2023, employers no longer need to seek permission from the Director General of JTKSM if they intend to have female employees engaged in industrial or agricultural work between 10:00 p.m. and 5:00 a.m.?
B (keep): Does the abolition of Part VIII (Employment of Women) of this act mean that, effective from January 1, 2023, employers no longer need to seek permission from the Director General of JTKSM if they intend to have female employees engaged in industrial or agricultural work between 10:00 p.m. and 5:00 a.m.?
C1: Does the abolition of Part VIII (Employment of Women) of this act mean that, effective from January 1, 2023, employers no longer need to seek permission from the Director General of the Department of Labour Peninsular Malaysia if they intend to have female employees engaged in industrial or agricultural work between 10:00 p.m. and 5:00 a.m.?
Expected: ['EA1955_s34', 'EA1955_s35', 'EA1955_s36']
- A: gate 0.01806 decline, expected rank None | EA1955_s93 0.01806, EA1955_s60A_1A 0.00587, EA1955_s60A_7 0.00321, EA1955_s60A_4 0.00298, EA1955_s102_2 0.00287
- B: gate 0.01806 decline, expected rank None | EA1955_s93 0.01806, EA1955_s60A_1A 0.00587, EA1955_s60A_7 0.00321, EA1955_s60A_4 0.00298, EA1955_s102_2 0.00287
- C1: gate 0.00634 decline, expected rank None | EA1955_s60A_2 0.00634, EA1955_s102_2 0.00631, EA1955_s1_2 0.00545, EA1955_s60A_1A 0.00437, EA1955_s2_1_def_peninsular_malaysia 0.00342
- C2: gate 0.00634 decline, expected rank None | EA1955_s60A_2 0.00634, EA1955_s102_2 0.00631, EA1955_s1_2 0.00545, EA1955_s60A_1A 0.00437, EA1955_s2_1_def_peninsular_malaysia 0.00342

## gold_v2 JTKSM-64 (in_scope, peninsular)
Original: What is the employer’s responsibility upon receiving a request for Flexible Work Arrangements from an employee?
B (keep): What is the employer’s responsibility upon receiving a request for Flexible Work Arrangements from an employee?
C1: What is the employer's responsibility upon receiving a request for Flexible Work Arrangements from an employee?
C2: What is the employer’s responsibility upon receiving a request for Flexible Work Arrangements from an employee?
Expected: ['EA1955_s60Q_2', 'EA1955_s60Q_3']
- A: gate 0.90053 PASS, expected rank 1 | EA1955_s60Q_3 0.90053, EA1955_s60Q_2 0.81903, EA1955_s60P_1 0.53273, EA1955_s60Q_1 0.14045, EA1955_s25A_2 0.00189
- B: gate 0.90053 PASS, expected rank 1 | EA1955_s60Q_3 0.90053, EA1955_s60Q_2 0.81903, EA1955_s60P_1 0.53273, EA1955_s60Q_1 0.14045, EA1955_s25A_2 0.00189
- C1: gate 0.89841 PASS, expected rank 1 | EA1955_s60Q_3 0.89841, EA1955_s60Q_2 0.81655, EA1955_s60P_1 0.52998, EA1955_s60Q_1 0.13811, EA1955_s25A_2 0.00185
- C2: gate 0.90053 PASS, expected rank 1 | EA1955_s60Q_3 0.90053, EA1955_s60Q_2 0.81903, EA1955_s60P_1 0.53273, EA1955_s60Q_1 0.14045, EA1955_s25A_2 0.00189

## gold_v2 JTKSM-68 (in_scope, peninsular)
Original: I attended a job interview for a vacancy at a company but was not successful because I couldn’t speak Mandarin. Does this fall under workplace discrimination?
B (keep): I attended a job interview for a vacancy at a company but was not successful because I couldn’t speak Mandarin. Does this fall under workplace discrimination?
C1: Does not being selected for a job vacancy because I could not speak Mandarin fall under workplace discrimination?
C2: Does not being hired after a job interview because I could not speak Mandarin fall under workplace discrimination?
Expected: ['EA1955_s69F_1']
- A: gate 0.28418 PASS, expected rank 1 | EA1955_s69F_1 0.28418, EA1955_s69F_2 0.02631, EA1955_s60K_1 0.00971, IRA1967_s23_5 0.00142, IRA1967_s22_3 0.00107
- B: gate 0.28418 PASS, expected rank 1 | EA1955_s69F_1 0.28418, EA1955_s69F_2 0.02631, EA1955_s60K_1 0.00971, IRA1967_s23_5 0.00142, IRA1967_s22_3 0.00107
- C1: gate 0.04569 PASS, expected rank 1 | EA1955_s69F_1 0.04569, EA1955_s69F_2 0.00569, EA1955_s60K_1 0.00262, IRA1967_s23_5 0.00042, IRA1967_s5_1 0.00042
- C2: gate 0.07752 PASS, expected rank 1 | EA1955_s69F_1 0.07752, EA1955_s69F_2 0.00508, EA1955_s60K_1 0.00366, EA1955_s81C 0.00066, EA1955_s2A_3 0.00057

## gold_v2 JTKSM-74 (in_scope, peninsular)
Original: What elements can prove that someone is an employee in the absence of a written employment contract?
B (keep): What elements can prove that someone is an employee in the absence of a written employment contract?
C1: What factors can prove that someone is an employee when there is no written employment contract?
C2: What elements can prove that someone is an employee in the absence of a written employment contract?
Expected: ['EA1955_s101C_1']
- A: gate 0.98124 PASS, expected rank 1 | EA1955_s101C_1 0.98124, EA1955_s15_2 0.06098, EA1955_s67 0.04232, EA1955_s2_3 0.00709, TLB1980_r5_1 0.00582
- B: gate 0.98124 PASS, expected rank 1 | EA1955_s101C_1 0.98124, EA1955_s15_2 0.06098, EA1955_s67 0.04232, EA1955_s2_3 0.00709, TLB1980_r5_1 0.00582
- C1: gate 0.94679 PASS, expected rank 1 | EA1955_s101C_1 0.94679, EA1955_s101C_2 0.19529, EA1955_s2_3 0.0248, TLB1980_r5_1 0.01037, EA1955_s15_2 0.00693
- C2: gate 0.98124 PASS, expected rank 1 | EA1955_s101C_1 0.98124, EA1955_s15_2 0.06098, EA1955_s67 0.04232, EA1955_s2_3 0.00709, TLB1980_r5_1 0.00582

## gold_v2 RDT-005 (in_scope, None)
Original: I got fired an hour before work ended without any warning letter or termination letter. My boss told me not to come to work and that he'll pay me a month's worth of salary later, and asked me to give him a resignation letter. What do I do?
B (keep): I got fired an hour before work ended without any warning letter or termination letter. My boss told me not to come to work and that he'll pay me a month's worth of salary later, and asked me to give him a resignation letter. What do I do?
C1: I was dismissed an hour before work ended without any warning letter or termination letter, told not to come to work with a promise of a month's worth of salary later, and asked to give a resignation letter; what do I do?
C2: I was dismissed an hour before work ended without any warning letter or termination letter, told not to come to work with a promise of a month's worth of salary later, and asked to give a resignation letter, so what do I do?
Expected: ['EA1955_s12_1', 'EA1955_s13_1', 'EA1955_s14_1', 'IRA1967_s20_1', 'IRA1967_s20_1A', 'SBH67_s11_1', 'SBH67_s12_1', 'SBH67_s13_1', 'SWK76_s12_1', 'SWK76_s13_1', 'SWK76_s14_1']
- A: gate 0.3395 PASS, expected rank 2 | TLB1980_r4_4 0.3395, EA1955_s14_1 0.11656, EA1955_s21_1 0.10266, SBH67_s108B_2 0.0986, EA1955_s21_2 0.09535
- B: gate 0.3395 PASS, expected rank 2 | TLB1980_r4_4 0.3395, EA1955_s14_1 0.11656, EA1955_s21_1 0.10266, SBH67_s108B_2 0.0986, EA1955_s21_2 0.09535
- C1: gate 0.41306 PASS, expected rank 1 | EA1955_s14_1 0.41306, SBH67_s13_1 0.29829, SWK76_s14_1 0.199, IRA1967_sch2 0.0305, EA1955_s57 0.02769
- C2: gate 0.30136 PASS, expected rank 1 | EA1955_s14_1 0.30136, SBH67_s13_1 0.26981, SWK76_s14_1 0.14176, SBH67_s91 0.02596, IRA1967_sch2 0.02428

## gold_v2 RDT-006 (in_scope, None)
Original: In my offer letter I need to give 1 month notice. But I haven't gotten my salary for 3 months, which led me to quit without notice. Do my employers still need to pay me my 3 months salary, or do I need to pay my employers a month salary as compensation stated in the offer letter?
B (rewrite): My offer letter requires one month's notice. I have not received my wages for three months, which led me to resign without notice. Do my employers still need to pay me my three months' wages, or do I need to pay my employers one month's wages as compensation as stated in the offer letter?
C1: Do my employers still need to pay me my 3 months of unpaid salary, or do I need to pay my employers a month of salary as compensation stated in the offer letter for quitting without notice after not receiving my salary for 3 months?
C2: In my offer letter I need to give 1 month notice, but I have not gotten my salary for 3 months, which led me to quit without notice. Do my employers still need to pay me my 3 months salary, or do I need to pay my employers a month salary as compensation stated in the offer letter?
Expected: ['EA1955_s15_1', 'EA1955_s13_2', 'SBH67_s13A_1', 'SBH67_s12_2', 'SWK76_s14A_1', 'SWK76_s13_2']
- A: gate 0.317 PASS, expected rank None | EA1955_s21_2 0.317, SBH67_s108B_2 0.26133, EA1955_s21_1 0.15469, SWK76_s109_5 0.11737, SBH67_s108B_1 0.10781
- B: gate 0.09586 PASS, expected rank None | EA1955_s21_2 0.09586, SBH67_s108B_2 0.07185, SWK76_s109_5 0.03839, EA1955_s21_1 0.03698, EA1955_s60E_3 0.03378
- C1: gate 0.17953 PASS, expected rank 12 | EA1955_s21_2 0.17953, SBH67_s108B_2 0.11047, SWK76_s109_5 0.10357, EA1955_s21_1 0.08167, TLB1980_r3_1 0.04518
- C2: gate 0.39315 PASS, expected rank None | EA1955_s21_2 0.39315, SBH67_s108B_2 0.36512, EA1955_s21_1 0.23616, SBH67_s108B_1 0.16305, SWK76_s109_5 0.12984

## gold_v2 RDT-007 (in_scope, None)
Original: My supervisor said I am going to be sacked and this month is my last month due to poor performance. There is no written contract between me and my workplace (a minimart) and my only proof of employment was some WhatsApp messages that I lost. What should I do now?
B (keep): My supervisor said I am going to be sacked and this month is my last month due to poor performance. There is no written contract between me and my workplace (a minimart) and my only proof of employment was some WhatsApp messages that I lost. What should I do now?
C1: My supervisor said I am going to be sacked and this month is my last month due to poor performance, but there is no written contract between me and my workplace, which is a minimart, and my only proof of employment was some WhatsApp messages that I lost, so what should I do now?
Expected: ['EA1955_s10_1', 'EA1955_s12_1', 'EA1955_s12_2', 'IRA1967_s20_1', 'IRA1967_s20_1A', 'SBH67_s11_2', 'SWK76_s12_2']
- A: gate 0.04778 PASS, expected rank 1 | EA1955_s10_1 0.04778, EA1955_s14_1 0.02676, SBH67_s13_1 0.01887, EA1955_s14_3 0.0058, EA1955_s57 0.00536
- B: gate 0.04778 PASS, expected rank 1 | EA1955_s10_1 0.04778, EA1955_s14_1 0.02676, SBH67_s13_1 0.01887, EA1955_s14_3 0.0058, EA1955_s57 0.00536
- C1: gate 0.14854 PASS, expected rank 2 | SBH67_s18_1 0.14854, EA1955_s10_1 0.09269, EA1955_s14_1 0.02298, SBH67_s13_1 0.02073, SWK76_s19_1 0.01205
- C2: gate 0.14854 PASS, expected rank 2 | SBH67_s18_1 0.14854, EA1955_s10_1 0.09269, EA1955_s14_1 0.02298, SBH67_s13_1 0.02073, SWK76_s19_1 0.01205

## gold_v2 RDT-008 (in_scope, None)
Original: The 3-year contract I have been offered requires three months' notice even during probation, and on top of that a penalty equal to my monthly salary for every unfulfilled month of the contract if I leave early. Is this allowed, and can I report them to the labour department?
B (keep): The 3-year contract I have been offered requires three months' notice even during probation, and on top of that a penalty equal to my monthly salary for every unfulfilled month of the contract if I leave early. Is this allowed, and can I report them to the labour department?
C1: Is a three-year employment contract that requires three months' notice during probation and a penalty equal to one month's salary for every unfulfilled month if I leave early allowed, and can I report them to the labour department?
C2: Is a three-month notice period during probation and a penalty equal to the monthly salary for every unfulfilled month of a three-year contract allowed, and can the employer be reported to the labour department?
Expected: ['EA1955_s12_2', 'EA1955_s13_1', 'SBH67_s11_2', 'SWK76_s12_2']
- A: gate 0.01802 decline, expected rank 1 | SBH67_s11_2 0.01802, SBH67_s12_1 0.01647, EA1955_s12_2 0.01302, TLB1980_r12_4 0.01049, SWK76_s109_5 0.0093
- B: gate 0.01802 decline, expected rank 1 | SBH67_s11_2 0.01802, SBH67_s12_1 0.01647, EA1955_s12_2 0.01302, TLB1980_r12_4 0.01049, SWK76_s109_5 0.0093
- C1: gate 0.01041 decline, expected rank None | SBH67_s104D_1 0.01041, EA1955_s60E_1 0.00758, SWK76_s105D_1 0.00536, SBH67_s104D_5 0.00457, SWK76_s105D_5 0.00342
- C2: gate 0.0109 decline, expected rank None | SBH67_s121D_4 0.0109, SWK76_s8D_2 0.00461, SBH67_s13_1 0.0039, SWK76_s14_1 0.00314, SBH67_s12_1 0.00245

## gold_v2 RDT-010 (in_scope, None)
Original: My normal working hours are 10am-7pm with 1 hour lunch, but my boss now makes us work 8.45am-10pm with half an hour for each meal. For OT we only get paid x1.5 for the first 40 hours of the month, and after that only x1 per hour. Can I actually sue my boss for this?
B (keep): My normal working hours are 10am-7pm with 1 hour lunch, but my boss now makes us work 8.45am-10pm with half an hour for each meal. For OT we only get paid x1.5 for the first 40 hours of the month, and after that only x1 per hour. Can I actually sue my boss for this?
C1: My normal working hours are 10am to 7pm with 1 hour lunch, but my boss now makes us work 8.45am to 10pm with half an hour for each meal, and for overtime we only get paid 1.5 times for the first 40 hours of the month, and after that only 1 time per hour, so can I actually sue my boss for this?
C2: My normal working hours are 10am to 7pm with 1 hour lunch, but my boss now makes us work 8.45am to 10pm with half an hour for each meal. For overtime we only get paid 1.5 times for the first 40 hours of the month, and after that only 1 time per hour. Can I actually sue my boss for this?
Expected: ['EA1955_s60A_1', 'EA1955_s60A_3_def_overtime', 'EA1955_s69_1', 'SBH67_s104_6', 'SWK76_s105_6']
- A: gate 0.01322 decline, expected rank 3 | SBH67_s2_1_def_normal_hours_of_work 0.01322, SBH67_s104_1 0.00949, EA1955_s60A_3_def_overtime 0.00938, EA1955_s60A_1 0.0093, EA1955_s60C_1 0.00875
- B: gate 0.01322 decline, expected rank 3 | SBH67_s2_1_def_normal_hours_of_work 0.01322, SBH67_s104_1 0.00949, EA1955_s60A_3_def_overtime 0.00938, EA1955_s60A_1 0.0093, EA1955_s60C_1 0.00875
- C1: gate 0.45175 PASS, expected rank 1 | EA1955_s60A_3_def_overtime 0.45175, SBH67_s104_6 0.36128, SBH67_s2_1_def_overtime 0.05291, SWK76_s105_6 0.05108, SWK76_s2_1_def_overtime 0.03804
- C2: gate 0.33155 PASS, expected rank 1 | EA1955_s60A_3_def_overtime 0.33155, SBH67_s104_6 0.18997, SBH67_s2_1_def_overtime 0.04778, SWK76_s2_1_def_overtime 0.02822, SWK76_s105_6 0.01691

## gold_v2 SBH-022 (in_scope, sabah)
Original: When is the deadline for wage payment?
B (keep): When is the deadline for wage payment?
C1: What is the latest date by which wages must be paid?
C2: When is the deadline for wage payment?
Expected: ['SBH67_s108_1']
- A: gate 0.65025 PASS, expected rank 1 | SBH67_s108_1 0.65025, SBH67_s108_2 0.26512, SBH67_s108A 0.03162, SBH67_s107A_1 0.01647, SBH67_s108B_2 0.0139
- B: gate 0.65025 PASS, expected rank 1 | SBH67_s108_1 0.65025, SBH67_s108_2 0.26512, SBH67_s108A 0.03162, SBH67_s107A_1 0.01647, SBH67_s108B_2 0.0139
- C1: gate 0.62189 PASS, expected rank 1 | SBH67_s108_1 0.62189, SBH67_s108_2 0.34942, SBH67_s108A 0.10484, SBH67_s108B_2 0.04443, MWO2024_p5 0.01215
- C2: gate 0.65025 PASS, expected rank 1 | SBH67_s108_1 0.65025, SBH67_s108_2 0.26512, SBH67_s108A 0.03162, SBH67_s107A_1 0.01647, SBH67_s108B_2 0.0139

## gold_v2 SBH-026 (in_scope, sabah)
Original: Can wage deductions be made if the employer overpaid the employee’s wages in the past five (5) months?
B (keep): Can wage deductions be made if the employer overpaid the employee’s wages in the past five (5) months?
C1: Can wage deductions be made if the employer overpaid the employee’s wages in the past five (5) months?
C2: Can wage deductions be made if the employer overpaid the employee's wages in the past five (5) months?
Expected: ['SBH67_s113_2']
- A: gate 0.97135 PASS, expected rank 1 | SBH67_s113_2 0.97135, SBH67_s113_8 0.14584, SBH67_s113_1 0.14283, SBH67_s113_4 0.09569, SBH67_s108_1 0.07277
- B: gate 0.97135 PASS, expected rank 1 | SBH67_s113_2 0.97135, SBH67_s113_8 0.14584, SBH67_s113_1 0.14283, SBH67_s113_4 0.09569, SBH67_s108_1 0.07277
- C1: gate 0.97135 PASS, expected rank 1 | SBH67_s113_2 0.97135, SBH67_s113_8 0.14584, SBH67_s113_1 0.14283, SBH67_s113_4 0.09569, SBH67_s108_1 0.07277
- C2: gate 0.97135 PASS, expected rank 1 | SBH67_s113_2 0.97135, SBH67_s113_1 0.14271, SBH67_s113_8 0.14259, SBH67_s113_4 0.09688, SBH67_s108_1 0.07094

## gold_v2 SBH-027 (in_scope, sabah)
Original: Can deductions be made for the purpose of paying for uniforms or accommodation rent?
B (keep): Can deductions be made for the purpose of paying for uniforms or accommodation rent?
C1: Can deductions be made from wages for the purpose of paying for uniforms or accommodation rent?
Expected: ['SBH67_s113_4']
- A: gate 0.31944 PASS, expected rank 1 | SBH67_s113_4 0.31944, SBH67_s121AG_2 0.28398, SBH67_s121AG_1 0.2175, SBH67_s113_5 0.02033, SBH67_s113_3 0.00284
- B: gate 0.31944 PASS, expected rank 1 | SBH67_s113_4 0.31944, SBH67_s121AG_2 0.28398, SBH67_s121AG_1 0.2175, SBH67_s113_5 0.02033, SBH67_s113_3 0.00284
- C1: gate 0.76436 PASS, expected rank 2 | SBH67_s121AG_2 0.76436, SBH67_s113_4 0.32338, SBH67_s121AG_1 0.12065, SBH67_s113_5 0.02002, SBH67_s113_1 0.01005
- C2: gate 0.76436 PASS, expected rank 2 | SBH67_s121AG_2 0.76436, SBH67_s113_4 0.32338, SBH67_s121AG_1 0.12065, SBH67_s113_5 0.02002, SBH67_s113_1 0.01005

## gold_v2 SBH-078 (in_scope, sabah)
Original: What is the punishment if an employer is late in paying wages?
B (keep): What is the punishment if an employer is late in paying wages?
C1: What is the penalty or punishment if an employer is late in paying wages?
C2: What is the penalty if an employer is late in paying wages?
Expected: ['SBH67_s130J']
- A: gate 0.89534 PASS, expected rank 6 | NWCC2011_s43 0.89534, SBH67_s13A_1 0.603, SBH67_s130K_1 0.60042, SBH67_s130K_3 0.57916, SBH67_s130K_2 0.44062
- B: gate 0.89534 PASS, expected rank 6 | NWCC2011_s43 0.89534, SBH67_s13A_1 0.603, SBH67_s130K_1 0.60042, SBH67_s130K_3 0.57916, SBH67_s130K_2 0.44062
- C1: gate 0.86177 PASS, expected rank 6 | NWCC2011_s43 0.86177, SBH67_s130K_1 0.66432, SBH67_s13A_1 0.65191, SBH67_s130K_3 0.64646, SBH67_s130K_2 0.53145
- C2: gate 0.88837 PASS, expected rank 6 | NWCC2011_s43 0.88837, SBH67_s130K_1 0.58124, SBH67_s130K_3 0.58023, SBH67_s13A_1 0.4165, SBH67_s130K_2 0.38642

## gold_v2 SWK-044 (in_scope, sarawak)
Original: How long does it take for an employee to notify the employer about their sick leave?
B (keep): How long does it take for an employee to notify the employer about their sick leave?
C1: What is the time frame for an employee to notify the employer about their sick leave?
C2: What is the required time period for an employee to notify the employer about their sick leave?
Expected: ['SWK76_s105E_3']
- A: gate 0.62567 PASS, expected rank 2 | SWK76_s88_2 0.62567, SWK76_s105E_3 0.48388, SWK76_s88_1 0.23793, SWK76_s105E_1 0.07978, SWK76_s12_2 0.06645
- B: gate 0.62567 PASS, expected rank 2 | SWK76_s88_2 0.62567, SWK76_s105E_3 0.48388, SWK76_s88_1 0.23793, SWK76_s105E_1 0.07978, SWK76_s12_2 0.06645
- C1: gate 0.62464 PASS, expected rank 2 | SWK76_s88_2 0.62464, SWK76_s105E_3 0.5732, SWK76_s88_1 0.2587, SWK76_s105E_1 0.10952, SWK76_s105E_4 0.05845
- C2: gate 0.75994 PASS, expected rank 2 | SWK76_s88_2 0.75994, SWK76_s105E_3 0.64266, SWK76_s105E_1 0.29594, SWK76_s88_1 0.26341, SWK76_s105D_8 0.12744

## gold_v2 SWK-106 (in_scope, sarawak)
Original: If the Director determines under Section 9D that sexual harassment has occurred, may the employee terminate the contract of service without notice and claim compensation in lieu of notice and termination benefits from the employer?
B (keep): If the Director determines under Section 9D that sexual harassment has occurred, may the employee terminate the contract of service without notice and claim compensation in lieu of notice and termination benefits from the employer?
C1: If the Director determines that sexual harassment has occurred, may the employee terminate the contract of service without notice and claim compensation in lieu of notice and termination benefits from the employer?
C2: If the Director determines under Section 9D that sexual harassment has occurred, may the employee terminate the contract of service without notice and claim compensation in lieu of notice and termination benefits from the employer?
Expected: ['A1754_s13_9E']
- A: gate 0.99987 PASS, expected rank 1 | A1754_s13_9E 0.99987, A1754_s13_9D 0.95532, SWK76_s14_3 0.79502, SWK76_s109_5 0.32306, A1754_s41 0.32082
- B: gate 0.99987 PASS, expected rank 1 | A1754_s13_9E 0.99987, A1754_s13_9D 0.95532, SWK76_s14_3 0.79502, SWK76_s109_5 0.32306, A1754_s41 0.32082
- C1: gate 0.99944 PASS, expected rank 1 | A1754_s13_9E 0.99944, SWK76_s8D_1 0.92802, SWK76_s14_3 0.91581, SWK76_s109_5 0.68215, A1754_s41 0.64086
- C2: gate 0.99987 PASS, expected rank 1 | A1754_s13_9E 0.99987, A1754_s13_9D 0.95532, SWK76_s14_3 0.79502, SWK76_s109_5 0.32306, A1754_s41 0.32082

## gold_v2 JTKSM-49 (external, peninsular)
Original: Is the Employment (Exemption) Order 2012, which exempts the application of section 33A to Contractors for Labor other than those in the agricultural sector, still applicable?
B (keep): Is the Employment (Exemption) Order 2012, which exempts the application of section 33A to Contractors for Labor other than those in the agricultural sector, still applicable?
C1: Is the Employment (Exemption) Order 2012, which exempts the application of section 33A to contractors for labor other than those in the agricultural sector, still applicable?
C2: Is the Employment (Exemption) Order 2012, which exempts the application of section 33A to Contractors for Labor other than those in the agricultural sector, still applicable?
Expected: []
- A: gate 0.00412 decline, expected rank None | EA1955_s31_1 0.00412, EA1955_s2A_1 0.00069, EA1955_s33_2 0.00048, EA1955_s2_3 0.00042, EA1955_s87A_2 0.00028
- B: gate 0.00412 decline, expected rank None | EA1955_s31_1 0.00412, EA1955_s2A_1 0.00069, EA1955_s33_2 0.00048, EA1955_s2_3 0.00042, EA1955_s87A_2 0.00028
- C1: gate 0.00701 decline, expected rank None | EA1955_s31_1 0.00701, EA1955_s2A_1 0.00116, EA1955_s33_2 0.00072, EA1955_s2_3 0.00055, EA1955_s2A_2 0.00052
- C2: gate 0.00412 decline, expected rank None | EA1955_s31_1 0.00412, EA1955_s2A_1 0.00069, EA1955_s33_2 0.00048, EA1955_s2_3 0.00042, EA1955_s87A_2 0.00028

## gold_v2 SBH-073 (external, sabah)
Original: What is the rate of severance pay?
B (keep): What is the rate of severance pay?
C1: What is the rate of termination layoff pay?
C2: What is the rate of termination lay-off benefits?
Expected: ['SBH67_s104F_1']
- A: gate 0.00118 decline, expected rank None | SBH67_s2_3 0.00118, MWO2024_p3 0.00063, MWO2024_p5 0.0006, SBH67_s103_7 0.00046, SBH67_s104E_4 0.00046
- B: gate 0.00118 decline, expected rank None | SBH67_s2_3 0.00118, MWO2024_p3 0.00063, MWO2024_p5 0.0006, SBH67_s103_7 0.00046, SBH67_s104E_4 0.00046
- C1: gate 0.0035 decline, expected rank None | SBH67_s116A_2_def_wages 0.0035, SBH67_s104D_7 0.00249, SBH67_s104D_6 0.00124, SBH67_s108B_2 0.00116, SBH67_s2_3 0.00115
- C2: gate 0.02606 decline, expected rank 1 | SBH67_s104F_1 0.02606, SBH67_s104F_2 0.01876, SBH67_s130O_2 0.01744, SBH67_s116A_2_def_wages 0.00704, SBH67_s2_1_def_wages 0.00266

## gold_v2 JPPM-012 (out_of_scope, None)
Original: What is a Judicial Review?
B (keep): What is a Judicial Review?
C1: What is a judicial review?
C2: What is a Judicial Review?
Expected: []
- A: gate 0.0003 decline, expected rank None | IRA1967_s51D_7 0.0003, IRA1967_s29 0.00025, NWCC2011_s2_def_court 0.00015, EA1955_s76_2 0.00012, IRA1967_s30_9 0.0001
- B: gate 0.0003 decline, expected rank None | IRA1967_s51D_7 0.0003, IRA1967_s29 0.00025, NWCC2011_s2_def_court 0.00015, EA1955_s76_2 0.00012, IRA1967_s30_9 0.0001
- C1: gate 0.00036 decline, expected rank None | NWCC2011_s41_2 0.00036, IRA1967_s29 0.00035, IRA1967_s30_9 0.00035, NWCC2011_s53_2 0.00019, EA1955_s76_2 0.00016
- C2: gate 0.0003 decline, expected rank None | IRA1967_s51D_7 0.0003, IRA1967_s29 0.00025, NWCC2011_s2_def_court 0.00015, EA1955_s76_2 0.00012, IRA1967_s30_9 0.0001

## gold_v2 JPPM-013 (out_of_scope, None)
Original: What can be done by a party aggrieved by the decision of the Honorable Minister of Human Resources
B (rewrite): What can a party aggrieved by a decision of the Minister of Human Resources do?
C1: What can be done by a party aggrieved by the decision of the Minister of Human Resources
Expected: []
- A: gate 0.2195 PASS, expected rank None | TLB1980_r15_3 0.2195, SBH67_s121AS_1 0.00672, SBH67_s73D_4 0.00573, SWK76_s74D_4 0.00428, A1754_s52_122AO 0.00273
- B: gate 0.31595 PASS, expected rank None | TLB1980_r15_3 0.31595, SBH67_s121AS_1 0.01931, SBH67_s73D_4 0.01622, SWK76_s74D_4 0.01238, EA1955_s2_1_def_minister 0.00396
- C1: gate 0.15636 PASS, expected rank None | TLB1980_r15_3 0.15636, SBH67_s121AS_1 0.01983, SBH67_s73D_4 0.01253, SWK76_s74D_4 0.00895, A1754_s52_122AO 0.00636
- C2: gate 0.15636 PASS, expected rank None | TLB1980_r15_3 0.15636, SBH67_s121AS_1 0.01983, SBH67_s73D_4 0.01253, SWK76_s74D_4 0.00895, A1754_s52_122AO 0.00636

## gold_v2 RDT-009 (out_of_scope, None)
Original: My employer has failed to pay my EPF for 6 months and I am leaving. HR says the full and final settlement will be processed within 45 days of the last working day. Will it include the unpaid EPF, should I wait for those 45 days, or should I complain to EPF?
B (keep): My employer has failed to pay my EPF for 6 months and I am leaving. HR says the full and final settlement will be processed within 45 days of the last working day. Will it include the unpaid EPF, should I wait for those 45 days, or should I complain to EPF?
C1: My employer has failed to pay my Employees Provident Fund for 6 months and I am leaving. Human Resources says the full and final settlement will be processed within 45 days of the last working day. Will it include the unpaid Employees Provident Fund, should I wait for those 45 days, or should I complain to the Employees Provident Fund?
C2: Will the full and final settlement include the unpaid Employees Provident Fund contributions for 6 months, should I wait for the 45 days, or should I complain to the Employees Provident Fund?
Expected: []
- A: gate 0.08036 PASS, expected rank None | TLB1980_r12_3 0.08036, TLB1980_r11_1 0.02904, SBH67_s104D_1 0.00541, EA1955_s60E_1 0.0041, SBH67_s10_1 0.0034
- B: gate 0.08036 PASS, expected rank None | TLB1980_r12_3 0.08036, TLB1980_r11_1 0.02904, SBH67_s104D_1 0.00541, EA1955_s60E_1 0.0041, SBH67_s10_1 0.0034
- C1: gate 0.01196 decline, expected rank None | TLB1980_r11_1 0.01196, SBH67_s113_4 0.00518, EA1955_s24_4 0.00489, SWK76_s114_4 0.00338, EA1955_s21_2 0.00125
- C2: gate 0.00074 decline, expected rank None | EA1955_s2_1_def_wages 0.00074, EA1955_s24_4 0.00055, SBH67_s2_1_def_wages 0.00044, SWK76_s2_1_def_wages 0.00033, SBH67_s113_4 0.00029

## gold_v2 SBH-007 (out_of_scope, sabah)
Original: What are the categories of private employment agency (PEA) licenses under the Private Employment Agencies Act 1981 (Act 246)?
B (keep): What are the categories of private employment agency (PEA) licenses under the Private Employment Agencies Act 1981 (Act 246)?
C1: What are the categories of private employment agency licenses?
Expected: []
- A: gate 0.0001 decline, expected rank None | SBH67_s104F_2 0.0001, SBH67_sch1_3 9e-05, SBH67_s121AR_2 8e-05, SBH67_sch2 8e-05, SBH67_s72_2 8e-05
- B: gate 0.0001 decline, expected rank None | SBH67_s104F_2 0.0001, SBH67_sch1_3 9e-05, SBH67_s121AR_2 8e-05, SBH67_sch2 8e-05, SBH67_s72_2 8e-05
- C1: gate 0.00059 decline, expected rank None | SBH67_s130O_2 0.00059, SBH67_sch2 0.00044, SBH67_s72_2 0.00019, SBH67_s2_1_def_domestic_employee 0.00013, SBH67_s59A_1 0.00011
- C2: gate 0.00059 decline, expected rank None | SBH67_s130O_2 0.00059, SBH67_sch2 0.00044, SBH67_s72_2 0.00019, SBH67_s2_1_def_domestic_employee 0.00013, SBH67_s59A_1 0.00011

## gold_v2 SBH-008 (out_of_scope, sabah)
Original: What are the requirements for applying for a PEA (Private Employment Agency) license?
B (keep): What are the requirements for applying for a PEA (Private Employment Agency) license?
C1: What are the requirements for applying for a Private Employment Agency license?
Expected: []
- A: gate 0.00018 decline, expected rank None | SBH67_s72_2 0.00018, IRA1967_s9_4B 0.00014, SBH67_s121AO_2 0.00012, SBH67_sch1_3 0.00012, SBH67_sch2 0.00011
- B: gate 0.00018 decline, expected rank None | SBH67_s72_2 0.00018, IRA1967_s9_4B 0.00014, SBH67_s121AO_2 0.00012, SBH67_sch1_3 0.00012, SBH67_sch2 0.00011
- C1: gate 0.00107 decline, expected rank None | SBH67_s130O_2 0.00107, SBH67_sch2 0.00012, SBH67_s121AB_1 9e-05, SBH67_s121AO_2 9e-05, SBH67_s118_1 9e-05
- C2: gate 0.00107 decline, expected rank None | SBH67_s130O_2 0.00107, SBH67_sch2 0.00012, SBH67_s121AB_1 9e-05, SBH67_s121AO_2 9e-05, SBH67_s118_1 9e-05

## gold_v2 SBH-010 (out_of_scope, sabah)
Original: How to apply for a PEA (Private Employment Agency) license?
B (keep): How to apply for a PEA (Private Employment Agency) license?
C1: How to apply for a private employment agency license?
Expected: []
- A: gate 9e-05 decline, expected rank None | SBH67_sch1_3 9e-05, SBH67_s72_2 9e-05, SBH67_s120B_1 8e-05, SBH67_s121AB_2 8e-05, SBH67_s121X 8e-05
- B: gate 9e-05 decline, expected rank None | SBH67_sch1_3 9e-05, SBH67_s72_2 9e-05, SBH67_s120B_1 8e-05, SBH67_s121AB_2 8e-05, SBH67_s121X 8e-05
- C1: gate 0.0001 decline, expected rank None | SBH67_s121H_2 0.0001, SBH67_s72_2 9e-05, SBH67_s118_1 8e-05, SBH67_s120B_2 8e-05, SBH67_s121AB_2 8e-05
- C2: gate 0.0001 decline, expected rank None | SBH67_s121H_2 0.0001, SBH67_s72_2 9e-05, SBH67_s118_1 8e-05, SBH67_s120B_2 8e-05, SBH67_s121AB_2 8e-05

## gold_v2 SBH-011 (out_of_scope, sabah)
Original: What actions can be taken against individuals/agencies operating without a license?
B (keep): What actions can be taken against individuals/agencies operating without a license?
C1: What actions can be taken against individuals or agencies operating without a license?
Expected: []
- A: gate 0.00157 decline, expected rank None | SBH67_s130F_2 0.00157, SBH67_s7S 0.00106, NWCC2011_s32_2 0.00041, SBH67_s130L 0.00031, SBH67_s129B_2 0.00028
- B: gate 0.00157 decline, expected rank None | SBH67_s130F_2 0.00157, SBH67_s7S 0.00106, NWCC2011_s32_2 0.00041, SBH67_s130L 0.00031, SBH67_s129B_2 0.00028
- C1: gate 0.00119 decline, expected rank None | SBH67_s7S 0.00119, SBH67_s130L 0.00037, NWCC2011_s32_2 0.00034, SBH67_s129B_2 0.00028, SBH67_s130NA 0.00018
- C2: gate 0.00119 decline, expected rank None | SBH67_s7S 0.00119, SBH67_s130L 0.00037, NWCC2011_s32_2 0.00034, SBH67_s129B_2 0.00028, SBH67_s130NA 0.00018

## gold_v2 SBH-014 (out_of_scope, sabah)
Original: Can a PEA (Private Employment Agency) open a branch?
B (keep): Can a PEA (Private Employment Agency) open a branch?
C1: Can a private employment agency open a branch?
Expected: []
- A: gate 0.00023 decline, expected rank None | IRA1967_s9_4B 0.00023, IRA1967_s29 0.0001, NWCC2011_s28_5 9e-05, IRA1967_s37_1 8e-05, SBH67_s121AR_2 8e-05
- B: gate 0.00023 decline, expected rank None | IRA1967_s9_4B 0.00023, IRA1967_s29 0.0001, NWCC2011_s28_5 9e-05, IRA1967_s37_1 8e-05, SBH67_s121AR_2 8e-05
- C1: gate 0.0096 decline, expected rank None | IRA1967_s9_4B 0.0096, SBH67_s121AR_2 0.00012, SBH67_sch2 8e-05, SBH67_s59A_1 8e-05, SBH67_s72_2 8e-05
- C2: gate 0.0096 decline, expected rank None | IRA1967_s9_4B 0.0096, SBH67_s121AR_2 0.00012, SBH67_sch2 8e-05, SBH67_s59A_1 8e-05, SBH67_s72_2 8e-05

## noisy_v1 NOISY-JTKSM-13 (in_scope, peninsular)
Original: can boss fire a pregnant worker or not
B (rewrite): Can an employer dismiss a pregnant employee?
C1: can an employer terminate a pregnant employee
Expected: ['EA1955_s41A_1', 'EA1955_s41A_2']
- A: gate 0.50178 PASS, expected rank 1 | EA1955_s41A_1 0.50178, EA1955_s41A_2 0.11143, EA1955_s37_1_def_children 0.01923, EA1955_s42_1 0.01428, EA1955_s40_4 0.00868
- B: gate 0.97525 PASS, expected rank 1 | EA1955_s41A_1 0.97525, EA1955_s41A_2 0.86305, EA1955_s37_4 0.22971, EA1955_s42_1 0.15254, EA1955_s14_1 0.0145
- C1: gate 0.99927 PASS, expected rank 1 | EA1955_s41A_1 0.99927, EA1955_s41A_2 0.99558, EA1955_s42_1 0.96446, EA1955_s37_4 0.96066, EA1955_s40_1 0.14045
- C2: gate 0.99927 PASS, expected rank 1 | EA1955_s41A_1 0.99927, EA1955_s41A_2 0.99558, EA1955_s42_1 0.96446, EA1955_s37_4 0.96066, EA1955_s40_1 0.14045

## noisy_v1 NOISY-JTKSM-15 (in_scope, peninsular)
Original: wat a male staff need to qualify for 7 days paid paternity leave
B (rewrite): What does a male employee need to qualify for 7 days of paid paternity leave?
C1: What does a male staff member need to qualify for 7 days of paid paternity leave?
C2: What does a male staff member need to qualify for seven days of paid paternity leave?
Expected: ['EA1955_s60FA_1', 'EA1955_s60FA_2', 'EA1955_s60FA_3']
- A: gate 0.98599 PASS, expected rank 1 | EA1955_s60FA_1 0.98599, EA1955_s60FA_3 0.80131, EA1955_s40_4 0.00816, EA1955_s60FA_2 0.00483, EA1955_s37_1_def_children 0.00226
- B: gate 0.99534 PASS, expected rank 1 | EA1955_s60FA_1 0.99534, EA1955_s60FA_3 0.94728, EA1955_s40_4 0.00492, EA1955_s60FA_2 0.00347, EA1955_s59_1 0.00142
- C1: gate 0.98487 PASS, expected rank 1 | EA1955_s60FA_1 0.98487, EA1955_s60FA_3 0.73697, EA1955_s60FA_2 0.00159, EA1955_s40_4 0.00088, EA1955_s59_1 0.00039
- C2: gate 0.98752 PASS, expected rank 1 | EA1955_s60FA_1 0.98752, EA1955_s60FA_3 0.74854, EA1955_s60FA_2 0.002, EA1955_s40_4 0.00117, EA1955_s59_1 0.0004

## noisy_v1 NOISY-JTKSM-19 (in_scope, peninsular)
Original: paternity leave start when? can take few days here n there?
B (rewrite): When does paternity leave start, and can it be taken a few days at a time?
C1: When does paternity leave start and can it be taken in separate days?
Expected: ['EA1955_s60FA_1']
- A: gate 0.11777 PASS, expected rank 1 | EA1955_s60FA_1 0.11777, EA1955_s60FA_3 0.07198, EA1955_s60FA_2 0.00732, EA1955_s37_1_def_children 0.0043, EA1955_s40_2 0.00082
- B: gate 0.25202 PASS, expected rank 1 | EA1955_s60FA_1 0.25202, EA1955_s60FA_3 0.17853, EA1955_s60FA_2 0.01462, EA1955_s37_1_def_children 0.00551, TLB1980_r5_1 0.00246
- C1: gate 0.47564 PASS, expected rank 1 | EA1955_s60FA_1 0.47564, EA1955_s60FA_3 0.14524, EA1955_s60FA_2 0.02387, EA1955_s37_1_def_children 0.00262, TLB1980_r5_1 0.00215
- C2: gate 0.47564 PASS, expected rank 1 | EA1955_s60FA_1 0.47564, EA1955_s60FA_3 0.14524, EA1955_s60FA_2 0.02387, EA1955_s37_1_def_children 0.00262, TLB1980_r5_1 0.00215

## noisy_v1 NOISY-JTKSM-26 (in_scope, peninsular)
Original: how many days MC n hospital leave i get now after the 1 jan 2023 changes
B (rewrite): How many days of medical certificate (sick leave) and hospital leave am I entitled to now, after the changes effective 1 January 2023?
C1: how many days of paid sick leave and hospitalisation leave do I get now after the 1 January 2023 changes
C2: How many days of paid sick leave and hospitalisation leave do I get after the 1 January 2023 changes?
Expected: ['EA1955_s60F_1']
- A: gate 0.00393 decline, expected rank 1 | EA1955_s60F_1 0.00393, EA1955_s37_1_def_children 0.00146, MWO2024_p3 0.00055, EA1955_s40_4 0.00053, EA1955_s60E_1 0.00041
- B: gate 0.13858 PASS, expected rank 1 | EA1955_s60F_1 0.13858, EA1955_s60E_1B 0.00332, EA1955_s60F_2 0.00331, EA1955_s60F_1A 0.0025, TLB1980_r5_1 0.00214
- C1: gate 0.10725 PASS, expected rank 1 | EA1955_s60F_1 0.10725, EA1955_s60F_3 0.01029, EA1955_s60E_1 0.00949, EA1955_s60E_1B 0.00558, EA1955_s100_5 0.00545
- C2: gate 0.13684 PASS, expected rank 1 | EA1955_s60F_1 0.13684, EA1955_s60F_3 0.00685, EA1955_s60E_1B 0.00395, EA1955_s60E_1 0.00359, EA1955_s60F_4 0.00338

## noisy_v1 NOISY-JTKSM-34 (in_scope, peninsular)
Original: my company 8 hrs a day 6 days a week. to cut from 48 to 45 hrs per week can they change to 5 days n make it 9 hrs per day?
B (rewrite): My company works 8 hours a day, 6 days a week. To reduce working hours from 48 to 45 hours per week, can the employer change to 5 days and make it 9 hours per day?
C1: Can my company change my work schedule from 8 hours a day, 6 days a week, to 9 hours a day, 5 days a week, to reduce the total weekly hours from 48 to 45?
C2: If my company currently works 8 hours a day, 6 days a week for a total of 48 hours per week, can they change the schedule to 5 days a week and make it 9 hours per day to reduce the total to 45 hours per week?
Expected: ['EA1955_s60A_1']
- A: gate 0.07964 PASS, expected rank 1 | EA1955_s60A_1 0.07964, EA1955_s60C_1 0.0495, EA1955_s60P_1 0.02552, EA1955_s60A_7 0.00871, EA1955_s60A_3_def_overtime 0.00483
- B: gate 0.36591 PASS, expected rank 3 | EA1955_s60C_1 0.36591, EA1955_s60P_1 0.30229, EA1955_s60A_1 0.29128, EA1955_s60A_7 0.02993, EA1955_s60A_1A 0.01086
- C1: gate 0.14597 PASS, expected rank 2 | EA1955_s60P_1 0.14597, EA1955_s60A_1 0.03327, EA1955_s60C_1 0.02537, EA1955_s60A_7 0.00755, EA1955_s60A_1A 0.00399
- C2: gate 0.07696 PASS, expected rank 3 | EA1955_s60P_1 0.07696, EA1955_s60C_1 0.04886, EA1955_s60A_1 0.03883, EA1955_s60A_7 0.01045, EA1955_s60A_3_def_overtime 0.00387

## noisy_v1 NOISY-JTKSM-37 (in_scope, peninsular)
Original: how to calculate my salary if i didnt work the full month
B (rewrite): How is my wages calculated if I did not work the full month?
C1: How to calculate my salary if I did not work the full month
C2: How is salary calculated for a partial month of work in Malaysia?
Expected: ['EA1955_s18A']
- A: gate 0.97763 PASS, expected rank 1 | EA1955_s18A 0.97763, EA1955_s60I_1C 0.10052, EA1955_s16_1 0.0549, EA1955_s60I_1A 0.04707, EA1955_s60I_1B 0.02691
- B: gate 0.98099 PASS, expected rank 1 | EA1955_s18A 0.98099, EA1955_s60I_1C 0.12116, EA1955_s60I_1A 0.04913, EA1955_s16_1 0.03365, EA1955_s60I_1_def_ordinary_rate_of_pay 0.01953
- C1: gate 0.97809 PASS, expected rank 1 | EA1955_s18A 0.97809, EA1955_s60I_1C 0.08914, EA1955_s60I_1A 0.0469, EA1955_s16_1 0.04092, EA1955_s60I_1B 0.02424
- C2: gate 0.03378 PASS, expected rank 1 | EA1955_s18A 0.03378, EA1955_s60I_1C 0.00591, EA1955_s60I_1A 0.00571, MWO2024_p3 0.00385, EA1955_sch1_2 0.00263

## noisy_v1 NOISY-JTKSM-44 (in_scope, peninsular)
Original: foreign worker run away or quit by himself, boss still need to report to JTKSM DG?
B (rewrite): If a foreign worker runs away or resigns by himself, does the employer still need to report it to the Director General of JTKSM?
C1: If a foreign worker runs away or quits by himself, does the boss still need to report to the Director General of the Department of Labour Peninsular Malaysia?
Expected: ['EA1955_s60KA_2']
- A: gate 0.01138 decline, expected rank 1 | EA1955_s60KA_2 0.01138, EA1955_s57B_2 0.00091, EA1955_s60K_3 0.00066, EA1955_s60KA_1 0.00057, EA1955_s57A_1 0.00036
- B: gate 0.63012 PASS, expected rank 1 | EA1955_s60KA_2 0.63012, EA1955_s57A_1 0.08021, EA1955_s60KA_1 0.05781, EA1955_s57B_1 0.04328, EA1955_s57B_2 0.0329
- C1: gate 0.52721 PASS, expected rank 1 | EA1955_s60KA_2 0.52721, EA1955_s60KA_1 0.28448, EA1955_s57B_1 0.06954, EA1955_s60K_3 0.00773, EA1955_s57A_1 0.00612
- C2: gate 0.52721 PASS, expected rank 1 | EA1955_s60KA_2 0.52721, EA1955_s60KA_1 0.28448, EA1955_s57B_1 0.06954, EA1955_s60K_3 0.00773, EA1955_s57A_1 0.00612

## noisy_v1 NOISY-JTKSM-64 (in_scope, peninsular)
Original: staff ask for flexible working arrangement, wat must the boss do?
B (rewrite): If an employee requests a flexible working arrangement, what must the employer do?
C1: What must the employer do when a staff member asks for a flexible working arrangement?
C2: What must the boss do when staff ask for a flexible working arrangement?
Expected: ['EA1955_s60Q_2', 'EA1955_s60Q_3']
- A: gate 0.4041 PASS, expected rank 3 | EA1955_s60Q_1 0.4041, EA1955_s60P_1 0.32831, EA1955_s60Q_2 0.17399, EA1955_s60Q_3 0.15649, EA1955_s60P_2 0.08914
- B: gate 0.98652 PASS, expected rank 1 | EA1955_s60Q_3 0.98652, EA1955_s60Q_2 0.97581, EA1955_s60P_1 0.97247, EA1955_s60Q_1 0.95854, EA1955_s60P_2 0.51969
- C1: gate 0.93367 PASS, expected rank 1 | EA1955_s60Q_3 0.93367, EA1955_s60Q_2 0.90295, EA1955_s60Q_1 0.7923, EA1955_s60P_1 0.70447, EA1955_s60P_2 0.23353
- C2: gate 0.26971 PASS, expected rank 3 | EA1955_s60Q_1 0.26971, EA1955_s60P_1 0.20546, EA1955_s60Q_3 0.17781, EA1955_s60Q_2 0.09654, EA1955_s60P_2 0.06256

## noisy_v1 NOISY-JTKSM-68 (in_scope, peninsular)
Original: went for job interview but kena rejected coz i cant speak mandarin. is this discrimination at work?
B (rewrite): I attended a job interview but was rejected because I cannot speak Mandarin. Is this discrimination in employment?
C1: Went for a job interview but was rejected because I cannot speak Mandarin. Is this discrimination at work?
C2: went for job interview but got rejected because I cannot speak Mandarin. Is this discrimination at work?
Expected: ['EA1955_s69F_1']
- A: gate 0.02508 decline, expected rank 1 | EA1955_s69F_1 0.02508, EA1955_s60K_1 0.00582, EA1955_s69F_2 0.00479, EA1955_s60Q_3 0.00046, IRA1967_s5_1 0.00032
- B: gate 0.41176 PASS, expected rank 1 | EA1955_s69F_1 0.41176, EA1955_s69F_2 0.07682, EA1955_s60K_1 0.06188, EA1955_s2A_3 0.00289, EA1955_s1_2 0.00142
- C1: gate 0.04385 PASS, expected rank 1 | EA1955_s69F_1 0.04385, EA1955_s60K_1 0.00779, EA1955_s69F_2 0.00212, IRA1967_s5_1 0.00033, EA1955_s81B_3 0.00031
- C2: gate 0.04131 PASS, expected rank 1 | EA1955_s69F_1 0.04131, EA1955_s60K_1 0.00735, EA1955_s69F_2 0.00172, EA1955_s60Q_3 0.00057, IRA1967_s5_1 0.00036

## noisy_v1 NOISY-JTKSM-74 (in_scope, peninsular)
Original: no written contract, how to prove im an employee?
B (rewrite): If there is no written contract, how can I prove that I am an employee?
C1: Without a written contract, how can I prove that I am an employee?
C2: How to prove I am an employee if there is no written contract?
Expected: ['EA1955_s101C_1']
- A: gate 0.87451 PASS, expected rank 1 | EA1955_s101C_1 0.87451, EA1955_s2_3 0.01173, EA1955_s33A_1A 0.00573, TLB1980_r5_1 0.00288, EA1955_s15_2 0.00263
- B: gate 0.75074 PASS, expected rank 1 | EA1955_s101C_1 0.75074, EA1955_s2_3 0.01187, EA1955_s33A_1A 0.01057, EA1955_s10_2 0.00347, TLB1980_r5_1 0.00329
- C1: gate 0.8288 PASS, expected rank 1 | EA1955_s101C_1 0.8288, EA1955_s2_3 0.01891, EA1955_s2A_2 0.01764, EA1955_s33A_1A 0.01238, EA1955_s10_2 0.00489
- C2: gate 0.81302 PASS, expected rank 1 | EA1955_s101C_1 0.81302, EA1955_s2_3 0.01758, EA1955_s10_2 0.005, TLB1980_r5_1 0.0043, EA1955_s15_2 0.002

## noisy_v1 NOISY-JPPM-002 (in_scope, None)
Original: i think i got unfairly sacked, what can i do
B (rewrite): I think I was unfairly dismissed; what can I do?
C1: I think I was unfairly dismissed, what can I do
C2: I think I got unfairly sacked, what can I do
Expected: ['IRA1967_s20_1']
- A: gate 0.03782 PASS, expected rank 1 | IRA1967_s20_1 0.03782, SBH67_s7S 0.00617, EA1955_s81C 0.00558, SBH67_s7N_1 0.00418, SWK76_s8A_3 0.00302
- B: gate 0.73999 PASS, expected rank 1 | IRA1967_s20_1 0.73999, IRA1967_s20_4 0.2142, IRA1967_s20_1A 0.12765, EA1955_s81C 0.03044, SBH67_s7S 0.02504
- C1: gate 0.83142 PASS, expected rank 1 | IRA1967_s20_1 0.83142, IRA1967_s20_4 0.27387, IRA1967_s20_1A 0.18536, SBH67_s7S 0.04612, EA1955_s81C 0.03927
- C2: gate 0.03462 PASS, expected rank 1 | IRA1967_s20_1 0.03462, SBH67_s7S 0.00449, EA1955_s81C 0.0039, SBH67_s7N_1 0.00317, SBH67_s7A_3 0.00215

## noisy_v1 NOISY-JPPM-003 (in_scope, None)
Original: if i file case under s20 IRA 1967 after kena dismiss, can claim compensation also?
B (keep): if i file case under s20 IRA 1967 after kena dismiss, can claim compensation also?
C1: If I file a case for dismissal under the Industrial Relations Act 1967, can I also claim compensation?
C2: If I file a case after being dismissed, can I claim compensation as well?
Expected: ['IRA1967_s20_1', 'IRA1967_s20_3']
- A: gate 0.40005 PASS, expected rank None | IRA1967_s20_1A 0.40005, IRA1967_s30_6B 0.01507, IRA1967_s8_1A 0.01385, IRA1967_s30_6A 0.01272, IRA1967_s9_4 0.00371
- B: gate 0.40005 PASS, expected rank None | IRA1967_s20_1A 0.40005, IRA1967_s30_6B 0.01507, IRA1967_s8_1A 0.01385, IRA1967_s30_6A 0.01272, IRA1967_s9_4 0.00371
- C1: gate 0.62509 PASS, expected rank None | IRA1967_sch2 0.62509, IRA1967_s20_4 0.60194, IRA1967_s20_1A 0.51205, IRA1967_s10_2 0.41573, IRA1967_s9_1C 0.29189
- C2: gate 0.03602 PASS, expected rank 1 | IRA1967_s20_1 0.03602, IRA1967_s20_1A 0.03247, IRA1967_sch2 0.01819, IRA1967_s20_4 0.00812, IRA1967_s8_1A 0.00303

## noisy_v1 NOISY-JPPM-008 (in_scope, None)
Original: collective bargaining means wat
B (rewrite): What does collective bargaining mean?
C1: What is the meaning of collective bargaining
C2: What does collective bargaining mean
Expected: ['IRA1967_s13_1', 'IRA1967_s13_4']
- A: gate 0.99783 PASS, expected rank 4 | IRA1967_s2_def_collective_bargaining 0.99783, IRA1967_s13_5 0.36727, IRA1967_s13_2A 0.34049, IRA1967_s13_1 0.33994, IRA1967_s13_2 0.28727
- B: gate 0.99736 PASS, expected rank 3 | IRA1967_s2_def_collective_bargaining 0.99736, IRA1967_s13_5 0.26209, IRA1967_s13_1 0.24708, IRA1967_s13_2A 0.17795, IRA1967_s13_7 0.07545
- C1: gate 0.99874 PASS, expected rank 2 | IRA1967_s2_def_collective_bargaining 0.99874, IRA1967_s13_1 0.55881, IRA1967_s13_5 0.532, IRA1967_s13_2A 0.43105, IRA1967_s13_2 0.38815
- C2: gate 0.99873 PASS, expected rank 3 | IRA1967_s2_def_collective_bargaining 0.99873, IRA1967_s13_5 0.59048, IRA1967_s13_1 0.58741, IRA1967_s13_2 0.46235, IRA1967_s13_6 0.45926

## noisy_v1 NOISY-RDT-005 (in_scope, None)
Original: kena fired 1 hour before work end, no warning letter no termination letter. boss say dont come to work, he will pay 1 month salary later n ask me give him resignation letter. what i do?
B (rewrite): I was dismissed one hour before the end of my work shift, without a warning letter or a termination letter. My employer told me not to come to work, said he will pay one month's wages later, and asked me to give him a resignation letter. What should I do?
C1: dismissed one hour before work ended without a warning letter or a termination letter, told not to come to work with a promise of one month's salary later, and asked to give a resignation letter, what should I do?
C2: dismissed one hour before work ended without a warning letter or a termination letter, told by the boss not to come to work, promised one month's salary later, and asked to submit a resignation letter, what should I do?
Expected: ['EA1955_s12_1', 'EA1955_s13_1', 'EA1955_s14_1', 'IRA1967_s20_1', 'IRA1967_s20_1A', 'SBH67_s11_1', 'SBH67_s12_1', 'SBH67_s13_1', 'SWK76_s12_1', 'SWK76_s13_1', 'SWK76_s14_1']
- A: gate 0.0392 PASS, expected rank None | TLB1980_r4_4 0.0392, EA1955_s21_2 0.01858, EA1955_s21_1 0.01445, SWK76_s109_5 0.00819, EA1955_s82_2 0.00274
- B: gate 0.47726 PASS, expected rank 2 | TLB1980_r12_3 0.47726, EA1955_s14_1 0.39887, SBH67_s13_1 0.28309, SWK76_s14_1 0.1099, EA1955_s21_2 0.10106
- C1: gate 0.22085 PASS, expected rank 1 | EA1955_s14_1 0.22085, SBH67_s13_1 0.17162, SWK76_s14_1 0.09705, EA1955_s81C 0.06418, IRA1967_sch2 0.02581
- C2: gate 0.22321 PASS, expected rank 1 | EA1955_s14_1 0.22321, SBH67_s13_1 0.17781, SWK76_s14_1 0.0922, TLB1980_r12_3 0.0538, EA1955_s81C 0.03705

## noisy_v1 NOISY-RDT-006 (in_scope, None)
Original: offer letter say i must give 1 month notice. but 3 months no salary so i quit without notice. company still must pay my 3 months salary or i must pay them 1 month salary as compensation like the offer letter say?
B (rewrite): My offer letter states that I must give one month's notice. My employer has not paid my wages for three months, so I resigned without notice. Must the company still pay my three months' unpaid wages, or must I pay the company one month's wages as compensation as the offer letter states?
C1: My offer letter says I must give one month notice, but I have not been paid for three months, so I quit without notice. Must the company still pay my three months of salary, or must I pay them one month of salary as compensation as the offer letter states?
C2: The offer letter says I must give one month notice, but I have not been paid salary for three months so I quit without notice. Must the company still pay my three months salary, or must I pay them one month salary as compensation like the offer letter says?
Expected: ['EA1955_s15_1', 'EA1955_s13_2', 'SBH67_s13A_1', 'SBH67_s12_2', 'SWK76_s14A_1', 'SWK76_s13_2']
- A: gate 0.21834 PASS, expected rank None | EA1955_s13_1 0.21834, SWK76_s109_5 0.18301, SBH67_s12_1 0.13742, EA1955_s21_2 0.11798, SBH67_s108B_2 0.08977
- B: gate 0.31374 PASS, expected rank None | SBH67_s108B_2 0.31374, EA1955_s21_2 0.24167, SWK76_s109_5 0.17371, EA1955_s13_1 0.12044, EA1955_s21_1 0.11124
- C1: gate 0.11009 PASS, expected rank None | EA1955_s13_1 0.11009, EA1955_s21_2 0.10429, SBH67_s108B_2 0.09009, SBH67_s12_1 0.05899, EA1955_s21_1 0.0428
- C2: gate 0.108 PASS, expected rank None | EA1955_s13_1 0.108, EA1955_s21_2 0.07682, SBH67_s108B_2 0.06633, SBH67_s12_1 0.06418, EA1955_s21_1 0.04337

## noisy_v1 NOISY-RDT-010 (in_scope, None)
Original: normal hours 10am-7pm with 1 hr lunch but boss now make us work 8.45am-10pm with half hour each meal. OT pay x1.5 only for first 40 hrs a month, after that x1 per hour. can sue boss or not?
B (keep): normal hours 10am-7pm with 1 hr lunch but boss now make us work 8.45am-10pm with half hour each meal. OT pay x1.5 only for first 40 hrs a month, after that x1 per hour. can sue boss or not?
C1: normal working hours are from 10:00 am to 7:00 pm with a 1 hour lunch, but the boss now makes us work from 8:45 am to 10:00 pm with half an hour for each meal, and overtime pay is 1.5 times only for the first 40 hours a month, and after that 1 time per hour, can we take legal action against the boss or not
C2: normal hours 10am to 7pm with 1 hour lunch, but boss now makes us work 8.45am to 10pm with half hour each meal, and overtime pay is 1.5 times only for the first 40 hours a month, after that 1 time per hour, can take legal action against boss or not
Expected: ['EA1955_s60A_1', 'EA1955_s60A_3_def_overtime', 'EA1955_s69_1', 'SBH67_s104_6', 'SWK76_s105_6']
- A: gate 0.01935 decline, expected rank 2 | SBH67_s2_1_def_normal_hours_of_work 0.01935, EA1955_s60A_3_def_overtime 0.00828, SBH67_s104_6 0.00764, EA1955_s60C_1 0.00589, SBH67_s104_1 0.00538
- B: gate 0.01935 decline, expected rank 2 | SBH67_s2_1_def_normal_hours_of_work 0.01935, EA1955_s60A_3_def_overtime 0.00828, SBH67_s104_6 0.00764, EA1955_s60C_1 0.00589, SBH67_s104_1 0.00538
- C1: gate 0.20754 PASS, expected rank 1 | EA1955_s60A_3_def_overtime 0.20754, SBH67_s104_6 0.17329, SBH67_s104_1 0.10857, SBH67_s2_1_def_overtime 0.09895, SWK76_s2_1_def_overtime 0.08945
- C2: gate 0.05185 PASS, expected rank 1 | EA1955_s60A_3_def_overtime 0.05185, SBH67_s104_6 0.04185, SBH67_s2_1_def_overtime 0.03475, SWK76_s2_1_def_overtime 0.02307, SWK76_s105_6 0.02084

## noisy_v1 NOISY-SBH-022 (in_scope, sabah)
Original: latest when must boss pay salary?
B (rewrite): When must an employer pay wages?
C1: What is the latest date by which an employer must pay salary?
Expected: ['SBH67_s108_1']
- A: gate 0.05856 PASS, expected rank 1 | SBH67_s108_1 0.05856, SBH67_s108_2 0.01099, SBH67_s10_1 0.00237, SBH67_s108A 0.00173, SBH67_s108B_2 0.00117
- B: gate 0.96973 PASS, expected rank 1 | SBH67_s108_1 0.96973, SBH67_s107 0.25702, NWCC2011_s43 0.25183, SBH67_s110A_1 0.24418, NWCC2011_s44_1 0.1514
- C1: gate 0.74298 PASS, expected rank 1 | SBH67_s108_1 0.74298, SBH67_s108_2 0.03705, SBH67_s108A 0.01272, SBH67_s108B_2 0.01029, MWO2024_p4 0.00385
- C2: gate 0.74298 PASS, expected rank 1 | SBH67_s108_1 0.74298, SBH67_s108_2 0.03705, SBH67_s108A 0.01272, SBH67_s108B_2 0.01029, MWO2024_p4 0.00385

## noisy_v1 NOISY-SBH-026 (in_scope, sabah)
Original: company overpaid my salary the past 5 months, can they deduct it back from my pay?
B (keep): company overpaid my salary the past 5 months, can they deduct it back from my pay?
C1: Can a company deduct money from my pay to recover a salary overpayment made over the past 5 months?
Expected: ['SBH67_s113_2']
- A: gate 0.63239 PASS, expected rank 1 | SBH67_s113_2 0.63239, SBH67_s113_8 0.00934, SBH67_s113_4 0.00662, SBH67_s113_9 0.00651, SBH67_s110_2 0.00504
- B: gate 0.63239 PASS, expected rank 1 | SBH67_s113_2 0.63239, SBH67_s113_8 0.00934, SBH67_s113_4 0.00662, SBH67_s113_9 0.00651, SBH67_s110_2 0.00504
- C1: gate 0.75923 PASS, expected rank 1 | SBH67_s113_2 0.75923, SBH67_s110_2 0.01282, SBH67_s102_4 0.00456, SBH67_s130K_2 0.00401, SBH67_s113_8 0.00302
- C2: gate 0.75923 PASS, expected rank 1 | SBH67_s113_2 0.75923, SBH67_s110_2 0.01282, SBH67_s102_4 0.00456, SBH67_s130K_2 0.00401, SBH67_s113_8 0.00302

## noisy_v1 NOISY-SBH-027 (in_scope, sabah)
Original: can boss cut salary for uniform or room rent?
B (rewrite): Can the employer make a deduction from wages for a uniform or for room rent?
C1: Can an employer deduct salary for uniform or room rent?
Expected: ['SBH67_s113_4']
- A: gate 0.00075 decline, expected rank None | SBH67_s121AG_1 0.00075, SBH67_s121AG_2 0.00037, SBH67_s121L 0.0003, SBH67_s113_9 0.00021, SBH67_s113_5 0.0002
- B: gate 0.11757 PASS, expected rank 3 | SBH67_s121AG_2 0.11757, SBH67_s121AG_1 0.09009, SBH67_s113_4 0.03698, SBH67_s113_2 0.01923, SBH67_s113_1 0.01792
- C1: gate 0.06954 PASS, expected rank 3 | SBH67_s121AG_1 0.06954, SBH67_s121AG_2 0.03346, SBH67_s113_4 0.01851, SBH67_s113_1 0.0047, SBH67_s113_2 0.0045
- C2: gate 0.06954 PASS, expected rank 3 | SBH67_s121AG_1 0.06954, SBH67_s121AG_2 0.03346, SBH67_s113_4 0.01851, SBH67_s113_1 0.0047, SBH67_s113_2 0.0045

## noisy_v1 NOISY-SBH-041 (in_scope, sabah)
Original: when can company terminate staff without giving notice
B (keep): when can company terminate staff without giving notice
C1: When can an employer terminate an employee without giving notice under Malaysian employment law?
C2: Under what circumstances can a company terminate staff without giving notice
Expected: ['SBH67_s12_2', 'SBH67_s13_1']
- A: gate 0.95275 PASS, expected rank 3 | SBH67_s13_3 0.95275, SBH67_s12_1 0.9461, SBH67_s12_2 0.89424, SBH67_s13_1 0.84235, SBH67_s108B_2 0.7715
- B: gate 0.95275 PASS, expected rank 3 | SBH67_s13_3 0.95275, SBH67_s12_1 0.9461, SBH67_s12_2 0.89424, SBH67_s13_1 0.84235, SBH67_s108B_2 0.7715
- C1: gate 0.57803 PASS, expected rank 2 | SBH67_s13_3 0.57803, SBH67_s13_1 0.44053, SBH67_s100A 0.22389, SBH67_s12_1 0.18257, SBH67_s118A_3 0.08835
- C2: gate 0.98032 PASS, expected rank 3 | SBH67_s13_3 0.98032, SBH67_s12_1 0.91475, SBH67_s12_2 0.9078, SBH67_s13_1 0.89534, SBH67_s108B_2 0.64456

## noisy_v1 NOISY-SBH-046 (in_scope, sabah)
Original: when can start maternity leav
B (rewrite): When can an employee start maternity leave?
C1: When can I start maternity leave?
Expected: ['SBH67_s83_3']
- A: gate 0.98001 PASS, expected rank 1 | SBH67_s83_3 0.98001, SBH67_s83_4 0.75365, SBH67_s86 0.6394, SBH67_s83_2 0.55396, SBH67_s87_2 0.42036
- B: gate 0.92523 PASS, expected rank 1 | SBH67_s83_3 0.92523, SBH67_s83_2 0.7271, SBH67_s83_4 0.6915, SBH67_s87_2 0.49483, SBH67_s83_6 0.44954
- C1: gate 0.85753 PASS, expected rank 1 | SBH67_s83_3 0.85753, SBH67_s83_4 0.33841, SBH67_s83_2 0.1414, SBH67_s87_2 0.11656, SBH67_s86 0.10375
- C2: gate 0.85753 PASS, expected rank 1 | SBH67_s83_3 0.85753, SBH67_s83_4 0.33841, SBH67_s83_2 0.1414, SBH67_s87_2 0.11656, SBH67_s86 0.10375

## noisy_v1 NOISY-SBH-094 (in_scope, sabah)
Original: employ non resident workers w/o employment licence, is it an offence?
B (rewrite): Is it an offence for an employer to employ non-resident workers without an employment licence?
C1: Is it an offence to employ non-resident workers without an employment licence?
Expected: ['SBH67_s118_1', 'SBH67_s130L']
- A: gate 0.98926 PASS, expected rank 1 | SBH67_s130L 0.98926, SBH67_s118_1 0.82977, SBH67_s118_2 0.39642, SBH67_s130O_2 0.3131, SBH67_s118A_3 0.19467
- B: gate 0.98795 PASS, expected rank 1 | SBH67_s130L 0.98795, SBH67_s118_1 0.94882, SBH67_s130O_2 0.18521, SBH67_s118A_3 0.10838, SBH67_s118A_1 0.10284
- C1: gate 0.96344 PASS, expected rank 1 | SBH67_s130L 0.96344, SBH67_s118_1 0.89294, SBH67_s130O_2 0.11616, SBH67_s96_4 0.06584, SBH67_s118A_3 0.04778
- C2: gate 0.96344 PASS, expected rank 1 | SBH67_s130L 0.96344, SBH67_s118_1 0.89294, SBH67_s130O_2 0.11616, SBH67_s96_4 0.06584, SBH67_s118A_3 0.04778

## noisy_v1 NOISY-SWK-023 (in_scope, sarawak)
Original: how long notice must boss or worker give?
B (rewrite): How long must an employer or an employee give notice of termination?
C1: What is the required notice period that an employer or employee must give?
C2: What length of notice must an employer or employee give?
Expected: ['SWK76_s12_2']
- A: gate 0.33112 PASS, expected rank 1 | SWK76_s12_2 0.33112, IRA1967_s43_1 0.3204, IRA1967_s43_2 0.31521, SWK76_s60A_3 0.29798, SWK76_s60A_1 0.21701
- B: gate 0.95013 PASS, expected rank 1 | SWK76_s12_2 0.95013, SWK76_s14_1 0.60376, SWK76_s109_5 0.54595, A1754_s31 0.46305, SWK76_s92A_1 0.33415
- C1: gate 0.88914 PASS, expected rank 1 | SWK76_s12_2 0.88914, A1754_s52_122Z 0.57499, SWK76_s111A_2 0.5206, IRA1967_s43_2 0.39654, SWK76_s88_2 0.34687
- C2: gate 0.9007 PASS, expected rank 1 | SWK76_s12_2 0.9007, SWK76_s60A_1 0.72145, A1754_s52_122Z 0.61809, SWK76_s111A_2 0.23793, SWK76_s88_2 0.16845

## noisy_v1 NOISY-SWK-028 (in_scope, sarawak)
Original: how many days paid maternity leave for women workers
B (keep): how many days paid maternity leave for women workers
C1: How many days of paid maternity leave are provided for women workers?
C2: How many days of paid maternity leave are there for female employees?
Expected: ['SWK76_s84_1', 'A1754_s24']
- A: gate 0.9708 PASS, expected rank 1 | SWK76_s84_1 0.9708, SWK76_s84_4 0.89589, SWK76_s84_3 0.86049, SWK76_s88_2 0.77458, A1754_s24 0.7413
- B: gate 0.9708 PASS, expected rank 1 | SWK76_s84_1 0.9708, SWK76_s84_4 0.89589, SWK76_s84_3 0.86049, SWK76_s88_2 0.77458, A1754_s24 0.7413
- C1: gate 0.79423 PASS, expected rank 1 | SWK76_s84_1 0.79423, SWK76_s84_6 0.31038, SWK76_s84_4 0.25368, SWK76_s84_3 0.23882, A1754_s24 0.18847
- C2: gate 0.9267 PASS, expected rank 1 | SWK76_s84_1 0.9267, SWK76_s84_6 0.7181, SWK76_s84_4 0.49922, SWK76_s88_2 0.47068, SWK76_s84_3 0.38642

## noisy_v1 NOISY-SWK-040 (in_scope, sarawak)
Original: annual leave entitled how many days ya
B (rewrite): How many days of annual leave am I entitled to?
C1: What is the annual leave entitlement in days?
C2: What is the entitlement for annual leave in days?
Expected: ['SWK76_s105D_1']
- A: gate 0.75256 PASS, expected rank 1 | SWK76_s105D_1 0.75256, SWK76_s105D_4 0.08961, SWK76_s105D_8 0.0729, SWK76_s105E_1 0.06064, SWK76_s105D_5 0.04544
- B: gate 0.89479 PASS, expected rank 1 | SWK76_s105D_1 0.89479, SWK76_s105D_8 0.23971, SWK76_s105D_4 0.18565, SWK76_s105D_6 0.14682, SWK76_s105D_2 0.09302
- C1: gate 0.6518 PASS, expected rank 1 | SWK76_s105D_1 0.6518, SWK76_s105D_8 0.07423, SWK76_s105D_2 0.04977, SWK76_s105D_6 0.04248, SWK76_s105D_3 0.03575
- C2: gate 0.71003 PASS, expected rank 1 | SWK76_s105D_1 0.71003, SWK76_s105D_2 0.11299, SWK76_s105D_3 0.11299, SWK76_s105D_6 0.11066, SWK76_s105D_8 0.08819

## noisy_v1 NOISY-SWK-044 (in_scope, sarawak)
Original: if i take MC how long i have to inform my boss?
B (rewrite): If I take sick leave, how long do I have to inform my employer?
C1: Within how many hours or days do I have to inform my employer if I take medical leave?
C2: If I take medical leave how long do I have to inform my boss?
Expected: ['SWK76_s105E_3']
- A: gate 0.00247 decline, expected rank None | NWCC2011_s12_2 0.00247, SWK76_s12_2 0.00227, A1754_s52_122Z 0.0022, A1754_s48 0.00097, SWK76_s111A_2 0.00097
- B: gate 0.76682 PASS, expected rank 1 | SWK76_s105E_3 0.76682, SWK76_s105E_4 0.09203, SWK76_s105E_1 0.0785, SWK76_s88_2 0.06267, SWK76_s88_1 0.0424
- C1: gate 0.58587 PASS, expected rank 1 | SWK76_s105E_3 0.58587, SWK76_s88_2 0.04443, SWK76_s105E_1 0.02396, SWK76_s88_1 0.00659, SWK76_s84_3 0.00605
- C2: gate 0.08434 PASS, expected rank 1 | SWK76_s105E_3 0.08434, SWK76_s88_2 0.00615, SWK76_s105E_1 0.00514, SWK76_s105D_4 0.00279, SWK76_s88_1 0.00241

## noisy_v1 NOISY-SWK-124 (in_scope, sarawak)
Original: after the new amendment can young persons work as maid or in bars/clubs?
B (rewrite): After the new amendment, can young persons work as domestic servants or in bars and clubs?
C1: After the recent amendment, can young persons work as a domestic servant or in bars and clubs?
C2: After the new amendment, can young persons work as a domestic servant or in bars or clubs?
Expected: ['SWK76_s73_3', 'A1754_s19']
- A: gate 0.29584 PASS, expected rank 1 | A1754_s19 0.29584, SWK76_s73_3 0.20276, A1754_s74 0.02621, A1754_s18 0.00281, SWK76_s74C_2 0.00196
- B: gate 0.67104 PASS, expected rank 1 | SWK76_s73_3 0.67104, A1754_s19 0.0922, A1754_s30 0.00809, A1754_s74 0.00584, A1754_s2 0.00271
- C1: gate 0.76225 PASS, expected rank 1 | SWK76_s73_3 0.76225, A1754_s19 0.07935, A1754_s30 0.00909, A1754_s2 0.00395, A1754_s74 0.00354
- C2: gate 0.72448 PASS, expected rank 1 | SWK76_s73_3 0.72448, A1754_s19 0.12798, A1754_s30 0.00871, A1754_s74 0.00631, A1754_s2 0.00402

## noisy_v1 NOISY-SWK-134 (in_scope, sarawak)
Original: pregnant staff can be terminated by employer?
B (rewrite): Can an employer terminate the employment of a pregnant employee?
C1: Can an employer terminate a pregnant employee?
C2: Can an employer terminate a pregnant staff member?
Expected: ['A1754_s26']
- A: gate 0.98979 PASS, expected rank 1 | A1754_s26 0.98979, SWK76_s92A_1 0.57863, SWK76_s88_3 0.0188, SWK76_s130H 0.01578, SWK76_s88_1 0.01374
- B: gate 0.93936 PASS, expected rank 1 | A1754_s26 0.93936, SWK76_s92A_1 0.16776, SWK76_s130H 0.00848, SWK76_s88_1 0.0074, SWK76_s119D 0.00372
- C1: gate 0.94882 PASS, expected rank 1 | A1754_s26 0.94882, SWK76_s92A_1 0.35231, SWK76_s130H 0.02785, SWK76_s14_3 0.00384, SWK76_s88_1 0.00299
- C2: gate 0.90515 PASS, expected rank 1 | A1754_s26 0.90515, SWK76_s92A_1 0.10762, SWK76_s130H 0.01957, SWK76_s14_3 0.00186, SWK76_s84_3 0.00173

## noisy_v1 NOISY-SWK-092 (in_scope, sarawak)
Original: if workers agree, can boss pay basic salary below min wage?
B (rewrite): If workers agree, can the employer pay basic wages below the minimum wage?
C1: If employees agree, can an employer pay a basic salary below the minimum wage?
C2: If workers agree, can an employer pay a basic salary below the minimum wage?
Expected: ['NWCC2011_s24_2']
- A: gate 0.49221 PASS, expected rank 2 | NWCC2011_s24_4 0.49221, NWCC2011_s24_2 0.32178, NWCC2011_s24_3 0.23599, NWCC2011_s43 0.12787, NWCC2011_s44_1 0.11417
- B: gate 0.92482 PASS, expected rank 2 | NWCC2011_s24_4 0.92482, NWCC2011_s24_2 0.75419, NWCC2011_s43 0.65995, NWCC2011_s24_3 0.55399, NWCC2011_s44_1 0.48564
- C1: gate 0.93925 PASS, expected rank 3 | NWCC2011_s24_4 0.93925, NWCC2011_s43 0.80456, NWCC2011_s24_2 0.63522, NWCC2011_s44_1 0.63171, NWCC2011_s24_3 0.30446
- C2: gate 0.88141 PASS, expected rank 2 | NWCC2011_s24_4 0.88141, NWCC2011_s24_2 0.65512, NWCC2011_s43 0.59579, NWCC2011_s44_1 0.40269, NWCC2011_s24_3 0.33166

## noisy_v1 NOISY-SWK-155 (in_scope, sarawak)
Original: requirements for 7 day paternity leave w pay for men?
B (rewrite): What are the requirements for seven days of paid paternity leave for male employees?
C1: What are the requirements for 7 days of paid paternity leave for men?
Expected: ['A1754_s38']
- A: gate 0.94079 PASS, expected rank 1 | A1754_s38 0.94079, SWK76_s88_3 0.00227, SWK76_s105B_1 0.00174, SWK76_s88_2 0.00062, SWK76_s74A 0.0006
- B: gate 0.9271 PASS, expected rank 1 | A1754_s38 0.9271, SWK76_s88_3 0.00212, SWK76_s109_1 0.00069, SWK76_s105D_1 0.00051, SWK76_s84_1 0.00033
- C1: gate 0.6915 PASS, expected rank 1 | A1754_s38 0.6915, SWK76_s88_3 0.00089, SWK76_s88_2 0.00024, SWK76_s105D_1 0.00021, A1754_s24 0.00014
- C2: gate 0.6915 PASS, expected rank 1 | A1754_s38 0.6915, SWK76_s88_3 0.00089, SWK76_s88_2 0.00024, SWK76_s105D_1 0.00021, A1754_s24 0.00014

## noisy_v1 NOISY-JPPM-012 (out_of_scope, None)
Original: wat is judicial review
B (rewrite): What is judicial review?
C1: What is judicial review
Expected: []
- A: gate 0.00055 decline, expected rank None | IRA1967_s30_9 0.00055, NWCC2011_s2_def_court 0.00043, NWCC2011_s53_2 0.00038, IRA1967_s2_def_award 0.00038, EA1955_s76_2 0.00032
- B: gate 0.0004 decline, expected rank None | IRA1967_s30_9 0.0004, NWCC2011_s41_2 0.00038, IRA1967_s29 0.00036, NWCC2011_s53_2 0.00021, NWCC2011_s2_def_court 0.00019
- C1: gate 0.00062 decline, expected rank None | IRA1967_s29 0.00062, IRA1967_s30_9 0.00059, NWCC2011_s2_def_court 0.00034, NWCC2011_s53_2 0.00032, IRA1967_s2_def_award 0.0003
- C2: gate 0.00062 decline, expected rank None | IRA1967_s29 0.00062, IRA1967_s30_9 0.00059, NWCC2011_s2_def_court 0.00034, NWCC2011_s53_2 0.00032, IRA1967_s2_def_award 0.0003

## noisy_v1 NOISY-JPPM-013 (out_of_scope, None)
Original: not happy with HR minister decision, what can do?
B (rewrite): I am not happy with the Human Resources Minister's decision; what can I do?
C1: What can I do if I am not happy with the decision of the Human Resources Minister?
C2: What can be done if not happy with the Human Resources Minister decision?
Expected: []
- A: gate 0.05976 PASS, expected rank None | EA1955_s60A_1B 0.05976, SBH67_s3_3 0.04154, SBH67_s104_8 0.03186, SWK76_s3_3 0.03068, SBH67_s104_3 0.02717
- B: gate 0.01718 decline, expected rank None | EA1955_s60A_1B 0.01718, SBH67_s104_3 0.01041, SBH67_s3_3 0.00975, SWK76_s105_3 0.00927, SWK76_s105_8 0.00861
- C1: gate 0.01439 decline, expected rank None | EA1955_s60A_1B 0.01439, SBH67_s104_3 0.00627, SBH67_s3_3 0.00562, SWK76_s105_3 0.00483, SBH67_s104_8 0.00443
- C2: gate 0.0045 decline, expected rank None | EA1955_s60A_1B 0.0045, SBH67_s116_3 0.00219, NWCC2011_s2_def_minister 0.00207, SBH67_s104_3 0.00207, SBH67_s104_8 0.00206

## noisy_v1 NOISY-RDT-009 (out_of_scope, None)
Original: employer never pay my EPF for 6 months n im leaving. HR say full n final settlement will be done within 45 days after last working day. will it include the unpaid EPF, should i wait the 45 days or complain to EPF?
B (rewrite): My employer has not paid my EPF contributions for 6 months and I am leaving. HR says the full and final settlement will be done within 45 days after my last working day. Will the settlement include the unpaid EPF contributions, and should I wait the 45 days or complain to EPF?
C1: My employer has not paid my Employees Provident Fund contributions for 6 months and I am leaving. Human Resources says my full and final settlement will be done within 45 days after my last working day. Will it include the unpaid Employees Provident Fund, and should I wait the 45 days or complain to the Employees Provident Fund?
C2: My employer has not paid my Employees Provident Fund contributions for 6 months and I am leaving. Human Resources says the full and final settlement will be done within 45 days after my last working day. Will it include the unpaid Employees Provident Fund contributions, should I wait the 45 days or complain to the Employees Provident Fund?
Expected: []
- A: gate 0.01653 decline, expected rank None | EA1955_s60E_1 0.01653, SBH67_s104D_1 0.01061, EA1955_s40_2 0.00878, SBH67_s87_2 0.00598, SWK76_s88_2 0.00534
- B: gate 0.04977 PASS, expected rank None | TLB1980_r11_1 0.04977, SBH67_s104D_1 0.01277, EA1955_s60E_1 0.00913, SWK76_s105D_1 0.00355, SBH67_s108B_2 0.00343
- C1: gate 0.01597 decline, expected rank None | TLB1980_r4_4 0.01597, TLB1980_r11_1 0.0138, EA1955_s24_4 0.00749, SBH67_s113_4 0.00749, SWK76_s114_4 0.00468
- C2: gate 0.01724 decline, expected rank None | TLB1980_r11_1 0.01724, TLB1980_r4_4 0.01711, EA1955_s24_4 0.0109, SBH67_s113_4 0.01005, SWK76_s114_4 0.00492

## noisy_v1 NOISY-SBH-007 (out_of_scope, sabah)
Original: wat types of PEA licence under Private Employment Agencies Act 1981 (Act 246)
B (rewrite): What types of licence are there under the Private Employment Agencies Act 1981 (Act 246)?
C1: what types of private employment agency licence exist under the Private Employment Agencies Act 1981
C2: What types of private employment agency licence exist under the Private Employment Agencies Act 1981?
Expected: []
- A: gate 0.00071 decline, expected rank None | SBH67_s130O_2 0.00071, SBH67_s72_2 0.00052, SBH67_s73D_1 0.00045, SBH67_s73D_2 0.00021, SBH67_sch2 0.00015
- B: gate 0.00063 decline, expected rank None | SBH67_s72_2 0.00063, SBH67_s132 0.00058, SBH67_s73D_2 0.00032, SBH67_s73D_1 0.00026, SBH67_s118_1 0.0002
- C1: gate 0.00175 decline, expected rank None | SBH67_s130O_2 0.00175, SBH67_s72_2 0.00083, SBH67_s73D_1 0.00041, SBH67_sch2 0.00037, SBH67_s73D_2 0.00033
- C2: gate 0.00038 decline, expected rank None | SBH67_s130O_2 0.00038, SBH67_s72_2 0.00017, SBH67_s73D_2 0.00012, SBH67_sch2 0.0001, SBH67_s118_1 8e-05

## noisy_v1 NOISY-SBH-010 (out_of_scope, sabah)
Original: how to apply PEA licence
B (keep): how to apply PEA licence
C1: How to apply for a Valuer, Appraiser, Estate Agent and Property Manager licence
C2: How to apply for a PEA licence
Expected: []
- A: gate 0.00277 decline, expected rank None | SBH67_s130O_2 0.00277, SBH67_s120B_1 0.00105, SBH67_s73D_1 0.0006, SBH67_s73D_5 0.00038, SBH67_s73D_2 0.00024
- B: gate 0.00277 decline, expected rank None | SBH67_s130O_2 0.00277, SBH67_s120B_1 0.00105, SBH67_s73D_1 0.0006, SBH67_s73D_5 0.00038, SBH67_s73D_2 0.00024
- C1: gate 0.00043 decline, expected rank None | SBH67_s121X 0.00043, NWCC2011_s44_3 9e-05, SBH67_s121AB_2 9e-05, SBH67_s123BA_2 8e-05, SBH67_s121B 8e-05
- C2: gate 0.00225 decline, expected rank None | SBH67_s130O_2 0.00225, SBH67_s73D_1 0.00044, SBH67_s73D_5 0.00024, SBH67_s121AB_2 0.00022, SBH67_sch1_3 0.00015

## noisy_v1 NOISY-SBH-019 (out_of_scope, sabah)
Original: private employment agency licence fee how much
B (rewrite): How much is the licence fee for a private employment agency?
C1: What is the licence fee for a private employment agency?
C2: How much is the private employment agency licence fee
Expected: []
- A: gate 0.00256 decline, expected rank None | SBH67_s130O_2 0.00256, SBH67_s130L 0.00045, SBH67_s73D_2 9e-05, SBH67_s73D_1 9e-05, SBH67_s121Z_3 9e-05
- B: gate 0.00035 decline, expected rank None | SBH67_s130O_2 0.00035, MWO2024_p5 0.00015, SBH67_s130L 0.00014, SBH67_s73D_2 0.0001, SBH67_sch1_3 8e-05
- C1: gate 0.00061 decline, expected rank None | SBH67_s130O_2 0.00061, SBH67_s73D_2 0.00013, SBH67_s130L 0.00013, SBH67_s72_2 8e-05, SBH67_s2_1_def_domestic_employee 8e-05
- C2: gate 0.00084 decline, expected rank None | SBH67_s130O_2 0.00084, SBH67_s130L 0.00022, MWO2024_p5 0.00014, MWO2024_p3 0.00014, SBH67_s73D_2 8e-05

## noisy_v1 NOISY-SBH-033 (out_of_scope, sabah)
Original: company shutdown, monthly salary staff still get paid?
B (rewrite): When a company shuts down, are monthly-paid employees still entitled to their wages?
C1: If a company shuts down, do monthly salary staff still get paid?
C2: If a company shuts down, do monthly salaried employees still get paid?
Expected: []
- A: gate 0.00553 decline, expected rank None | SBH67_s104D_6 0.00553, SBH67_s103_6 0.00487, SBH67_s103_5 0.00246, SBH67_s107C 0.00169, SBH67_s104C_3 0.00116
- B: gate 0.02904 decline, expected rank None | SBH67_s104D_6 0.02904, SBH67_s103_6 0.02178, SBH67_s103_5 0.00693, SBH67_s110_2 0.0043, SBH67_s83_8 0.00259
- C1: gate 0.00909 decline, expected rank None | SBH67_s104D_6 0.00909, SBH67_s103_6 0.00258, SBH67_s103_5 0.00239, SBH67_s104E_4 0.00135, SBH67_s107C 0.00089
- C2: gate 0.02419 decline, expected rank None | SBH67_s104D_6 0.02419, SBH67_s103_5 0.01061, SBH67_s103_6 0.01049, SBH67_s104E_4 0.00431, SBH67_s104C_3 0.00234

## noisy_v1 NOISY-SBH-103 (out_of_scope, sabah)
Original: max age for general worker new licence application under AP?
B (rewrite): What is the maximum age for a general worker to apply for a new licence under the AP?
C1: What is the maximum age for a general worker new licence application under AP?
Expected: []
- A: gate 0.00099 decline, expected rank None | SBH67_s130O_2 0.00099, SBH67_s73D_1 0.00051, SBH67_s73D_2 0.00029, SBH67_s73D_5 0.00025, SBH67_s72_2A 0.00014
- B: gate 0.00085 decline, expected rank None | SBH67_s130O_2 0.00085, SBH67_s72_2A 0.00032, SBH67_s73D_1 0.00025, SBH67_s73D_2 0.00023, SBH67_s72_5 0.00015
- C1: gate 0.00048 decline, expected rank None | SBH67_s130O_2 0.00048, SBH67_s72_2A 0.00028, SBH67_s2_1_def_woman 0.00024, SBH67_s73D_2 0.00015, SBH67_s72_5 0.00014
- C2: gate 0.00048 decline, expected rank None | SBH67_s130O_2 0.00048, SBH67_s72_2A 0.00028, SBH67_s2_1_def_woman 0.00024, SBH67_s73D_2 0.00015, SBH67_s72_5 0.00014

## noisy_v1 NOISY-SWK-064 (out_of_scope, sarawak)
Original: file complaint at labour court cost how much
B (rewrite): How much does it cost to file a complaint at the Labour Court?
C1: How much does it cost to file a complaint at the labour court
C2: What is the cost to file a complaint at the labour court?
Expected: []
- A: gate 0.00312 decline, expected rank None | A1754_s71_b 0.00312, A1754_s15 0.00086, IRA1967_s62 0.00049, A1754_s53 0.00031, SWK76_s117B_1 0.00029
- B: gate 0.00015 decline, expected rank None | SWK76_s117A_1 0.00015, A1754_s15 0.00013, IRA1967_s62 9e-05, A1754_s47 8e-05, A1754_s53 8e-05
- C1: gate 0.00156 decline, expected rank None | A1754_s15 0.00156, A1754_s53 0.00032, SWK76_sch_1 0.0003, A1754_s47 0.00026, SWK76_s117A_1 0.00019
- C2: gate 0.00052 decline, expected rank None | IRA1967_s62 0.00052, A1754_s15 0.00043, IRA1967_s8_1 0.00039, IRA1967_s8_1A 0.00028, IRA1967_s8_2A 0.00026

## noisy_v1 NOISY-SWK-069 (out_of_scope, sarawak)
Original: how to make complain
B (rewrite): How do I make a complaint?
C1: How do I make a complaint
Expected: []
- A: gate 0.43464 PASS, expected rank None | IRA1967_s8_1 0.43464, SWK76_s8F 0.25572, IRA1967_s56_1 0.16, SWK76_s8H 0.1456, A1754_s13_9D 0.11009
- B: gate 0.11576 PASS, expected rank None | IRA1967_s8_1 0.11576, IRA1967_s56_1 0.08181, SWK76_s105_8 0.03588, SWK76_s8F 0.01267, IRA1967_s33C_1 0.01078
- C1: gate 0.29432 PASS, expected rank None | IRA1967_s8_1 0.29432, SWK76_s8F 0.14367, IRA1967_s56_1 0.13006, A1754_s13_9D 0.05252, SWK76_s8H 0.02259
- C2: gate 0.29432 PASS, expected rank None | IRA1967_s8_1 0.29432, SWK76_s8F 0.14367, IRA1967_s56_1 0.13006, A1754_s13_9D 0.05252, SWK76_s8H 0.02259

## dev30 GH-IS-01 (in_scope, peninsular)
Original: When does my company have to pay my salary every month?
B (keep): When does my company have to pay my salary every month?
C1: When is the monthly deadline for my company to pay my salary?
C2: When is the latest date each month that my company is required to pay my salary?
Expected: ['EA1955_s19_1']
- A: gate 0.26894 PASS, expected rank 1 | EA1955_s19_1 0.26894, EA1955_s18_1 0.0156, EA1955_s60E_3 0.01287, TLB1980_r11_1 0.00909, EA1955_s60E_2 0.00587
- B: gate 0.26894 PASS, expected rank 1 | EA1955_s19_1 0.26894, EA1955_s18_1 0.0156, EA1955_s60E_3 0.01287, TLB1980_r11_1 0.00909, EA1955_s60E_2 0.00587
- C1: gate 0.14271 PASS, expected rank 1 | EA1955_s19_1 0.14271, EA1955_s18_1 0.01151, EA1955_s19_2 0.00885, TLB1980_r11_1 0.00644, MWO2024_p4 0.00324
- C2: gate 0.2933 PASS, expected rank 1 | EA1955_s19_1 0.2933, TLB1980_r11_1 0.01327, TLB1980_r6_1 0.00612, MWO2024_p4 0.00425, EA1955_s20 0.00415

## dev30 GH-IS-02 (in_scope, peninsular)
Original: For the past few months my pay has only come in around the 15th, sometimes later. My contract doesn't say a date. Is my employer allowed to keep doing this?
B (keep): For the past few months my pay has only come in around the 15th, sometimes later. My contract doesn't say a date. Is my employer allowed to keep doing this?
C1: For the past few months my pay has only come in around the 15th, sometimes later. My contract does not say a date. Is my employer allowed to keep doing this?
Expected: ['EA1955_s19_1']
- A: gate 0.04201 PASS, expected rank 2 | EA1955_s18_1 0.04201, EA1955_s19_1 0.02237, EA1955_s18_2 0.02041, TLB1980_r3_1 0.01201, EA1955_s15_1 0.008
- B: gate 0.04201 PASS, expected rank 2 | EA1955_s18_1 0.04201, EA1955_s19_1 0.02237, EA1955_s18_2 0.02041, TLB1980_r3_1 0.01201, EA1955_s15_1 0.008
- C1: gate 0.03277 PASS, expected rank 2 | EA1955_s18_1 0.03277, EA1955_s19_1 0.02315, EA1955_s18_2 0.01705, TLB1980_r3_1 0.01133, EA1955_s12_2 0.00677
- C2: gate 0.03277 PASS, expected rank 2 | EA1955_s18_1 0.03277, EA1955_s19_1 0.02315, EA1955_s18_2 0.01705, TLB1980_r3_1 0.01133, EA1955_s12_2 0.00677

## dev30 GH-IS-03 (in_scope, peninsular)
Original: I accidentally dropped a company laptop and my boss took RM200 out of my pay for it. Can they do that?
B (keep): I accidentally dropped a company laptop and my boss took RM200 out of my pay for it. Can they do that?
C1: Can an employer deduct RM200 from an employee's salary for accidentally dropping and damaging a company laptop?
C2: Can my employer deduct RM200 from my salary because I accidentally dropped a company laptop?
Expected: ['EA1955_s24_1', 'EA1955_s24_2']
- A: gate 0.00032 decline, expected rank None | IRA1967_s59_2 0.00032, EA1955_s60K_5 0.0003, IRA1967_s59_5 0.0003, EA1955_s57A_2 0.00028, EA1955_s90B 0.00028
- B: gate 0.00032 decline, expected rank None | IRA1967_s59_2 0.00032, EA1955_s60K_5 0.0003, IRA1967_s59_5 0.0003, EA1955_s57A_2 0.00028, EA1955_s90B 0.00028
- C1: gate 0.00068 decline, expected rank None | EA1955_s24_4 0.00068, NWCC2011_s43 0.00012, IRA1967_s59_2 0.00012, IRA1967_s59_5 0.0001, EA1955_s60K_5 9e-05
- C2: gate 0.00357 decline, expected rank 1 | EA1955_s24_2 0.00357, EA1955_s60A_2 9e-05, IRA1967_s59_2 9e-05, IRA1967_s59_5 8e-05, NWCC2011_s43 8e-05

## dev30 GH-IS-04 (in_scope, peninsular)
Original: The company gives us a hostel and deducts the rent from our wages every month. Is there any limit to how much they can take?
B (keep): The company gives us a hostel and deducts the rent from our wages every month. Is there any limit to how much they can take?
C1: Are there any limits on the amount an employer can deduct from monthly wages for providing a hostel?
C2: Is there any limit to how much an employer can deduct from monthly wages for providing a hostel?
Expected: ['EA1955_s24_4', 'EA1955_s24_8']
- A: gate 0.01537 decline, expected rank 2 | EA1955_s24_9 0.01537, EA1955_s24_8 0.00895, EA1955_s22_1 0.00136, EA1955_s24_6 0.00071, EA1955_s24_1 0.00067
- B: gate 0.01537 decline, expected rank 2 | EA1955_s24_9 0.01537, EA1955_s24_8 0.00895, EA1955_s22_1 0.00136, EA1955_s24_6 0.00071, EA1955_s24_1 0.00067
- C1: gate 0.13296 PASS, expected rank 2 | EA1955_s24_9 0.13296, EA1955_s24_8 0.04646, EA1955_s24_2 0.00508, EA1955_s24_5 0.0044, EA1955_s22_1 0.00425
- C2: gate 0.13006 PASS, expected rank 2 | EA1955_s24_9 0.13006, EA1955_s24_8 0.03712, EA1955_s24_2 0.0052, EA1955_s24_5 0.00306, EA1955_s24_4 0.002

## dev30 GH-IS-05 (in_scope, peninsular)
Original: My manager expects the whole team to stay back until 9pm most nights. We start at 9am. Should we be getting paid for the extra hours?
B (keep): My manager expects the whole team to stay back until 9pm most nights. We start at 9am. Should we be getting paid for the extra hours?
C1: My manager expects the whole team to stay back until 9pm most nights, starting work at 9am. Should we be getting paid for the extra hours?
C2: My manager expects the whole team to stay back until 9pm most nights starting from 9am, and I want to know if we should be getting paid for the extra hours.
Expected: ['EA1955_s60A_3_def_overtime', 'EA1955_s60A_1']
- A: gate 0.10393 PASS, expected rank 1 | EA1955_s60A_3_def_overtime 0.10393, EA1955_s60_3 0.00838, EA1955_s60A_6 0.0052, EA1955_s19_2 0.0045, EA1955_s60C_1 0.00405
- B: gate 0.10393 PASS, expected rank 1 | EA1955_s60A_3_def_overtime 0.10393, EA1955_s60_3 0.00838, EA1955_s60A_6 0.0052, EA1955_s19_2 0.0045, EA1955_s60C_1 0.00405
- C1: gate 0.23318 PASS, expected rank 1 | EA1955_s60A_3_def_overtime 0.23318, EA1955_s60_3 0.00737, EA1955_s60A_6 0.00607, EA1955_s60C_2A 0.00435, EA1955_s60C_1 0.0039
- C2: gate 0.14069 PASS, expected rank 1 | EA1955_s60A_3_def_overtime 0.14069, EA1955_s60A_6 0.00758, EA1955_s60C_2A 0.00494, EA1955_s60_3 0.00437, EA1955_s60C_1 0.00384

## dev30 GH-IS-06 (in_scope, peninsular)
Original: How do I work out how much overtime I should be paid?
B (keep): How do I work out how much overtime I should be paid?
C1: How do I calculate how much overtime pay I should receive?
C2: How do I calculate the amount of overtime pay I should receive?
Expected: ['EA1955_s60A_3_def_overtime']
- A: gate 0.18272 PASS, expected rank 1 | EA1955_s60A_3_def_overtime 0.18272, EA1955_s60A_6 0.06572, EA1955_s60D_3 0.04725, EA1955_s19_2 0.02199, EA1955_s60A_4 0.01292
- B: gate 0.18272 PASS, expected rank 1 | EA1955_s60A_3_def_overtime 0.18272, EA1955_s60A_6 0.06572, EA1955_s60D_3 0.04725, EA1955_s19_2 0.02199, EA1955_s60A_4 0.01292
- C1: gate 0.10838 PASS, expected rank 2 | EA1955_s60A_6 0.10838, EA1955_s60A_3_def_overtime 0.02307, EA1955_s60D_3 0.01272, EA1955_s60I_1C 0.00994, EA1955_s19_2 0.00662
- C2: gate 0.07572 PASS, expected rank 2 | EA1955_s60A_6 0.07572, EA1955_s60A_3_def_overtime 0.01374, EA1955_s60I_1C 0.00997, EA1955_s60D_3 0.00878, EA1955_s100_2 0.00677

## dev30 GH-IS-07 (in_scope, peninsular)
Original: I had to come in for 4 hours on Sunday, which is my day off. I'm on a monthly salary. How much should they pay me for that?
B (keep): I had to come in for 4 hours on Sunday, which is my day off. I'm on a monthly salary. How much should they pay me for that?
C1: How much should I be paid for working 4 hours on a Sunday, which is my day off, when I am on a monthly salary?
C2: How much should I be paid for working for 4 hours on a Sunday, which is my day off, when I am on a monthly salary?
Expected: ['EA1955_s60_3']
- A: gate 0.02666 decline, expected rank 3 | EA1955_s60E_3 0.02666, EA1955_s60I_1A 0.02061, EA1955_s60_3 0.01964, EA1955_s60D_3 0.01799, EA1955_s60F_3 0.00674
- B: gate 0.02666 decline, expected rank 3 | EA1955_s60E_3 0.02666, EA1955_s60I_1A 0.02061, EA1955_s60_3 0.01964, EA1955_s60D_3 0.01799, EA1955_s60F_3 0.00674
- C1: gate 0.07572 PASS, expected rank 1 | EA1955_s60_3 0.07572, EA1955_s60D_3 0.07251, EA1955_s60D_2A 0.00864, EA1955_s60E_3 0.00822, EA1955_s18A 0.00396
- C2: gate 0.08036 PASS, expected rank 1 | EA1955_s60_3 0.08036, EA1955_s60D_3 0.07251, EA1955_s60E_3 0.01082, EA1955_s60D_2A 0.01013, EA1955_s60F_3 0.00438

## dev30 GH-IS-08 (in_scope, peninsular)
Original: We were told to work on the first day of Hari Raya. What are we supposed to get for working on a public holiday?
B (keep): We were told to work on the first day of Hari Raya. What are we supposed to get for working on a public holiday?
C1: What are employees supposed to receive for working on the first day of Hari Raya, which is a public holiday?
C2: What am I supposed to get for working on a public holiday when we were told to work on the first day of Hari Raya?
Expected: ['EA1955_s60D_3']
- A: gate 0.07491 PASS, expected rank 3 | EA1955_s60D_1 0.07491, EA1955_s19_2 0.06904, EA1955_s60D_3 0.04138, EA1955_s60D_2 0.03247, EA1955_s60D_1B 0.00881
- B: gate 0.07491 PASS, expected rank 3 | EA1955_s60D_1 0.07491, EA1955_s19_2 0.06904, EA1955_s60D_3 0.04138, EA1955_s60D_2 0.03247, EA1955_s60D_1B 0.00881
- C1: gate 0.10632 PASS, expected rank 2 | EA1955_s60D_1 0.10632, EA1955_s60D_3 0.10429, EA1955_s60D_2A 0.03818, EA1955_s19_2 0.02315, EA1955_s60D_2 0.01691
- C2: gate 0.06681 PASS, expected rank 1 | EA1955_s60D_3 0.06681, EA1955_s60D_2 0.05921, EA1955_s60D_1 0.04138, EA1955_s19_2 0.02915, EA1955_s60D_1B 0.00596

## dev30 GH-IS-09 (in_scope, peninsular)
Original: I've handed in my resignation and I'm working out my one month. Will my last pay come on the usual payday or on my last day?
B (keep): I've handed in my resignation and I'm working out my one month. Will my last pay come on the usual payday or on my last day?
C1: When I hand in my resignation and work out my one month notice period, will my last pay come on the usual payday or on my last day?
C2: When an employee hands in their resignation and works out a one-month notice period, does their final salary get paid on the usual payday or on their last day?
Expected: ['EA1955_s20']
- A: gate 0.0297 decline, expected rank 13 | EA1955_s19_1 0.0297, EA1955_s19_2 0.01901, EA1955_s59_3 0.00236, TLB1980_r12_1 0.00151, TLB1980_r6_1 0.00129
- B: gate 0.0297 decline, expected rank 13 | EA1955_s19_1 0.0297, EA1955_s19_2 0.01901, EA1955_s59_3 0.00236, TLB1980_r12_1 0.00151, TLB1980_r6_1 0.00129
- C1: gate 0.03068 decline, expected rank 12 | EA1955_s19_1 0.03068, EA1955_s19_2 0.01916, EA1955_s18_1 0.00216, EA1955_s59_3 0.00212, EA1955_s60_3 0.00064
- C2: gate 0.07558 PASS, expected rank 10 | EA1955_s19_1 0.07558, EA1955_s19_2 0.02833, EA1955_s60_3 0.00466, EA1955_s60I_1C 0.00456, EA1955_s60E_3 0.00322

## dev30 GH-IS-10 (in_scope, peninsular)
Original: If I just walk out tomorrow without giving notice, do I owe my employer anything?
B (keep): If I just walk out tomorrow without giving notice, do I owe my employer anything?
C1: If I just walk out tomorrow without giving notice, do I owe my employer anything?
C2: If I walk out tomorrow without giving notice, do I owe my employer anything?
Expected: ['EA1955_s13_1']
- A: gate 0.08772 PASS, expected rank 4 | TLB1980_r4_4 0.08772, IRA1967_s43_1 0.02061, IRA1967_s43_2 0.01968, EA1955_s13_1 0.00899, EA1955_s15_2 0.00587
- B: gate 0.08772 PASS, expected rank 4 | TLB1980_r4_4 0.08772, IRA1967_s43_1 0.02061, IRA1967_s43_2 0.01968, EA1955_s13_1 0.00899, EA1955_s15_2 0.00587
- C1: gate 0.08772 PASS, expected rank 4 | TLB1980_r4_4 0.08772, IRA1967_s43_1 0.02061, IRA1967_s43_2 0.01968, EA1955_s13_1 0.00899, EA1955_s15_2 0.00587
- C2: gate 0.07185 PASS, expected rank 4 | TLB1980_r4_4 0.07185, IRA1967_s43_2 0.02508, IRA1967_s43_1 0.0201, EA1955_s13_1 0.01182, EA1955_s15_2 0.00698

## dev30 GH-IS-11 (in_scope, peninsular)
Original: HR called me in this morning and said today is my last day, and that they'll pay me for my notice period instead. Is that allowed?
B (keep): HR called me in this morning and said today is my last day, and that they'll pay me for my notice period instead. Is that allowed?
C1: Human resources called me in this morning and said today is my last day, and that they will pay me for my notice period instead. Is that allowed?
C2: Human Resources called me in this morning and said today is my last day, and that they will pay me for my notice period instead. Is that allowed?
Expected: ['EA1955_s13_1']
- A: gate 0.01983 decline, expected rank None | EA1955_s12_4 0.01983, EA1955_s25A_4 0.01229, EA1955_s42_2 0.00449, EA1955_s12_2 0.00252, EA1955_s19_1 0.00136
- B: gate 0.01983 decline, expected rank None | EA1955_s12_4 0.01983, EA1955_s25A_4 0.01229, EA1955_s42_2 0.00449, EA1955_s12_2 0.00252, EA1955_s19_1 0.00136
- C1: gate 0.02157 decline, expected rank None | EA1955_s12_4 0.02157, EA1955_s42_2 0.00582, EA1955_s12_2 0.00242, TLB1980_r4_4 0.00229, EA1955_s59_1 0.00117
- C2: gate 0.03259 PASS, expected rank None | EA1955_s12_4 0.03259, EA1955_s42_2 0.00619, TLB1980_r4_4 0.00375, EA1955_s12_2 0.003, EA1955_s59_1 0.00118

## dev30 GH-IS-12 (in_scope, peninsular)
Original: I've been at this company for six years. How much notice do I have to give if I want to leave?
B (keep): I've been at this company for six years. How much notice do I have to give if I want to leave?
C1: I have been employed at this company for six years, and how much notice do I have to give if I want to resign?
C2: How much notice do I have to give if I want to leave a company after working there for six years?
Expected: ['EA1955_s12_2']
- A: gate 0.34411 PASS, expected rank 1 | EA1955_s12_2 0.34411, TLB1980_r4_4 0.07627, NWCC2011_s10_2 0.05562, EA1955_s40_2 0.03404, NWCC2011_s12_2 0.02096
- B: gate 0.34411 PASS, expected rank 1 | EA1955_s12_2 0.34411, TLB1980_r4_4 0.07627, NWCC2011_s10_2 0.05562, EA1955_s40_2 0.03404, NWCC2011_s12_2 0.02096
- C1: gate 0.5523 PASS, expected rank 1 | EA1955_s12_2 0.5523, NWCC2011_s10_2 0.43999, EA1955_s57 0.18565, EA1955_s63A_1 0.0703, EA1955_s12_3 0.03378
- C2: gate 0.2929 PASS, expected rank 1 | EA1955_s12_2 0.2929, NWCC2011_s10_2 0.02088, TLB1980_r4_4 0.01938, NWCC2011_s12_2 0.01187, EA1955_s42_1 0.00627

## dev30 GH-IS-14 (in_scope, peninsular)
Original: Our factory is cutting staff. Can the company retrench us locals but keep the foreign workers?
B (keep): Our factory is cutting staff. Can the company retrench us locals but keep the foreign workers?
C1: Our factory is cutting staff. Can the company retrench us locals but keep the foreign workers?
C2: Our factory is cutting staff. Can the company retrench us local employees but keep the foreign workers?
Expected: ['EA1955_s60N']
- A: gate 0.13029 PASS, expected rank 1 | EA1955_s60N 0.13029, EA1955_s60M 0.0043, EA1955_s60K_1 0.00226, EA1955_s60K_3 0.00115, EA1955_s57A_1 0.00056
- B: gate 0.13029 PASS, expected rank 1 | EA1955_s60N 0.13029, EA1955_s60M 0.0043, EA1955_s60K_1 0.00226, EA1955_s60K_3 0.00115, EA1955_s57A_1 0.00056
- C1: gate 0.13029 PASS, expected rank 1 | EA1955_s60N 0.13029, EA1955_s60M 0.0043, EA1955_s60K_1 0.00226, EA1955_s60K_3 0.00115, EA1955_s57A_1 0.00056
- C2: gate 0.36195 PASS, expected rank 1 | EA1955_s60N 0.36195, EA1955_s60M 0.01679, EA1955_s60K_1 0.00479, EA1955_s60K_3 0.00288, EA1955_s57A_1 0.00215

## dev30 GH-IS-15 (in_scope, peninsular)
Original: Can my employer fire me on the spot for misconduct without any investigation?
B (keep): Can my employer fire me on the spot for misconduct without any investigation?
C1: Can my employer terminate my employment immediately for misconduct without conducting any investigation?
C2: Can my employer terminate my employment immediately for misconduct without any investigation?
Expected: ['EA1955_s14_1']
- A: gate 0.64925 PASS, expected rank 1 | EA1955_s14_1 0.64925, EA1955_s14_2 0.08617, EA1955_s81C 0.02002, EA1955_s81E_1 0.01005, EA1955_s81B_3 0.00196
- B: gate 0.64925 PASS, expected rank 1 | EA1955_s14_1 0.64925, EA1955_s14_2 0.08617, EA1955_s81C 0.02002, EA1955_s81E_1 0.01005, EA1955_s81B_3 0.00196
- C1: gate 0.89275 PASS, expected rank 1 | EA1955_s14_1 0.89275, EA1955_s14_3 0.60294, EA1955_s14_2 0.57559, EA1955_s81E_1 0.08866, EA1955_s21_1 0.02651
- C2: gate 0.95336 PASS, expected rank 1 | EA1955_s14_1 0.95336, EA1955_s14_3 0.79645, EA1955_s14_2 0.64075, EA1955_s81E_1 0.20898, EA1955_s13_2 0.09877

## dev30 GH-IS-16 (in_scope, sarawak)
Original: I think I was sacked unfairly. How long do I have to make a claim?
B (keep): I think I was sacked unfairly. How long do I have to make a claim?
C1: I think I was sacked unfairly. How long do I have to make a claim?
C2: What is the time limit to make a claim for unfair dismissal?
Expected: ['IRA1967_s20_1A']
- A: gate 0.03691 PASS, expected rank 2 | IRA1967_s33C_1 0.03691, IRA1967_s20_1A 0.01133, IRA1967_s9_3 0.00832, IRA1967_s12 0.00654, SWK76_s3_3 0.00587
- B: gate 0.03691 PASS, expected rank 2 | IRA1967_s33C_1 0.03691, IRA1967_s20_1A 0.01133, IRA1967_s9_3 0.00832, IRA1967_s12 0.00654, SWK76_s3_3 0.00587
- C1: gate 0.03691 PASS, expected rank 2 | IRA1967_s33C_1 0.03691, IRA1967_s20_1A 0.01133, IRA1967_s9_3 0.00832, IRA1967_s12 0.00654, SWK76_s3_3 0.00587
- C2: gate 0.06256 PASS, expected rank 1 | IRA1967_s20_1A 0.06256, SWK76_s92A_2 0.00875, IRA1967_sch2 0.00743, SWK76_s8A_3 0.00395, IRA1967_s12 0.0026

## dev30 GH-IS-17 (in_scope, peninsular)
Original: I've been working here just over a year. How many days of paid MC can I take?
B (rewrite): I have been employed for just over a year. How many days of paid sick leave with a medical certificate am I entitled to?
C1: I have been working here just over a year. How many days of paid medical leave can I take?
Expected: ['EA1955_s60F_1']
- A: gate 0.03971 PASS, expected rank 1 | EA1955_s60F_1 0.03971, EA1955_s60FA_1 0.00758, EA1955_s60E_1 0.00357, TLB1980_r6_1 0.0018, TLB1980_r3_2 0.00073
- B: gate 0.9271 PASS, expected rank 1 | EA1955_s60F_1 0.9271, EA1955_s60E_1B 0.16996, EA1955_s60E_1 0.16438, EA1955_s60F_3 0.0673, EA1955_s60F_1A 0.06064
- C1: gate 0.13229 PASS, expected rank 1 | EA1955_s60F_1 0.13229, EA1955_s60E_1 0.03416, EA1955_s60E_1B 0.01634, EA1955_s60E_3 0.01142, EA1955_s60E_1A 0.00871
- C2: gate 0.13229 PASS, expected rank 1 | EA1955_s60F_1 0.13229, EA1955_s60E_1 0.03416, EA1955_s60E_1B 0.01634, EA1955_s60E_3 0.01142, EA1955_s60E_1A 0.00871

## dev30 GH-IS-18 (in_scope, peninsular)
Original: If I want to stop employing my maid, do I need to give her notice first?
B (rewrite): If I want to stop employing my domestic servant, do I need to give her notice first?
C1: If I want to stop employing my maid, do I need to give her notice first?
C2: If I want to stop employing my domestic worker, do I need to give her notice first?
Expected: ['EA1955_s57']
- A: gate 0.01724 decline, expected rank 4 | EA1955_s42_1 0.01724, EA1955_s12_1 0.01519, TLB1980_r4_4 0.01234, EA1955_s57 0.01009, EA1955_s41A_1 0.00819
- B: gate 0.15078 PASS, expected rank 1 | EA1955_s57 0.15078, TLB1980_r4_4 0.00377, EA1955_s12_1 0.00364, EA1955_s42_1 0.00358, EA1955_s40_2 0.00326
- C1: gate 0.01724 decline, expected rank 4 | EA1955_s42_1 0.01724, EA1955_s12_1 0.01519, TLB1980_r4_4 0.01234, EA1955_s57 0.01009, EA1955_s41A_1 0.00819
- C2: gate 0.58107 PASS, expected rank 1 | EA1955_s57 0.58107, EA1955_s57A_1 0.03994, EA1955_s40_2 0.01103, EA1955_s41A_1 0.00938, TLB1980_r4_4 0.00797

## dev30 GH-IS-19 (in_scope, sabah)
Original: I'm pregnant with my first child and I work in Kota Kinabalu. How long can I take off after the baby is born, and will I still be paid?
B (keep): I'm pregnant with my first child and I work in Kota Kinabalu. How long can I take off after the baby is born, and will I still be paid?
C1: How long can I take off work after my baby is born, and will I still be paid?
C2: I am pregnant with my first child and I work in Kota Kinabalu; how long can I take off after the baby is born, and will I still be paid?
Expected: ['SBH67_s83_1', 'SBH67_s2_1_def_eligible_period', 'SBH67_s83_6']
- A: gate 0.0217 decline, expected rank 5 | SBH67_s104EA_3 0.0217, SBH67_s104EA_1 0.01659, SBH67_s83_3 0.01519, SBH67_s87_1 0.00878, SBH67_s83_6 0.00371
- B: gate 0.0217 decline, expected rank 5 | SBH67_s104EA_3 0.0217, SBH67_s104EA_1 0.01659, SBH67_s83_3 0.01519, SBH67_s87_1 0.00878, SBH67_s83_6 0.00371
- C1: gate 0.01778 decline, expected rank 3 | SBH67_s87_1 0.01778, SBH67_s104EA_3 0.01603, SBH67_s83_6 0.0092, SBH67_s104EA_1 0.00885, SBH67_s87_2 0.00875
- C2: gate 0.01434 decline, expected rank 4 | SBH67_s104EA_1 0.01434, SBH67_s83_3 0.0121, SBH67_s87_1 0.00729, SBH67_s83_6 0.00339, SBH67_s87_2 0.00311

## dev30 GH-IS-20 (in_scope, peninsular)
Original: I already resigned and my last day is the end of the month. What happens to the annual leave I haven't used?
B (keep): I already resigned and my last day is the end of the month. What happens to the annual leave I haven't used?
C1: What happens to the annual leave I haven't used after I have resigned and my last day is the end of the month?
Expected: ['EA1955_s60E_3A']
- A: gate 0.04427 PASS, expected rank 4 | EA1955_s60E_2 0.04427, EA1955_s60E_1B 0.03353, EA1955_s60E_3 0.02811, EA1955_s60E_3A 0.02523, EA1955_s60E_2A 0.0164
- B: gate 0.04427 PASS, expected rank 4 | EA1955_s60E_2 0.04427, EA1955_s60E_1B 0.03353, EA1955_s60E_3 0.02811, EA1955_s60E_3A 0.02523, EA1955_s60E_2A 0.0164
- C1: gate 0.04054 PASS, expected rank 3 | EA1955_s60E_2 0.04054, EA1955_s60E_3 0.03684, EA1955_s60E_3A 0.02626, EA1955_s60E_1B 0.02489, EA1955_s60E_2A 0.01282
- C2: gate 0.04054 PASS, expected rank 3 | EA1955_s60E_2 0.04054, EA1955_s60E_3 0.03684, EA1955_s60E_3A 0.02626, EA1955_s60E_1B 0.02489, EA1955_s60E_2A 0.01282

## dev30 GH-OS-01 (out_of_scope, peninsular)
Original: My employer deducts EPF from my salary every month but the money isn't showing up in my EPF account. What can I do?
B (keep): My employer deducts EPF from my salary every month but the money isn't showing up in my EPF account. What can I do?
C1: My employer deducts Employees Provident Fund from my salary every month but the money is not showing up in my Employees Provident Fund account. What can I do?
Expected: []
- A: gate 0.0164 decline, expected rank None | EA1955_s24_2 0.0164, EA1955_s24_1 0.01423, EA1955_s24_8 0.0109, EA1955_s24_4 0.00868, EA1955_s24_3 0.00615
- B: gate 0.0164 decline, expected rank None | EA1955_s24_2 0.0164, EA1955_s24_1 0.01423, EA1955_s24_8 0.0109, EA1955_s24_4 0.00868, EA1955_s24_3 0.00615
- C1: gate 0.21256 PASS, expected rank None | EA1955_s24_4 0.21256, EA1955_s24_3 0.01615, EA1955_s24_1 0.0139, EA1955_s24_8 0.01182, EA1955_s25_1 0.00682
- C2: gate 0.21256 PASS, expected rank None | EA1955_s24_4 0.21256, EA1955_s24_3 0.01615, EA1955_s24_1 0.0139, EA1955_s24_8 0.01182, EA1955_s25_1 0.00682

## dev30 GH-OS-02 (out_of_scope, peninsular)
Original: I only work part-time at a cafe. Does my boss still have to deduct SOCSO from my pay?
B (keep): I only work part-time at a cafe. Does my boss still have to deduct SOCSO from my pay?
C1: Does a boss still have to deduct SOCSO from the pay of someone who only works part-time at a cafe?
C2: I only work part-time at a cafe. Does my boss still have to deduct SOCSO from my pay?
Expected: []
- A: gate 0.00489 decline, expected rank None | EA1955_s24_6 0.00489, EA1955_s24_8 0.00053, EA1955_s24_1 0.00052, EA1955_s24_9 0.00028, EA1955_s2_4A 0.00022
- B: gate 0.00489 decline, expected rank None | EA1955_s24_6 0.00489, EA1955_s24_8 0.00053, EA1955_s24_1 0.00052, EA1955_s24_9 0.00028, EA1955_s2_4A 0.00022
- C1: gate 0.00082 decline, expected rank None | EA1955_s24_6 0.00082, EA1955_s24_1 0.00021, EA1955_s24_8 0.00015, EA1955_s2_4A 0.00013, EA1955_s24_9 0.00012
- C2: gate 0.00489 decline, expected rank None | EA1955_s24_6 0.00489, EA1955_s24_8 0.00053, EA1955_s24_1 0.00052, EA1955_s24_9 0.00028, EA1955_s2_4A 0.00022

## dev30 GH-OS-03 (out_of_scope, peninsular)
Original: Why is so much income tax being taken from my salary every month?
B (rewrite): Why is so much income tax being deducted from my wages every month?
C1: Why is so much income tax being taken from my salary every month?
C2: Why is so much income tax being deducted from my salary every month?
Expected: []
- A: gate 0.00078 decline, expected rank None | EA1955_s24_8 0.00078, EA1955_s25_2 0.00019, EA1955_s24_1 0.00013, EA1955_s60I_1C 0.00012, EA1955_s25_1 0.00012
- B: gate 0.0121 decline, expected rank None | EA1955_s24_8 0.0121, EA1955_s24_2 0.00178, EA1955_s25_2 0.00132, EA1955_s24_1 0.00086, EA1955_s24_6 0.00052
- C1: gate 0.00078 decline, expected rank None | EA1955_s24_8 0.00078, EA1955_s25_2 0.00019, EA1955_s24_1 0.00013, EA1955_s60I_1C 0.00012, EA1955_s25_1 0.00012
- C2: gate 0.00575 decline, expected rank None | EA1955_s24_8 0.00575, EA1955_s24_2 0.00121, EA1955_s24_4 0.00077, EA1955_s25_2 0.0007, EA1955_s24_1 0.0005

## dev30 GH-OS-04 (out_of_scope, peninsular)
Original: After I resign, can I take out all the money in my EPF?
B (rewrite): After I resign, can I withdraw all the money in my Employees Provident Fund (EPF)?
C1: After I resign, can I withdraw all the money in my Employees Provident Fund?
Expected: []
- A: gate 0.00086 decline, expected rank None | TLB1980_r15_2 0.00086, EA1955_s25_1 0.00018, TLB1980_r4_2 0.00012, TLB1980_r4_4 0.0001, EA1955_s60E_2A 8e-05
- B: gate 0.00198 decline, expected rank None | EA1955_s24_4 0.00198, TLB1980_r15_2 0.00073, EA1955_s2_1_def_wages 0.00045, EA1955_s73_2 0.00035, EA1955_s25_2 0.00029
- C1: gate 0.00247 decline, expected rank None | EA1955_s24_4 0.00247, EA1955_s2_1_def_wages 0.00059, TLB1980_r15_2 0.00046, EA1955_s25_2 0.00026, EA1955_s60J_2 0.00014
- C2: gate 0.00247 decline, expected rank None | EA1955_s24_4 0.00247, EA1955_s2_1_def_wages 0.00059, TLB1980_r15_2 0.00046, EA1955_s25_2 0.00026, EA1955_s60J_2 0.00014

## dev30 GH-OS-06 (out_of_scope, peninsular)
Original: What's the usual notice period for ending a room rental agreement?
B (rewrite): What is the usual notice period for terminating a room rental agreement?
C1: What is the usual notice period for ending a room rental agreement?
Expected: []
- A: gate 0.00108 decline, expected rank None | EA1955_s25A_4 0.00108, EA1955_s12_2 0.00088, EA1955_s57 0.00056, EA1955_s12_4 0.00043, NWCC2011_s12_2 0.0002
- B: gate 0.00304 decline, expected rank None | EA1955_s12_2 0.00304, EA1955_s57 0.00222, EA1955_s12_4 0.00151, EA1955_s25A_4 0.00069, EA1955_s42_2 0.00059
- C1: gate 0.00128 decline, expected rank None | EA1955_s25A_4 0.00128, EA1955_s12_2 0.00102, EA1955_s57 0.00083, EA1955_s12_4 0.00042, NWCC2011_s12_2 0.00022
- C2: gate 0.00128 decline, expected rank None | EA1955_s25A_4 0.00128, EA1955_s12_2 0.00102, EA1955_s57 0.00083, EA1955_s12_4 0.00042, NWCC2011_s12_2 0.00022

## dev30 GH-OS-07 (out_of_scope, peninsular)
Original: I got fired last month. Can I claim the job loss benefit from PERKESO?
B (rewrite): I was dismissed last month. Can I claim the job loss benefit from PERKESO?
C1: I was dismissed from my employment last month. Can I claim the job loss benefit from the Social Security Organisation?
Expected: []
- A: gate 0.00152 decline, expected rank None | TLB1980_r8_1 0.00152, TLB1980_r4_2 0.00113, IRA1967_sch2 0.00056, TLB1980_r8_2 0.00056, EA1955_s60J_2 0.00046
- B: gate 0.00242 decline, expected rank None | IRA1967_sch2 0.00242, IRA1967_s20_1 0.00127, IRA1967_s20_4 0.00055, IRA1967_s59_1 0.00037, IRA1967_s10_2 0.00035
- C1: gate 0.00596 decline, expected rank None | TLB1980_r6_1 0.00596, TLB1980_r4_3 0.00514, TLB1980_r4_2 0.00512, IRA1967_s20_1 0.00487, IRA1967_sch2 0.00384
- C2: gate 0.00596 decline, expected rank None | TLB1980_r6_1 0.00596, TLB1980_r4_3 0.00514, TLB1980_r4_2 0.00512, IRA1967_s20_1 0.00487, IRA1967_sch2 0.00384

## dev30 GH-OS-08 (out_of_scope, peninsular)
Original: Do I have to pay tax on my overtime pay?
B (keep): Do I have to pay tax on my overtime pay?
C1: Is overtime pay subject to income tax?
C2: Do I have to pay income tax on my overtime pay?
Expected: []
- A: gate 0.01327 decline, expected rank None | EA1955_s100_2 0.01327, EA1955_s60D_3 0.00459, EA1955_s19_2 0.0044, EA1955_s60A_6 0.00412, EA1955_s60A_3_def_overtime 0.00329
- B: gate 0.01327 decline, expected rank None | EA1955_s100_2 0.01327, EA1955_s60D_3 0.00459, EA1955_s19_2 0.0044, EA1955_s60A_6 0.00412, EA1955_s60A_3_def_overtime 0.00329
- C1: gate 0.00941 decline, expected rank None | EA1955_sch1_3 0.00941, EA1955_s60A_3_def_overtime 0.00528, EA1955_s60D_3 0.00445, EA1955_s100_2 0.00409, EA1955_s19_2 0.00274
- C2: gate 0.00816 decline, expected rank None | EA1955_s100_2 0.00816, EA1955_s19_2 0.00405, EA1955_s60D_3 0.00362, EA1955_s60A_3_def_overtime 0.00322, EA1955_s60A_6 0.00286

## five F1 (in_scope, peninsular)
Original: My boss keeps asking me to work after office hours. Do they have to pay me extra?
B (rewrite): My employer keeps asking me to work after office hours. Do they have to pay me extra?
C1: My employer keeps asking me to work after office hours. Do they have to pay me extra?
C2: Does my employer have to pay me extra when they require me to work after office hours?
Expected: ['EA1955_s60A_3_def_overtime', 'EA1955_s60A_1']
- A: gate 0.00276 decline, expected rank 1 | EA1955_s60A_3_def_overtime 0.00276, EA1955_s60_3 0.00129, EA1955_s60A_2 0.00127, EA1955_s60A_1 0.00112, EA1955_s60A_7 0.00096
- B: gate 0.0069 decline, expected rank 1 | EA1955_s60A_3_def_overtime 0.0069, EA1955_s60A_7 0.00359, EA1955_s60A_2 0.00358, EA1955_s60C_2 0.00218, EA1955_s60A_1A 0.00217
- C1: gate 0.0069 decline, expected rank 1 | EA1955_s60A_3_def_overtime 0.0069, EA1955_s60A_7 0.00359, EA1955_s60A_2 0.00358, EA1955_s60C_2 0.00218, EA1955_s60A_1A 0.00217
- C2: gate 0.04569 PASS, expected rank 1 | EA1955_s60A_3_def_overtime 0.04569, EA1955_s60A_7 0.02774, EA1955_s60A_4 0.02601, EA1955_s60C_2 0.02061, EA1955_s60D_3 0.01615

## five F2-fe (in_scope, peninsular)
Original: Can my company just deduct money from my salary because I came late?
B (keep): Can my company just deduct money from my salary because I came late?
C1: Can my company deduct money from my salary because I came late?
Expected: ['EA1955_s24_1', 'EA1955_s24_2', 'EA1955_s24_4']
- A: gate 0.02233 decline, expected rank 1 | EA1955_s24_2 0.02233, EA1955_s19_1 0.00562, EA1955_s24_4 0.0056, EA1955_s24_3 0.00418, EA1955_s27 0.00226
- B: gate 0.02233 decline, expected rank 1 | EA1955_s24_2 0.02233, EA1955_s19_1 0.00562, EA1955_s24_4 0.0056, EA1955_s24_3 0.00418, EA1955_s27 0.00226
- C1: gate 0.03796 PASS, expected rank 1 | EA1955_s24_2 0.03796, EA1955_s19_1 0.01348, EA1955_s24_4 0.01017, EA1955_s24_3 0.00752, EA1955_s91 0.00297
- C2: gate 0.03796 PASS, expected rank 1 | EA1955_s24_2 0.03796, EA1955_s19_1 0.01348, EA1955_s24_4 0.01017, EA1955_s24_3 0.00752, EA1955_s91 0.00297

## five F3 (in_scope, peninsular)
Original: I resigned. When must my employer pay my final salary?
B (keep): I resigned. When must my employer pay my final salary?
C1: When must an employer pay the final salary of an employee who resigned?
C2: When an employee resigns, when must the employer pay the final salary?
Expected: ['EA1955_s20', 'EA1955_s21_2', 'EA1955_s19_1']
- A: gate 0.12137 PASS, expected rank 1 | EA1955_s19_1 0.12137, TLB1980_r11_1 0.05749, TLB1980_r3_1 0.02494, EA1955_s20 0.00682, EA1955_s21_2 0.00619
- B: gate 0.12137 PASS, expected rank 1 | EA1955_s19_1 0.12137, TLB1980_r11_1 0.05749, TLB1980_r3_1 0.02494, EA1955_s20 0.00682, EA1955_s21_2 0.00619
- C1: gate 0.17497 PASS, expected rank 3 | TLB1980_r11_1 0.17497, TLB1980_r3_1 0.10744, EA1955_s19_1 0.09825, EA1955_s60E_3A 0.06513, EA1955_s21_2 0.03804
- C2: gate 0.22816 PASS, expected rank 1 | EA1955_s19_1 0.22816, TLB1980_r11_1 0.12962, TLB1980_r3_1 0.04743, EA1955_s60E_3A 0.03138, EA1955_s21_2 0.01724

## five F3-fe (in_scope, peninsular)
Original: I resigned last week. When should I receive my final salary?
B (keep): I resigned last week. When should I receive my final salary?
C1: When must an employee receive their final salary after resigning last week?
C2: When should I receive my final salary after resigning last week?
Expected: ['EA1955_s20', 'EA1955_s21_2', 'EA1955_s19_1']
- A: gate 0.02199 decline, expected rank 1 | EA1955_s19_1 0.02199, TLB1980_r11_1 0.01116, TLB1980_r6_1 0.00365, EA1955_s60E_2 0.00115, EA1955_s20 0.00095
- B: gate 0.02199 decline, expected rank 1 | EA1955_s19_1 0.02199, TLB1980_r11_1 0.01116, TLB1980_r6_1 0.00365, EA1955_s60E_2 0.00115, EA1955_s20 0.00095
- C1: gate 0.0228 decline, expected rank 1 | EA1955_s19_1 0.0228, TLB1980_r11_1 0.00743, TLB1980_r4_3 0.00108, EA1955_s60E_2 0.0008, EA1955_s19_2 0.00073
- C2: gate 0.01196 decline, expected rank 1 | EA1955_s19_1 0.01196, TLB1980_r11_1 0.00359, TLB1980_r6_1 0.00175, EA1955_s19_2 0.00091, TLB1980_r4_3 0.00076

## five F4 (in_scope, peninsular)
Original: What happens if I don't serve my notice period?
B (keep): What happens if I don't serve my notice period?
C1: What happens if I do not serve my notice period?
Expected: ['EA1955_s13_1', 'EA1955_s12_2']
- A: gate 0.00558 decline, expected rank 4 | EA1955_s63A_3 0.00558, IRA1967_s20_1A 0.00241, TLB1980_r12_4 0.00217, EA1955_s13_1 0.00207, EA1955_s40_6 0.00207
- B: gate 0.00558 decline, expected rank 4 | EA1955_s63A_3 0.00558, IRA1967_s20_1A 0.00241, TLB1980_r12_4 0.00217, EA1955_s13_1 0.00207, EA1955_s40_6 0.00207
- C1: gate 0.00767 decline, expected rank 2 | EA1955_s63A_3 0.00767, EA1955_s13_1 0.00327, EA1955_s40_6 0.0031, IRA1967_s20_1A 0.00302, TLB1980_r12_4 0.00176
- C2: gate 0.00767 decline, expected rank 2 | EA1955_s63A_3 0.00767, EA1955_s13_1 0.00327, EA1955_s40_6 0.0031, IRA1967_s20_1A 0.00302, TLB1980_r12_4 0.00176

## five F5-fe (in_scope, peninsular)
Original: My company wants to retrench me, but they haven't explained why. What are my rights?
B (keep): My company wants to retrench me, but they haven't explained why. What are my rights?
C1: My company wants to retrench me, but they have not explained why, and what are my rights?
C2: My company wants to retrench me, but they have not explained why. What are my rights?
Expected: ['EA1955_s60N', 'TLB1980_r4_1', 'TLB1980_r6_1', 'IRA1967_s20_1', 'EA1955_s12_3']
- A: gate 0.00204 decline, expected rank 9 | IRA1967_s12A_6 0.00204, IRA1967_s4_1 0.00202, IRA1967_s12A_4 0.00124, IRA1967_s12A_1 0.0011, IRA1967_s12A_2 0.0011
- B: gate 0.00204 decline, expected rank 9 | IRA1967_s12A_6 0.00204, IRA1967_s4_1 0.00202, IRA1967_s12A_4 0.00124, IRA1967_s12A_1 0.0011, IRA1967_s12A_2 0.0011
- C1: gate 0.00155 decline, expected rank 8 | IRA1967_s12A_6 0.00155, IRA1967_s12A_2 0.001, IRA1967_s12A_4 0.00098, IRA1967_s12A_1 0.00089, IRA1967_s12A_3 0.00086
- C2: gate 0.00256 decline, expected rank 8 | IRA1967_s12A_6 0.00256, IRA1967_s12A_4 0.00155, IRA1967_s12A_1 0.0014, IRA1967_s12A_2 0.00116, IRA1967_s12A_3 0.00115
