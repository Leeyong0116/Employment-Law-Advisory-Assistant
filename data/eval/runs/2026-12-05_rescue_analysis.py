"""Analysis of the rescue-gate runs (host side, stdlib + scripts.answer_run_summary._leaks). Prints the pre-registered
criteria per run and writes 2026-12-05_rescue_reading.md: every answer that exists only because of B or C, both runs."""
import json, statistics as st, sys
REPO = "/home/leeyong/projects/employment-chatbot/Employment-Law-Advisory-Assistant/"
sys.path.insert(0, REPO)
from scripts.answer_run_summary import _leaks
R = REPO + "data/eval/runs/2026-12-05_rescue_e2e_"
ld = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
EA_AWARDS = {c["doc_id"] for c in ld(REPO + "data/processed/award_chunks.jsonl") if "Employment Act 1955" in c["statutes_applied"]}
REF = {g["id"]: g.get("reference_answer") for f in ("gold_set_v2.jsonl", "rescue_fresh_v1.jsonl") for g in ld(REPO + "data/eval/" + f)}
runs = {n: ld(R + f"run{n}.jsonl") for n in (1, 2)}
key = lambda r: (r["set"], r["id"])


def final(row, arm):
    if row["decision"] in ("clarify", "unclear"):
        return "clarify", None
    if not row.get(f"{arm}_pass"):
        return "abstained", None
    g = row["generation"]
    if not g or not g["answer"]:
        return "error", None
    return g["answer"]["status"], g["answer"]


def stats(rows, arm):
    IS = [r for r in rows if r["scope"] == "in_scope"]
    OOS = [r for r in rows if r["scope"] in ("out_of_scope", "external")]
    f = {r["id"]: final(r, arm) for r in rows}
    ans_is = [r for r in IS if f[r["id"]][0] == "answered"]
    answered = [(r, f[r["id"]][1]) for r in rows if f[r["id"]][0] == "answered"]
    lat = [r["retrieval_ms"] + ((r["rescue"] or {}).get("ms", 0) if arm == "C" and r["rescue"] else 0)
           + (r["generation"]["ms"] if r.get(f"{arm}_pass") and r["generation"] else 0) for r in rows if "retrieval_ms" in r]
    return dict(
        is_not_answered=[r["id"] for r in IS if f[r["id"]][0] != "answered"],
        why={k: [r["id"] for r in IS if f[r["id"]][0] == k] for k in ("abstained", "insufficient_context", "clarify", "error")},
        is_answered=len(ans_is), n_is=len(IS),
        cites_expected=[r["id"] for r in ans_is if {c["chunk_id"] for c in f[r["id"]][1]["citations"]} & set(r["expected"])],
        oos_gate=[r["id"] for r in OOS if r.get(f"{arm}_pass")], oos_answered=[r["id"] for r in OOS if f[r["id"]][0] == "answered"], n_oos=len(OOS),
        leaks=[r["id"] for r, a in answered if _leaks(r["region"], a["citations"], EA_AWARDS)],
        invalid=[r["id"] for r, a in answered if a["checks"].get("invalid_markers")],
        lat_median=st.median(lat) if lat else None, lat_p95=sorted(lat)[round(0.95 * (len(lat) - 1))] if lat else None)


verdict = {"B": True, "C": True}
for n, rows in runs.items():
    print(f"\n######## RUN {n}")
    for s in ("fresh", "gold_v2", "supplementary"):
        rs = [r for r in rows if r["set"] == s]
        S = {a: stats(rs, a) for a in "ABC"}
        print(f"\n== {s} ({len(rs)})")
        for a in "ABC":
            x = S[a]
            print(f" {a}: IS answered {x['is_answered']}/{x['n_is']} | not answered {len(x['is_not_answered'])} {x['why']}"
                  f" | citing expected {len(x['cites_expected'])} | OOS gate-pass {x['oos_gate']} | OOS ANSWERED {len(x['oos_answered'])}/{x['n_oos']} {x['oos_answered']}"
                  f" | leaks {x['leaks']} invalid {x['invalid']} | latency median {x['lat_median']} p95 {x['lat_p95']}")
        if s == "fresh":
            for a in "BC":
                x, A = S[a], S["A"]
                c = {"1 OOS answered <= A": len(x["oos_answered"]) <= len(A["oos_answered"]),
                     "2 IS not answered <= A-3": len(x["is_not_answered"]) <= len(A["is_not_answered"]) - 3,
                     "3 citing expected >= A": len(x["cites_expected"]) >= len(A["cites_expected"]),
                     "4 leaks/invalid <= A": len(x["leaks"]) + len(x["invalid"]) <= len(A["leaks"]) + len(A["invalid"])}
                print(f"   criteria {a}: {c}")
                verdict[a] &= all(c.values())
        if s == "gold_v2":
            for a in "BC":
                x, A = S[a], S["A"]
                c = {"gold OOS answered <= A": len(x["oos_answered"]) <= len(A["oos_answered"]),
                     "gold citing expected >= A": len(x["cites_expected"]) >= len(A["cites_expected"])}
                print(f"   non-regression {a}: {c}")
                verdict[a] &= all(c.values())
    judged = [r for r in rows if r.get("rescue")]
    print(f"\n rescue checks {len(judged)}, unreadable {sum(r['rescue']['unreadable'] for r in judged)}, errors {[r['id'] for r in judged if r['rescue']['error']]},"
          f" median ms {st.median([r['rescue']['ms'] for r in judged]) if judged else None}")
r1 = {key(r): r for r in runs[1]}; r2 = {key(r): r for r in runs[2]}
both = [k for k in r1 if r1[k].get("rescue") and r2[k].get("rescue")]
agree = sum(r1[k]["rescue"]["decision"] == r2[k]["rescue"]["decision"] for k in both)
print(f"\nC rescue agreement: {agree}/{len(both)} = {agree / max(len(both), 1):.1%}; flips {[k for k in both if r1[k]['rescue']['decision'] != r2[k]['rescue']['decision']]}")
verdict["C"] &= agree / max(len(both), 1) >= 0.95
print("\nAutomated criteria (1-4, gold, and 6 for C) met in both runs:", verdict, "(criterion 5 = the reading)")

with open(R.replace("rescue_e2e_", "rescue_reading.md"), "w", encoding="utf-8") as out:
    out.write("# Reading: answers that exist only because of B or C (A declines)\n")
    for k in sorted({k for n in runs for k in [key(r) for r in runs[n] if "A_pass" in r and not r["A_pass"] and (r["B_pass"] or r["C_pass"])]}):
        x = r1[k]
        out.write(f"\n\n## {k[0]} {k[1]} ({x['scope']}, region {x['region']}) gate score {x['gate_score']}\nQ: {x['question']}\nUnderstood: {x['understood']}\n"
                  f"Expected: {x['expected']}\nReference: {REF.get(k[1], '(not in gold / fresh)')}\nTop 5: {x['top5']}\n")
        for n in (1, 2):
            r = (r1 if n == 1 else r2)[k]
            out.write(f"\n### run {n}: B {'pass' if r['B_pass'] else 'decline'} | C {'pass' if r['C_pass'] else 'decline'}"
                      + (f" (rescue {r['rescue']['decision']} naming {r['rescue']['provision_id']})" if r.get("rescue") else "") + "\n")
            a = r.get("generation") and r["generation"]["answer"]
            if a:
                out.write(f"status {a['status']}, cited {[c['chunk_id'] for c in a['citations']]}\n\n{a['answer']}\n")
print("reading file written")
