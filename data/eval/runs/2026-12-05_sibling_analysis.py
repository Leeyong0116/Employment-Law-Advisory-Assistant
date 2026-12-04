import json, statistics as st, yaml, collections
S='/tmp/claude-1000/s/776473578256/scratchpad/'; ROOT='/home/leeyong/projects/employment-chatbot/Employment-Law-Advisory-Assistant/'
REG=yaml.safe_load(open(ROOT+'config/config.yaml'))['retrieval']['regions']
T={t['id']:t for t in json.load(open(S+'sib_contexts.json')) if t.get('searched')}
R={}
for run in (1,2):
    for l in open(S+f'sib_e2e_run{run}.jsonl'):
        x=json.loads(l); R[(run,x['id'],x['variant'])]=x
ids=sorted({k[1] for k in R})
def info(run,i,v):
    x=R.get((run,i,v))
    if not x: return None
    a=x['answer']; t=T[i]; cited=[c['chunk_id'] for c in a['citations']]
    allowed=set(REG[t['region']]) if t['region'] else None
    return dict(status=a['status'],cited=cited,exp=bool(set(cited)&set(t['expected'])),
                sib_cited=[c for c in cited if c in t.get(v+'_added',[])] if v!='A' else [],
                invalid=len(a['checks']['invalid_markers']),leak=sum(1 for c in a['citations'] if allowed and c['jurisdiction'] not in allowed),
                ptok=a['generator']['prompt_tokens'],ms=a['generator']['latency_ms'],words=len((a['answer'] or '').split()))
for run in (1,2):
    print(f'\n===== run {run}')
    for setname in ('gold_v2','supp'):
        sel=[i for i in ids if (T[i]['set']=='gold_v2')==(setname=='gold_v2')]
        for v in 'ABC':
            rows=[(i,info(run,i,v)) for i in sel]; rows=[(i,x) for i,x in rows if x]
            IS=[(i,x) for i,x in rows if T[i]['scope']=='in_scope']; OOS=[(i,x) for i,x in rows if T[i]['scope']!='in_scope']
            print(f"{setname} {v}: items {len(rows)} | IS not answered {sum(x['status']!='answered' for _,x in IS)}/{len(IS)} | IS answered citing expected {sum(x['status']=='answered' and x['exp'] for _,x in IS)} | OOS/ext answered {[i for i,x in OOS if x['status']=='answered']} | invalid {sum(x['invalid'] for _,x in rows)} leaks {sum(x['leak'] for _,x in rows)} | sibling cited in {sum(bool(x['sib_cited']) for _,x in rows)} | prompt tok median {st.median([x['ptok'] for _,x in rows])} | latency median {st.median([x['ms'] for _,x in rows])/1000:.1f}s | words median {st.median([x['words'] for _,x in rows])}")
    for i in ('SBH-043','NOISY-JPPM-008','GH-IS-05','F2','NOISY-JPPM-003','JPPM-003','JPPM-011'):
        print('  ',i,{v:(info(run,i,v)['status'][:8],info(run,i,v)['sib_cited']) for v in 'ABC' if info(run,i,v)})
print('\n===== status or cited-set differs from A (either run)')
diff=collections.defaultdict(set)
for run in (1,2):
    for i in ids:
        a=info(run,i,'A')
        for v in 'BC':
            x=info(run,i,v)
            if x and (x['status']!=a['status'] or set(x['cited'])!=set(a['cited'])): diff[v].add(i)
# A's own run-to-run instability, for scale
a_unstable={i for i in ids if info(1,i,'A')['status']!=info(2,i,'A')['status'] or set(info(1,i,'A')['cited'])!=set(info(2,i,'A')['cited'])}
print('A vs A (run1 vs run2) differs:',len(a_unstable),'of',len(ids))
for v in 'BC': print(v,len(diff[v]),sorted(diff[v]))
print('\nstatus changes vs A:')
for run in (1,2):
    for i in ids:
        a=info(run,i,'A')
        for v in 'BC':
            x=info(run,i,v)
            if x and x['status']!=a['status']: print(f"  run{run} {i} [{T[i]['scope']}] A {a['status']} -> {v} {x['status']} sib_cited {x['sib_cited']}")
