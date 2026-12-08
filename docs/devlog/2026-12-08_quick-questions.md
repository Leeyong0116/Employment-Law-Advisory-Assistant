# Devlog 2026-12-08: quick questions on the empty chat screen

Plan `docs/plans/2026-12-08-quick-questions.md`. Branch `quick-questions` (from `main` `5b3472b`). Frontend only.

## Request
- Author: a 2x2 layout of quick questions in the main chat interface; Claude chooses the questions. (The FAQ list with its own search, and a fixed greeting reply, were discussed and left for later.)

## Built
- `QuestionChips` gets an optional `grid` prop: 2x2 cards (one column on narrow screens) instead of the wrapped row used for follow-up suggestions.
- `App.tsx`: `QUICK_QUESTIONS` (4) shown in the empty state; a pick fills the question box, like the follow-up chips. Nothing is sent: the region is required and never defaulted, and the user can edit first.
- Questions, one per main topic, no region or Act named: minimum wage (SWK-088), paid maternity leave (SWK-028; peninsular checked live today), notice to end a contract (SBH-040, SWK-023), unfair dismissal (JPPM-002). Each was answered in both Experiment D gold v2 runs in at least one region. Reworded in the user's voice; not re-run (no paid run).

## Tests
- 2 new App tests (4 cards, a pick fills the box and sends nothing; gone once a conversation is open). Frontend 85 passed; `tsc` and `vite build` clean; oxlint warnings only the 3 existing shadcn ones.
- Not seen in a browser by Claude: the headless browser here lacks system libraries (`libnss3`). The author checks the layout at http://localhost:5173.

## Commit
- Committed `5126a07` on `quick-questions` and pushed (author: "you make it"); not merged.

## Later the same day: source PDF link (branch `source-pdf-link`, plan `docs/plans/2026-12-08-source-pdf-link.md`)
- Author asked for sub-features 1 (open the official PDF at the page) and 2 (live pipeline steps).
- Feature 1 was bigger than first said: stored links are weak and `source_page` is the printed number. Author chose to serve our own PDFs.
- Built `src/api/documents.py` (`SourcePdfs`, `page_map`), `GET /api/documents/{doc_id}/pdf`, `Provision.pdf_url`, the panel link. OpenAPI dump and frontend types regenerated.
- Tests: 10 new backend (771 passed), 2 new frontend (87 passed), build clean. Live check: every chunk gets a page link; mapping checked against chunk text 2,049 / 2,055.

## Later the same day: live pipeline steps (branch `live-steps`, plan `docs/plans/2026-12-08-live-steps.md`)
- The frontend now asks over the existing stage stream and shows three steps (understanding, searching, writing).
- Stream gains a first `understanding` stage; `retrieving` moved to just before the search. `/api/ask` unchanged.
- Tests: backend 771 passed; frontend 93 passed; build clean. Live through the Vite proxy: events arrive as they happen.
- Branches stack: `quick-questions` -> `source-pdf-link` -> `live-steps`. None merged into `main`. Layout not seen in a browser by Claude (headless browser lacks `libnss3`).
