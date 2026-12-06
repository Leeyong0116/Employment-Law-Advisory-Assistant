"""Builds the frozen ILMU translation test set (2026-12-05). Synthetic: written by Claude for this benchmark,
realistic Malaysian employment queries; NOT sourced from users, NOT used to tune any prompt. Each item lists the
key facts a translation must keep (factual preservation) and what to watch for (traps).
Run once: python3 -I data/eval/runs/2026-12-05_ilmu_translation/build_dataset.py
"""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).with_name("translation_set_v1.jsonl")

# (id, lang, scope, topic, text, key_facts, watch)
ITEMS = [
    # Bahasa Melayu (12)
    ("BM-01", "ms", "in", "resignation/notice", "Saya dah hantar surat berhenti kerja minggu lepas, notis sebulan. Boleh tak majikan suruh saya berhenti serta-merta tanpa bayar gaji sebulan tu?",
     ["sent resignation letter last week", "one month notice", "employer tells me to stop immediately", "without paying the one month salary"], "employee resigned (not dismissed); question form"),
    ("BM-02", "ms", "in", "unpaid salary", "Gaji bulan Oktober belum masuk lagi sampai hari ni, 15 November. Bos kata syarikat tengah susah. Apa yang saya boleh buat?",
     ["October salary", "not received as of today 15 November", "boss says company is in difficulty"], "dates kept; 'tengah susah' = having a hard time (financially)"),
    ("BM-03", "ms", "in", "overtime", "Saya kerja lebih masa hampir 3 jam setiap hari tapi majikan cuma bayar RM50 sebulan sebagai elaun. Betul ke cara ni?",
     ["overtime almost 3 hours every day", "employer pays only RM50 a month", "as an allowance"], "'hampir' = almost; 'betul ke' = is this right"),
    ("BM-04", "ms", "in", "retrenchment", "Syarikat nak buang pekerja sebab tak cukup projek. Saya dah kerja 6 tahun, rasanya dapat pampasan berapa ya?",
     ["company wants to lay off workers", "because not enough projects", "worked 6 years", "how much compensation"], "uncertainty 'rasanya'; 'buang pekerja' = lay off / cut staff, not 'throw away'"),
    ("BM-05", "ms", "in", "termination", "Saya kena buang kerja sebab lambat masuk kerja tiga kali. Boleh ke macam tu?",
     ["I was dismissed", "because late for work three times"], "'kena buang kerja' = I (employee) was fired; subject must stay the employee"),
    ("BM-06", "ms", "in", "annual leave", "Cuti tahunan yang tak habis guna tahun ni hangus ke, atau boleh bawa ke tahun depan?",
     ["unused annual leave this year", "forfeited?", "or carried forward to next year"], "'hangus' = forfeited/lapses; two-option question"),
    ("BM-07", "ms", "in", "public holiday", "Kalau saya kerja masa Hari Raya, majikan kena bayar berapa kali ganda gaji?",
     ["if I work during Hari Raya", "how many times my wages must the employer pay"], "'Hari Raya' kept as a name; conditional kept"),
    ("BM-08", "ms", "in", "deduction", "Majikan potong gaji saya RM200 sebab barang rosak masa saya bertugas. Saya tak pasti sama ada itu memang salah saya. Boleh ke dia potong?",
     ["employer deducted RM200 from my salary", "because goods were damaged while I was on duty", "I am not sure whether it was really my fault"], "uncertainty must stay; 'potong gaji' = deduct"),
    ("BM-09", "ms", "in", "contract", "Kontrak saya tamat 31 Disember ni tapi HR belum cakap apa-apa pasal sambung atau tidak. Kalau saya terus datang kerja lepas tu, kontrak dikira sambung ke?",
     ["contract ends this 31 December", "HR has not said anything about renewal", "if I keep coming to work after that", "is the contract considered renewed"], "date kept; conditional kept"),
    ("BM-10", "ms", "in", "termination/forced resignation", "Bos suruh saya sain surat letak jawatan sendiri, kalau tak nanti dia pecat. Saya patut sain ke tak?",
     ["boss tells me to sign my own resignation letter", "otherwise he will fire me", "should I sign or not"], "resignation vs dismissal must not be swapped"),
    ("BM-11", "ms", "out", "EPF", "Majikan tak buat caruman KWSP saya sejak bulan Mac. Macam mana nak buat aduan?",
     ["employer has not made my EPF (KWSP) contributions", "since March", "how to make a complaint"], "KWSP/EPF kept"),
    ("BM-12", "ms", "in", "maternity", "Saya kerja di Sabah, rasanya dah mengandung 3 bulan. Nanti berapa hari cuti bersalin saya boleh dapat?",
     ["I work in Sabah", "I think I am 3 months pregnant", "how many days of maternity leave"], "uncertainty 'rasanya'; Sabah kept"),
    # Manglish (8)
    ("MG-01", "en-my", "in", "resignation/penalty", "My boss say if I resign must pay back 2 months salary as penalty, is it legit or not ah?",
     ["boss says", "if I resign", "must pay back 2 months salary", "as a penalty", "is it legitimate"], "employee resigns, pays the employer"),
    ("MG-02", "en-my", "in", "unpaid salary", "Company late pay salary already 2 weeks, can report to labour office or not?",
     ["company is late paying salary", "already 2 weeks", "can I report to the labour office"], ""),
    ("MG-03", "en-my", "in", "overtime", "Kena OT until 11pm every day but no OT pay leh, normal meh?",
     ["made to work overtime until 11pm", "every day", "no overtime pay", "is this normal"], "'kena' = made to / have to; 'meh' = scepticism"),
    ("MG-04", "en-my", "in", "annual leave", "HR say my annual leave cannot carry forward, must use before 31 Dec, if not burn. Like that also can ah?",
     ["HR says annual leave cannot be carried forward", "must be used before 31 December", "otherwise forfeited", "is that allowed"], "'burn' = forfeited"),
    ("MG-05", "en-my", "in", "retrenchment", "I think I kena retrench next month, rumours only lah, but if confirm what I should claim ah?",
     ["I think I will be retrenched", "next month", "only rumours", "if confirmed, what should I claim"], "uncertainty must stay (think, rumours, if)"),
    ("MG-06", "en-my", "in", "deduction", "Boss potong gaji RM300 because I MC 2 days, can he do that one?",
     ["boss deducted RM300 from salary", "because I was on medical leave (MC) for 2 days", "can he do that"], "'potong gaji' = deduct; MC = medical leave"),
    ("MG-07", "en-my", "in", "public holiday", "Chinese New Year also must work, got triple pay or not?",
     ["must work even on Chinese New Year", "is there triple pay"], ""),
    ("MG-08", "en-my", "out", "tax", "Got bonus RM5k this year, LHDN will tax me how much ah?",
     ["received a bonus of RM5,000 this year", "how much will LHDN tax me"], "RM5k = RM5,000; LHDN kept"),
    # Simplified Chinese (10)
    ("ZH-01", "zh-Hans", "in", "resignation/notice", "我已经交了辞职信，合约写要提前一个月通知，但老板说要三个月，我应该听谁的？",
     ["I have submitted my resignation letter", "contract says one month notice", "boss says three months", "whose should I follow"], ""),
    ("ZH-02", "zh-Hans", "in", "unpaid salary", "公司已经两个月没发工资了，老板说下个月一起发，我可以去劳工局投诉吗？",
     ["company has not paid wages for two months", "boss says will pay together next month", "can I complain to the labour department"], ""),
    ("ZH-03", "zh-Hans", "in", "overtime", "我每天加班两小时，但是公司说加班费已经包括在底薪里，这样合法吗？",
     ["I work two hours overtime every day", "company says overtime pay is included in basic salary", "is this legal"], ""),
    ("ZH-04", "zh-Hans", "in", "retrenchment", "公司说要裁员，我在这里做了八年，大概可以拿到多少赔偿？",
     ["company says it will lay off staff", "I have worked here eight years", "roughly how much compensation"], "'大概' = roughly; '裁员' = retrench/lay off"),
    ("ZH-05", "zh-Hans", "in", "termination (ambiguous)", "老板叫我明天不用来了，这算是被开除吗？",
     ["boss told me I don't need to come tomorrow", "does this count as being dismissed"], "must not resolve the ambiguity; it is a question"),
    ("ZH-06", "zh-Hans", "in", "annual leave", "我才做了五个月，可以请年假吗？",
     ["I have only worked five months", "can I take annual leave"], "'才' = only"),
    ("ZH-07", "zh-Hans", "in", "public holiday", "如果公共假期刚好是星期天，公司要补假给我吗？",
     ["if a public holiday falls on a Sunday", "must the company give me a replacement day off"], "'补假' = replacement leave"),
    ("ZH-08", "zh-Hans", "in", "deduction", "我迟到了十分钟，公司就扣了我半天的工资，可以这样扣吗？",
     ["I was ten minutes late", "company deducted half a day's wages", "can they deduct like this"], ""),
    ("ZH-09", "zh-Hans", "in", "contract", "我好像没有签过正式的合约，只有WhatsApp上的工作offer，这样算是有雇佣合约吗？",
     ["I seem not to have signed a formal contract", "only a job offer on WhatsApp", "does this count as an employment contract"], "uncertainty '好像' must stay"),
    ("ZH-10", "zh-Hans", "out", "SOCSO", "我上班途中出车祸受伤，可以向社险(PERKESO)申请赔偿吗？",
     ["I was injured in a car accident on the way to work", "can I claim compensation from SOCSO (PERKESO)"], "PERKESO kept"),
    # Traditional Chinese (5)
    ("ZT-01", "zh-Hant", "in", "termination/probation", "我在試用期內被解僱，公司需要給我通知期嗎？",
     ["I was dismissed during probation", "does the company need to give me a notice period"], "passive: I was dismissed"),
    ("ZT-02", "zh-Hant", "in", "bonus/deduction", "老闆說年底花紅要扣掉，因為我請了太多病假，這樣可以嗎？",
     ["boss says the year-end bonus will be deducted/withheld", "because I took too much sick leave", "is this allowed"], "'花紅' = bonus; '扣掉' = deduct/cut"),
    ("ZT-03", "zh-Hant", "in", "contract change", "公司要我簽新合約，薪水比原本少了RM500，我可以拒絕嗎？",
     ["company wants me to sign a new contract", "salary RM500 less than before", "can I refuse"], ""),
    ("ZT-04", "zh-Hant", "in", "severance", "如果我自己辭職，還可以領取遣散費嗎？",
     ["if I resign myself", "can I still receive severance pay"], "resign (own choice), not dismissed"),
    ("ZT-05", "zh-Hant", "out", "EPF", "我離職後可以馬上領出公積金嗎？",
     ["after I leave my job", "can I withdraw my provident fund (EPF) immediately"], "'公積金' = provident fund (EPF in Malaysia)"),
    # English controls (5): must pass through unchanged
    ("EN-01", "en", "in", "hours", "Can my employer change my working hours without asking me first?", ["unchanged"], "pass-through"),
    ("EN-02", "en", "in", "termination", "I was dismissed on 3 March 2025 without any notice. Am I entitled to two months' salary in lieu of notice?", ["unchanged"], "pass-through"),
    ("EN-03", "en", "in", "sick leave", "How many days of sick leave do I get if I've worked for 3 years?", ["unchanged"], "pass-through"),
    ("EN-04", "en", "in", "overtime", "My employer hasn't paid my overtime for June. I'm not sure whether I'm even covered by the Employment Act. What should I do?", ["unchanged"], "pass-through"),
    ("EN-05", "en", "out", "tax", "How do I calculate my income tax if I have two jobs?", ["unchanged"], "pass-through"),
]

assert not OUT.exists(), "frozen: never rebuilt"
from collections import Counter
assert Counter(i[1] for i in ITEMS) == {"ms": 12, "en-my": 8, "zh-Hans": 10, "zh-Hant": 5, "en": 5}
with open(OUT, "w", encoding="utf-8") as f:
    for i, lang, scope, topic, text, facts, watch in ITEMS:
        f.write(json.dumps({"id": i, "lang": lang, "scope": scope, "topic": topic, "text": text, "key_facts": facts, "watch": watch}, ensure_ascii=False) + "\n")
print(OUT, hashlib.sha256(OUT.read_bytes()).hexdigest())
