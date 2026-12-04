"""Analysis of the end-to-end A vs B runs (host side, stdlib only). Writes e2e_reading.md for the manual reading."""
import json, statistics as st, sys
sys.path.insert(0, '/home/leeyong/projects/employment-chatbot/Employment-Law-Advisory-Assistant')
from scripts.answer_run_summary import _leaks
REPO = '/home/leeyong/projects/employment-chatbot/Employment-Law-Advisory-Assistant/'
S = '/tmp/claude-1000/s/776473578256/scratchpad/'
ld = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
GOLD = {g['id']: g for g in ld(REPO + 'data/eval/gold_set_v2.jsonl')}
CH = {c['chunk_id']: c for c in ld(REPO + 'data/processed/chunks.jsonl')}
EA_AWARDS = {c['doc_id'] for c in ld(REPO + 'data/processed/award_chunks.jsonl') if 'Employment Act 1955' in c['statutes_applied']}
runs = {n: ld(S + f'e2e_gate_run{n}.jsonl') for n in (1, 2)}

def final(row, sysname):
    """(status, answer dict or None, how) for one system."""
    if row['decision'] in ('clarify', 'unclear'):
        return 'clarify', None, 'resolver'
    if not row[f'{sysname}_pass']:
        return 'abstained', None, 'gate'
    a = row['generation']['answer']
    return a['status'], a, 'generator'

def pct(v, q):
    v = sorted(v); return v[min(len(v) - 1, round(q * (len(v) - 1)))] if v else None

for n, rows in runs.items():
    print(f'\n######## RUN {n}')
    for setname in ('gold_v2', 'supplementary'):
        R = [r for r in rows if r['set'] == setname]
        print(f'\n== {setname} ({len(R)} items)')
        for sysname in ('A', 'B'):
            IS = [r for r in R if r['scope'] == 'in_scope']; OOS = [r for r in R if r['scope'] == 'out_of_scope']; EXT = [r for r in R if r['scope'] == 'external']
            f = {r['id']: final(r, sysname) for r in R}
            ans_is = [r for r in IS if f[r['id']][0] == 'answered']
            not_ans = [r for r in IS if f[r['id']][0] != 'answered']
            why = {k: [r['id'] for r in not_ans if f[r['id']][0] == k] for k in ('abstained', 'insufficient_context', 'clarify')}
            cites = [r['id'] for r in ans_is if {c['chunk_id'] for c in f[r['id']][1]['citations']} & set(r['expected'])]
            oos_ans = [r['id'] for r in OOS if f[r['id']][0] == 'answered']
            oos_gate = [r['id'] for r in OOS if r.get(f'{sysname}_pass')]
            answered = [(r, f[r['id']][1]) for r in R if f[r['id']][0] == 'answered']
            leaks = [r['id'] for r, a in answered if _leaks(r['region'], a['citations'], EA_AWARDS)]
            invalid = [r['id'] for r, a in answered if a['checks'].get('invalid_markers')]
            noncur = [r['id'] for r, a in answered if a['checks'].get('non_current_citations')]
            uncited = [a['checks'].get('uncited_sentences', 0) for r, a in answered]
            lat = []
            for r in R:
                if r['decision'] in ('clarify', 'unclear'): continue
                t = r['retrieval_ms'] + (r['ai_gate']['ms'] if sysname == 'B' else 0)
                if r.get(f'{sysname}_pass'): t += r['generation']['ms']
                lat.append(t)
            gtok = sum((r['ai_gate']['prompt_tokens'] or 0) + (r['ai_gate']['completion_tokens'] or 0) for r in R if sysname == 'B' and 'ai_gate' in r)
            atok = sum((g['prompt_tokens'] or 0) + (g['completion_tokens'] or 0) for r, a in [(r, f[r['id']][1]) for r in R if r.get(f'{sysname}_pass')] if a and (g := a.get('generator')))
            ncalls = sum(1 for r in R if r.get(f'{sysname}_pass') and f[r['id']][1] is not None)
            print(f" {sysname}: IS answered {len(ans_is)}/{len(IS)} | IS not answered {len(not_ans)} {why} | answered citing expected {len(cites)}/{len(ans_is)}"
                  f" | OOS gate-pass {len(oos_gate)} {oos_gate} | OOS ANSWERED {len(oos_ans)}/{len(OOS)} {oos_ans}"
                  f" | external answered {[r['id'] for r in EXT if f[r['id']][0]=='answered']}"
                  f" | leaks {leaks} invalid {invalid} non-current {noncur} | uncited/answer {round(sum(uncited)/max(len(uncited),1),2)}"
                  f" | latency ms median {st.median(lat) if lat else None} p95 {pct(lat,0.95)} | tokens gate {gtok} answer {atok} (answer calls {ncalls})")
        unread = sum(r['ai_gate']['unreadable'] for r in R if 'ai_gate' in r)
        print(' AI gate unreadable:', unread)
# agreement and differing items
print('\n######## gate agreement between runs (B), status agreement')
k = lambda r: (r['set'], r['id'])
r1 = {k(r): r for r in runs[1]}; r2 = {k(r): r for r in runs[2]}
flips = [x for x in r1 if 'ai_gate' in r1[x] and r1[x]['B_pass'] != r2[x]['B_pass']]
print('B gate flips:', flips)
diff = sorted({x for n in runs for x in [k(r) for r in runs[n] if 'A_pass' in r and final(r, 'A')[0] != final(r, 'B')[0]]})
print('items whose final status differs A vs B in either run:', diff)
FOCUS = {('gold_v2', 'JTKSM-35'), ('gold_v2', 'SWK-152'), ('supplementary', 'GH-IS-09'), ('gold_v2', 'JPPM-013'), ('gold_v2', 'RDT-009'), ('gold_v2', 'SBH-033'), ('gold_v2', 'SWK-069')} | {('supplementary', i) for i in ('F1', 'F2', 'F2-fe', 'F3', 'F3-fe', 'F4', 'F5', 'F5-fe')}
with open(S + 'e2e_reading.md', 'w') as out:
    for x in sorted(set(diff) | FOCUS):
        g = GOLD.get(x[1], {})
        out.write(f"\n\n# {x[0]} {x[1]} ({r1[x]['scope']}, region {r1[x]['region']})\nQ: {r1[x]['question']}\nUnderstood: {r1[x]['understood']}\nExpected: {r1[x]['expected']}\nReference: {g.get('reference_answer','(none: not a gold item)')}\nTop 5: {r1[x].get('top5')} gate score {r1[x].get('gate_score')}\n")
        for n in (1, 2):
            r = runs[n][[k(y) for y in runs[n]].index(x)]
            for sysname in ('A', 'B'):
                st_, a, how = final(r, sysname)
                out.write(f"\n## run {n} {sysname}: {st_} ({how})" + (f" | AI gate {r['ai_gate']['decision']} naming {r['ai_gate']['provision_id']}" if sysname == 'B' and 'ai_gate' in r else '') + '\n')
            a = r.get('generation') and r['generation']['answer']
            if a:
                out.write(f"\n### answer run {n} ({a['status']}), cited: {[c['chunk_id'] for c in a['citations']]}\n{a['answer']}\n")
print('reading file written')
