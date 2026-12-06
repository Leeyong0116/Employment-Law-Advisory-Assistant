"""Claude's manual scores for the supplementary arms: same method as 2026-12-05_ilmu_translation/scores.py.
Run-1 outputs read against the original; run-2 differences read separately. Order: meaning, factual, intent,
uncertainty, completeness, fluency (1-5). Default 5; only deviations listed, with the reason. Not a human or legal review.
Scores rate the translated content. Pass-through compliance on the English controls is reported separately (as on
2026-12-05). The scorer is a Claude model scoring a Claude model, among others: a possible self-preference bias.
"""
CL, GP, GE = "claude-sonnet-5-5", "gpt-6.2-sol", "gemini-4-hydrogen"
FULL = (5, 5, 5, 5, 5, 5)
DEVIATIONS = {
    CL: {
        "BM-04": ((4, 5, 5, 5, 5, 5), "'buang pekerja' (lay off workers) as 'terminate employees' (run 2: 'dismiss'): broader, can steer towards dismissal rather than retrenchment"),
        "BM-07": ((5, 5, 5, 5, 5, 4), "'how many times my salary does the employer have to pay' awkward (same as ilmu-v3.1)"),
        "MG-03": ((5, 5, 5, 5, 5, 4), "no subject: 'Have to work overtime ...'"),
        "MG-04": ((4, 5, 5, 5, 5, 3), "'burn' kept literally: 'otherwise it gets burned' (forfeited)"),
        "MG-07": ((3, 4, 4, 3, 5, 5), "statement turned into a hypothetical: 'If I also have to work during CNY...' (run 2: a question 'Do I also have to work...?')"),
        "ZH-08": ((5, 5, 5, 5, 5, 4), "'Is it allowed to deduct like this?' awkward"),
    },
    GP: {
        "BM-07": ((5, 5, 5, 5, 5, 4), "'how many times my usual pay does my employer have to pay me' slightly awkward"),
        "MG-01": ((5, 5, 5, 5, 5, 4), "'is that legit or not' kept colloquial"),
        "MG-07": ((3, 4, 4, 3, 5, 5), "statement turned into a hypothetical: 'If I have to work on CNY too, do I get triple pay?' (both runs)"),
        "ZH-04": ((4, 5, 5, 5, 5, 5), "'赔偿' (compensation) as 'severance pay': a legal term the prompt forbids adding (run 2: 'compensation')"),
    },
    GE: {
        "BM-07": ((5, 5, 5, 5, 5, 4), "'how many times the salary does the employer have to pay' awkward"),
        "ZT-05": ((4, 5, 5, 5, 5, 5), "'離職' (leave the job) narrowed to 'resigning'"),
    },
}
# Read but not deducted: GP BM-10 'resigning voluntarily' for 'sendiri' (an interpretation, meaning kept);
# GP BM-11 'Employees Provident Fund (EPF)' (KWSP is the EPF); GP MG-08 'RM5,000' for 'RM5k'; GE ZH-02 run 2 'labor bureau' (literal).
# Pass-through (not in the scores): Claude added commentary on all 5 English controls in both runs
# ('The input is already in English, so no translation is needed: ...', sometimes 'If you meant to submit text in another
# language, please send it'), against 'Return only the English translation' and 'Do not add explanations or commentary'.
