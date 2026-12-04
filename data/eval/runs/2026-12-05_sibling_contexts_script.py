import json, sys
sys.path.insert(0, '/tmp/claude-1000/s/776473578256/scratchpad')
from sib_rules import expand, by_section
import yaml
ROOT='/home/leeyong/projects/employment-chatbot/Employment-Law-Advisory-Assistant/'
CH={c['chunk_id']:c for c in map(json.loads,open(ROOT+'data/processed/chunks.jsonl',encoding='utf-8'))}
IDX=by_section(CH); REG=yaml.safe_load(open(ROOT+'config/config.yaml'))['retrieval']['regions']
T=json.load(open('/tmp/claude-1000/s/776473578256/scratchpad/sib_traces.json'))
for t in T:
    if not t['searched']: continue
    allowed=set(REG[t['region']]) if t['region'] else None
    top5=[c for c,_ in t['top20'][:5]]; statute_ctx=[c for c,w in t['context'] if w!='award']
    pr={c:i for i,(c,_) in enumerate(t['top20'],1)}
    t['B_added']=expand(CH,IDX,top5,statute_ctx,allowed,'B',pr); t['C_added']=expand(CH,IDX,top5,statute_ctx,allowed,'C',pr)
    t['statute_ctx']=len(statute_ctx)
json.dump(T,open('/tmp/claude-1000/s/776473578256/scratchpad/sib_contexts.json','w'),indent=1,ensure_ascii=False)
import statistics as st
for s in ('gold_v2','noisy_v1','dev30','five'):
    p=[t for t in T if t['set']==s and t['searched'] and t['gate']>=0.0325]
    for v in 'BC':
        ch=[t for t in p if t[v+'_added']]; n=[len(t[v+'_added']) for t in ch]
        print(f"{s:8} {v}: passing {len(p)}, context changed {len(ch)}, added median {st.median(n) if n else 0} max {max(n) if n else 0} | amendment pairs {sum(any(CH[c]['chunk_type']=='amendment' for c in t[v+'_added']) for t in ch)}")
for t in T:
    if t['set']=='gold_v2' and t.get('C_added'): print('  C', t['id'], t['scope'], t['C_added'])
print('SBH-043 B:', next(t['B_added'] for t in T if t['id']=='SBH-043'))
