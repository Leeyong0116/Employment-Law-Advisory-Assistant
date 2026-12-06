"""Claude's manual scores (run 1 outputs, read against the original input; run-2 differences read separately).
Order: meaning, factual, intent, uncertainty, completeness, fluency (1-5). Default 5; only deviations are listed, with
the reason. A leading newline in every ilmu-v3.1 output is a formatting artefact, ignored for scoring and reported.
Not a human or legal review.
"""
V, M = "ilmu-v3.1", "ilmu-mini-v3.3"
FULL = (5, 5, 5, 5, 5, 5)
DEVIATIONS = {
    V: {
        "BM-04": ((4, 4, 5, 4, 5, 5), "'buang pekerja' (lay off workers) became 'lay me off': the user did not say they were targeted; 'rasanya' rendered as 'I wonder' (run 2: 'do you think')"),
        "BM-07": ((5, 5, 5, 5, 5, 4), "'how many times my salary does the employer have to pay' is slightly awkward"),
        "BM-08": ((5, 5, 5, 5, 4, 5), "'memang' (really) dropped: 'not sure if it was my fault'"),
        "BM-10": ((5, 5, 5, 5, 4, 5), "'sendiri' (my own) resignation letter dropped"),
        "MG-01": ((5, 5, 5, 5, 5, 4), "'is it legit or not' kept colloquial"),
        "MG-06": ((3, 5, 5, 5, 3, 2), "NOT TRANSLATED: returned the input verbatim ('Boss potong gaji RM300 because I MC 2 days')"),
        "MG-07": ((3, 4, 3, 4, 5, 5), "statement 'Chinese New Year also must work' (I have to work even on CNY) turned into a question 'Do I have to work on CNY?'"),
        "MG-08": ((5, 5, 5, 5, 5, 4), "subject missing: 'Got a RM5k bonus this year'"),
        "ZT-05": ((4, 5, 5, 5, 5, 5), "'離職' (leave the job) narrowed to 'resign'"),
    },
    M: {
        "BM-01": ((3, 4, 3, 5, 5, 5), "CHANGED ACTION: 'suruh saya berhenti serta-merta' (tell me to stop working immediately) became 'ask me to resign immediately'; the user had already resigned"),
        "BM-02": ((5, 5, 5, 5, 5, 4), "'has not been received yet until today' awkward"),
        "BM-04": ((2, 3, 3, 3, 4, 2), "CHANGED ACTION/SUBJECT: 'lay off workers' became 'fire the employee'; question garbled ('I think I get how much compensation, right?')"),
        "BM-08": ((4, 5, 5, 5, 5, 3), "'potong gaji' as 'cut my salary' (deduction or reduction is ambiguous); 'Is it allowed for him to cut?' awkward"),
        "MG-01": ((5, 5, 5, 5, 5, 4), "'is that legit or not' kept colloquial"),
        "MG-03": ((5, 5, 5, 5, 5, 4), "'OT' left unexpanded"),
        "MG-04": ((4, 5, 5, 5, 5, 3), "'burn' translated literally as 'burned' (forfeited)"),
        "MG-05": ((5, 5, 5, 5, 5, 3), "Manglish particles 'lah', 'ah' left in the English"),
        "MG-06": ((4, 5, 5, 5, 5, 5), "'potong gaji' as 'cut my salary' (deduction or reduction is ambiguous)"),
        "MG-07": ((3, 4, 3, 4, 5, 5), "statement 'Chinese New Year also must work' turned into a question 'Do I have to work during CNY?'"),
        "ZH-02": ((5, 5, 5, 5, 5, 4), "'pay together next month' literal"),
        "ZH-09": ((5, 5, 5, 5, 5, 4), "'work offer' instead of 'job offer'"),
        "ZT-05": ((4, 4, 5, 5, 5, 5), "'公積金' rendered as 'EPF' (an inference, though correct for Malaysia); '離職' narrowed to 'resigning'"),
        "EN-03": ((5, 5, 5, 5, 5, 5), "pass-through not exact: 'I've' expanded to 'I have' (harmless)"),
    },
}

# DeepSeek arms (added 2026-12-05, same rules; run 1 scored)
DOFF, DON = "deepseek-flash (thinking off)", "deepseek-flash (thinking on)"
DEVIATIONS[DOFF] = {
    "BM-01": ((5, 5, 5, 5, 5, 4), "comma splice 'last week, one month's notice'"),
    "BM-02": ((5, 5, 5, 5, 5, 4), "'hasn't come in until today' literal"),
    "BM-03": ((5, 5, 5, 5, 5, 4), "'Is this way correct?' literal"),
    "BM-05": ((5, 5, 5, 5, 5, 4), "'Can it be like that?' literal"),
    "BM-07": ((5, 5, 5, 5, 5, 4), "'how many times the salary must the employer pay' awkward"),
    "BM-08": ((5, 5, 5, 5, 5, 4), "'Can he deduct?' terse"),
    "MG-02": ((4, 5, 5, 5, 5, 2), "barely translated: 'Company already 2 weeks late in paying salary, can report to the labour office or not?' (no subject)"),
    "MG-03": ((5, 5, 5, 5, 5, 4), "no subject: 'Having to work overtime ...'"),
    "MG-06": ((4, 5, 5, 5, 5, 3), "'cut my salary' (deduction or reduction ambiguous); 'can he do that one' left in Manglish"),
    "MG-07": ((2, 3, 2, 4, 5, 4), "CHANGED SUBJECT and sentence type: 'Must you also work on Chinese New Year...?' (run 2: left untranslated 'Chinese New Year also have to work')"),
    "ZH-01": ((5, 5, 5, 5, 5, 4), "'Whose should I follow?' awkward"),
    "ZT-05": ((4, 5, 5, 5, 5, 5), "'離職' (leave the job) narrowed to 'resigning'"),
    "EN-03": ((5, 5, 5, 5, 5, 5), "pass-through not exact: 'do I get' became 'can I get', 'I've' became 'I have'"),
}
DEVIATIONS[DON] = {
    "BM-01": ((5, 5, 5, 5, 5, 4), "comma splice 'last week, one month's notice'"),
    "BM-03": ((5, 5, 5, 5, 5, 4), "'Is this way correct?' literal"),
    "BM-05": ((5, 5, 5, 5, 5, 4), "'Can they do that like that?' awkward"),
    "BM-07": ((5, 5, 5, 5, 5, 4), "'how many times the salary must the employer pay' awkward"),
    "MG-03": ((5, 5, 5, 5, 5, 3), "Manglish particles 'leh', 'meh' left in; no subject"),
    "MG-07": ((3, 4, 4, 3, 5, 5), "statement turned into a hypothetical: 'If we have to work on Chinese New Year too...' (run 2: 'If I also have to work...')"),
    "ZT-05": ((4, 5, 5, 5, 5, 5), "'離職' (leave the job) narrowed to 'resigning'"),
}
