import json, collections
S='/tmp/claude-1000/s/776473578256/scratchpad/'; RUNS='/home/leeyong/projects/employment-chatbot/Employment-Law-Advisory-Assistant/data/eval/runs/'
CH={c['chunk_id']:c for c in map(json.loads,open(RUNS+'../../processed/chunks.jsonl',encoding='utf-8'))}
T=json.load(open(S+'sib_traces.json'))
sec=lambda c:(CH[c]['doc_id'],CH[c].get('section')) if c in CH else None
# four saved answer runs of the deployed prompt (same contexts)
ans=collections.defaultdict(list)
for f in ('2026-12-02_prompt_gold-v2_answers_m4-v6-layout.jsonl','2026-12-02_prompt_gold-v2_answers_m4-v6-layout_run2.jsonl'):
    for l in open(RUNS+f):
        r=json.loads(l); a=r['answer']; ans[r['id']].append((a['status'],[c['chunk_id'] for c in a['citations']]))
for f in ('2026-12-05_e2e_gate_run1.jsonl','2026-12-05_e2e_gate_run2.jsonl'):
    for l in open(RUNS+f):
        r=json.loads(l)
        if r['set']=='gold_v2' and r.get('A_pass') and r['generation']:
            a=r['generation']['answer']; ans[r['id']].append((a['status'],[c['chunk_id'] for c in a['citations']]))
inv=[]
for t in T:
    if not t['searched'] or t['gate']<0.0325: continue
    ctx=[c for c,_ in t['context']]; top5=[c for c,_ in t['top20'][:5]]; rank={c:i for i,(c,_) in enumerate(t['top20'],1)}
    exp=t['expected']; missing=[e for e in exp if e not in ctx]
    top5secs={sec(c) for c in top5}
    sib_missing=[e for e in missing if sec(e) in top5secs]
    row=dict(set=t['set'],id=t['id'],scope=t['scope'],region=t['region'],gate=t['gate'],expected=exp,missing=missing,
             missing_rank={e:rank.get(e) for e in missing},sib_missing=sib_missing,top5=top5,
             same_section_in_top5=collections.Counter(sec(c) for c in top5).most_common(1)[0][1],
             runs=[st for st,_ in ans.get(t['id'],[])],
             cited_expected=[bool(set(c)&set(exp)) for _,c in ans.get(t['id'],[])])
    inv.append(row)
json.dump(inv,open(S+'sib_phase1.json','w'),indent=1)
g=[r for r in inv if r['set']=='gold_v2' and r['scope']=='in_scope']
print('gold in-scope passing gate:',len(g))
print('\n-- items with an expected chunk missing from the context:')
for r in g:
    if r['missing']:
        print(f"{r['id']:9} gate {r['gate']:.3f} runs {r['runs']} cited_exp {r['cited_expected']}\n   missing {r['missing_rank']} sibling_of_top5 {r['sib_missing']} | top5 {r['top5']}")
print('\n-- refusals / partial with nothing missing:')
for r in g:
    if not r['missing'] and any(s!='answered' for s in r['runs']): print(r['id'],r['runs'],r['top5'][:3])
print('\n-- other sets: expected missing but sibling of a top-5 chunk (retrieval only)')
for r in inv:
    if r['set']!='gold_v2' and r['sib_missing']: print(r['set'],r['id'],r['gate'],r['missing_rank'],r['top5'])
