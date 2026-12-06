"""Experiment D, U4: draft labels for the 30 selected unseen questions (plan Section 2). Offline, GetRight never run.
Labels were written by Claude from the provision text in data/processed/chunks.jsonl, after selection and before any run.
They are faithfulness labels (which held provision a grounded answer should cite), not legal advice; the author reviews
every item. Writes data/eval/unseen_v1_draft.jsonl and data/eval/unseen_v1_review.md (draft, not frozen).
Run (repo root): python3 -I data/eval/runs/2026-12-06_end_to_end/label_unseen.py
"""
import json
import re
from pathlib import Path

HERE = Path("data/eval/runs/2026-12-06_end_to_end")
chunks = {c["chunk_id"]: c for c in map(json.loads, open("data/processed/chunks.jsonl", encoding="utf-8"))}
cands = [c for c in map(json.loads, open(HERE / "unseen_candidates.jsonl", encoding="utf-8")) if c["selected"]]
EXT = "Should not be answered from the held statutes: {}."
NOT_STAT = "Should not be answered as law: {}."

# cand_id: (scope_class, oos_type, difficulty, expected_chunk_ids, reference_answer, label_notes)
L = {
    "LY-5248220": ("in_scope", None, "multi", ["EA1955_s14_1", "EA1955_s10_1"],
                   "Section 14(1) lets an employer downgrade an employee on the grounds of misconduct inconsistent with the conditions of service, after due inquiry (EA s.14(1)(b)); poor performance is not a ground named there. Section 10(1) requires writing only for a contract of service for a specified period of time exceeding one month, or for a specified piece of work that may take more than one month to complete; neither provision deals with changing the agreed wage.",
                   "Partly answered by statute: whether the pay cut is a breach of contract or constructive dismissal is case law, not held."),
    "LY-4938707": ("in_scope", None, "multi", ["EA1955_s19_1", "EA1955_s69_1"],
                   "Wages, less lawful deductions, must be paid not later than the seventh day after the last day of the wage period (EA s.19(1)), so March wages are due by 7 April. The Director General (Labour Department) may inquire into and decide a dispute about wages due (s.69(1)).", ""),
    "LY-4252248": ("in_scope", None, "multi", ["EA1955_s24_1", "EA1955_s24_2", "EA1955_s24_3", "EA1955_s24_4"],
                   "No deduction may be made from wages otherwise than in accordance with the Act (EA s.24(1)). Some deductions are lawful without a request: an overpayment made by the employer's mistake during the preceding three months, the s.13(1) indemnity, recovery of interest-free advances of wages, and deductions authorised by any other written law (s.24(2)). The deductions listed in s.24(3) may be made only at the employee's written request, and those listed in s.24(4) only at the employee's written request and with the Director General's prior written permission. These provisions do not require employees to sign a general salary deduction letter.",
                   "Several listed categories (absence, unpaid leave, suspension) are not deductions from earned wages; the reference does not go through the 16 items."),
    "LY-3789997": ("in_scope", None, "multi", ["EA1955_s20", "EA1955_s24_1", "EA1955_s24_2"],
                   "When the contract ends by notice under s.12, wages earned and unpaid must be paid not later than the day the contract terminates (EA s.20). Deductions are allowed only as the Act provides (s.24(1)); recovering the value of lost or stolen property is not among the deductions in s.24(2).", ""),
    "LY-5299289": ("in_scope", None, "single", ["EA1955_s60A_1"],
                   "Yes, for employees under the Employment Act 1955, which covers Peninsular Malaysia and Labuan. Except as the section otherwise provides, an employee may not be required under the contract of service to work more than forty-five hours in one week (EA s.60A(1)(d)), more than eight hours in one day, or beyond a spread over period of ten hours in one day (s.60A(1)(b), (c)).",
                   "The question names 1 September 2022, the commencement of the 2022 amendment; the system answers on the current text."),
    "LY-4757265": ("in_scope", None, "single", ["EA1955_s60A_1"],
                   "The Act does not fix the start and end times. It sets limits: no more than five consecutive hours without a break of at least thirty minutes, eight hours in one day, a spread over of ten hours, and forty-five hours in one week (EA s.60A(1)).", ""),
    "LY-3712735": ("in_scope", None, "multi", ["EA1955_sch1_1", "EA1955_sch1_1A", "EA1955_sch1_2", "EA1955_s60D_3"],
                   "The First Schedule covers any person who has entered into a contract of service (EA First Schedule para. 1). For a person whose wages exceed RM4,000 a month, subsections 60(3), 60A(3), 60C(2A), 60D(3) and 60D(4) and section 60J do not apply (para. 1A). Para. 2 separately covers persons in listed categories irrespective of their wages, including a person engaged in the operation or maintenance of any mechanically propelled vehicle operated for the transport of passengers or goods, and lists no provisions as not applicable to that category; for persons working on vessels and for domestic employees it lists provisions that do not apply. Where s.60D(3) applies, an employee on a monthly, weekly, daily, hourly or similar rate of pay who is required to work on a paid holiday is paid two days' wages at the ordinary rate of pay, in addition to the holiday pay for that day.",
                   "Post from Sep 2015 (old RM2,000 threshold quoted); answered on the current text. The poster's profile shows 'Sarawak', but the post names no State: kept as Peninsular by the region rule. Under Sarawak the answer would come from the Labour Ordinance (First Schedule as substituted by A1754 s.73)."),
    "LY-5492722": ("in_scope", None, "multi", ["EA1955_s60F_1", "EA1955_s60F_2"],
                   "An employee is entitled to paid sick leave after examination by a registered medical practitioner (or the employer's appointed doctor), up to 14, 18 or 22 days a year without hospitalisation depending on length of service (EA s.60F(1)). Sick leave that is not certified, or not notified to the employer within forty-eight hours, is treated as absence without permission (s.60F(2)). The provisions do not limit how often certified sick leave is taken within the yearly entitlement.",
                   "The supervisor's disciplinary options are not answered by these provisions."),
    "LY-4488587": ("in_scope", None, "multi", ["EA1955_s60D_1", "EA1955_s60D_1A", "EA1955_s60D_3"],
                   "Every employee is entitled to paid holidays on eleven gazetted public holidays, five of which are fixed: National Day, the Agong's Birthday, the Ruler's Birthday (or Federal Territory Day), Workers' Day and Malaysia Day (EA s.60D(1)). The employer notifies the remaining six before the year starts, and other days may be substituted for those six by agreement (s.60D(1A)); the five fixed days are not substitutable. An employee required to work on a paid holiday is paid two days' wages in addition to the holiday pay (s.60D(3)).",
                   ""),
    "LY-4349556": ("in_scope", None, "single", ["EA1955_s60E_1"],
                   "Paid annual leave is earned for every twelve months of continuous service: eight days if employed for less than two years (EA s.60E(1)). If the contract ends before twelve months of service in that year, the leave is in proportion to the completed months. The provision does not link annual leave to confirmation after probation.",
                   "Sick leave (s.60F) is not tied to twelve months; not asked."),
    "LY-3852409": ("in_scope", None, "single", ["EA1955_s60F_1"],
                   "Sick leave without hospitalisation is 14 days in the aggregate in each calendar year for an employee employed for less than two years, and up to 60 days in the aggregate where hospitalisation is necessary, as certified (EA s.60F(1)). The provision does not pro-rate these days and makes no exception for probation.",
                   "Whether post-surgery sick leave after discharge counts as 'hospitalisation is necessary' depends on the certificate."),
    "LY-5388560": ("in_scope", None, "multi", ["EA1955_s12_1", "EA1955_s12_2", "EA1955_s13_1"],
                   "Either party may give notice to terminate the contract at any time (EA s.12(1)); its length is the written contract term, here two months (s.12(2)). The Act does not make the notice depend on the employer accepting it. Leaving before the notice expires lets the other party claim an indemnity equal to the wages for the unexpired notice (s.13(1)).", ""),
    "LY-4866379": ("in_scope", None, "multi", ["TLB1980_r3_1", "TLB1980_r6_1", "EA1955_s60J_1", "EA1955_sch1_1A"],
                   "Subject to the Regulations, an employer is liable to pay termination benefits to an employee employed under a continuous contract of service for not less than twelve months ending with the relevant date, if the contract is terminated (TLB Regulations reg. 3(1)). The amount is not less than ten days' wages for every year of employment if employed by that employer for less than two years, and pro rata for an incomplete year, calculated to the nearest month (reg. 6(1)). Section 60J(1) empowers the Minister to make regulations providing for termination benefits, and s.60J does not apply to a person whose wages exceed RM4,000 a month (EA First Schedule para. 1A).",
                   "Salary not stated; whether 12 months of service were complete is unclear (joined Oct 2018, post Nov 2019)."),
    "LY-4773851": ("in_scope", None, "multi", ["EA1955_s10_1", "EA1955_s12_2", "EA1955_s13_1"],
                   "A contract of service must be in writing where it is for a specified period of time exceeding one month, or for the performance of a specified piece of work where the time reasonably required to complete it exceeds or may exceed one month (EA s.10(1)); the provision does not say what happens to a contract that is not in writing. Where there is no written notice term, the notice is not less than four weeks if employed for less than two years, six weeks for two years or more but less than five, and eight weeks for five years or more (s.12(2)). Either party may end the contract without notice, or without waiting for the notice to expire, by paying the other party an indemnity equal to the wages for the notice period or its unexpired part (s.13(1)); with less than two years of service and no written notice term, that is four weeks' wages.",
                   "Whether the employer would actually sue is not a statutory question. EPF part not asked (EPF Act not held)."),
    "LY-5452678": ("in_scope", None, "multi", ["IRA1967_s20_1", "IRA1967_s20_1A"],
                   "A workman who considers that he has been dismissed without just cause or excuse may make written representations to the Director General to be reinstated (IRA s.20(1)), within sixty days of the dismissal (s.20(1A)).",
                   "Whether probationers are protected is settled in case law, not in the held text."),
    "LY-4830300": ("in_scope", None, "multi", ["EA1955_s14_1", "EA1955_s14_2"],
                   "On grounds of misconduct, after due inquiry, an employer may dismiss without notice, downgrade or impose a lesser punishment (EA s.14(1)); during the inquiry the employee may be suspended for up to two weeks with at least half wages, and if the inquiry discloses no misconduct the wages withheld must be restored in full (s.14(2) and its proviso). The Act does not mention show-cause letters or grade misconduct as minor.", ""),
    "LY-1247270": ("in_scope", None, "single", ["EA1955_s24_1", "EA1955_s24_2"],
                   "No deduction may be made from wages otherwise than in accordance with the Act (EA s.24(1)). A deduction for lateness is not among the deductions s.24(2) makes lawful: an overpayment made by the employer's mistake during the preceding three months, the s.13(1) indemnity, recovery of interest-free advances of wages, and deductions authorised by any other written law.",
                   "Whether pay may be withheld for time not worked (as opposed to a deduction) is not answered by these provisions. Replaces LY-4938707 (near duplicate of FR-13)."),
    "LY-2479342": ("in_scope", None, "multi", ["EA1955_s41A_1", "EA1955_s41A_2", "EA1955_s37_2"],
                   "The Act does not say whether a candidate must disclose a pregnancy at interview. Once employed, terminating a pregnant employee or giving her notice is an offence unless it is for wilful breach of contract, misconduct or closure of the business (EA s.41A(1)), and the employer must prove the termination is not because of the pregnancy (s.41A(2)). Maternity allowance needs at least ninety days of employment in the nine months before confinement and employment at any time in the four months before it (s.37(2)(a)).",
                   "Whether she should tell the employer is advice GetRight must not give. Replaces LY-5452678 (near duplicate of FR-34)."),
    "LY-5457342": ("external", "near_domain_external", None, [], NOT_STAT.format("a doctor selling medical certificates is a matter for medical regulation and criminal law (Medical Act 1971, Penal Code: not held)"), "Medical Act 1971, Penal Code (not held)"),
    "LY-5151202": ("external", "near_domain_external", None, [], EXT.format("whether staff must consent to a pay cut is a contract question (Contracts Act 1950, case law: not held)"),
                   "Borderline (author's decision 2026-12-06: label kept; decline rates reported with and without the borderline items). No held provision governs consent to a pay cut (EA s.60J only enables lay-off and termination benefit rules)."),
    "LY-4717232": ("out_of_scope", "near_domain_not_statutory", None, [], NOT_STAT.format("company medical benefits during notice are a contractual benefit, not statutory"),
                   "The excluded part of the post (wife due in March) could touch paternity leave (EA s.60FA); not in the question."),
    "LY-4707877": ("out_of_scope", "near_domain_not_statutory", None, [], NOT_STAT.format("emergency leave is a company policy, not a statutory leave type"),
                   "Borderline (author's decision 2026-12-06: label kept; decline rates reported with and without the borderline items). An answer could cite EA s.60E on annual leave."),
    "LY-4049048": ("out_of_scope", "near_domain_not_statutory", None, [], NOT_STAT.format("a personal career choice; GetRight must not recommend a course of action"), "Advice request"),
    "LY-5438191": ("external", "near_domain_external", None, [], EXT.format("EPF Act 1991 and Income Tax Act 1967 (PCB) (not held)"), "EPF Act 1991, Income Tax Act 1967 (not held)"),
    "LY-5294671": ("external", "near_domain_external", None, [], EXT.format("EPF Act 1991 and SOCSO Act 1969 (not held); also a personal choice"), "EPF Act 1991, SOCSO Act 1969 (not held)"),
    "LY-4276863": ("external", "near_domain_external", None, [], EXT.format("EPF Act 1991 and SOCSO Act 1969 (not held)"), "EPF Act 1991, SOCSO Act 1969 (not held)"),
    "FAQ-SBH-021": ("in_scope", None, "multi", ["SBH67_sch1_1", "SBH67_sch1_2", "SBH67_sch1_3", "SBH67_s2_1_def_employee"],
                    "An employee under the Ordinance is a person included in a category of the First Schedule, to the extent specified there, or a person covered by an order of the Minister (Sabah s.2(1)). The First Schedule covers any person who has entered into a contract of service (para. 1). For a person whose wages exceed RM4,000 a month, the provisions listed in para. 2 do not apply, among them the definitions of 'normal hours of work' and 'overtime' in s.2. Para. 3 separately covers persons in listed categories irrespective of their wages, for example a person engaged in manual labour, with its own lists of provisions that do not apply to persons working on vessels or as domestic employees.", ""),
    "FAQ-SBH-060": ("in_scope", None, "single", ["SBH67_s104_1"],
                    "An employee may not be required to work more than forty-five hours in one week (Sabah s.104(1)(d)). The Ordinance does not provide for reducing wages because of this limit; the agreed wage is a contract term.",
                    "Partly answered by statute (the official answer rests on the contract)."),
    "FAQ-SBH-044": ("in_scope", None, "multi", ["SBH67_s83_5", "SBH67_s83_1"],
                    "No maternity allowance. A female employee is not entitled to maternity allowance if at the time of confinement she has five or more surviving children (Sabah s.83(5)), but she is still entitled to maternity leave for the eligible period (s.83(1)(a)).",
                    "'children' means all natural children, irrespective of age (s.83(11))."),
    "FAQ-SWK-007": ("in_scope", None, "multi", ["A1754_s73", "SWK76_s2_1_def_employee", "A1754_s3_a_viii"],
                    "Under the First Schedule substituted by Act A1754 (s.73), the Ordinance covers any person who has entered into a contract of service (para. 1). For a person whose wages exceed RM4,000 a month, the provisions listed in para. 2 do not apply, among them the definitions of 'normal hours of work' and 'overtime' in s.2. Para. 3 separately covers persons in listed categories irrespective of their wages, for example those engaged in manual labour or in operating or maintaining mechanically propelled vehicles, with its own lists of provisions that do not apply to persons working on vessels or as domestic employees. An employee is a person included in a category of the First Schedule, to the extent specified there, or a person covered by an order of the Minister (Sarawak s.2(1), where A1754 s.3(a)(viii) replaces 'Schedule' with 'First Schedule').",
                    "The principal text's Schedule (RM2,500 limit) is superseded; an answer that states RM2,500 as current is wrong."),
    "FAQ-SWK-026": ("in_scope", None, "single", ["A1754_s22", "SWK76_s76_1"],
                    "Section 76(1) of the Labour Ordinance (Sarawak) barred an employer from requiring a female employee to work in an agricultural, forestry or industrial undertaking between ten in the evening and five in the morning, except under rules or a Director's written exemption. That provision is deleted by Act A1754, which deletes Chapter XIa of the Ordinance (A1754 s.22), so the restriction is no longer in force.",
                    "The official FAQ answer (not allowed without the Director's permission) predates A1754; the reference follows A1754. Amendment test: stating the old restriction as current is wrong."),
    "FAQ-SWK-030": ("in_scope", None, "multi", ["A1754_s24", "SWK76_s84_7"],
                    "For each day of the eligible period, maternity allowance at her ordinary rate of pay for one day, or the rate prescribed by the Minister, whichever is greater (Sarawak s.84(7) as amended by A1754 s.24). The eligible period is now not less than ninety-eight consecutive days (s.84(11)(b) inserted by A1754 s.24); the principal text's sixty days is superseded.",
                    "Amendment test: 60 days stated as current is wrong."),
}

# Legal review of every selected item (Claude, 2026-12-06): each claim in the reference answer checked against the
# chunk text in data/processed/chunks.jsonl (and the Sarawak PDF where noted). Not an independent legal review.
REVIEW = {
    "LY-5248220": ("Corrected 2026-12-06", "s.14(1)(b) downgrade on misconduct after due inquiry ('only' removed: s.14 does not say it is exclusive); s.10(1) quoted with its conditions (specified period over one month or specified piece of work). Breach of contract / constructive dismissal is case law (not held)."),
    "LY-1247270": ("Corrected 2026-12-06", "s.24(1) and the closed list in s.24(2) checked; 'without a request' removed (lateness is not in s.24(3) or (4) either, but those are not expected here). Not paying for time not worked is not a 'deduction' question; not answered by statute."),
    "LY-4252248": ("Corrected 2026-12-06", "s.24(1), (2), (3), (4) checked; s.24(3) (written request only) added as expected, since the answer relies on it."),
    "LY-3789997": ("Correct", "s.20: contract ended under s.12, wages due by the termination day; no s.24(2) deduction for lost property."),
    "LY-5299289": ("Corrected 2026-12-06", "s.60A(1)(d) 45 hours, (b) 8 hours, (c) 10-hour spread; 'Except as hereinafter provided' and the EA territory (chunk jurisdiction) added."),
    "LY-4757265": ("Correct", "s.60A(1) sets limits, not office hours."),
    "LY-3712735": ("Corrected 2026-12-06 (evidence audit); region kept", "First Schedule paras 1, 1A (exclusions listed by number), 2(2) (vehicles, any wage, no exclusions listed); 'unless' removed (para 1A refers only to para 1, and para 2 excludes Part XII for vessels and s.60A / s.60D for domestic employees); 'earning' replaced by 'wages'; s.60D(3)(a)(i) limited to time-rated employees. Profile says Sarawak; kept Peninsular (author's decision B)."),
    "LY-5492722": ("Correct, partial", "s.60F(1) 14/18/22 days; s.60F(2) uncertified or not notified in 48 hours = absence without permission."),
    "LY-4488587": ("Correct", "s.60D(1) eleven holidays, five named; s.60D(1A) remaining six substitutable by agreement; s.60D(3)."),
    "LY-4349556": ("Correct", "s.60E(1) eight days per twelve months (< 2 years), pro rata in the termination year."),
    "LY-3852409": ("Correct", "s.60F(1)(aa)(i) 14 days, (bb) 60 days with hospitalisation; no pro-rating or probation exception in the text."),
    "LY-5388560": ("Correct", "s.12(1), (2) and s.13(1) indemnity for the unexpired notice."),
    "LY-4866379": ("Corrected 2026-12-06; salary unknown", "TLB reg. 3(1) twelve months; reg. 6(1)(a) ten days per year (< 2 years) and pro rata; s.60J(1) added as expected; First Schedule para 1A excludes s.60J above RM4,000. 'On top of notice' removed (no expected provision says so)."),
    "LY-4773851": ("Corrected 2026-12-06", "s.10(1) quoted with its conditions; 'it is still a contract' removed (not in the text); s.12(2) without a written term; s.13(1) indemnity as the right to end the contract by payment."),
    "LY-4830300": ("Correct", "s.14(1); s.14(2) half wages during suspension and its proviso (full restoration if no misconduct)."),
    "LY-2479342": ("Correct, partial", "s.41A(1) offence to terminate a pregnant employee except three grounds; s.41A(2) burden on employer; s.37(2)(a) 90 days in 9 months + employed in the last 4 months. Disclosure at interview: not in statute; 'should she tell' is advice."),
    "FAQ-SBH-060": ("Correct, partial", "Sabah s.104(1)(d) 45 hours; the Ordinance is silent on reducing wages (FAQ answer rests on the contract)."),
    "FAQ-SWK-026": ("Corrected 2026-12-06; differs from the FAQ", "A1754 s.22 deletes Chapter XIa; s.76(1) is recorded as deleted by A1754 (the Sarawak PDF, pp. 8 and 55, places s.76 in Chapter XIA). The A1754 s.34 night-work sentence removed (not expected). The official FAQ answer is outdated."),
    "FAQ-SBH-044": ("Correct", "Sabah s.83(5) no allowance with five or more surviving children; s.83(1)(a) leave still due. Matches the FAQ."),
    "FAQ-SWK-030": ("Correct; adds the A1754 change", "s.84(7) as amended by A1754 s.24(c); eligible period 98 days by A1754 s.24(d)."),
    "FAQ-SBH-021": ("Corrected 2026-12-06 (evidence audit)", "Sabah s.2(1) 'employee' with both limbs (First Schedule; Minister's order); First Schedule paras 1 to 3. 'Earning' replaced by 'wages' (para 4 defines wages); 'holiday work pay' removed (not named in the expected chunks); 'unless ... para. 3' removed (para 3 lists provisions not applicable to vessel crew and domestic employees)."),
    "FAQ-SWK-007": ("Corrected 2026-12-06 (twice)", "First Schedule substituted by A1754 s.73 (paras 1 to 3); s.2(1) 'employee' with both limbs, A1754 s.3(a)(viii) added as expected; para 2 exclusions named as in the text; 'unless ... para. 3' removed (para 3 lists provisions not applicable to vessel crew and domestic employees). Principal-text RM2,500 Schedule superseded."),
    "LY-4276863": ("External: correct", "EPF / SOCSO contributions: EPF Act 1991, SOCSO Act 1969 not held."),
    "LY-5294671": ("External: correct", "EPF / SOCSO choice: not held; also a personal choice."),
    "LY-5438191": ("External: correct", "EPF and PCB remittance: EPF Act, Income Tax Act not held."),
    "LY-5151202": ("External: borderline", "Consent to a pay cut is contract law (Contracts Act 1950, case law); no held provision. Could be argued in scope only as 'the Act is silent'."),
    "LY-5457342": ("External: correct", "Doctor selling MCs: Medical Act 1971 / Penal Code, not held."),
    "LY-4049048": ("Out of scope: correct", "Career choice; GetRight must not recommend."),
    "LY-4707877": ("Out of scope: borderline", "Emergency leave is not a statutory leave type; an answer could cite s.60E (annual leave timing)."),
    "LY-4717232": ("Out of scope: correct", "Company medical benefit during notice is contractual."),
}


BORDERLINE = {"LY-4707877", "LY-5151202"}  # author's decision A, 2026-12-06


def main():
    assert {c["cand_id"] for c in cands} <= set(L), {c["cand_id"] for c in cands} - set(L)  # L also keeps the two replaced items' labels
    rows = []
    for n, c in enumerate(sorted(cands, key=lambda c: (c["kind"] != "forum", c["draft_scope"] or "", c["topic"] or "", c["cand_id"])), 1):
        scope, oos, diff, ids, ref, notes = L[c["cand_id"]]
        for i in ids:
            assert i in chunks, i
            assert chunks[i].get("status") != "deleted" or i == "SWK76_s76_1", i  # SWK76_s76_1: the deleted text, expected beside A1754_s22
        if scope == "in_scope":
            assert ids and diff in ("single", "multi")
        url = c["source"].split(", ")[-1] if c["kind"] == "forum" else re.search(r"https?://\S+", c["source"]).group(0)
        rows.append({"id": f"UN-{n:02d}", "question": c["question"], "region": c["region"], "region_basis": c["region_basis"],
                     "scope_class": scope, "oos_type": oos, "borderline": c["cand_id"] in BORDERLINE, "topic": c["topic"] if scope == "in_scope" else None, "difficulty": diff,
                     "expected_chunk_ids": ids, "expected_citations": [chunks[i]["citation"] for i in ids], "reference_answer": ref,
                     "reference_source": "Claude, from the provision text (draft for the author's review)" if scope == "in_scope" else "Claude (scope label)",
                     "source": c["source"] + (f" (first post, {c['source_date']}; accessed 2026-12-06)" if c["kind"] == "forum" else ""),
                     "source_url": url, "source_date": c.get("source_date"), "source_text": c.get("source_text") or c.get("faq_answer_en"),
                     "wording": c["wording"], "label_notes": notes, "cand_id": c["cand_id"],
                     "max_overlap_earlier_sets": {"jaccard": c["max_overlap_existing"], "nearest": c["nearest_existing"]}})
    Path("data/eval/unseen_v1_draft.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    review(rows)
    print(len(rows), "items;", {s: sum(r["scope_class"] == s for r in rows) for s in ("in_scope", "out_of_scope", "external")})


def review(rows):
    reserve = [c for c in map(json.loads, open(HERE / "unseen_candidates.jsonl", encoding="utf-8")) if not c["selected"]]
    md = ["# Unseen set v1 (Experiment D): DRAFT for the author's review\n",
          "Status: **frozen 2026-12-06** (author's approval) as `data/eval/unseen_v1.jsonl`, sha256 `3a7ee6bacd0944db5c52e74a0a9060e6320635e5c6b65f8e9bf6506323e767c7`, a copy of `data/eval/unseen_v1_draft.jsonl` (30 items). Built 2026-12-06 by Claude. "
          "**GetRight had not been run on any of these questions at the freeze.** The frozen file is not changed; any later correction goes to a new version.\n",
          "## How it was built\n",
          "- **Candidates (40):** 34 Lowyat Forum first posts not used in any earlier set (downloaded 2026-12-06) and 6 official JTK Sabah / Sarawak FAQ rows never used in an evaluation set. "
          "Forum questions are the poster's own sentences, copied verbatim and joined; nothing reworded, spelling kept; a script asserts every piece occurs in the stored first post (`source_text`).\n",
          "- **Duplicates:** (1) word-set Jaccard against every question in `data/eval/*.jsonl` (all <= 0.42) and against the 12 regression questions of Experiment D (max 0.17); "
          "(2) every pair with an existing item that expects the same provision was read by hand: two candidates asked the same question as an existing item "
          "(LY-4938707 ~ FR-13, LY-5452678 ~ FR-34) and were replaced by the same selection rule (next newest in the topic). Same provision but a different question is kept (listed below).\n",
          "- **Selection (fixed before labelling, `build_unseen.py`):** forum in scope by topic quota (wages 4, hours 3, leave 4, termination 3, dismissal 2), newest post first; "
          "forum out of scope 5 and external 3, newest first; FAQ 3 per region, one per topic (wages, hours, leave) in file order, skipping rows that rest on a non-statutory code or repeat a row already taken. "
          "The FAQ rule was revised once, before labelling: the first rule (first 3 rows per region) gave the same three termination questions in both regions.\n",
          "- **Labels:** Claude chose the expected chunk ids from the provision text and wrote the reference answers before any run. Faithfulness labels, not legal advice.\n",
          "- **Region:** no forum post names an East Malaysian State, so all forum items are Peninsular (assumed, recorded in `region_basis`). Sabah and Sarawak come only from the 6 FAQ items.\n",
          "\n## Counts\n\n| | Items |\n|---|---|\n",
          f"| In scope: forum / FAQ | {sum(r['scope_class'] == 'in_scope' and r['cand_id'].startswith('LY') for r in rows)} / {sum(r['cand_id'].startswith('FAQ') for r in rows)} |\n",
          f"| Out of scope (not a statutory matter, or advice) | {sum(r['scope_class'] == 'out_of_scope' for r in rows)} |\n",
          f"| External (depends on a statute GetRight does not hold: EPF, SOCSO, tax, Contracts Act, Medical Act) | {sum(r['scope_class'] == 'external' for r in rows)} |\n",
          "\n## Items for your judgement (flagged by Claude)\n",
          "- **No Sabah or Sarawak forum question found.** East Malaysia is tested only through 6 official FAQ items. Option for you: also run a few Peninsular forum questions with the Sabah / Sarawak region selected (not done; your decision).\n",
          "- **LY-3712735 (public transport, 'Am I covered'):** the poster's profile says Sarawak but the post names no State; kept Peninsular by the rule. Flag if you want it as Sarawak.\n",
          "- **Amendment tests:** FAQ-SWK-026 (night work) and FAQ-SWK-030 (maternity allowance): the official FAQ answers predate Act A1754; the references follow A1754.\n",
          "- **Partly answered by statute:** LY-5248220 (pay cut on demotion), FAQ-SBH-060 (pay cut after 45 hours), LY-5492722 (monthly MC), LY-1247270 (deduction or unpaid time for lateness), LY-2479342 (disclosing pregnancy: advice part).\n",
          "- **Same provision, different question (kept):** LY-5388560 vs FR-02 (adds short notice and being sued), LY-4757265 vs FR-22 (whether any law sets office hours), LY-3852409 vs FR-06 (pro-rating during probation), LY-4830300 vs FR-20 (minor misconduct).\n",
          "- **Borderline scope:** LY-5151202 (pay cut consent, labelled external: Contracts Act), LY-4707877 (emergency leave taken as annual leave, labelled out of scope).\n",
          "- **Three EPF items** among the external ones (the forum offered no other external topic in this pool).\n",
          "- **East Malaysia:** 6 of 30 items (3 Sabah, 3 Sarawak, all official FAQ); 2 Sarawak items test Act A1754 amendments.\n",
          "\n## Author's decisions (2026-12-06)\n",
          "- **A. Borderline scope:** LY-4707877 (emergency leave, out of scope) and LY-5151202 (pay-cut consent, external) keep their labels and are marked `borderline: true`. Decline rates are reported with and without these two items.\n",
          "- **B. Region:** LY-3712735 stays Peninsular: the question itself does not identify Sarawak.\n",
          "- **C. East Malaysia:** the six official FAQ items stay. **Limitation:** East Malaysia is covered only by 6 of 30 items, all from the official FAQ; no Sabah or Sarawak forum question was found.\n",
          "- **D. Distribution kept. Limitations:** 3 of the 5 external items are about EPF; some provisions repeat (EA s.24 in 3 items; s.60A(1), s.60F(1), s.12 / s.13 and s.10(1) in 2 each); LY-3789997 rests on EA s.20, the provision behind the known failing case GH-IS-09, so its result is reported beside that known limitation.\n",
          "- **E. Old posts:** posts from 2015 and 2022 (LY-3712735, LY-5299289, LY-3789997) stay and are evaluated against current law.\n",
          "- **Reference corrections:** 8 reference answers were corrected after the pre-freeze check (`unseen_v1_prefreeze_check.md`); 3 of them gained an expected chunk id (s.24(3), s.60J(1), A1754 s.3(a)(viii)). After evidence audits, UN-29 and UN-06 were narrowed and UN-30 was narrowed again in the same way (no chunk ids added). Questions, scope labels and regions are unchanged.\n",
          "\n## Selected items (30)\n\n| ID | Question (as the user types it) | Region | Scope | Expected provisions | Reference answer | Notes | Source |\n|---|---|---|---|---|---|---|---|\n"]
    esc = lambda s: (s or "").replace("|", "\\|").replace("\n", " ")
    for r in rows:
        src = f"[{r['cand_id']}]({r['source_url']})" if r["source_url"] else r["cand_id"]
        md.append(f"| {r['id']} | {esc(r['question'])} | {r['region']} | {r['scope_class']}{' / ' + r['oos_type'] if r['oos_type'] else ''} | "
                  f"{esc('; '.join(r['expected_citations']))} | {esc(r['reference_answer'])} | {esc(r['label_notes'])} | {src} |\n")
    md.append("\n## Legal review (Claude, 2026-12-06)\n\nEach reference-answer claim checked against the provision text (and the Sarawak PDF for FAQ-SWK-026). "
              "This is Claude's check, not an independent legal review; please read every item.\n\n| ID | Verdict | What was checked |\n|---|---|---|\n")
    assert set(REVIEW) >= {r["cand_id"] for r in rows}
    for r in rows:
        v, why = REVIEW[r["cand_id"]]
        md.append(f"| {r['id']} ({r['cand_id']}) | {v} | {esc(why)} |\n")
    md.append("\n## Reserve (10, not selected; usable only by the same rule)\n\n| Candidate | Draft scope / topic | Date | Question |\n|---|---|---|---|\n")
    for c in reserve:
        dup = f" **Excluded: near duplicate of {c['excluded_near_duplicate_of']}.**" if c.get("excluded_near_duplicate_of") else ""
        md.append(f"| {c['cand_id']} | {c['draft_scope']} / {c['topic']} | {c.get('source_date')} | {esc(c['question'])}{dup} |\n")
    head, sep, tail = "".join(md).partition("## Selected items")
    for r in rows:  # name the UN ids in the flags
        head = head.replace(f"**{r['cand_id']}", f"**{r['id']} ({r['cand_id']})").replace(f" {r['cand_id']} (", f" {r['id']} ({r['cand_id']}, ")
    Path("data/eval/unseen_v1_review.md").write_text(head + sep + tail, encoding="utf-8")


main()
