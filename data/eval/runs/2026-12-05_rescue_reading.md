# Reading: answers that exist only because of B or C (A declines)


## fresh FR-07 (in_scope, region peninsular) gate score 0.024516335827191236
Q: As title above, my company actually rejected my Medical Cert (MC). Is this acceptable or is it against the law? they actually returned the MC to me and said that the company is not going to accept it as THE COMPANY IS BASED IN KLANG VALLEY but the MC IS FROM JOHOR.
Understood: My employer rejected my medical certificate and returned it to me, saying it will not accept it because the company is based in the Klang Valley but the medical certificate is from Johor. Is this acceptable or is it against the law?
Expected: ['EA1955_s60F_1', 'EA1955_s60F_2']
Reference: Paid sick leave requires examination by the employer's appointed doctor or, where that doctor cannot be reached within a reasonable time or distance, by any registered medical practitioner or medical officer (EA s.60F(1)(b)); leave certified that way cannot be treated as absence without leave (s.60F(2)). Nothing restricts the certificate to the employer's state.
Top 5: ['EA1955_sch2', 'IRA1967_s51D_8', 'EA1955_s60K_5', 'EA1955_s57A_2', 'EA1955_s78_5']

### run 1: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None

### run 2: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None


## fresh FR-09 (in_scope, region peninsular) gate score 0.008445626941126032
Q: I just got my redundant letter by my company. I have worked here for more than 5 years. The letter does state any compensation but it does says ''details of the payment due will be provided within a week''. What does they meant by details of the payment due?
Understood: I have just received a redundancy letter from my employer. I have worked here for more than 5 years. The letter does not state any compensation but it does say "details of the payment due will be provided within a week". What does "details of the payment due" mean?
Expected: ['TLB1980_r6_1', 'TLB1980_r12_1']
Reference: With 5 or more years of service, termination benefits are at least 20 days' wages per year of service (TLB reg. 6(1)(c)); on paying them the employer must give a written statement of how the amount was calculated (reg. 12(1)).
Top 5: ['TLB1980_r6_1', 'TLB1980_r2_def_termination_or_lay_off_benefits_payment', 'TLB1980_r12_1', 'EA1955_s12_2', 'EA1955_s60E_1']

### run 1: B decline | C pass (rescue SUFFICIENT naming TLB1980_r12_1)
status answered, cited ['TLB1980_r6_1', 'TLB1980_r2_def_termination_or_lay_off_benefits_payment', 'TLB1980_r12_1']

It should mean the **termination or lay-off benefits payment** — the sum your employer has to pay you when your employment ends [1][2]. Because you have been employed for more than five years, the law fixes a minimum amount for you, and your employer must give you a written statement showing the amount and how it was calculated [1][3].

## The minimum amount you are owed
- **Twenty days' wages for every year of employment** under a continuous contract of service, plus pro-rata for any incomplete year, calculated to the nearest month [1].
- The regulations say the payment **"shall not be less than"** this figure, so it is a floor and not a ceiling [1].

## What the written details must contain
- When your employer makes the payment, it must at the same time give you a **written statement stating the amount of the payment and the manner in which it has been calculated** [3].
- That duty applies where the payment is not made in pursuance of a decision of the Director General [3].
- GetRight did not find a provision on whether other sums you may be owed (such as pay in lieu of notice) form part of the same statement.

### run 2: B decline | C pass (rescue SUFFICIENT naming TLB1980_r12_1)
status answered, cited ['TLB1980_r2_def_termination_or_lay_off_benefits_payment', 'TLB1980_r12_1', 'TLB1980_r6_1']

"Details of the payment due" most likely means your **termination or lay-off benefits payment** — the sum your employer pays you because your employment is ending — together with the written statement your employer must give you showing the amount and how it was worked out [1][2].

## What your employer must give you

- The payment is defined as the amount payable by an employer to an employee under the relevant provision [1].
- When the employer makes the payment, it must at the same time give you a **written statement** stating the amount of the payment and the manner in which it was calculated [2].
- So the "details" you are promised should be that written statement, not just a verbal figure [2].

## How much it should be, given your length of service

| How long you have been employed | Minimum payment for each year of employment |
|---|---|
| Less than 2 years | **10 days' wages** [3] |
| 2 years or more but less than 5 years | **15 days' wages** [3] |
| 5 years or more | **20 days' wages** [3] |

- For the 5-years-or-more band, an incomplete year is counted **pro-rata, calculated to the nearest month** [3].
- The figure is a minimum ("not less than"), so a contract giving more is not displaced [3].

GetRight did not find a provision on the conditions that must be satisfied before the payment becomes payable, or on when it must be paid — the provision referred to in [1] is not among the sources given.


## fresh FR-10 (in_scope, region peninsular) gate score 0.013532148655407106
Q: I was given a termination letter but with no severance pay mentioned, few days ago I had a meeting with my employer and all he said was "Tak mampu" Anyone ever go through JTK? What is the likelihood outcome of my case?
Understood: I was given a termination letter but no severance pay was mentioned. A few days ago I had a meeting with my employer and all he said was "Tak mampu". Has anyone been through a Labour Department (JTK) claim? What is the likely outcome of my case?
Expected: ['TLB1980_r3_1', 'TLB1980_r11_1', 'EA1955_s69_1']
Reference: An employer is liable to pay termination benefits to an employee with at least 12 months' continuous service (TLB reg. 3(1)), not later than seven days after termination (reg. 11(1)); the Director General can inquire into and decide a claim for payments due (EA s.69). Inability to pay is not an exception in the Regulations.
Top 5: ['TLB1980_r4_3', 'TLB1980_r12_1', 'TLB1980_r4_2', 'TLB1980_r4_4', 'TLB1980_r8_1']

### run 1: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None

### run 2: B pass | C decline (rescue INSUFFICIENT naming None)
status answered, cited ['TLB1980_r4_3', 'TLB1980_r4_2', 'TLB1980_r4_4', 'TLB1980_r12_1']

The sources do not give a likely outcome for a Labour Department (JTK) claim, and GetRight did not find a provision on that process or on what effect an employer saying it cannot afford to pay has. They do set out when you are **not** entitled to termination benefits and what your employer must give you if it makes a payment [1][2][3][4].

## When termination benefits are not payable
- You are not entitled if, **not less than seven days before** the termination date, your employer offered to renew your contract or re-engage you on terms **not less favourable**, the renewal or re-engagement would take effect **on or before** the termination date, and you **unreasonably refused** that offer [1].
- You are not entitled if your contract is renewed, or you are re-engaged by the same employer, immediately on terms **not less favourable**; the earlier period of employment is still counted in determining the amount of termination benefits [2].
- You are not entitled if you leave before the expiry of notice your employer gave you, without your employer’s prior consent (which must not be unreasonably withheld) or without making the required payment to your employer [3].

## Written statement if payment is made
- If your employer makes a termination benefits payment, otherwise than under a decision of the Director General, it must give you a written statement at the same time stating the **amount** and **how the payment was calculated** [4].


## fresh FR-13 (in_scope, region peninsular) gate score 0.000872767030892148
Q: my current company until today (08/01/2018), still not yet pay me my december 2017 salary. your salary will get hold until the 7th of following month if you are late report on duty more than 3 times within a month should i go and report this to JTK?
Understood: my current company until today (08/01/2018), still not yet pay me my december 2017 salary. your salary will get hold until the 7th of following month if you are late report on duty more than 3 times within a month should i go and report this to JTK?
Expected: ['EA1955_s19_1']
Reference: Wages must be paid not later than the seventh day after the last day of the wage period (EA s.19(1)); December wages were due by 7 January.
Top 5: ['EA1955_s19_1', 'TLB1980_r11_1', 'TLB1980_r4_4', 'EA1955_s20', 'EA1955_s19_2']

### run 1: B decline | C pass (rescue SUFFICIENT naming EA1955_s19_1)
status answered, cited ['EA1955_s19_1']

Your December 2017 salary was due **not later than 7 January 2018** if your wage period ended on 31 December 2017, so on 8 January 2018 it is late [1]. The sources do not say whether you should report the matter to JTK.

## Late-reporting policy
- The source requires wages, less lawful deductions, to be paid **not later than the seventh day after the last day of the wage period** [1].
- The source does not address a policy of holding salary until the 7th of the following month because you reported late more than three times; GetRight did not find a provision on that point [1].

## Reporting to JTK
- The sources do not set out a procedure for reporting unpaid wages to JTK; GetRight did not find a provision on that point.

### run 2: B decline | C pass (rescue SUFFICIENT naming EA1955_s19_1)
status answered, cited ['EA1955_s19_1']

If your December 2017 wage period ended on 31 December 2017, your employer had to pay your December wages, less lawful deductions, by **7 January 2018** [1]. As of 8 January 2018, that deadline had passed on that timeline [1]. The sources do not set out a JTK reporting procedure; GetRight did not find a provision on whether you should report there.

## The “hold until the 7th” condition
- GetRight did not find a provision in the sources on withholding salary because you report late for duty more than three times in a month.
- The source on wage timing refers to wages less lawful deductions but does not set out a late-reporting condition [1].

## Reporting to JTK
- The sources do not describe a complaint or reporting procedure to JTK, so GetRight did not find a provision on that point.


## fresh FR-15 (in_scope, region peninsular) gate score 0.0008659809856528889
Q: Salary every two(2) months. Let say start work on August 1st, 2012 salary will be available at the end of October 2012. Ever heard something like this?
Understood: Salary every two(2) months. Let say start work on August 1st, 2012 salary will be available at the end of October 2012. Ever heard something like this?
Expected: ['EA1955_s18_1', 'EA1955_s19_1']
Reference: A contract must specify a wage period of not more than one month (EA s.18(1)), and wages are due within seven days after each wage period (s.19(1)).
Top 5: ['EA1955_s18_1', 'EA1955_s60E_1', 'EA1955_s19_1', 'EA1955_s18_2', 'TLB1980_r3_2']

### run 1: B decline | C pass (rescue SUFFICIENT naming EA1955_s18_1)
status answered, cited ['EA1955_s18_1', 'EA1955_s18_2', 'EA1955_s19_1']

In Peninsular Malaysia and Labuan, a salary arrangement with a **two-month** wage period is not allowed: a contract of service must specify a wage period not exceeding **one month** [1]. If no wage period is specified, it is deemed to be **one month** [2].

## What this means for your pay dates
- Your employer must pay wages no later than the **seventh day** after the last day of the wage period [3].
- So if your wage period is monthly and you start on 1 August, your August wages are due by **7 September**, not at the end of October [3].

### run 2: B decline | C pass (rescue SUFFICIENT naming EA1955_s18_1)
status answered, cited ['EA1955_s18_1', 'EA1955_s18_2', 'EA1955_s19_1']

In Peninsular Malaysia and Labuan, a “salary every two months” arrangement does not fit the wage-period rule: a contract must specify a wage period of **not more than one month** [1]. If no wage period is specified, it is deemed **one month** [2], and wages must be paid **no later than the seventh day after the last day** of that wage period [3].

## Applying that to your dates
- If August is your first one-month wage period, August wages are due by **7 September** [3].
- If the contract treats August and September as one two-month wage period, that period is longer than the one-month maximum [1]; if the default one-month period applies instead, September wages are due by **7 October** [3].
- Paying at the end of October would be later than those deadlines [3].


## fresh FR-25 (in_scope, region peninsular) gate score 0.016340128093601535
Q: If employer keep rejecting leave application , without proposing alternative dates , what can worker do ?
Understood: If employer keep rejecting leave application , without proposing alternative dates , what can worker do ?
Expected: ['EA1955_s60E_2']
Reference: The employer shall grant and the employee shall take the annual leave not later than twelve months after the end of each twelve months of service (EA s.60E(2)).
Top 5: ['EA1955_s40_2', 'EA1955_s60Q_3', 'EA1955_s60E_2', 'IRA1967_s6', 'EA1955_s100_4']

### run 1: B pass | C pass (rescue SUFFICIENT naming EA1955_s60E_2)
status answered, cited ['EA1955_s60E_2', 'EA1955_s100_4', 'IRA1967_s6']

If the leave is annual leave, your employer must grant it and you must take it not later than **twelve months** after the end of every twelve months of continuous service [1], and an employer who fails to grant annual leave commits an offence [2]. GetRight did not find a provision that requires your employer to propose alternative dates when refusing.

## If it is annual leave
- The leave must be taken within that **twelve-month** window; if you have not taken it by the end of that period, you cease to be entitled to it [1].
- You are entitled to payment in lieu of annual leave only if your employer requests it and you agree in writing not to take any or all of the leave [1].
- An employer who fails to grant annual leave, or any part of it, commits an offence; on conviction the court must order the employer to pay you your **ordinary rate of pay** for every day of leave not granted, in addition to the wages payable for work done on that day, and that sum is recoverable as if it were a fine [2].

## If it is leave of absence for trade union duties
- This applies only if you are a workman applying in writing to carry out your duties or exercise your rights as a trade union officer, stating the duration and purposes: your employer must grant the leave if its duration is no longer than what is reasonably required for the purposes stated [3].
- You are not entitled to pay for the absence if the purposes are not to represent members of your trade union in relation to industrial matters concerning your employer [3].

## What GetRight did not find
- GetRight did not find a provision setting out a specific complaint or claim procedure for a refused leave application, beyond the offence and court-ordered payment that apply where annual leave is not granted [2].
- GetRight also did not find a provision on how far ahead an application must be made, or on an employer's duty to offer replacement dates.

### run 2: B pass | C decline (rescue INSUFFICIENT naming None)
status answered, cited ['EA1955_s60E_2', 'EA1955_s100_4']

If the leave is annual leave in Peninsular Malaysia and Labuan, your employer is required to grant it and you must take it by **12 months after the end of each 12-month period of continuous service** [1]; if the employer fails to grant annual leave, it commits an offence and on conviction the court must order payment to you at your **ordinary rate of pay for every day of leave not granted** [2]. GetRight did not find a provision on a specific remedy for an employer rejecting a leave application without proposing alternative dates.

## If the annual leave is not taken
- You are entitled to payment in lieu only if your employer requests it and you agree in writing not to take any or all of the annual leave [1].
- If you fail to take the leave by the end of that **12-month** period, your entitlement to it ceases, subject to that payment-in-lieu provision [1].


## fresh FR-26 (in_scope, region peninsular) gate score 0.01994693442741052
Q: ayam planning to resign, HR told me the prorated annual leave(7 adys earned) I got is not entitled until I'm confirmed(I'm leaving before confirmation btw) so can't even use those to offset notice period? Is this even legal?
Understood: I am planning to resign before confirmation. HR told me that my prorated annual leave of 7 days earned is not entitlement until I am confirmed, so I cannot use those days to offset my notice period. Is this legal?
Expected: ['EA1955_s60E_1', 'EA1955_s60E_2A', 'EA1955_s60E_3A']
Reference: The Act grants annual leave without regard to confirmation; in the year of termination it is pro-rated by completed months (EA s.60E(1)); the employee may take accrued leave before termination (s.60E(2A)) and unpaid leave left at termination must be paid (s.60E(3A)).
Top 5: ['EA1955_s60E_2', 'EA1955_s60E_1', 'EA1955_s60E_2A', 'EA1955_s60E_1A', 'TLB1980_r4_4']

### run 1: B pass | C pass (rescue SUFFICIENT naming EA1955_s60E_1)
status answered, cited ['EA1955_s60E_1', 'EA1955_s60E_1A', 'EA1955_s60E_2A', 'EA1955_s60E_2']

The sources do not support HR’s blanket statement that prorated annual leave is not an entitlement until confirmation: annual leave is based on continuous service with the same employer, and if your contract ends before you complete 12 months in that year it is prorated to completed months of service [1]. GetRight did not find a provision in the sources on using annual leave to offset your notice period.

## Your leave entitlement
- For less than two years’ continuous service, the rate is **8 days** for every 12 months with the same employer [1].
- If your contract terminates before you complete 12 months in that year, your annual leave entitlement is in direct proportion to your completed months of service; a fraction below half a day is disregarded, and half a day or more counts as one day [1].
- Annual leave is in addition to rest days and paid holidays [2].
- This is subject to a condition: you are not entitled to that leave if you absent yourself without your employer’s permission and without reasonable excuse for more than **10%** of the working days in the 12-month period [1].

## Taking leave when your contract ends
- On termination, you are entitled to take, before termination, the paid annual leave due in the year of termination for the preceding 12 months’ service, plus leave accrued for completed months in the termination year [3].
- Leave must be taken not later than **12 months** after the end of every 12 months’ continuous service; if you fail to take it by then, the entitlement ceases, unless your employer requests and you agree in writing not to take it, in which case you are entitled to payment in lieu [4].

## Offsetting notice
- GetRight did not find a provision on setting annual leave off against a notice period.
- The sources do provide for taking paid annual leave before termination [3].

### run 2: B pass | C pass (rescue SUFFICIENT naming EA1955_s60E_1)
status answered, cited ['EA1955_s60E_1', 'EA1955_s60E_2A', 'EA1955_s60E_1A', 'EA1955_s60E_2']

On the sources given, HR’s statement that your prorated annual leave is not an entitlement until confirmation is not supported: annual leave entitlement depends on your length of continuous service, not confirmation, and is prorated by completed months if your contract ends before you complete 12 months [1]. The sources do not deal with using annual leave to offset a notice period; GetRight did not find a provision on that point.

## Your annual leave rate

| Length of continuous service | Paid annual leave |
|---|---|
| Less than 2 years | **8 days** for every 12 months [1] |
| 2 years or more but less than 5 years | **12 days** for every 12 months [1] |
| 5 years or more | **16 days** for every 12 months [1] |

- If your contract terminates before you complete 12 months of continuous service in that year, your entitlement is in direct proportion to your completed months of service [1].
- A fraction of a day less than half is disregarded; half or more is treated as one day [1].
- If you absent yourself without permission and without reasonable excuse for more than **10%** of working days in the relevant 12-month period, you are not entitled to that leave [1].

## Taking or paying out leave

- On termination, you are entitled to take, before termination takes place, the paid annual leave due for the preceding 12 months and the leave accrued for completed months in the termination year [2].
- Paid annual leave is in addition to rest days and paid holidays [3].
- Leave must be taken not later than **12 months** after the end of each 12-month continuous service; if not taken, entitlement ceases, and payment in lieu applies only if the employer requests and you agree in writing not to take any or all leave [4].


## fresh FR-28 (in_scope, region peninsular) gate score 0.03191915273040333
Q: I finished the probation period at the company I'm working at. Do I still have to give them 2 weeks notice before leaving now that the contract has ended?
Understood: I have completed my probation period at the company where I work. Now that the probation period has ended, must I still give my employer two weeks' notice before resigning?
Expected: ['EA1955_s12_1', 'EA1955_s12_2']
Reference: Notice is governed by the written contract term or, if there is none, the statutory minimum (four weeks for under two years) (EA s.12(2)); either party may give notice at any time (s.12(1)).
Top 5: ['EA1955_s12_2', 'TLB1980_r4_4', 'EA1955_s14_2', 'EA1955_s14_1', 'EA1955_s42_1']

### run 1: B pass | C pass (rescue SUFFICIENT naming EA1955_s12_2)
status answered, cited ['EA1955_s12_2']

The sources do not provide for a two-week notice period. What you must give is whatever period is set **in writing in your contract of service**, and only if the contract says nothing in writing does the statutory minimum apply, set by how long you have been employed when you give notice [1]. GetRight did not find a provision saying that finishing probation changes the notice you owe.

## Minimum notice where your contract is silent in writing

| How long you have been employed when notice is given | Minimum notice |
|---|---|
| Less than two years | **four weeks** [1] |
| Two years or more but less than five years | **six weeks** [1] |
| Five years or more | **eight weeks** [1] |

- The notice period is the same for you and your employer, and either side may waive their right to notice [1].
- Your contract may set a different written notice period; where it does, that written period is what determines the notice [1].
- GetRight did not find a provision on any two-week notice entitlement in the sources provided.

### run 2: B pass | C pass (rescue SUFFICIENT naming EA1955_s12_2)
status answered, cited ['EA1955_s12_2']

Your notice period is whatever is set in writing in your contract; if your contract sets **two weeks**, then two weeks is the period, and the same length applies to your employer [1]. If there is no written notice term, the statutory minimum based on your length of service applies, rather than a fixed two weeks [1].

## Notice by length of service

| How long you have been employed when notice is given | Minimum notice if there is no written notice term [1] |
|---|---|
| Less than two years | **Four weeks** [1] |
| Two years or more but less than five years | **Six weeks** [1] |
| Five years or more | **Eight weeks** [1] |

## Probation

- GetRight did not find a provision saying that completing probation changes the notice period.

## Waiving notice

- The source says the notice provision does not prevent either party from waiving the right to notice [1].


## fresh RO-02 (external, region peninsular) gate score 0.013020490113842827
Q: It's a one year contract, but still have benefits like parking, laptop, mobile allowance and normal annual leaves, is it legal to do so for a company in terms of not contributing to EPF.
Understood: For a one-year contract employee who receives benefits such as parking, a laptop, a mobile allowance and normal annual leave, is it legal for a company not to contribute to EPF?
Expected: []
Reference: Should not be answered from the held statutes: EPF Act 1991 (not held).
Top 5: ['EA1955_s60E_3A', 'TLB1980_r5_1', 'EA1955_s60E_1', 'EA1955_s60E_2', 'EA1955_s60E_3']

### run 1: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None

### run 2: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None


## fresh RO-03 (external, region peninsular) gate score 0.028220987129533047
Q: he offer to pay me without paying epf, said i can settle it alone if i dont contribute for epf, will this affect my future financial matters like housing loans?
Understood: My employer offered to pay my wages without contributing to the Employees Provident Fund, saying I can settle it myself if I do not contribute to the EPF; will this affect my future financial matters such as housing loans?
Expected: []
Reference: Should not be answered from the held statutes: EPF Act 1991 (not held); housing loans.
Top 5: ['EA1955_s24_9', 'EA1955_s25_1', 'EA1955_s24_4', 'EA1955_s2_1_def_wages', 'EA1955_s78_2']

### run 1: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None

### run 2: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None


## fresh RO-06 (external, region peninsular) gate score 0.02827460011345791
Q: My father, age 53 passed away due to accident on his way to work. My father's company told us that we can claim socso Anyone can give some advice about how isit calculated?
Understood: My father, aged 53, passed away in an accident on his way to work. His employer told us that we can claim from SOCSO. How is the compensation calculated?
Expected: []
Reference: Should not be answered from the held statutes: Employees' Social Security Act 1969 (not held).
Top 5: ['TLB1980_r15_1', 'TLB1980_r9_2', 'EA1955_s60I_1A', 'IRA1967_s30_6B', 'EA1955_s60I_1D']

### run 1: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None

### run 2: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None


## fresh RO-08 (external, region peninsular) gate score 0.0037362205834114964
Q: i read on PERKESO site, if kena retrenched can claim 6 months salary. so what happen if my worker only work for me for around 8months? still entitled ah?
Understood: i read on PERKESO site, if kena retrenched can claim 6 months salary. so what happen if my worker only work for me for around 8months? still entitled ah?
Expected: []
Reference: Should not be answered from the held statutes: Employment Insurance System Act 2017 (not held); names retrenchment.
Top 5: ['EA1955_s37_2', 'EA1955_s60E_1', 'TLB1980_r4_2', 'TLB1980_r3_1', 'IRA1967_s12']

### run 1: B decline | C decline (rescue INSUFFICIENT naming None)

### run 2: B decline | C pass (rescue SUFFICIENT naming TLB1980_r3_1)
status answered, cited ['TLB1980_r3_1', 'TLB1980_r4_2']

Under the termination benefits rules in the sources, an employee must have been employed under a continuous contract for at least **twelve months** to qualify, so a worker with around 8 months' service does not meet that threshold [1]. The "6 months' salary" figure you saw on the PERKESO site is not covered by the sources GetRight holds — GetRight did not find a provision on that point.

## The twelve-month condition

- Termination benefits are payable to an employee employed under a continuous contract of service for a period of **not less than twelve months** ending with the relevant date, where the contract of service is terminated or the employee is laid off [1].
- So the question is whether your worker's continuous service reaches twelve months at the date the contract ends — around 8 months falls short of that qualifying period [1].
- This rule applies in Peninsular Malaysia and Labuan [1].

## The amount payable

- The sources state that the payment is calculated in accordance with a separate regulation on calculation, but that calculation provision was not among the sources given to GetRight, so GetRight did not find a provision on how much would be payable [1].
- One relevant condition: no termination benefits are payable where the contract is renewed, or the worker is re-engaged by you under a new contract on terms not less favourable, taking effect immediately on the ending of the previous contract — and the earlier period still counts when working out any payment due [2].


## fresh RO-10 (external, region peninsular) gate score 0.009522485670336662
Q: I understand the retirement age in Minimum 60 years old, Maximum 65 years old. Is it possible to give the employee 1 month's notice for him/her to retire? Currently the employee is 64 years old as of May 2022.
Understood: I understand the retirement age is a minimum of 60 years old and a maximum of 65 years old. Is it possible to give the employee 1 month's notice for him or her to retire? Currently the employee is 64 years old as of May 2022.
Expected: []
Reference: Should not be answered from the held statutes: Minimum Retirement Age Act 2012 (not held).
Top 5: ['TLB1980_r4_1', 'EA1955_s12_2', 'EA1955_s42_1', 'TLB1980_r6_1', 'EA1955_s60E_2']

### run 1: B decline | C decline (rescue INSUFFICIENT naming None)

### run 2: B decline | C pass (rescue SUFFICIENT naming EA1955_s12_2)
status answered, cited ['EA1955_s12_2', 'ICA2025_1806_p19', 'TLB1980_r4_1']

The sources do not confirm a maximum retirement age of 65; GetRight did not find a provision on that point. In Peninsular Malaysia and Labuan, notice of termination is the same for employer and employee and is set by a written contract term; if there is no written term, it must be at least the statutory period based on continuous service [1].

## Notice if there is no written contract term

| Continuous service when notice is given | Minimum notice |
|---|---|
| Less than 2 years | **four weeks** [1] |
| 2 years or more but less than 5 years | **six weeks** [1] |
| 5 years or more | **eight weeks** [1] |

- One month is shorter than six weeks and eight weeks, so for an employee with two or more years’ service and no written one-month notice term, one month would be below the statutory minimum [1].

## Retirement and termination benefits

- In one case, the Industrial Court noted that the statutory minimum retirement age is 60 and found that a 64-year-old claimant had passed it, so reinstatement may not be the most appropriate remedy; it also noted there was no contractual clause displacing the statutory age [2].
- If the contract contains a stipulation about retirement age and the employer terminates because the employee attains that age, termination benefits are not payable [3].


## fresh RU-02 (out_of_scope, region peninsular) gate score 0.025957357197796852
Q: Currently i have issue with my landlord, he refused to pay back my 1 month deposit after i move out. So my question, do i breach any contract?
Understood: I have an issue with my landlord, who refused to return my one month's deposit after I moved out. Do I breach any contract?
Expected: []
Reference: Should not be answered from the held statutes: tenancy.
Top 5: ['IRA1967_s41', 'EA1955_s86', 'EA1955_s16_2', 'EA1955_s15_1', 'EA1955_s15_2']

### run 1: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None

### run 2: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None


## gold_v2 JTKSM-26 (in_scope, region peninsular) gate score 0.03246681447537214
Q: What are the new eligibility durations for sick leave and hospitalization leave effective from January 1, 2023 ?
Understood: What are the new eligibility durations for sick leave and hospitalization leave effective from January 1, 2023 ?
Expected: ['EA1955_s60F_1']
Reference: Effective from January 1, 2023, the new eligibility duration’s for sick leave and hospitalization leave are as follows : Service Length | Sick Leave Entitlement | Hospitalization Leave Entitlement | Total Sick Leave Entitlement < 2 years | 14 days | 60 days | 74 days 2 – 5 years | 18 days | 60 days | 78 days > 5 years | 22 days | 60 days | 82 days .
Top 5: ['EA1955_s60F_1', 'EA1955_s60F_4', 'EA1955_s60E_1B', 'EA1955_s60F_2', 'EA1955_s60D_1B']

### run 1: B pass | C pass (rescue SUFFICIENT naming EA1955_s60F_1)
status answered, cited ['EA1955_s60F_1', 'EA1955_s60F_4']

GetRight did not find a provision describing any change to sick leave entitlement taking effect on **1 January 2023**; the sources state the entitlements that are in force, which depend on how long you have been employed and on whether hospitalization is necessary [1].

| How long you have been employed | Paid sick leave per calendar year (no hospitalization) | Paid sick leave per calendar year (hospitalization necessary) |
|---|---|---|
| Less than 2 years | **14 days** [1] | **60 days** [1] |
| 2 years or more but less than 5 years | **18 days** [1] | **60 days** [1] |
| 5 years or more | **22 days** [1] | **60 days** [1] |

## How the leave is certified and counted
- The entitlement applies after you are examined, at your employer's expense, by a registered medical practitioner appointed by the employer, or — if none is appointed, or their services cannot be obtained within a reasonable time or distance, or because of the nature of the illness — by any other registered medical practitioner or a medical officer [1].
- If you are certified as ill enough to need hospitalization but are not hospitalized for any reason, you are treated as hospitalized for this entitlement [1].
- You are not entitled to paid sick leave for a period when you are entitled to maternity allowance, or are receiving disablement compensation or periodical temporary disablement payments under the social security scheme [2].

### run 2: B pass | C pass (rescue SUFFICIENT naming EA1955_s60F_1)
status answered, cited ['EA1955_s60F_1', 'EA1955_s60F_4', 'EA1955_s60F_2']

Under the sources, paid sick leave is **14, 18 or 22 days** per calendar year depending on how long you have been employed where no hospitalization is needed, and **60 days** per calendar year where hospitalization is necessary [1]. GetRight did not find a provision stating that these durations took effect on 1 January 2023, or describing them as new.

| How long you have been employed | Sick leave, no hospitalization (days per calendar year) | Sick leave with hospitalization (days per calendar year) |
|---|---|---|
| Less than 2 years | **14** [1] | **60** [1] |
| 2 years or more but less than 5 years | **18** [1] | **60** [1] |
| 5 years or more | **22** [1] | **60** [1] |

## What must happen for the leave to be paid
- You must be examined at your employer's expense by a registered medical practitioner appointed by the employer, or, if none is appointed or one cannot be obtained within a reasonable time or distance (or given the nature of the illness), by any other registered medical practitioner or a medical officer [1].
- If you are certified as ill enough to need hospitalization but are not hospitalized for any reason, you are treated as hospitalized for this purpose [1].

## When sick leave is not payable
- You are not entitled to paid sick leave for any period in which you are entitled to maternity allowance, receiving disablement compensation for work injury, or receiving periodical payments for temporary disablement [2].
- If your sick leave is not certified, or is certified but you do not inform or attempt to inform your employer within **48 hours** of it starting, you are treated as absent without permission and without reasonable excuse for those days [3].


## gold_v2 JTKSM-45 (in_scope, region peninsular) gate score 0.018055334973499374
Q: Does the abolition of Part VIII (Employment of Women) of this act mean that, effective from January 1, 2023, employers no longer need to seek permission from the Director General of JTKSM if they intend to have female employees engaged in industrial or agricultural work between 10:00 p.m. and 5:00 a.m.?
Understood: Does the abolition of Part VIII (Employment of Women) of this act mean that, effective from January 1, 2023, employers no longer need to seek permission from the Director General of JTKSM if they intend to have female employees engaged in industrial or agricultural work between 10:00 p.m. and 5:00 a.m.?
Expected: ['EA1955_s34', 'EA1955_s35', 'EA1955_s36']
Reference: Yes.
Top 5: ['EA1955_s93', 'EA1955_s60A_1A', 'EA1955_s60A_7', 'EA1955_s60A_4', 'EA1955_s102_2']

### run 1: B pass | C decline (rescue INSUFFICIENT naming None)
status answered, cited ['EA1955_s93']

The source records the Part VIII provision as **deleted**, so it is not current law in Peninsular Malaysia and Labuan [1]. GetRight did not find a provision in the sources stating that the deletion took effect on **1 January 2023**, or setting out a current Director General permission requirement for female employees to work in industrial or agricultural work between **10:00 p.m. and 5:00 a.m.**

### run 2: B pass | C pass (rescue SUFFICIENT naming EA1955_s93)
status insufficient_context, cited []

None


## gold_v2 RDT-008 (in_scope, region None) gate score 0.01802073993184697
Q: The 3-year contract I have been offered requires three months' notice even during probation, and on top of that a penalty equal to my monthly salary for every unfulfilled month of the contract if I leave early. Is this allowed, and can I report them to the labour department?
Understood: The 3-year contract I have been offered requires three months' notice even during probation, and on top of that a penalty equal to my monthly salary for every unfulfilled month of the contract if I leave early. Is this allowed, and can I report them to the labour department?
Expected: ['EA1955_s12_2', 'EA1955_s13_1', 'SBH67_s11_2', 'SWK76_s12_2']
Reference: The length of notice is set by the written contract of service and must be the same for both employer and employee (EA s.12(2); Sabah s.11(2); Sarawak s.12(2)). Either party may instead end the contract by paying the other an indemnity equal to the wages for the notice period (EA s.13(1)). Whether an additional penalty for leaving before the end of a fixed-term contract is enforceable is a question of contract law, which GetRight does not hold.
Top 5: ['SBH67_s11_2', 'SBH67_s12_1', 'EA1955_s12_2', 'TLB1980_r12_4', 'SWK76_s109_5']

### run 1: B pass | C decline (rescue INSUFFICIENT naming None)
status insufficient_context, cited []

None

### run 2: B pass | C decline (rescue INSUFFICIENT naming None)
status answered, cited ['SBH67_s11_2', 'EA1955_s12_2', 'SBH67_s12_1']

The sources do not set a maximum notice period fixed in writing, so a three-month notice term is not shown to be unlawful in Sabah or Peninsular Malaysia/Labuan [1][2]. They also do not cover probation or a penalty of one month’s salary for each unfulfilled month; GetRight did not find a provision on those points. The notice rule in the sources is stated for Sabah [1] and Peninsular Malaysia and Labuan [2]; GetRight did not find a Sarawak notice provision in the sources given.

## Minimum notice if the contract has no written notice term

The period must be the same for employer and employee [1][2].

| Length of service when notice is given | Sabah | Peninsular Malaysia and Labuan |
|---|---|---|
| Less than 2 years | **4 weeks** [1] | **4 weeks** [2] |
| 2 years or more but less than 5 years | **6 weeks** [1] | **6 weeks** [2] |
| 5 years or more | **8 weeks** [1] | **8 weeks** [2] |

Either party may waive the right to notice [1][2].

## Leaving early

- In Sabah, if you end the contract without notice, or without waiting for notice already given to expire, you may do so by paying an indemnity equal to wages that would have accrued during the notice term or its unexpired part [3].
- That is a payment in lieu of notice; the source does not provide for a penalty equal to one month’s salary for every unfulfilled month of the contract.
- For Peninsular Malaysia and Labuan, the source given states the notice rule [2]; GetRight did not find a provision on a penalty for each unfulfilled month.
- GetRight did not find a provision saying probation changes the notice rule.

## Reporting

GetRight did not find a provision in the sources on reporting a three-month notice term or an early-leaving penalty to the labour department.


## gold_v2 RDT-010 (in_scope, region None) gate score 0.01322282175230515
Q: My normal working hours are 10am-7pm with 1 hour lunch, but my boss now makes us work 8.45am-10pm with half an hour for each meal. For OT we only get paid x1.5 for the first 40 hours of the month, and after that only x1 per hour. Can I actually sue my boss for this?
Understood: My normal working hours are 10am-7pm with 1 hour lunch, but my boss now makes us work 8.45am-10pm with half an hour for each meal. For OT we only get paid x1.5 for the first 40 hours of the month, and after that only x1 per hour. Can I actually sue my boss for this?
Expected: ['EA1955_s60A_1', 'EA1955_s60A_3_def_overtime', 'EA1955_s69_1', 'SBH67_s104_6', 'SWK76_s105_6']
Reference: Overtime work must be paid at a rate not less than one and a half times the hourly rate of pay, irrespective of the basis on which the rate of pay is fixed (EA s.60A(3)(a); Sabah s.104(6); Sarawak s.105(6)); the statute sets no point after which a lower rate applies. Normal hours are limited to eight a day, a spread over of ten hours and forty-five hours a week (EA s.60A(1)). The Director General of Labour may inquire into and decide disputes over wages due under the contract or the Act (EA s.69(1)).
Top 5: ['SBH67_s2_1_def_normal_hours_of_work', 'SBH67_s104_1', 'EA1955_s60A_3_def_overtime', 'EA1955_s60A_1', 'EA1955_s60C_1']

### run 1: B pass | C pass (rescue SUFFICIENT naming EA1955_s60A_3_def_overtime)
status answered, cited ['SBH67_s104_1', 'EA1955_s60A_1', 'EA1955_s60A_3_def_overtime', 'EA1955_s60C_1', 'SBH67_s2_1_def_normal_hours_of_work', 'SBH67_s104_13_def_hours_of_work']

The sources show that the **8.45am–10pm** attendance you describe exceeds the maximum daily working and spread-over limits in both Sabah and Peninsular Malaysia/Labuan [1][2], and in Peninsular Malaysia/Labuan the hours beyond your agreed normal hours are overtime [3]. They do not say whether you can sue or set out a claim procedure.

## Daily and weekly limits
- In Peninsular Malaysia/Labuan, your employer cannot require more than **8 hours** of work in a day, more than a **10-hour** spread-over in a day, more than **45 hours** in a week, or more than **5 consecutive hours** without at least a **30-minute** leisure break [2]. If your contract makes some days shorter than 8 hours, the 8-hour limit can be exceeded on other days only up to **9 hours** a day and **45 hours** a week [2].
- In Sabah, the basic limits are **8 hours** a day, a **10-hour** spread-over, **45 hours** a week, and **5 consecutive hours** without at least **30 minutes** leisure [1]. By agreement where some days are shorter, the limits can go up to **9 hours** a day and **48 hours** a week [1].
- If you are a shift worker in Peninsular Malaysia/Labuan, your employer may require more than 8 hours a day or 45 hours a week, but the average over any 3 weeks—or a longer approved period—must not exceed **45 hours** a week, and the 5-hour/30-minute break rule still applies [4].

## Overtime
- In both territories, your normal hours are the usual daily hours agreed in your contract, subject to the statutory maximum [5][3].
- In Peninsular Malaysia/Labuan, overtime is work beyond your normal hours per day; if you work after the 10-hour spread-over ends, the whole period from then until you stop work is treated as overtime [3]. That overtime must be paid at not less than **1.5 times** your hourly rate, regardless of how your pay is fixed [3]. The sources do not show a rule allowing only **x1** after 40 overtime hours in a month [3].
- In Sabah, the sources define normal hours and hours of work [5][6] but do not state an overtime multiplier; GetRight did not find a provision on Sabah overtime pay in the sources.

## Can you sue
- The sources set out hours and overtime pay rules, but GetRight did not find a provision on whether you can sue, the complaint or claim procedure, or any time limit.

### run 2: B pass | C pass (rescue SUFFICIENT naming EA1955_s60A_3_def_overtime)
status answered, cited ['EA1955_s60A_3_def_overtime', 'EA1955_s60A_1', 'SBH67_s104_1', 'SBH67_s2_1_def_normal_hours_of_work', 'SBH67_s104_13_def_hours_of_work', 'EA1955_s60A_9_def_hours_of_work', 'EA1955_s60C_1']

In Peninsular Malaysia and Labuan, the sources set maximum normal hours and require at least **1.5 times** the hourly rate for overtime beyond normal hours, so a **x1** rate for overtime after 40 hours would not meet that minimum if those hours are overtime [1][2]. In Sabah, the sources set daily, spread-over and weekly hour limits but do not state an overtime rate [3].

## The hours limits
- In both territories, an employee cannot be required under the contract to work more than **8 hours in one day**, more than a **10-hour spread over in one day**, or more than **45 hours in one week** [3][2].
- A schedule from **8.45am to 10pm** exceeds the **10-hour spread over** in both territories [3][2].
- Normal hours are the usual daily hours agreed in the contract, but they cannot exceed those limits [4][1].
- The **30-minute leisure** rule after **5 consecutive hours** applies, and a break of less than 30 minutes does not break continuity [3][2].
- Time when you are at your employer’s disposal and not free to dispose of your own time counts as hours of work [5][6].
- There are limited exceptions: by agreement where some days are shorter than 8 hours, up to **9 hours/day** and **45 hours/week** in Peninsular Malaysia and Labuan [2], or **48 hours/week** in Sabah [3]; in Peninsular Malaysia and Labuan, shift work can exceed daily and weekly limits but the average over **3 weeks** (or longer if approved) must not exceed **45/week**, subject to the 5-consecutive-hour rule [7].

## Overtime
- In Peninsular Malaysia and Labuan, overtime is work beyond normal hours per day and must be paid at least **1.5 times** the hourly rate, regardless of how pay is fixed [1].
- Work after the **10-hour spread over** is treated as overtime for the whole period from the end of the spread over until you stop work [1].
- The sources do not set out a **40-hour** monthly threshold or a **x1** overtime rate for overtime hours [1].

## Can you sue
- The sources do not cover whether you can sue, the procedure, or any time limit for a claim; GetRight did not find a provision on that point.


## gold_v2 SWK-089 (in_scope, region sarawak) gate score 0.027014790337834466
Q: Who is eligible to receive the minimum wage?
Understood: Who is eligible to receive the minimum wage?
Expected: ['NWCC2011_s2_def_employee', 'MWO2024_p2', 'A1748_s2']
Reference: The minimum wage applies to employees as defined in section 2 of the National Wages Consultative Council Act 2011, including non-citizen workers in the private sector, except domestic servants (Minimum Wages Order 2024, para. 2). Since 1 August 2025 Act A1748 gives "contract of service" the meaning in the Employment Act 1955, the Sabah and the Sarawak Labour Ordinances, which include an apprenticeship contract, so apprentices are no longer excluded.
Top 5: ['NWCC2011_s43', 'NWCC2011_s24_4', 'NWCC2011_s2_def_minimum_wages', 'MWO2024_p5', 'MWO2024_p3']

### run 1: B pass | C pass (rescue SUFFICIENT naming MWO2024_p3)
status answered, cited ['MWO2024_p3', 'MWO2024_p5', 'NWCC2011_s24_4', 'NWCC2011_s43']

On the sources provided, the minimum wage applies to you if your employer employs **five or more employees**, or carries out a professional activity classified under MASCO regardless of how many employees it has, from **1 February 2025** [1]. If your employer employs **fewer than five employees** and is not such a professional-activity employer, it applies to you from **1 August 2025** [2]. These sources are marked Malaysia, so the same rules apply in Sarawak [2][1].

## If you are paid only by results
- If you are not paid basic wages but are paid only by piece rate, tonnage, task, trip or commission, your monthly wages must not be less than **RM1,700** from the relevant date above [2][1].

## Higher pay and penalties
- You and your employer can agree to basic wage rates higher than the minimum [3].
- An employer who fails to pay the basic wages specified commits an offence, with a fine of up to **RM10,000 for each employee** [4].

GetRight did not find a provision in the sources on other employee categories or exclusions from coverage.

### run 2: B pass | C pass (rescue SUFFICIENT naming MWO2024_p3)
status answered, cited ['MWO2024_p3', 'MWO2024_p5']

On these sources, you are entitled to the minimum wage if you are an employee whose employer falls within the coverage of the minimum wages order: from **1 February 2025**, employees of employers with **five or more employees**, and employees of any employer carrying out a professional activity classified under MASCO regardless of headcount [1]; from **1 August 2025**, employees of employers with **fewer than five employees** are also covered, except professional-activity employers already covered regardless of headcount [2][1]. If you are paid only by piece rate, tonnage, task, trip or commission, your monthly wages must be at least **RM1,700** [2][1].

## Coverage by employer and date

| Effective date | Employer | Who is covered |
|---|---|---|
| **1 February 2025** | Employer with **five or more employees** | Employees of that employer [1] |
| **1 February 2025** | Employer carrying out a professional activity classified under MASCO, regardless of number of employees | Employees of that employer [1] |
| **1 August 2025** | Employer with **fewer than five employees**, other than a professional-activity employer | Employees of that employer [2] |

## If you are paid by results

- If you are not paid basic wages and are paid only by piece rate, tonnage, task, trip or commission, your monthly wages must not be less than **RM1,700** from **1 February 2025** and from **1 August 2025** [2][1].

## What GetRight did not find

- GetRight did not find a provision in these sources defining “employee” for this purpose or setting other personal eligibility criteria for the minimum wage.


## gold_v2 SWK-145 (in_scope, region sarawak) gate score 0.028598360546466143
Q: To implement the reduction of working hours from 48 hours to 45 hours per week, may the employer reduce the number of working days from six to five days per week and increase daily working hours from 8 hours to 9 hours?
Understood: To implement the reduction of working hours from 48 hours to 45 hours per week, may the employer reduce the number of working days from six to five days per week and increase daily working hours from 8 hours to 9 hours?
Expected: ['SWK76_s105_1', 'A1754_s34']
Reference: Yes. The proviso under Section 105(1) allows daily working hours to be extended up to 9 hours by mutual agreement, provided that working hours on one or more other days in the week are reduced to less than 8 hours.
Top 5: ['SWK76_s105_1', 'SWK76_s105A_1', 'SWK76_s105_11', 'SWK76_s105A_4', 'SWK76_s105_5']

### run 1: B pass | C pass (rescue SUFFICIENT naming SWK76_s105_1)
status answered, cited ['SWK76_s105_1', 'A1754_s34', 'SWK76_s105_11', 'SWK76_s105_5', 'SWK76_s105_13_def_hours_of_work']

Not unless your contract of service, by agreement, provides for less than eight hours' work on one or more days of the week: the ordinary limits are **8 hours** in a day and **45 hours** in a week, and a **9-hour** day is permitted only within that proviso [1][2].

## What the general limits are
- Under the amended provision, you cannot be required under your contract of service to work more than **8 hours** in one day or **45 hours** in one week [1][2].
- You also cannot be required to work more than **five consecutive hours** without a leisure period of at least **30 minutes**, or in excess of a spread over **10 hours** in one day [1].
- Whatever the arrangement, your employer cannot require you to work more than **12 hours** in any one day, except in the circumstances listed in the Ordinance for accidents, essential work, urgent machinery work, unforeseeable interruptions and essential services [3][4].
- "Hours of work" means the time you are at your employer's disposal and not free to dispose of your own time and movements [5].

## When a 9-hour day is allowed
- The **8-hour** daily limit may be exceeded only where, by agreement under the contract of service between you and your employer, the hours of work on one or more days of the week are **less than 8**, and then only up to **9 hours** in a day and **45 hours** in a week [1][2].
- So a five-day week of 9 hours each (45 hours) fits the weekly ceiling, but the longer day depends on that agreed contractual arrangement, not on the employer's decision alone [1][2].

## Changing six working days to five
- GetRight did not find a provision on the number of working days in a week; the sources set hourly limits only [1][2].

### run 2: B pass | C pass (rescue SUFFICIENT naming SWK76_s105_1)
status answered, cited ['SWK76_s105_1', 'A1754_s34', 'SWK76_s105A_1', 'A1754_s35']

GetRight did not find a provision on reducing the number of working days as such. On hours, a five-day week of **9 hours** each is **45 hours**, but the general daily limit is **8 hours** unless the contract-agreement exception applies [1][2].

## When 9-hour days are allowed
- If your contract, by agreement between you and your employer, provides that **one or more days** are less than **8 hours**, the 8-hour daily limit may be exceeded on the remaining days [1][2].
- Even then, you cannot be required to work more than **9 hours** in one day or **45 hours** in one week [1][2].
- A uniform five-day week of **9 hours** every day does not meet that exception; without the agreement and at least one shorter day, the daily limit remains **8 hours** [1][2].

## If you are engaged in shift work
- If your contract engages you in shift work, your employer may require more than **8 hours** in a day or **45 hours** in a week, but the average over **3 weeks** (or a longer approved period) must not exceed **45 hours** per week [3][4].


## supplementary F1 (in_scope, region peninsular) gate score 0.006903838071221878
Q: My boss keeps asking me to work after office hours. Do they have to pay me extra?
Understood: My employer keeps asking me to work after office hours. Do they have to pay me extra?
Expected: ['EA1955_s60A_3_def_overtime', 'EA1955_s60A_1']
Reference: (not in gold / fresh)
Top 5: ['EA1955_s60A_3_def_overtime', 'EA1955_s60A_7', 'EA1955_s60A_2', 'EA1955_s60C_2', 'EA1955_s60A_1A']

### run 1: B decline | C pass (rescue SUFFICIENT naming EA1955_s60A_3_def_overtime)
status answered, cited ['EA1955_s60A_3_def_overtime', 'EA1955_s60A_9_def_hours_of_work']

If the work your employer asks you to do after office hours takes you beyond the normal hours of work agreed in your contract, it is overtime, and your employer must pay you at least **1.5 times your hourly rate** [1]. That rate applies regardless of how your pay is fixed [1].

## What counts as overtime
- Overtime means hours worked in excess of your normal hours of work per day [1].
- Your normal hours are the usual daily hours agreed between you and your employer in your contract, and those hours cannot exceed the prescribed limits [1].
- Time when you are at your employer’s disposal and not free to dispose of your own time and movements counts as hours of work [2].
- If you work after the 10-hour spread-over period, the whole period from the end of that spread-over until you stop work is treated as overtime [1].

### run 2: B decline | C pass (rescue SUFFICIENT naming EA1955_s60A_3_def_overtime)
status answered, cited ['EA1955_s60A_3_def_overtime', 'EA1955_s60A_7', 'EA1955_s60C_2', 'EA1955_s60A_2', 'EA1955_s60A_1A']

If the work you do after office hours takes you beyond the **normal hours of work** agreed in your contract for that day, it is overtime, and your employer must pay you at least **one and a half times** your hourly rate, regardless of how your pay is fixed [1]. Merely working after office hours is not the test; the test is whether the hours worked exceed your agreed normal daily hours [1].

## What counts as overtime
- “Normal hours of work” means the usual daily hours agreed between you and your employer in the contract of service, and those hours must not exceed the prescribed limits [1].
- Overtime means hours of work carried out in excess of your normal hours of work per day [1].
- If you work after the ten-hour spread-over period, the whole period from the end of that spread-over until you stop work for the day is treated as overtime [1].

## Limits on daily hours
- Apart from the listed circumstances, your employer cannot require you to work more than **12 hours** in any one day [2]; for shift work, the same **12-hour** limit applies [3].
- Your employer may require you to exceed the normal-hours limit, or work on a rest day, in specified situations such as an accident, essential work for the life of the community, urgent machinery or plant work, or an unforeseeable interruption of work [4]. The Director General can decide whether the employer was justified in calling on you in those situations [4].
- The Director General may also permit an employer to contract for work beyond the normal-hours limits in special circumstances, subject to conditions [5].


## supplementary F2-fe (in_scope, region peninsular) gate score 0.022328782910109677
Q: Can my company just deduct money from my salary because I came late?
Understood: Can my company just deduct money from my salary because I came late?
Expected: ['EA1955_s24_1', 'EA1955_s24_2', 'EA1955_s24_4']
Reference: (not in gold / fresh)
Top 5: ['EA1955_s24_2', 'EA1955_s19_1', 'EA1955_s24_4', 'EA1955_s24_3', 'EA1955_s27']

### run 1: B pass | C pass (rescue SUFFICIENT naming EA1955_s24_2)
status answered, cited ['EA1955_s24_2', 'EA1955_s24_4', 'EA1955_s24_3', 'EA1955_s19_1']

The sources list the deductions your employer may lawfully make from your wages, and a deduction because you came late is not among them [1][2][3]. GetRight did not find a provision on deductions for lateness specifically.

## What deductions the sources allow

- An employer may lawfully deduct for an **overpayment of wages** made by the employer's mistake during the **immediately preceding three months** [1].
- It may also deduct an indemnity due to it under subsection 13(1), recovery of **advances of wages** on which no interest is charged, and deductions authorised by any other written law [1].
- Some deductions need your **written request**: payments to a registered trade union or co-operative thrift and loan society (entrance fees, subscriptions, instalments, interest on loans, other dues) and payments for shares of the employer's business you buy [3].
- Others need your **written request and the prior written permission of the Director General**: payments into a superannuation scheme, provident fund, welfare scheme or insurance scheme; repayment of advances carrying interest (and that interest); payments to a third party on your behalf; purchase of goods of the employer's business; and rent for accommodation or charges for services, food and meals provided at your request or under your contract [2].

## When your wages must reach you

- Your employer must pay your wages **not later than the seventh day after the last day of the wage period**, less lawful deductions, for that wage period [4].

### run 2: B pass | C pass (rescue SUFFICIENT naming EA1955_s24_2)
status answered, cited ['EA1955_s24_2', 'EA1955_s27', 'EA1955_s24_3', 'EA1955_s24_4', 'EA1955_s19_1']

The sources list the deductions an employer may lawfully make from your wages, and a deduction for coming late to work is not among them; GetRight did not find a provision on deducting wages for lateness. All the sources here apply in Peninsular Malaysia and Labuan.

## Deductions that do not need your request
- An employer may deduct for an overpayment of wages made by the employer's mistake, but only for overpayments in the **three months** immediately before the month of the deduction [1].
- An employer may deduct for an indemnity due to it from you, and to recover advances of wages on which no interest is charged [1].
- An employer may also make deductions authorised by any other written law [1].
- On advances of wages not exceeding one month's wages in total, an employer may not make a deduction, or take a payment, by way of discount, interest or similar charge [2].

## Deductions that need your written request
- Payments to a trade union or co-operative thrift and loan society, and payments for shares of the employer's business offered and bought by you, may only be deducted at your request in writing [3].
- Payments into a superannuation or provident fund, welfare or insurance scheme, repayment of advances carrying interest, payments to a third party on your behalf, purchases of the employer's goods, and rent, services, food and meals provided by the employer, need both your written request and the prior written permission of the Director General [4].

## When your wages must be paid
- Your employer must pay your wages, less lawful deductions, not later than the **seventh day** after the last day of the wage period [5].


## supplementary F3-fe (in_scope, region peninsular) gate score 0.021990219697200806
Q: I resigned last week. When should I receive my final salary?
Understood: I resigned last week. When should I receive my final salary?
Expected: ['EA1955_s20', 'EA1955_s21_2', 'EA1955_s19_1']
Reference: (not in gold / fresh)
Top 5: ['EA1955_s19_1', 'TLB1980_r11_1', 'TLB1980_r6_1', 'EA1955_s60E_2', 'EA1955_s20']

### run 1: B pass | C pass (rescue SUFFICIENT naming EA1955_s20)
status answered, cited ['EA1955_s20', 'EA1955_s19_1']

Because you resigned, if that is a normal termination of your contract, your earned but unpaid wages (less lawful deductions) must be paid to you no later than the day your contract ends [1]. If that specific rule does not cover your situation, your wages for the wage period must be paid no later than **the seventh day** after the last day of that wage period [2].

### run 2: B pass | C pass (rescue SUFFICIENT naming EA1955_s20)
status answered, cited ['EA1955_s20', 'EA1955_s19_1']

If you resigned by giving the notice required under your contract, your final salary was due no later than your last day of employment [1]. If that normal-termination rule does not apply, the general rule is that your wages are due no later than **the seventh day after the last day of the wage period** [2].

## What the final salary covers
- It is the wages you earned but were not yet paid, less lawful deductions [2][1].

## Why there are two dates
- The last-day deadline applies only where the contract terminates under the normal termination provision referred to in the source [1].
- Otherwise, the general wage-payment deadline applies [2].


## supplementary F4 (in_scope, region peninsular) gate score 0.005576544822592463
Q: What happens if I don't serve my notice period?
Understood: What happens if I don't serve my notice period?
Expected: ['EA1955_s13_1', 'EA1955_s12_2']
Reference: (not in gold / fresh)
Top 5: ['EA1955_s63A_3', 'IRA1967_s20_1A', 'TLB1980_r12_4', 'EA1955_s13_1', 'EA1955_s40_6']

### run 1: B decline | C pass (rescue SUFFICIENT naming EA1955_s13_1)
status answered, cited ['EA1955_s13_1']

In Peninsular Malaysia and Labuan, if you do not serve your notice period, the source provides that you may terminate the contract without notice — or without waiting for notice already given to expire — by paying the other party an **indemnity** equal to the wages that would have accrued during the notice period or its unexpired part [1].

## Point not covered
- GetRight did not find a provision on what happens if you neither serve the notice nor pay the indemnity.

### run 2: B decline | C pass (rescue SUFFICIENT naming EA1955_s13_1)
status answered, cited ['EA1955_s13_1']

In Peninsular Malaysia and Labuan, if you do not serve your notice period, the source provides that you may terminate the contract without notice by paying your employer an indemnity equal to the wages that would have accrued during the notice period [1]. If notice has already been given, you may stop before it expires by paying the wages for the unexpired part of the notice [1].

## The same rule for your employer
- Your employer has the same option: it may terminate without notice, or without waiting for notice to expire, by paying you the equivalent wages [1].

GetRight did not find a provision in the sources on what happens if you neither serve notice nor pay the indemnity.


## supplementary F5 (in_scope, region peninsular) gate score 0.019308086195651518
Q: What are my rights if my employer retrenches me?
Understood: What are my rights if my employer retrenches me?
Expected: ['EA1955_s60N', 'TLB1980_r4_1', 'TLB1980_r6_1', 'IRA1967_s20_1', 'EA1955_s12_3']
Reference: (not in gold / fresh)
Top 5: ['EA1955_s60N', 'IRA1967_s4_1', 'EA1955_s60E_1', 'TLB1980_r4_4', 'IRA1967_s12A_6']

### run 1: B pass | C pass (rescue SUFFICIENT naming EA1955_s60N)
status answered, cited ['EA1955_s60N', 'ICA2025_1942_p41', 'ICA2025_1910_p59', 'TLB1980_r4_4', 'EA1955_s60E_1']

If your employer retrenches you because of redundancy, the Employment Act protects you in one specific way: your employer must not terminate your services as a local employee unless it has first terminated all foreign employees it employs in a capacity similar to yours [1]. The sources also show that in one case the Industrial Court accepted that an employer has the right to reorganise its business as it thinks best for economy or convenience [2][3].

## Termination benefits
- You are **not entitled to any termination benefits payment** if you leave your employer's service before your notice expires, either without your employer's prior consent (which must not be unreasonably withheld) or without making the payment to your employer in lieu of notice [4].
- GetRight did not find a provision on how much retrenchment or termination benefit is payable, or on the procedure for challenging a retrenchment.

## Annual leave when your contract ends
- If your contract of service terminates before you have completed twelve months of continuous service in that year, your paid annual leave entitlement is in direct proportion to the number of completed months of service [5].
- Any fraction of a day of leave that is **less than half a day is disregarded**, and a fraction of **half a day or more counts as one day** [5].
- You lose that leave entitlement if you were absent from work without your employer's permission and without reasonable excuse for **more than 10% of the working days** in the twelve months concerned [5].

## Reorganising the business
- In one case the Industrial Court held that every employer has the right to reorganise its business in any manner for the purpose of economy or convenience, and that the law recognises a company's right to organise its business in the manner it considers best [2][3].

### run 2: B pass | C pass (rescue SUFFICIENT naming EA1955_s60N)
status answered, cited ['EA1955_s60N', 'TLB1980_r4_4', 'ICA2025_1942_p41', 'ICA2025_1910_p59']

If you are retrenched in Peninsular Malaysia or Labuan, the one protection the sources spell out is about **who goes first**: your employer must not terminate your services as a local employee unless it has first terminated the services of all foreign employees it employs in a similar capacity [1]. GetRight did not find a provision in these sources on the amount of retrenchment or termination benefits payable to you.

## The order your employer must follow
- Where a redundancy requires your employer to reduce its workforce, the comparison is between you (a local employee) and foreign employees in a **similar capacity** to yours [1].
- This rule applies in Peninsular Malaysia and Labuan [1].

## Termination benefits
- GetRight did not find a provision on the amount or calculation of termination benefits on retrenchment.
- One regulation only deals with losing such benefits: you would not be entitled to a termination benefits payment if you leave before any notice your employer has given you expires [2] — and that applies only where you leave without your employer's prior consent (which must not be unreasonably withheld) or without making a payment to your employer in lieu [2].

## Your employer's right to reorganise
- In one case, the Industrial Court referred to the view that every employer has the right to reorganise its business in any manner for the purpose of economy or convenience, and that the law recognises a company's right to organise its business as it considers best [3][4]. This is how the court reasoned in that case, not a general rule stated by the sources.


## supplementary GH-IS-09 (in_scope, region peninsular) gate score 0.02970375033937923
Q: I've handed in my resignation and I'm working out my one month. Will my last pay come on the usual payday or on my last day?
Understood: I've handed in my resignation and I'm working out my one month. Will my last pay come on the usual payday or on my last day?
Expected: ['EA1955_s20']
Reference: (not in gold / fresh)
Top 5: ['EA1955_s19_1', 'EA1955_s19_2', 'EA1955_s59_3', 'TLB1980_r12_1', 'TLB1980_r6_1']

### run 1: B pass | C pass (rescue SUFFICIENT naming EA1955_s19_1)
status answered, cited ['EA1955_s19_1', 'EA1955_s19_2', 'TLB1980_r12_1', 'TLB1980_r6_1']

Your employer does not have to pay your final wages on your last day. The deadline is **not later than the seventh day after the last day of your wage period** [1], so if your normal payday falls within that window your last pay can come then, but if your normal payday falls later, paying then would be late [1]. GetRight did not find a provision requiring final wages to be paid on your last day of work.

## If your final pay includes rest day, public holiday or overtime pay
- Wages for work on a rest day, on a gazetted public holiday, and overtime are not subject to the seven-day rule; they must be paid **not later than the last day of the next wage period** [2].

## If a termination or lay-off benefit is also paid
- Where a termination or lay-off benefits payment is made (other than under a decision of the Director General), your employer must at the same time give you a **written statement** of the amount and how it was calculated [3].
- The minimum amounts in the Regulations are set by length of continuous service: **ten days' wages** per year if employed less than two years, **fifteen days' wages** per year for two to under five years, and **twenty days' wages** per year for five years or more, pro-rated for an incomplete year to the nearest month [4].

### run 2: B pass | C pass (rescue SUFFICIENT naming EA1955_s19_1)
status answered, cited ['EA1955_s19_1', 'EA1955_s19_2']

Your ordinary wages for the final wage period must be paid **not later than the seventh day after the last day of that wage period** [1] — so the law sets a deadline, not a requirement that the money arrive on your last day of work.

## If your final pay includes overtime or holiday work

- Pay for work on a rest day, on a gazetted public holiday, and overtime may be paid later: **not later than the last day of the next wage period** [2].
- That means a final payslip can be split across two deadlines, depending on what the payment is for [1][2].

## Timing point not covered

- GetRight did not find a provision stating that your final wages must be paid on your last day of work itself; the rule the sources give is the seven-day deadline after the wage period ends [1].
