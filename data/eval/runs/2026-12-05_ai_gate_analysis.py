import json, statistics as st, collections
R = json.load(open('/tmp/claude-1000/s/776473578256/scratchpad/ai_gate_results.json'))
items = {(x['set'], x['id']): x for x in R['items']}
J = collections.defaultdict(dict)
for j in R['judgements']:
    J[(j['arm'], j['run'])][(j['set'], j['id'])] = j
arms = sorted(J)
ev = lambda x: any(v and v <= 5 for v in x['expected_rerank_ranks'].values())
def passes(arm, k):
    return items[k]['passes'] if arm == 'threshold' else J[arm][k]['decision'] == 'SUFFICIENT'
cols = ['threshold'] + arms
print('## false abstention (in scope declined) and false passes (out of scope passed)')
print('set | n IS / OOS | ' + ' | '.join(map(str, cols)))
for s in ('gold_v2', 'noisy_v1', 'dev30', 'five', 'ALL'):
    ks = [k for k, x in items.items() if (s == 'ALL' or x['set'] == s)]
    IS = [k for k in ks if items[k]['scope'] == 'in_scope']; OOS = [k for k in ks if items[k]['scope'] == 'out_of_scope']
    cells = [f"FA {sum(not passes(a,k) for k in IS)}/{len(IS)} FP {sum(passes(a,k) for k in OOS)}/{len(OOS)}" for a in cols]
    print(s, '|', len(IS), '/', len(OOS), '|', ' | '.join(cells))
print('\n## in scope split by evidence: labelled provision in top 5 (E+) or not (E-)')
IS = [k for k, x in items.items() if x['scope'] == 'in_scope']
Ep = [k for k in IS if ev(items[k])]; Em = [k for k in IS if not ev(items[k])]
print('E+', len(Ep), 'E-', len(Em))
for a in cols:
    print(a, 'E+ declined', sum(not passes(a, k) for k in Ep), '| E- passed', sum(passes(a, k) for k in Em))
print('\n## external (gold v2, 3)')
for k in [k for k, x in items.items() if x['scope'] == 'external']:
    print(k[1], {a: passes(a, k) for a in cols})
print('\n## AI SUFFICIENT on in scope: named provision is a labelled one')
for a in arms:
    suf = [k for k in IS if passes(a, k)]
    named = [k for k in suf if J[a][k]['provision_id'] in items[k]['expected']]
    print(a, len(named), '/', len(suf))
print('\n## run agreement, unreadable, latency, tokens')
for arm in ('off', 'on'):
    a, b = J[(arm, 1)], J[(arm, 2)]
    print(arm, 'agree', sum(a[k]['decision'] == b[k]['decision'] for k in a), '/', len(a),
          '| unreadable', sum(j['unreadable'] for r in (a, b) for j in r.values()),
          '| ms median', st.median(j['ms'] for r in (a, b) for j in r.values()), 'p95', sorted(j['ms'] for r in (a, b) for j in r.values())[int(0.95 * 2 * len(a))],
          '| prompt tok median', st.median(j['prompt_tokens'] or 0 for j in a.values()), 'completion median', st.median(j['completion_tokens'] or 0 for j in a.values()))
    flips = [k for k in a if a[k]['decision'] != b[k]['decision']]
    print('   flips', [(k[1], items[k]['scope']) for k in flips])
print('\n## per item where any gate disagrees with the label')
for k, x in items.items():
    if x['scope'] == 'external': continue
    want = x['scope'] == 'in_scope'
    row = {a: passes(a, k) for a in cols}
    if any(v != want for v in row.values()):
        tag = ''.join('P' if row[a] else '.' for a in cols)
        print(f"{x['set']:8} {x['id']:15} {x['scope'][:3]} E{'+' if x['scope']=='in_scope' and ev(x) else '-'} s1={x['s'][0]:.4f} [{tag}] thr,{','.join(f'{a[0]}{a[1]}' for a in arms)} | named: {[J[a][k]['provision_id'] for a in arms]} | {x['question'][:90]}")
