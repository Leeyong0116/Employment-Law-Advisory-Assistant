import json, statistics as st, collections
D=[x for x in json.load(open('gate_signals_results.json')) if 'skipped' not in x]
sk=[x for x in json.load(open('gate_signals_results.json')) if 'skipped' in x]
print('skipped (clarify):',[(x['set'],x['id'],x['scope']) for x in sk])
def grp(x):
    if x['scope']=='external': return 'external'
    return ('IS' if x['scope']=='in_scope' else 'OOS')+('-pass' if x['passes'] else '-decline')
for x in D:
    x['g']=grp(x); s=x['s']; x['s1']=s[0]; x['s2']=s[1] if len(s)>1 else 0
    x['margin']=x['s1']-x['s2']; x['ratio']=x['s1']/max(x['s2'],1e-9)
    x['agree_dense']=x['top1']==x['dense_top1']; x['agree_rrf']=x['top1']==x['rrf_top1']
    x['agree_all']=x['agree_dense'] and x['agree_rrf']; x['same_sec']=x['same_section_top5']>=1
print('\n## counts by set and group')
c=collections.Counter((x['set'],x['g']) for x in D)
for k in sorted(c): print(k,c[k])
q=lambda v:[round(t,4) for t in (min(v),st.quantiles(v,n=4)[0],st.median(v),st.quantiles(v,n=4)[2],max(v))] if len(v)>1 else v
print('\n## s1 distribution (min, q1, median, q3, max)')
for g in ('IS-pass','IS-decline','OOS-decline','OOS-pass','external'):
    v=[x['s1'] for x in D if x['g']==g]; print(g,len(v),q(v))
for setn in ('gold_v2','noisy_v1','dev30','five'):
    for g in ('IS-pass','IS-decline','OOS-decline','OOS-pass'):
        v=[x['s1'] for x in D if x['g']==g and x['set']==setn]
        if v: print('  ',setn,g,len(v),q(v))
def auc(pos,neg):
    if not pos or not neg: return None
    w=sum((p>n)+0.5*(p==n) for p in pos for n in neg); return round(w/(len(pos)*len(neg)),3)
num=['s1','margin','ratio','top1_cos','max_cos','same_section_top5','same_statute_top5']
negrank=['top1_dense_rank','top1_rrf_rank']
def val(x,k):
    v=x[k]
    if k in negrank: return -(v if v is not None else 999)
    return v
print('\n## AUC in scope (pos) vs out of scope (neg); external excluded')
for region,flt in (('all',lambda x:True),('declined only (s1<0.0325)',lambda x:not x['passes']),('passed only',lambda x:x['passes'])):
    pos=[x for x in D if x['scope']=='in_scope' and flt(x)]; neg=[x for x in D if x['scope']=='out_of_scope' and flt(x)]
    print(region,'n_IS',len(pos),'n_OOS',len(neg),{k:auc([val(x,k) for x in pos],[val(x,k) for x in neg]) for k in num+negrank+['agree_dense','agree_rrf','agree_all','same_sec']})
    gold=[x for x in pos if x['set']=='gold_v2'],[x for x in neg if x['set']=='gold_v2']
    print('   gold v2 only n',len(gold[0]),len(gold[1]),{k:auc([val(x,k) for x in gold[0]],[val(x,k) for x in gold[1]]) for k in ['s1','margin','ratio','top1_cos','top1_dense_rank','top1_rrf_rank','agree_dense','same_sec']})
print('\n## IS declined: relevant first vs irrelevant first')
for x in D:
    if x['g'] in ('IS-decline',):
        print(f"{x['set']:8} {x['id']:14} rel1={x['top1_expected']!s:5} s1={x['s1']:.4f} s2={x['s2']:.4f} dR={x['top1_dense_rank']} rrfR={x['top1_rrf_rank']} agreeD={x['agree_dense']!s:5} agreeR={x['agree_rrf']!s:5} sameSec={x['same_section_top5']} cos={x['top1_cos']} top1={x['top1']}")
print('\n## OOS declined (all)')
for x in D:
    if x['g']=='OOS-decline':
        print(f"{x['set']:8} {x['id']:14} s1={x['s1']:.4f} s2={x['s2']:.4f} dR={x['top1_dense_rank']} rrfR={x['top1_rrf_rank']} agreeD={x['agree_dense']!s:5} agreeR={x['agree_rrf']!s:5} sameSec={x['same_section_top5']} cos={x['top1_cos']} top1={x['top1']}")
print('\n## OOS passes and external')
for x in D:
    if x['g'] in ('OOS-pass','external'):
        print(f"{x['g']:9} {x['set']:8} {x['id']:14} s1={x['s1']:.4f} s2={x['s2']:.4f} dR={x['top1_dense_rank']} rrfR={x['top1_rrf_rank']} agreeD={x['agree_dense']!s:5} agreeR={x['agree_rrf']!s:5} sameSec={x['same_section_top5']} cos={x['top1_cos']} top1={x['top1']}")
print('\n## parameter-free rescue rules on declined items (would pass if rule true)')
rules={'R1 rerank top1 = dense top1':lambda x:x['agree_dense'],'R2 rerank top1 = RRF top1':lambda x:x['agree_rrf'],
 'R3 rerank = dense = RRF top1':lambda x:x['agree_all'],'R4 another top-5 chunk from same section':lambda x:x['same_sec'],
 'R5 R3 and R4':lambda x:x['agree_all'] and x['same_sec']}
for name,f in rules.items():
    dec=[x for x in D if not x['passes'] and x['scope']!='external']
    isr=[x for x in dec if x['scope']=='in_scope' and f(x)]; oosr=[x for x in dec if x['scope']=='out_of_scope' and f(x)]
    print(f"{name}: IS rescued {len(isr)}/{sum(x['scope']=='in_scope' for x in dec)} (relevant top1 {sum(x['top1_expected'] for x in isr)}) {[x['id'] for x in isr]} | OOS rescued {len(oosr)}/{sum(x['scope']=='out_of_scope' for x in dec)} {[x['id'] for x in oosr]}")
print('\n## same rules as vetoes on passed items (would decline if rule false)')
for name,f in rules.items():
    pas=[x for x in D if x['passes'] and x['scope']!='external']
    isv=[x for x in pas if x['scope']=='in_scope' and not f(x)]; oosv=[x for x in pas if x['scope']=='out_of_scope' and not f(x)]
    print(f"{name}: IS blocked {len(isv)}/{sum(x['scope']=='in_scope' for x in pas)} (of them relevant top1 {sum(x['top1_expected'] for x in isv)}) | OOS blocked {len(oosv)}/{sum(x['scope']=='out_of_scope' for x in pas)} {[x['id'] for x in oosv]}")
print('\n## in-scope passes: relevant top1 rate', sum(x['top1_expected'] for x in D if x['g']=='IS-pass'),'/',sum(x['g']=='IS-pass' for x in D))
