import json, re, statistics as st
S = '/tmp/claude-1000/s/776473578256/scratchpad/'
R = json.load(open(S + 'gemini_rewrite_results.json'))
rows = R['rows']
V = ('A', 'B', 'C1', 'C2')
def metrics(items):
    IS = [x for x in items if x['scope'] == 'in_scope']; OOS = [x for x in items if x['scope'] == 'out_of_scope']
    out = {}
    for v in V:
        rk = [x[v]['best_expected_rank'] for x in IS]
        inpool = [r for r in rk if r]
        out[v] = dict(n_is=len(IS), hit1=sum(r == 1 for r in rk if r), hit5=sum(bool(r and r <= 5) for r in rk),
                      mrr=round(sum(1 / r for r in rk if r) / max(len(IS), 1), 3), passes=sum(x[v]['passes'] for x in IS),
                      exp_acc=sum(x[v]['passes'] and bool(x[v]['best_expected_rank'] and x[v]['best_expected_rank'] <= 5) for x in IS),
                      median_rank=st.median(inpool) if inpool else None, not_in_pool=sum(r is None for r in rk),
                      n_oos=len(OOS), oos_pass=sum(x[v]['passes'] for x in OOS), oos_pass_ids=[x['id'] for x in OOS if x[v]['passes']])
    return out
def show(name, items):
    m = metrics(items); print(f'\n== {name}')
    print('variant | Hit@1 | Hit@5 | MRR | IS pass | pass + expected in top 5 | median rank (in pool) / not in pool | OOS false pass')
    for v in V:
        d = m[v]
        print(f"{v:3} | {d['hit1']}/{d['n_is']} | {d['hit5']}/{d['n_is']} | {d['mrr']} | {d['passes']}/{d['n_is']} | {d['exp_acc']}/{d['n_is']} | {d['median_rank']} / {d['not_in_pool']} | {d['oos_pass']}/{d['n_oos']} {d['oos_pass_ids']}")
for s in ('gold_v2', 'noisy_v1', 'dev30', 'five'):
    show(s, [x for x in rows if x['set'] == s])
show('ALL', rows)
ext = [x for x in rows if x['scope'] == 'external']
print('\nexternal passes:', {v: [x['id'] for x in ext if x[v]['passes']] for v in V})
# Gemini usage
for run in ('1', '2'):
    g = [x['gemini_' + run] for x in rows]
    ok = [y for y in g if 'error' in y and False or 'text' in y]
    ms = sorted(y['ms'] for y in ok)
    print(f"\nGemini run {run}: ok {len(ok)}/{len(g)} | latency median {st.median(ms)} ms p95 {ms[int(.95*len(ms))]} max {ms[-1]} | tokens in {sum(y['input_tokens'] for y in ok)} out {sum(y['output_tokens'] for y in ok)} thought {sum(y['thought_tokens'] or 0 for y in ok)} | retried {sum(y['attempts']>1 for y in ok)}")
print('C1 == C2 text:', sum(x['C1']['query'] == x['C2']['query'] for x in rows), '/', len(rows), '| C1 == original:', sum(x['C1']['query'] == x['question'] for x in rows))
# automatic distortion flags (C1 and C2)
NUM = re.compile(r'\d+(?:[.,]\d+)?'); LAW = re.compile(r'\b(Act|section|s\.\s?\d|Ordinance|Regulations?)\b', re.I)
TOPIC = re.compile(r'\b(EPF|KWSP|SOCSO|PERKESO|tax|LHDN|immigration|permit|visa|loan|rent(?:al)?|tenancy|insurance)\b', re.I)
print('\n## automatic flags')
for x in rows:
    for v in ('C1', 'C2'):
        q, o = x[v]['query'] or '', x['question']
        flags = []
        if sorted(NUM.findall(q)) != sorted(NUM.findall(o)): flags.append(f"numbers {NUM.findall(o)} -> {NUM.findall(q)}")
        if LAW.search(q) and not LAW.search(o): flags.append('adds Act/section words')
        lost = {t.lower() for t in TOPIC.findall(o)} - {t.lower() for t in TOPIC.findall(q)}
        if lost: flags.append(f'topic word dropped {sorted(lost)}')
        if flags: print(x['set'], x['id'], v, flags)
# per-case file
with open(S + 'gemini_cases.md', 'w') as f:
    for x in rows:
        if x['C1']['query'] == x['question'] and x['C2']['query'] == x['question']: continue
        f.write(f"\n## {x['set']} {x['id']} ({x['scope']}, {x['region']})\nOriginal: {x['question']}\nB ({x['b_decision']}): {x['B']['query']}\nC1: {x['C1']['query']}\n")
        if x['C2']['query'] != x['C1']['query']: f.write(f"C2: {x['C2']['query']}\n")
        f.write(f"Expected: {x['expected']}\n")
        for v in V:
            if x[v]['query'] is None: f.write(f"- {v}: not searched\n"); continue
            f.write(f"- {v}: gate {x[v]['gate_score']} {'PASS' if x[v]['passes'] else 'decline'}, expected rank {x[v]['best_expected_rank']} | {', '.join(f'{c} {s}' for c, s in x[v]['top5'])}\n")
print('cases file written')
