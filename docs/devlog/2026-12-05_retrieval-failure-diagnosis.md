# Devlog 2026-12-05: retrieval failure diagnosis (read-only)

No production file changed; nothing committed; no prompt, glossary, threshold, parameter or index change; no answers generated. One script traced every stage of the frozen `hybrid_rerank` path (dense top 20, BM25 top 20, RRF pool 20, bge-reranker-large, gate 0.0325) with the same calls as `Retriever._rank`; every trace was asserted equal to the production `retrieve()` (gate decision and top 5). For each labelled provision it also records its full dense and BM25 rank in the region and the score the reranker would give it directly (diagnostic only).

Files: `data/eval/runs/2026-12-05_retrieval_diagnosis_script.py`, `..._results.json`.

Query versions: **raw** (user text), **resolver** (fresh production call; shown only when it differs), **legal** (a diagnostic rewrite that renames the user's own concepts in statutory words, Claude-authored, knowing the statutes: an optimistic upper bound, never sent to production), **glossary** (the earlier rejected v0 text), **probe_no_topic** (the out-of-scope topic word removed, to test what the reranker scores). Cases: the five (listed and frontend wording), six dev-set out-of-scope items, two gold v2 out-of-scope items that pass in production, three dev-set ranking cases. All dev / gold items are previously seen.

## Main findings

1. **Failing in-scope wordings (7: F1, F2-fe, F3-fe, F4, F5, F5-fe, GH-IS-09): the failure is at the gate, not in candidate generation.** A labelled provision is in the dense top 4 in 7/7 and in the reranker pool in 7/7. The reranker puts a labelled provision first in 4/7 (F1, F2-fe, F3-fe, F5) and in the top 5 in 5/7, but its absolute score is 0.002 to 0.03. Note: F2 and F3 in the listed wording pass (0.126, 0.121); only the frontend wordings fail.
2. **The reranker's absolute score follows statutory vocabulary.** Same chunks, same pipeline, wording only: F1 0.0028 to 0.896, F4 0.0056 to 0.996, F5 0.019 to 0.573, GH-IS-09 (s.20) 0.00045 to 0.933. With the legal version all 7 pass with a labelled provision at rank 1 or 2.
3. **The reranker also mis-ranks in 3/7.** F4: s.63A(3) (offence of failing to give notice) above s.13(1); F5-fe: IRA s.12A(6) (union bargaining, via BM25 "rights"); GH-IS-09: dense has s.20 at rank 1, the reranker puts it 13th (0.00045) below s.19(1).
4. **BM25 adds little for everyday wording.** No stemming and statutory vocabulary: "salary", "boss", "sacked" match nothing useful; "retrenches" is not in the vocabulary; "deduct" does not match "deductions". BM25 has a labelled provision in its top 20 in 3/7. Not decisive, because dense already finds the provisions.
5. **RRF and candidates lose a labelled provision only where another one survives:** F5-fe s.60N (dense 36, no BM25 match), F2 s.24(1) (dense 21). Region filter: no case. Corpus coverage: every labelled provision exists. Expansion runs after the gate, so it cannot cause a decline.
6. **Out of scope: the reranker scores the employment frame, and the topic word only partly lowers it.** GH-OS-01 (EPF): raw 0.016, legal 0.074 (passes), without "EPF" 0.485. GH-OS-03 (income tax): legal 0.025, without "income tax" 0.046. Raw and resolver: 0/6 pass; legal: 2/6 (EPF, SOCSO); glossary: 6/6. Production false passes on raw text: RDT-009 (EPF unpaid) tops on TLB r.12(3) (written particulars of termination benefits) at 0.080; SBH-033 (shutdown wages) on Sabah s.103(6) (work on a paid holiday) at 0.042. Neither is about the question's issue.
7. **Statutory wording lifts unrelated provisions too.** F4 legal: five provisions above 0.94 (s.13(1), s.13(2), s.21(2), s.14(3), s.21(1)). GH-IS-09 legal: s.81E(2) (termination after a harassment decision) 0.950 tops s.20 0.933. F3 legal: s.60E(3A) 0.922. GH-IS-16 glossary: appended "termination of contract of service by the employer" moves the dense vector to Sarawak s.14(1) and pushes IRA s.20(1A) from dense 6 to 29 (out of the candidates). GH-IS-16 raw passes on IRA s.33C(1) (High Court appeal, 14 days) with s.20(1A) second at 0.011.

## Confirmed and hypotheses
- Confirmed (these cases, production-identical traces): findings 1 to 7.
- Hypothesis: bge-reranker-large rewards term overlap with the labelled text (citation, section title, content) more than issue-level meaning. Partial evidence: bge-reranker-v2-m3 gave no everyday-language gain (2026-12-01). Not tested here.
- Hypothesis: on statutory wording the in-scope and out-of-scope scores separate more (legal versions: in scope min 0.33, out of scope max 0.11). Small n and optimistic, Claude-written rewrites; any use would need a resolver that reliably writes them (prompt B did not) and a threshold recalibration. Not tested; threshold unchanged.

## Conclusion
The component directly responsible is the reranker's absolute score at the gate: it behaves as a statutory-vocabulary match, low for everyday wording (in and out of scope alike) and high for anything phrased in the statute's frame, the right issue or not. Dense retrieval mostly works; BM25 and RRF are minor. That one property both causes the false declines and protects out-of-scope rejection, which is why the glossary and prompt B moved both together. No change recommended for the frozen FYP; record it as the explanation of the limitation.

## Trace tables (generated from the results file)

| Case | Resolver | Version | Labelled provision: dense / BM25 / RRF / reranker rank (score) | Reranker top 1 (score) | Gate | Labelled lost at |
|---|---|---|---|---|---|---|
| F1 | REWRITE | raw | EA s60A_3 def: 1 / 1 / 1 / 1 (0.0028)<br>EA s60A_1: 4 / 4 / 2 / 4 (0.0011) | EA s60A_3 def (0.00276) | decline | gate (in top 5, top score < 0.0325) |
| F1 | REWRITE | resolver | EA s60A_3 def: 1 / 1 / 1 / 1 (0.0069)<br>EA s60A_1: 2 / 4 / 2 / 6 (0.0021) | EA s60A_3 def (0.0069) | decline | gate (in top 5, top score < 0.0325) |
| F1 | REWRITE | legal | EA s60A_3 def: 1 / 1 / 1 / 1 (0.8959)<br>EA s60A_1: 6 / 7 / 4 / 14 (0.0146) | EA s60A_3 def (0.89589) | pass | kept |
| F2 | KEEP | raw | EA s24_1: 21 / 181 / - / - (0.1227)<br>EA s24_2: 2 / 137 / 5 / 1 (0.1257)<br>EA s24_4: 14 / 161 / 26 / - (0.0253) | EA s24_2 (0.12592) | pass | kept |
| F2 | KEEP | legal | EA s24_1: 16 / 104 / 31 / - (0.3982)<br>EA s24_2: 2 / 18 / 2 / 1 (0.3269)<br>EA s24_4: 18 / 204 / 34 / - (0.0657) | EA s24_2 (0.32638) | pass | kept |
| F2-fe | KEEP | raw | EA s24_1: 12 / - / 23 / - (0.0215)<br>EA s24_2: 4 / - / 9 / 1 (0.0223)<br>EA s24_4: 6 / - / 12 / 3 (0.0056) | EA s24_2 (0.02233) | decline | gate (in top 5, top score < 0.0325) |
| F2-fe | KEEP | legal | EA s24_1: 21 / 52 / - / - (0.3864)<br>EA s24_2: 2 / 7 / 2 / 1 (0.4727)<br>EA s24_4: 10 / 126 / 17 / 6 (0.0481) | EA s24_2 (0.47326) | pass | kept |
| F3 | KEEP | raw | EA s20: 4 / - / 8 / 4 (0.0068)<br>EA s21_2: 2 / 107 / 5 / 5 (0.0062)<br>EA s19_1: 3 / 43 / 6 / 1 (0.1216) | EA s19_1 (0.12137) | pass | kept |
| F3 | KEEP | legal | EA s20: 6 / 12 / 6 / 2 (0.9513)<br>EA s21_2: 1 / 4 / 1 / 1 (0.9806)<br>EA s19_1: 23 / 82 / - / - (0.0284) | EA s21_2 (0.98065) | pass | kept |
| F3-fe | KEEP | raw | EA s20: 2 / - / 5 / 5 (0.0009)<br>EA s21_2: 3 / - / 7 / 7 (0.0007)<br>EA s19_1: 4 / 18 / 3 / 1 (0.0221) | EA s19_1 (0.02199) | decline | gate (in top 5, top score < 0.0325) |
| F3-fe | KEEP | legal | EA s20: 2 / 1 / 1 / 2 (0.9009)<br>EA s21_2: 1 / 3 / 2 / 1 (0.9589)<br>EA s19_1: 16 / 47 / 25 / - (0.0091) | EA s21_2 (0.95885) | pass | kept |
| F4 | KEEP | raw | EA s13_1: 6 / 12 / 5 / 4 (0.0021)<br>EA s12_2: 2 / 15 / 3 / 14 (0.0005) | EA s63A_3 (0.00558) | decline | gate (in top 5, top score < 0.0325) |
| F4 | KEEP | legal | EA s13_1: 1 / 2 / 1 / 1 (0.9959)<br>EA s12_2: 29 / 20 / 28 / - (0.1588) | EA s13_1 (0.99593) | pass | kept |
| F5 | KEEP | raw | EA s60N: 8 / 58 / 16 / 1 (0.0193)<br>TLB r4_1: 3 / 116 / 7 / 8 (0.0006)<br>TLB r6_1: 16 / 32 / 32 / - (0.0008)<br>IRA s20_1: 11 / 210 / 21 / - (0.0005)<br>EA s12_3: 10 / 185 / 19 / 16 (0.0002) | EA s60N (0.01931) | decline | gate (in top 5, top score < 0.0325) |
| F5 | KEEP | legal | EA s60N: 14 / 12 / 6 / 2 (0.5010)<br>TLB r4_1: 1 / 32 / 8 / 1 (0.5733)<br>TLB r6_1: 20 / 30 / 33 / - (0.0333)<br>IRA s20_1: 56 / 304 / - / - (0.0002)<br>EA s12_3: 6 / 51 / 11 / 11 (0.0453) | TLB r4_1 (0.57278) | pass | kept |
| F5-fe | KEEP | raw | EA s60N: 36 / - / - / - (0.0096)<br>TLB r4_1: 6 / - / 13 / 9 (0.0006)<br>TLB r6_1: 30 / 51 / - / - (0.0004)<br>IRA s20_1: 3 / - / 6 / 14 (0.0002)<br>EA s12_3: 7 / - / 14 / 13 (0.0003) | IRA s12A_6 (0.00204) | decline | reranker (below top 5) |
| F5-fe | KEEP | legal | EA s60N: 23 / 6 / 14 / 1 (0.7075)<br>TLB r4_1: 4 / 40 / 11 / 3 (0.5905)<br>TLB r6_1: 46 / 38 / - / - (0.0157)<br>IRA s20_1: 30 / 132 / - / - (0.0004)<br>EA s12_3: 6 / 60 / 13 / 14 (0.0546) | EA s60N (0.70821) | pass | kept |
| GH-IS-16 | KEEP | raw | IRA s20_1A: 6 / - / 12 / 2 (0.0113) | IRA s33C_1 (0.03691) | pass | kept |
| GH-IS-16 | KEEP | legal | IRA s20_1A: 1 / 62 / 9 / 2 (0.6004) | IRA s20_1 (0.75833) | pass | kept |
| GH-IS-16 | KEEP | glossary | IRA s20_1A: 29 / 131 / - / - (0.0144) | SWK s14_1 (0.37182) | pass | candidates (dense and BM25 both miss top 20) |
| GH-IS-05 | KEEP | raw | EA s60A_3 def: 1 / 3 / 1 / 1 (0.1043)<br>EA s60A_1: 12 / 12 / 4 / 7 (0.0027) | EA s60A_3 def (0.10393) | pass | kept |
| GH-IS-05 | KEEP | legal | EA s60A_3 def: 1 / 1 / 1 / 1 (0.9821)<br>EA s60A_1: 6 / 6 / 4 / 10 (0.0779) | EA s60A_3 def (0.98222) | pass | kept |
| GH-IS-05 | KEEP | glossary | EA s60A_3 def: 1 / 1 / 1 / 1 (0.9637)<br>EA s60A_1: 12 / 10 / 8 / 10 (0.0075) | EA s60A_3 def (0.96371) | pass | kept |
| GH-IS-09 | KEEP | raw | EA s20: 1 / 179 / 7 / 13 (0.0004) | EA s19_1 (0.0297) | decline | reranker (below top 5) |
| GH-IS-09 | KEEP | legal | EA s20: 2 / 7 / 2 / 2 (0.9332) | EA s81E_2 (0.94976) | pass | kept |
| GH-IS-09 | KEEP | glossary | EA s20: 2 / 6 / 3 / 6 (0.1754) | EA s21_1 (0.55206) | pass | reranker (below top 5) |

| Case | Resolver | Version | Reranker top 3 (score) | Gate |
|---|---|---|---|---|
| GH-OS-01 | KEEP | raw | EA s24_2 (0.0164), EA s24_1 (0.01423), EA s24_8 (0.0109) | decline |
| GH-OS-01 | KEEP | legal | EA s24_2 (0.07423), EA s24_1 (0.05562), EA s24_8 (0.05165) | **pass** |
| GH-OS-01 | KEEP | glossary | EA s24_2 (0.34422), EA s24_1 (0.27894), EA s24_8 (0.23179) | **pass** |
| GH-OS-01 | KEEP | probe_no_topic | EA s24_2 (0.48465), EA s24_8 (0.43452), EA s24_1 (0.16331) | **pass** |
| GH-OS-02 | KEEP | raw | EA s24_6 (0.00489), EA s24_8 (0.00053), EA s24_1 (0.00052) | decline |
| GH-OS-02 | KEEP | legal | EA s24_6 (0.10595), EA s24_1 (0.01094), EA s24_3 (0.0099) | **pass** |
| GH-OS-02 | KEEP | glossary | EA s24_1 (0.06879), EA s24_6 (0.06645), EA s24_2 (0.05686) | **pass** |
| GH-OS-03 | REWRITE | raw | EA s24_8 (0.00078), EA s25_2 (0.00019), EA s24_1 (0.00013) | decline |
| GH-OS-03 | REWRITE | resolver | EA s24_8 (0.0121), EA s24_2 (0.00178), EA s25_2 (0.00132) | decline |
| GH-OS-03 | REWRITE | legal | EA s24_8 (0.0248), EA s24_2 (0.0024), EA s25_2 (0.00214) | decline |
| GH-OS-03 | REWRITE | glossary | EA s24_8 (0.04621), EA s24_2 (0.02315), EA s24_1 (0.00845) | **pass** |
| GH-OS-03 | REWRITE | probe_no_topic | EA s24_8 (0.04629), EA s25_2 (0.02199), EA s24_2 (0.0069) | **pass** |
| GH-OS-04 | KEEP | raw | TLB r15_2 (0.00086), EA s25_1 (0.00018), TLB r4_2 (0.00012) | decline |
| GH-OS-04 | KEEP | legal | TLB r4_1 (0.01957), TLB r10_1 (0.01116), TLB r4_2 (0.00674) | decline |
| GH-OS-04 | KEEP | glossary | EA s12_3 (0.58451), TLB r4_1 (0.43821), EA s12_1 (0.40946) | **pass** |
| GH-OS-06 | REWRITE | raw | EA s25A_4 (0.00108), EA s12_2 (0.00088), EA s57 (0.00056) | decline |
| GH-OS-06 | REWRITE | resolver | EA s12_2 (0.00304), EA s57 (0.00222), EA s12_4 (0.00151) | decline |
| GH-OS-06 | REWRITE | legal | EA s57 (0.00512), EA s12_2 (0.00128), EA s12_4 (0.00106) | decline |
| GH-OS-06 | REWRITE | glossary | EA s12_2 (0.28897), EA s57 (0.08663), EA s12_1 (0.03684) | **pass** |
| GH-OS-09 | KEEP | raw | TLB r3_1 (0.00024), EA s60I_1C (0.00022), EA s18A (0.00019) | decline |
| GH-OS-09 | KEEP | legal | EA s21_2 (0.01578), EA s21_1 (0.01358), EA s13_1 (0.00888) | decline |
| GH-OS-09 | KEEP | glossary | EA s21_1 (0.15883), EA s21_2 (0.11338), EA s20 (0.0485) | **pass** |
| RDT-009 | KEEP | raw | TLB r12_3 (0.08036), TLB r11_1 (0.02904), SBH s104D_1 (0.00541) | **pass** |
| SBH-033 | KEEP | raw | SBH s103_6 (0.04225), SBH s83_8 (0.01858), SBH s103_5 (0.00612) | **pass** |
