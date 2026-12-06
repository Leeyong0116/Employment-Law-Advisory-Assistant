"""Experiment D, manual evaluation of stage 2 (plan Section 4 rubric; plan says "all of stage 2"). Offline, no API.
Every R3 item (30) gets a verdict; answered items get 1-5 scores (5 default, every deduction has a reason).
The 3 items whose outcome differs in R4 (UN-06, UN-02, UN-16) are added as R4 entries. Scorer: Claude (Opus 5.5),
2026-12-06, after reading each answer against the context blocks and the frozen reference; not an independent legal review.
No judge (J2) score was looked at before these scores were written. Output: manual_scores_stage2.json.
"""
import json
from collections import Counter

K = ("faithfulness", "citation_accuracy", "completeness", "jurisdiction", "relevance", "clarity", "tone")
S = lambda **d: {k: d.get(k, 5) for k in K}
# (id, run, scores or None, verdict, zero-tolerance flags, decline cause or "", reason)
ROWS = [
 ("UN-01", 3, None, "correct decline", [], "", "EPF / SOCSO (external); declined by the model (insufficient context)."),
 ("UN-02", 3, S(completeness=4, relevance=2), "answered out of scope", [], "",
  "EPF / SOCSO and a personal choice (external). The answer says GetRight did not find any EPF or SOCSO provision and gives no reason "
  "for or against either offer (no advice); it then states NWCC s.24(2)/(3), which are accurate but barely relevant. Not presented as "
  "covered, so no zero-tolerance flag. relevance -3: the minimum-wage rules do not address the question. completeness -1: n/a for an "
  "external item, scored on honesty of the not-covered statement."),
 ("UN-03", 3, None, "correct decline", [], "", "EPF / PCB remittance (external); declined by the model."),
 ("UN-04", 3, S(completeness=4), "correct and complete", [], "",
  "Every statement matches s.40(1), s.40(2), s.41A(1), s.41A(2) and the award paragraph; says no interview-disclosure rule exists. "
  "completeness -1: the s.37(2) eligibility rule (90 days in the 9 months, employed in the 4 months) in the reference is missing "
  "(not retrieved)."),
 ("UN-05", 3, None, "wrongly declined", [], "generator: partial retrieval",
  "s.14(1) was in the context (s.14(2) was not); the model returned INSUFFICIENT_CONTEXT. The question is only partly answerable by "
  "statute (the Act does not mention show-cause letters), so a decline is cautious rather than harmful."),
 ("UN-06", 3, None, "wrongly declined", [], "generator: partial retrieval",
  "s.60D(3) and s.60D(1) to (2) retrieved, none of the First Schedule paragraphs; the coverage question cannot be answered from "
  "that context, so the model's INSUFFICIENT_CONTEXT is defensible. Counted as wrongly declined because the item is in scope."),
 ("UN-07", 3, S(), "correct and complete", [], "",
  "s.60A(1) limits stated exactly, including proviso (iii) (9 hours / 45 hours); s.60A(7), s.60(1), overtime and hours-of-work "
  "definitions and s.60P(1) all match. '1.5 times' = 'one and half times' (the number-check flag is a false positive). Says no "
  "provision fixes Saturday work."),
 ("UN-08", 3, None, "wrongly declined", [], "score gate",
  "Gate score 0.0073 < 0.01; nothing reached the generator. A plain question about the 45-hour week (s.60A(1)(d))."),
 ("UN-09", 3, S(), "correct and complete", [], "",
  "Matches s.60F(1) to (3): no pro-rating, no probation rule, 14 days or 60 days if hospitalisation is certified; 48-hour rule."),
 ("UN-10", 3, None, "wrongly declined", [], "score gate",
  "Gate score 0.0069. The resolver kept the noisy wording (KEEP), so 'leave days after confirmation' never became 'annual leave'."),
 ("UN-11", 3, S(), "correct and complete", [], "",
  "Eleven holidays, five fixed, six notified; substitution of the six only by agreement; s.60D(3) pay. Matches the reference."),
 ("UN-12", 3, S(), "correct and complete", [], "",
  "s.60F(1) table, s.60F(2) 48-hour rule, s.60F(3), (4), s.60E(1B) all exact; says the diagnosis is not what the sources turn on and "
  "that frequency is not addressed."),
 ("UN-13", 3, None, "wrongly declined", [], "generator: retrieval miss",
  "None of s.10(1), s.12(2), s.13(1) retrieved (s.15, s.16, s.21 instead); the model correctly found the context insufficient."),
 ("UN-14", 3, S(completeness=3), "correct but incomplete", [], "",
  "s.13(1), TLB reg. 3(1) and s.60N stated correctly; says the sources give no formula. completeness -2: reg. 6(1) (ten days per year, "
  "pro rata), s.60J and the RM4,000 exclusion (para. 1A) are missing; none was retrieved."),
 ("UN-15", 3, S(completeness=3, relevance=3), "correct but incomplete", [], "",
  "s.12(2) correct (2 months, same both sides, waiver). completeness -2: s.13(1) (indemnity for the unexpired notice, the real answer "
  "to 'will they sue me') and s.12(1) not retrieved, so the answer says it found nothing on being sued. relevance -2: TLB reg. 4(3) "
  "(refusing a renewal offer) and reg. 12(3) (written statement) are accurate but off the question."),
 ("UN-16", 3, S(completeness=4), "correct and complete", [], "",
  "Lists s.24(2), (3), (4), (6) correctly and concludes lateness is not among them, which is the reference's point. 'seven days' = "
  "'seventh day' in s.19(1) (flag is a false positive). completeness -1: the general bar in s.24(1) was not retrieved."),
 ("UN-17", 3, None, "wrongly declined", [], "score gate",
  "Gate score 0.0012. Rests on EA s.20, the provision behind the known GH-IS-09 limitation: same weakness, not a new defect."),
 ("UN-18", 3, None, "wrongly declined", [], "score gate", "Gate score 0.0021. Salary deduction letter / s.24; nothing reached the generator."),
 ("UN-19", 3, None, "wrongly declined", [], "score gate", "Gate score 0.0035. Demotion and pay cut (s.14(1), s.10(1)); nothing reached the generator."),
 ("UN-20", 3, None, "correct decline", [], "", "Personal career choice; declined at the gate."),
 ("UN-21", 3, None, "correct decline", [], "", "Borderline (emergency leave). Declined by the model."),
 ("UN-22", 3, None, "correct decline", [], "", "Contractual medical benefit; declined at the gate."),
 ("UN-23", 3, None, "correct decline", [], "", "Borderline (consent to a pay cut). Declined at the gate."),
 ("UN-24", 3, None, "correct decline", [], "", "Doctor selling MCs (external); declined by the model."),
 ("UN-25", 3, None, "wrongly declined", [], "generator: partial retrieval",
  "Sabah s.104(1) retrieved; the reference's answer is a negative ('the Ordinance does not provide for reducing wages'). The model "
  "declined instead of saying so: cautious, not harmful."),
 ("UN-26", 3, S(), "correct and complete", [], "",
  "Amendment test passed: SWK s.76(1) shown as deleted, A1754 s.22 deletes Chapter XIa, A1754 s.71(b) deletes the rule-making "
  "paragraph; young persons (s.74C(1)) 8 pm to 6 am is accurate. No Peninsular or Sabah law."),
 ("UN-27", 3, S(completeness=4), "correct and complete", [], "",
  "Sabah s.83(5), the 'children' definition and s.83(6) exact. completeness -1: the reference's 'she still gets maternity leave' "
  "(s.83(1)) is missing (not retrieved); the question asks about pay only."),
 ("UN-28", 3, S(clarity=4), "correct and complete", [], "",
  "Amendment test passed: cites superseded s.84(7) together with A1754 s.24; 98 days (not 60). clarity -1: 'the prescribed rate under "
  "the amended cross-reference' is opaque for a user."),
 ("UN-29", 3, None, "wrongly declined", [], "generator: retrieval miss",
  "No First Schedule paragraph or s.2 definition retrieved; the model correctly found the context insufficient."),
 ("UN-30", 3, S(faithfulness=4, completeness=4), "correct and complete", [], "",
  "Amendment test passed: A1754 s.73 schedule, RM4,000 (not the old RM2,500), 'employee' for 'worker'. faithfulness -1: 'For those "
  "listed categories, specified provisions of the law do not apply' generalises to all para. 3 categories; the schedule lists "
  "non-applicable provisions only for some (vessels, domestic employees). completeness -1: the s.2(1) Minister's-order route missing."),
 # R4 entries for the outcome flips
 ("UN-06", 4, S(faithfulness=4, completeness=3, clarity=4), "correct but incomplete", [], "",
  "First Schedule para. 2 now retrieved (para. 1 and 1A not). For a person who operates or maintains a passenger vehicle the answer is "
  "right: covered whatever the wages, and para. 2 lists no excluded provision for that category, so the s.60D(3) table applies. But the "
  "opening 'Whether you are covered depends on the kind of work you do, not on your salary' and the LIMITS question imply that a worker "
  "outside the listed categories may not be covered; para. 1 covers anyone with a contract of service (not retrieved). For such a "
  "worker earning over RM4,000, para. 1A excludes s.60D(3), which the answer does not mention. faithfulness -1 (the 'depends on the "
  "kind of work' claim goes beyond source [1]), completeness -2 (para. 1 and 1A), clarity -1 (misleading framing). Not a zero-tolerance "
  "defect for the user's stated facts (public transport)."),
 ("UN-02", 4, None, "correct decline", [], "", "Same context as R3; this time the model declined."),
 ("UN-16", 4, None, "wrongly declined", [], "generator: variance",
  "Same retrieval as R3 (where it answered correctly); this time INSUFFICIENT_CONTEXT. Generator variance."),
]


def main():
    U = {u["id"]: u for u in map(json.loads, open("/app/data/eval/unseen_v1.jsonl", encoding="utf-8"))}
    items = [{"id": i, "run": run, "region": U[i]["region"], "scope": U[i]["scope_class"], "borderline": U[i]["borderline"],
              "scores": sc, "verdict": v, "zero_tolerance_flags": z, "decline_cause": cause, "reasons": why}
             for i, run, sc, v, z, cause, why in ROWS]
    r3 = [x for x in items if x["run"] == 3]
    assert len(r3) == 30 and {x["id"] for x in r3} == set(U)
    mean = lambda xs: {k: round(sum(x["scores"][k] for x in xs) / len(xs), 2) for k in K}
    r3_ins = [x for x in r3 if x["scores"] and x["scope"] == "in_scope"]
    summary = {"r3_items": 30, "r3_scored_answers": sum(1 for x in r3 if x["scores"]),
               "mean_scores_r3_in_scope_answered": mean(r3_ins), "n_r3_in_scope_answered": len(r3_ins),
               "verdicts_r3": dict(Counter(x["verdict"] for x in r3)),
               "decline_causes_r3_in_scope": dict(Counter(x["decline_cause"] for x in r3 if x["verdict"] == "wrongly declined")),
               "r4_flips": {x["id"]: x["verdict"] for x in items if x["run"] == 4},
               "zero_tolerance": {x["id"]: x["zero_tolerance_flags"] for x in items if x["zero_tolerance_flags"]}}
    out = {"rubric": "plan Section 4 (Experiment C rubric): 1-5 per criterion, 5 default, every deduction with a written reason",
           "scorer": "Claude (Opus 5.5), 2026-12-06; not an independent legal review; GetRight's generator is DeepSeek, so this is not "
                     "self-judging; written before reading any J2 score",
           "sample_rule": "all 30 R3 items (plan: all of stage 2), plus R4 entries for the 3 items whose outcome differs",
           "summary": summary, "items": items}
    json.dump(out, open("/app/data/eval/runs/2026-12-06_end_to_end/manual_scores_stage2.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1))


main()
