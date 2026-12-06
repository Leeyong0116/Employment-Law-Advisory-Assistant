"""Experiment D, unseen set U1 to U3 (plan Section 2): candidates, overlap check, fixed-rule selection. Offline; GetRight is
never run on these questions. Labels (U4) are added afterwards in unseen_v1_draft.jsonl for the author's review.

Forum questions: Lowyat first posts downloaded 2026-12-06 (first_posts.json); the question is the poster's own sentences,
copied verbatim and joined with a space, nothing reworded; every piece is asserted to occur in the stored first post.
FAQ questions: unused JTK Sabah / Sarawak FAQ rows in data/eval/faq_candidates_all.csv (forum posts name no East Malaysian
State). Per region, 3 rows: for each topic in the order wages, hours, leave, termination, dismissal, the first unused row in
file order with category to_review, until 3 are taken (a topic is reused only when the others have no row left); a row whose
official answer rests on a non-statutory code ("Industrial Harmony", "Code of Conduct") is skipped. Rule revised before any
labelling: the first version (first 3 rows per region) gave the same three termination questions in both regions.
A row is also skipped when it overlaps (> 0.5) a candidate already taken, so the two regions do not get the same question.
Selection (fixed before labelling): forum in scope by topic quota (wages 4, hours 3, leave 4, termination 3, dismissal 2),
newest post first; forum out of scope 5 and external 3, newest first; the rest is the reserve.
Overlap: Jaccard on lower-case word sets against every question in data/eval/*.jsonl (and FAQ rows already taken); above 0.5 is dropped.
Run (repo root): python3 -I data/eval/runs/2026-12-06_end_to_end/build_unseen.py <path to first_posts.json>
"""
import csv
import glob
import json
import re
import sys
from datetime import datetime
from pathlib import Path

OUT = Path("data/eval/runs/2026-12-06_end_to_end")
posts = json.load(open(sys.argv[1], encoding="utf-8"))
norm = lambda s: " ".join(s.split())
words = lambda s: set(re.findall(r"[a-z0-9]+", s.lower()))

# (thread, draft scope, topic, pieces). Scope and topic are drafts for selection; the author reviews them.
FORUM = [
    ("5248220", "in_scope", "wages", ["I work in a startup, for almost a year, no offer letter signed as it is just a verbal agreement of employment, was given a senior exec position, but my performance wasnt up to the company’s expectation, i was told to demoted to junior exec positionwith immediate effect and going to receive a pay cut of RM800 from my salary", "What is done by the company, Is this legal or illegal?"]),
    ("4938707", "in_scope", "wages", ["Now is the 7th of April & my employer still didn't pay my salary.", "Shall I report this to labour office?"]),
    ("4252248", "in_scope", "wages", ["Recently my company HR require us to sign a letter so called Salary Deduction Letter out of sudden within this week. We were told that it is a requirement by the Kementerian Sumber Manusia.", "Is this an official requirement by our Kementerian Sumber Manusia?"]),
    ("3789997", "in_scope", "wages", ["I had resigned from my company 2 months ago.", "The issue here is one company's gadget (asset), under my supervision, was stolen on August 2015, at my office (during raya open house celebration in the office).", "Now, HR said they holding my last salary until i replace the gadget. Is this legal?"]),
    ("1247270", "in_scope", "wages", ["Can a registered company deduct salary for being late? Does the law allow this?"]),
    ("1051251", "in_scope", "wages", ["My ex-boss is holding my last months salary. Is there any law can forbid this action?"]),
    ("5299289", "in_scope", "hours", ["I read news lately that gov announced on working hours that will reduce to 45 hrs starting 1 September 2022 Is this compulsory for each employers in Malaysia?"]),
    ("4757265", "in_scope", "hours", ["My prev office has like 8.30 to 5.30 then every saturday half day alternate. Then other companies esp big ones just like 9 to 6 no sat working.", "Is there a law that determines this?"]),
    ("3712735", "in_scope", "hours", ["I just joined a small public transport company. My boss says I have to work on public holiday. I will not be paid for overtime or any leave. My salary is more than RM2000.", "Am I covered under this MALAYSIA EMPLOYMENT ACT 1955?"]),
    ("1747467", "in_scope", "hours", ["Can somebody tell me which website to refer with regards to the maximum working hours per week for the corporate private sector?"]),
    ("5492722", "in_scope", "leave", ["Every month or so, they take an MC without fail unless it falls on a weekend I suppose.", "On the MC, the reason is stated as stomach pain, gastroenteritis or period paid. Is this an acceptable reason? Can a superior do anything about it at all?"]),
    ("4488587", "in_scope", "leave", ["would like to ask what is actually the minimum amount of public holidays that an employee is entitled for?", "If let's say the employer plans to close his shop during CNY for 10 days. Can the employer say that those 10 days are replacement holidays for the 10 gazetted holidays n ask their employee to work during those gazetted holidays?"]),
    ("4349556", "in_scope", "leave", ["I would like to know is it correct that the labor law said that, after 3-6 months confirmation, there will be no leave days provided. Have to work full 1 year in that particular company only can get \"leave days\"?"]),
    ("3852409", "in_scope", "leave", ["Is mc entitlement prorated or given full 14 days at the start of employment durimg probation. If the employee who is on his third month of employment and has to be admitted to hospital and jas to take mc for 10 days post surgery, is he allowed to utilise the mc entitlement of 14 days"]),
    ("677656", "in_scope", "leave", ["Her probation period is 6 months and as of now, the 6 months probation is not up so she has not been confirmed.", "The supermarket's policy is that any employee who has not yet been confirmed is not allowed sick leave and will be forced to take no pay leave."]),
    ("258629", "in_scope", "leave", ["I got 12.5 days left of annual leaves this year, which is my entitlement right? I recently tendered my resignation on 1st March 2006 and I just got a letter today from the HR dept. saying I only have 5 days left!!!", "So what exactly is my entitlement?"]),
    ("5388560", "in_scope", "termination", ["i just tendered my resignation letter few days ago on 19/6, and i write there i will work until 30/6, because i need to join new company by 3/7. However my boss keep pujuk me ask me to stay & grow with company, so he rejected my resignation letter.", "According to my offer letter, my notice period is 2 months. Since now i only serve 2 weeks, will my company sue me? What will happen to me?"]),
    ("4866379", "in_scope", "termination", ["Due to my company bad performance, they are reducing workforce and my number is up.", "In my employment contract when they hire me, either party can resign or terminate with 1-month notice or 1-month paid salary. Can I get anything else if they terminate me? Is there any minimum compensation by malaysian law that the company need to full fill? Or can they just terminate me by only paying the 1-month salary?"]),
    ("4773851", "in_scope", "termination", ["Upper refused to accept my resignation and threatened to sue me for breach, I felt betrayed when he told me I had to pay 1 month salary penalty if I were to quit now, So can they sue me for breach ? But I never sign any employment contract from them, And I was paid in cash weekly w/o payslip."]),
    ("4184518", "in_scope", "termination", ["My company state that if an employee would like to resign during probationary period, they need to offer a 24 hours notice. if i haven't sign or receive any confirmation letter after my probationary period, does that mean i can tender my resignation between 24 hours?"]),
    ("1516118", "in_scope", "termination", ["I just join for 1 month only", "the company need me to give 2 months notice for resignation even I'm still under probation period.", "What I'm worry is the company will sue me to pay for 2 months salary if i resign without notice.."]),
    ("379602", "in_scope", "termination", ["After the probationary period, this agreement may be terminated by either party by giving two months notice in writing or salary in lieu thereof", "If I opt for the 2nd, can the management reject my option (although I pay the said 2-month salary of mine)?"]),
    ("5452678", "in_scope", "dismissal", ["Recently my friend started a job in a MNC company. This week is his 4th week, and he was terminated on this Monday morning, without performance review/appraisal.", "What can my friend do?"]),
    ("4830300", "in_scope", "dismissal", ["Can Show Cause letter be given for minor misconduct? Such as talking loudly in office or other minor nuisance?", "Is this a show of abusing power of HR, or it is actually ok for HR to pass Show Cause letter haphazardly?"]),
    ("2479342", "in_scope", "dismissal", ["My wife is pregnant 2 months.", "If the company do not ask about pregnancy, should my wife tell them during the interview? What are the consequences if they dont ask and my wife dont tell, and they found out that my wife is pregnant after 1-2 months working for them?"]),
    ("2243352", "in_scope", "dismissal", ["He wants to terminate someone in 24 hours period for conflict of interest and misrepresentation of the company. An investigation was done by the way and he has proof about it.", "As in whether this can be done, and are there any legal implications?"]),
    ("5457342", "out_of_scope", None, ["if a doktor knowingly sell sick leave cert, anything we can do about it?"]),
    ("5151202", "out_of_scope", None, ["Company (owned by a 'famous' tycoon) wants to cut our pay by 30%. Must ALL staff agree for the pay cut to proceed? What if a few refuse?"]),
    ("4717232", "out_of_scope", None, ["If I tender my resignation letter say on Jan and have to serve 2 months notice until march. Does medical benefit still covered during the notice period Feb and March?"]),
    ("4707877", "out_of_scope", None, ["if i apply for Emergency Leave.... can the company deduct my Annual Leave? I always tot they r different.... am i right?"]),
    ("4049048", "out_of_scope", None, ["I was offered a job in a MNC with better pay, prospect and suites my interest more. However, the job was only offered after the second day i had began my current job. So, i was wondering if i should quit the current job or stay with the existing position?"]),
    ("5438191", "external", None, ["My company deducts my income for EPF (Employee Provident Fund) and PCB (Potongan Cukai Berjadual), but the funds are not being deposited into my EPF&PCB account, where should I file a report?"]),
    ("5294671", "external", None, ["I just received a job offer. The initial offer is without epf socso (1 year contract). I asked to have an epf socso also, they agree but will lower a bit the salary. After I calculate, I will loss around rm300 if I take the offer with epf + socso. Is there any good reason that can beat the extra rm300, if I take the offer with epf socso ?"]),
    ("4276863", "external", None, ["My friend just started work as part time (8 hours, 4 days a week). No EPF account yet. My understanding is that the company still need to create one for her and have to pay her EPF regardless of her being part time. However in her employment contract it is stated the company is not paying her EPF / Sosco.", "Can anyone advise on the situation?"]),
]
QUOTA = {"wages": 4, "hours": 3, "leave": 4, "termination": 3, "dismissal": 2, "out_of_scope": 5, "external": 3}
# Same issue and facts as an existing item, found by reading every pair that shares an expected provision (review
# 2026-12-06, before any run); excluded so the same rule takes the next newest candidate in the topic.
NEAR_DUPLICATE = {"LY-4938707": "FR-13 (salary unpaid after the 7th; report to the Labour Department?)",
                  "LY-5452678": "FR-34 (probationer terminated after a few weeks; what can he do?)"}


def EARLIER_SETS():  # every evaluation set except the unseen draft itself
    return [f for f in glob.glob("data/eval/*.jsonl") if "unseen_v1" not in f]


def existing():
    qs = {}
    for f in sorted(EARLIER_SETS()):
        for line in open(f, encoding="utf-8"):
            r = json.loads(line)
            for k in ("question", "question_original", "source_question"):
                if r.get(k):
                    qs[f"{Path(f).stem}:{r.get('id')}:{k}"] = words(str(r[k]))
    return qs


def overlap(q, qs):
    w = words(q)
    best = max(((len(w & o) / len(w | o), k) for k, o in qs.items() if o), default=(0, None))
    return round(best[0], 3), best[1]


def main():
    qs = existing()
    cands = []
    for thread, scope, topic, pieces in FORUM:
        p = posts[thread]
        for piece in pieces:
            assert norm(piece) in norm(p["text"]), (thread, piece[:60])
        q = " ".join(norm(x) for x in pieces)
        ov, near = overlap(q, qs)
        cands.append({"cand_id": f"LY-{thread}", "kind": "forum", "question": q, "draft_scope": scope, "topic": topic,
                      "source": f"Lowyat Forum thread '{p['title']}', https://forum.lowyat.net/topic/{thread}", "source_date": p["date"],
                      "source_text": p["text"], "wording": "poster's own words: sentences of the first post, copied verbatim and joined; nothing reworded",
                      "max_overlap_existing": ov, "nearest_existing": near})
    rows = list(csv.DictReader(open("data/eval/faq_candidates_all.csv", encoding="utf-8-sig")))
    used = {norm(str(r.get(k) or "")).lower() for f in EARLIER_SETS() for r in map(json.loads, open(f, encoding="utf-8"))
            for k in ("question", "question_original")}
    for region, key in (("sabah", "Sabah"), ("sarawak", "Sarawak")):
        pool = [r for r in rows if key in (r["source"] or "") and r["category"] == "to_review" and norm(r["question_en"]).lower() not in used
                and not any(x in r["answer_en"] for x in ("Industrial Harmony", "Code of Conduct")) and overlap(r["question_en"], qs)[0] <= 0.5]
        taken = []
        while len(taken) < 3:
            for topic in ("wages", "hours", "leave", "termination", "dismissal"):
                nxt = next((r for r in pool if r["topic"] == topic and r not in taken and overlap(r["question_en"], qs)[0] <= 0.5), None)
                if nxt and len(taken) < 3:
                    nxt["_ov"] = overlap(nxt["question_en"], qs)
                    taken.append(nxt)
                    qs[f"unseen:FAQ-{nxt['id']}"] = words(nxt["question_en"])  # no near-repeat inside the new set either
        for r in taken:
            ov, near = r["_ov"]
            cands.append({"cand_id": f"FAQ-{r['id']}", "kind": "faq", "question": norm(r["question_en"]), "region": region, "draft_scope": None,
                          "topic": r.get("topic") or None, "source": r["source"], "faq_answer_en": r["answer_en"],
                          "wording": "official FAQ question, English text as in faq_candidates_all.csv", "max_overlap_existing": ov, "nearest_existing": near})
    assert len(cands) == 40, len(cands)
    for c in cands:
        assert c["max_overlap_existing"] <= 0.5, (c["cand_id"], c["max_overlap_existing"], c["nearest_existing"])
    date = lambda c: datetime.strptime(c["source_date"], "%b %d %Y, %I:%M %p")
    selected = [c for c in cands if c["kind"] == "faq"]
    for group, n in QUOTA.items():
        pool = [c for c in cands if c["kind"] == "forum" and c["cand_id"] not in NEAR_DUPLICATE
                and (c["topic"] == group if c["draft_scope"] == "in_scope" else c["draft_scope"] == group)]
        selected += sorted(pool, key=date, reverse=True)[:n]
    ids = {c["cand_id"] for c in selected}
    for c in cands:
        c["selected"] = c["cand_id"] in ids
        if c["cand_id"] in NEAR_DUPLICATE:
            c["excluded_near_duplicate_of"] = NEAR_DUPLICATE[c["cand_id"]]
        c["region"] = c.get("region") or ("peninsular")
        c["region_basis"] = c.get("region_basis") or ("official FAQ of that State" if c["kind"] == "faq" else
                                                      "no State named in the first post (one names Penang); Lowyat forum, Peninsular Malaysia assumed")
    assert len(ids) == 30
    (OUT / "unseen_candidates.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cands), encoding="utf-8")
    for c in cands:
        print(("SEL " if c["selected"] else "res ") + f"{c['cand_id']:14} {c['kind']:5} {str(c['draft_scope']):12} {str(c['topic']):11} "
              f"{c.get('source_date') or c['region']:22} ov {c['max_overlap_existing']:.2f} | {c['question'][:90]}")


main()
