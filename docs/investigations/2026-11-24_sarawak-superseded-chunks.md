# Investigation: Sarawak Cap. 76 chunks marked "superseded" too widely (opened 2026-11-24)

Status: **fixed 2026-11-27** (author: "fix it"; devlog `docs/devlog/2026-11-27_sarawak-superseded-fix-and-repeat-run.md`). Superseded Cap. 76 chunks 138 -> 74; 61 back to in force; 3 now deleted (s.3(3), s.7(2), s.60(2)); no text changed. Cause confirmed: A1754 sections under 450 words are one chunk and were linked to the whole section. Fix: `named_targets` / `only_inserts` in `src/ingestion/amendments.py`. The rest of this note is the original investigation.

## The problem

Act A1754 amends many Cap. 76 sections in only some subsections. The ingestion marks a Cap. 76 chunk `status: "superseded"` (with `amended_by`) when an A1754 chunk amends it. In several sections **every** chunk of the section is marked, including subsections A1754 does not change.

Known case (CLAUDE.md, "Data issues found"): A1754 s.24 changes s.84(1), (2), (7) and (11) only, but all 11 s.84 chunks (`SWK76_s84_1` to `SWK76_s84_10`, `SWK76_s84_11_def_children`) are `superseded`, linked to `A1754_s24`. The M4 smoke answer then stated the old s.84(2) wording.

## Why it matters

- Prompt rule 5 (m4-v2) and the frontend status banners treat a superseded chunk as "not the current wording". An unchanged subsection marked superseded is presented as replaced law: a correct, in-force provision looks out of date.
- Expansion pulls the whole amending chunk for every one of those subsections, so the context fills with amendment text that is not about the retrieved subsection.
- Traceability (core contribution 1) holds: citations still point at the real chunk. But the status shown with it is wrong.

## Evidence so far (2026-11-24, read-only look at `data/processed/chunks.jsonl`)

- 138 Cap. 76 chunks are `superseded`, linked from 61 A1754 chunks.
- Largest groups: A1754 s.34 -> 13 chunks (s.105: changes the marginal note, (1) and (10)); s.24 -> 11 (s.84); s.57 -> 11 (s.129, changes (1)); s.33 -> 10 (s.104, changes (1)); s.27 -> 6 (s.97, changes the marginal note and (1)).
- A rough text heuristic finds 9 A1754 chunks whose text names specific subsections ("in subsection (1)", "for subsection (2)") but which are linked to the whole section: about **50 principal chunks possibly over-marked**. The heuristic is rough: it also counts subsections only mentioned inside the new wording (s.24 mentions "(6)"). Each case needs checking against the Act.

## Likely cause (to confirm)

`src/ingestion/amendments.py`, `link()`:
- Each A1754 chunk carries a "narrowest target" (`_narrow`: section, subsection or defined term).
- When no subsection is found, the pool is the whole section, and every chunk in it becomes `superseded`.
- `A1754_s24` is a single chunk holding instructions (a) to (d) for four subsections. It was not split at its instruction paragraphs, so it has no single subsection, and the whole of s.84 was marked.
- The docstring says long sections are split at instruction paragraphs. Why s.24 (and s.34, s.57, s.33) stayed whole is the first thing to check.

## Proposed investigation steps (no change until agreed)

1. For each of the 9 flagged A1754 chunks, list the subsections the Act actually changes (read the A1754 PDF) and compare with the `amends` list.
2. Find why these sections were not split at "(a) by substituting for subsection (1) ..." (the instruction pattern, or a length rule).
3. Decide the fix with the author: split at instructions so each part links to its subsection; or keep one chunk but link only the named subsections. Either way, unchanged subsections go back to `in_force` with no `amended_by`.
4. Effects to measure after a fix:
   - `chunks.jsonl` changes, so the index version changes. With A2's vector reuse only edited chunks are re-embedded, and a status change re-embeds nothing (status is not embedded).
   - Gold v1 retrieval and answer runs need a re-run. Sarawak items SWK-152 and SWK-184 (non-current law cited) are the ones to watch.
   - Report as a documented data error, the one kind of change allowed to gold v1 results.
5. Tell Dr Azam (already in CLAUDE.md "Data issues found").
