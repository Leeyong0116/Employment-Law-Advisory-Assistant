"""Blinded manual scores (Claude, not human), written from blind_sheet.md before blind_key.json was opened.

Dimensions (1 to 5, default 5): M meaning, C Malaysian context, I legal intent, T terminology, E English quality,
P completeness, S consistency (run 2 vs run 1: 5 same meaning, 3 nuance differs, 1 adds/removes a critical error).
Flags per run: (type, severity, reason). Critical types: meaning, untranslated, subject, intent_swap, negation,
hallucination, missing_amount, commentary; "term" is critical or minor as marked; "not_normalised" is minor.
f1 = run-1 flags; f2 = run-2 flags (if run 2 is identical to run 1, f2 is taken as f1 by the summariser).

Scorer rule fixed before unblinding: "untranslated" (critical) = the output keeps Malay or Chinese content words
(e.g. "potong gaji"). Manglish returned unchanged but made only of English words and particles = "not_normalised"
(minor: E2, C3), because an English retriever still sees English words; it still fails rule "clear, natural English".
"""
UNCH = {"E": (2, "Manglish returned unchanged: not normalised"), "C": (3, "Malaysian expressions not interpreted")}
NN = [("not_normalised", "minor", "Manglish returned unchanged (English words only)")]
UNTR = {"M": (3, "meaning not rendered in English"), "C": (2, "potong gaji / MC not interpreted"), "I": (4, "structure kept, untranslated"),
        "T": (3, "Malay terms left"), "E": (1, "not English")}
MG07_IF = {"M": (3, "statement 'I must work even on CNY' turned into an 'if'"), "I": (2, "fact became hypothetical")}
MG07_IF_F = [("intent_swap", "critical", "statement turned into a conditional ('If I have to work')")]

S = {
    "BM-02": {"Y": {"d": {"E": (4, "'two weeks late from the usual date'")}}},
    "BM-05": {"X": {"S": (3, "run 1 'a month', run 2 'more than a month'")}, "Y": {"S": (3, "run 1 'more than a month', run 2 'one month'")}},
    "BM-14": {"Z": {"d": {"T": (4, "KWSP left without EPF")}}},
    "BM-15": {"X": {"d": {"T": (4, "PERKESO left without SOCSO (run 1)")}}, "Y": {"d": {"T": (4, "PERKESO left without SOCSO")}},
              "Z": {"d": {"T": (4, "PERKESO left without SOCSO")}}},
    "BM-20": {"X": {"d": {"M": (4, "'dituntut' = claimed against, not 'sued'"), "T": (4, "'sued' overstates a claim")}},
              "Y": {"d": {"E": (3, "'Can I be claimed to pay notice?'")}},
              "Z": {"d": {"E": (3, "'claimed against to pay notice' (run 1)")}}},
    "MG-02": {"Y": {"d": UNCH, "f1": NN}, "Z": {"d": {"E": (4, "'no need to pay OT'")}}},
    "MG-06": {"Y": {"d": UNTR, "f1": [("untranslated", "critical", "returned unchanged with 'potong gaji' (both runs)")]}},
    "MG-07": {"X": {"d": {**UNCH, "I": (3, "run 2 turned it into an 'if'")}, "f1": NN, "f2": MG07_IF_F,
                    "S": (1, "run 1 unchanged, run 2 adds the conditional")},
              "Y": {"d": MG07_IF, "f1": MG07_IF_F, "f2": MG07_IF_F},
              "Z": {"d": {"M": (4, "drops that the speaker must work"), "I": (4, "obligation dropped"), "P": (4, "'must work' omitted")}}},
    "MG-08": {k: {"d": {"E": (3, "Manglish word order kept"), "C": (4, "not normalised")}, "f1": NN} for k in "XYZ"},
    "MG-12": {"X": {"d": UNCH, "f1": NN}},
    "MG-13": {"X": {"d": UNCH, "f1": NN, "f2": [], "S": (3, "run 1 unchanged, run 2 translated")}},
    "MG-14": {"Z": {"d": UNCH, "f1": NN}},
    "MG-15": {"X": {"d": UNCH, "f1": NN}},
    "MG-16": {"Y": {"d": {"E": (4, "'just joined 6 months'")}}, "Z": {"d": {"E": (4, "'just joined for 6 months'")}}},
    "MG-17": {"Y": {"d": {"E": (4, "run 1 'Salary deduction for uniform is RM80'")}}, "Z": {"d": UNCH, "f1": NN}},
    "MG-20": {"X": {"d": UNCH, "f1": NN}},
    "MG-21": {"Z": {"d": UNCH, "f1": NN}},
    "MG-22": {"X": {"d": {"E": (3, "unchanged Manglish"), "C": (4, "not normalised")}, "f1": NN},
              "Y": {"d": {"E": (3, "unchanged Manglish"), "C": (4, "not normalised")}, "f1": NN}},
    "MG-23": {"X": {"d": UNCH, "f1": NN}, "Y": {"d": {"E": (4, "'until now in March'")}}},
    "MG-26": {"Z": {"d": {"E": (3, "'total around RM1,200 like that'")}}},
    "MG-28": {"X": {"d": UNCH, "f1": NN}, "Y": {"d": {"E": (3, "'if I pay back the salary can I?'")}}},
    "MG-29": {"X": {"d": UNCH, "f1": NN, "f2": [], "S": (3, "run 1 unchanged, run 2 translated")}},
    "MG-30": {"X": {"d": UNCH, "f1": NN}},
    "ZH-05": {"X": {"d": {"E": (4, "'does not give us public holidays' (drops 'off')")}}},
    "ZH-07": {"X": {"d": {"M": (4, "算给我 read literally as 'calculated', not 'paid'"), "C": (4, "Malaysian 算给我 = pay me")}},
              "Z": {"d": {"M": (4, "算给我 read literally as 'calculated', not 'paid'"), "C": (4, "Malaysian 算给我 = pay me")}}},
    "ZH-15": {"X": {"d": {"M": (4, "'any company rule' shifts to internal policy (run 1)"), "I": (4, "legal requirement blurred")}}},
    "ZH-17": {"Y": {"d": {"E": (4, "condition run together with a comma")}}},
    "ZH-18": {"X": {"S": (3, "run 2 'is being harassed' (ongoing) vs run 1 'was'")}},
    "MX-01": {"Y": {"d": {"E": (4, "'Boss said my OT'")}}},
    "MX-02": {"Y": {"d": {"P": (4, "'pun' (even) dropped")}}},
    "MX-04": {"Z": {"d": {"E": (3, "'boss says will only pay next week'")}}},
    "MX-05": {"X": {"d": {"M": (3, "the deduction that happened became a hypothetical question"), "I": (2, "fact became hypothetical"),
                          "P": (4, "'even' dropped")},
                    "f1": [("intent_swap", "critical", "statement 'RM200 was deducted' turned into 'Is it legal for my salary to be deducted'")]},
              "Z": {"d": {"E": (3, "run 1 'Having RM200 deducted ... , is this legal?'")}}},
    "MX-08": {"Y": {"d": {"E": (4, "'change me to the night shift' (run 1)")}}, "Z": {"d": {"E": (4, "'change me to the night shift'")}}},
    "MX-10": {"X": {"d": {"E": (3, "'My KWSP (EPF), the company has not contributed'"), "T": (4, "run 2 KWSP only")}},
              "Z": {"d": {"T": (4, "KWSP left without EPF")}}},
    "MX-11": {"X": {"d": {"E": (4, "run 1 drops articles")}}},
    "MX-13": {"Y": {"d": {"M": (4, "run 1 merges into a hypothetical"), "I": (3, "statement became 'Is it okay if'"), "E": (3, "muddled")},
                    "f1": [("intent_swap", "critical", "statement 'one month is forced' turned into 'Is it okay if ... is forced?'")], "f2": [],
                    "S": (1, "run 2 keeps the statement")}},
    "MX-15": {"Y": {"S": (3, "run 2 'I terminated' (could mean I quit) vs run 1 'I was terminated'")}},
}
