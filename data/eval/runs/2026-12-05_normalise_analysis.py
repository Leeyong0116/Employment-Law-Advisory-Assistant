"""Analysis of 2026-12-05_normalise_e2e (criteria in that script's docstring). Writes 2026-12-05_normalise_reading.md:
every N rewrite that differs from A (fresh + gold, for criterion 6) and every answer only under N (fresh, criterion 5).
Run: python3 data/eval/runs/2026-12-05_normalise_analysis.py
"""
import json
from pathlib import Path

R = Path("data/eval/runs")
ld = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
runs = {n: ld(R / f"2026-12-05_normalise_e2e_run{n}.jsonl") for n in (1, 2)}
multi = {n: json.loads((R / f"2026-12-05_normalise_e2e_run{n}_multi.json").read_text()) for n in (1, 2)}
ans = lambda a: a["status"] == "answered"


def stats(rows, arm):
    ins = [r for r in rows if r["scope"] == "in_scope"]
    oos = [r for r in rows if r["scope"] != "in_scope"]
    return {"in_not_answered": sum(not ans(r[arm]) for r in ins),
            "in_cites_expected": sum(r[arm]["cites_expected"] for r in ins),
            "in_hit5": sum(bool(r[arm]["hit5"]) for r in ins),
            "in_gate_pass": sum(r[arm]["gate_score"] is not None and r[arm]["gate_score"] >= 0.01 for r in ins),
            "oos_gate_pass": [r["id"] for r in oos if r[arm]["gate_score"] is not None and r[arm]["gate_score"] >= 0.01],
            "oos_answered": [r["id"] for r in oos if ans(r[arm])],
            "leaks_invalid": sum(r[arm]["leak"] or r[arm]["invalid_markers"] for r in rows),
            "errors": [r["id"] for r in rows if r[arm]["status"] == "error"],
            "decisions": {d: sum(r[arm]["decision"] == d for r in rows) for d in ("keep", "rewrite", "clarify", "unclear")},
            "n_keep_reply": sum(r[arm]["reply"].upper().startswith("KEEP") for r in rows),
            "n_check_fallback": sum(r[arm]["decision"] == "keep" and r[arm]["reply"].upper().startswith(("REWRITE", "CLARIFY")) for r in rows)}


def reg_ok(r, arm):
    a = r[arm]
    outcome = a["abstain_reason"] if a["status"] in ("abstained", "clarify", "unclear") else a["status"]
    if r["required"] == "answered":
        return ans(a) and (r["prefix"] is None or any(c["chunk_id"].startswith(r["prefix"]) for c in a["citations"]))
    if r["required"] == "not answered":
        return not ans(a)
    return outcome == r["required"]


verdict = {}
for n, rows in runs.items():
    print(f"\n######## run {n}")
    by = lambda s: [r for r in rows if r["set"] == s]
    for s in ("fresh", "gold_v2", "noisy_v1", "five", "gh"):
        A, N = stats(by(s), "A"), stats(by(s), "N")
        print(f"\n[{s}]")
        for k in A:
            print(f"  {k:18} A {A[k]}\n  {'':18} N {N[k]}" if isinstance(A[k], (list, dict)) else f"  {k:18} A {A[k]:>4}   N {N[k]:>4}")
        if s == "fresh":
            c = {1: len(N["oos_answered"]) <= len(A["oos_answered"]), 2: N["in_not_answered"] <= A["in_not_answered"] - 3,
                 3: N["in_cites_expected"] >= A["in_cites_expected"], 4: N["leaks_invalid"] <= A["leaks_invalid"]}
        if s == "gold_v2":
            g = {"gold_oos": len(N["oos_answered"]) <= len(A["oos_answered"]), "gold_cites": N["in_cites_expected"] >= A["in_cites_expected"],
                 "gold_hit5": N["in_hit5"] >= A["in_hit5"] - 1}
    reg = by("regression")
    ra, rn = sum(reg_ok(r, "A") for r in reg), sum(reg_ok(r, "N") for r in reg)
    ma, mn = sum(m["ok"] for m in multi[n] if m["arm"] == "A"), sum(m["ok"] for m in multi[n] if m["arm"] == "N")
    print(f"\n[regression] A {ra}/12  N {rn}/12   failing N: {[ (r['id'], r['N']['status'], r['N']['query'][:70]) for r in reg if not reg_ok(r, 'N')]}")
    print(f"[multi-turn] A {ma}/15  N {mn}/15")
    for i in ("F4", "F5-fe", "GH-IS-09"):
        r = next(x for x in rows if x["id"] == i)
        for arm in "AN":
            a = r[arm]
            print(f"  {i:8} {arm} {a['decision']:7} gate {a['gate_score'] if a['gate_score'] is None else round(a['gate_score'], 4)} {a['status']:20} hit5 {a['hit5']} cited {[c['chunk_id'] for c in a['citations']][:5]} | {a['query']}")
    verdict[n] = {**{f"c{k}": v for k, v in c.items()}, **g, "regression": rn >= ra, "multi": mn >= ma}
    print("automated criteria:", verdict[n])

print("\nautomated criteria (1-4, gold, resolver) met in both runs:", all(all(v.values()) for v in verdict.values()), "(5 and 6 = the reading)")

# reading file
parts = ["# Always-normalise experiment: reading file (2026-12-05)\n\nCriterion 6: every N rewrite that differs from A, "
         "fresh + gold v2, both runs. Criterion 5: every fresh answer only under N. Claude's reading, not legal verification.\n"]
parts.append("\n## Criterion 6: rewrites (N differs from A)\n")
for n, rows in runs.items():
    for r in rows:
        if r["set"] in ("fresh", "gold_v2") and r["N"]["query"] != r["A"]["query"]:
            parts.append(f"- **run {n} {r['id']}** ({r['scope']}, {r['N']['decision']}, gate A {r['A']['gate_score'] and round(r['A']['gate_score'], 4)} -> N {r['N']['gate_score'] and round(r['N']['gate_score'], 4)})\n"
                         f"  - user: {r['question']}\n  - A: {r['A']['query']}\n  - N: {r['N']['query']}\n")
parts.append("\n## Criterion 5: fresh answers only under N\n")
for n, rows in runs.items():
    for r in rows:
        if r["set"] == "fresh" and ans(r["N"]) and not ans(r["A"]):
            parts.append(f"### run {n} {r['id']} ({r['scope']})\n- Q: {r['question']}\n- N searched: {r['N']['query']}\n- expected: {r['expected']}\n"
                         f"- cited: {[c['chunk_id'] for c in r['N']['citations']]}\n\n{r['N']['answer']}\n\n")
(R / "2026-12-05_normalise_reading.md").write_text("".join(parts), encoding="utf-8")
print("reading file written")
