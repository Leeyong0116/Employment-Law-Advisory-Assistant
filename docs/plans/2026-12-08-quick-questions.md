# Plan: quick questions on the empty chat screen (2026-12-08)

**Request (author, 2026-12-08):** "in the main chat interface introduce 2x2 layout for quick question, you can decide what to choose from". This is the "4 suggested topics" item of the M6 landing page, deferred on 2026-11-04.

Branch `quick-questions` (from `main` `5b3472b`). Frontend only; no backend, prompt or retrieval change.

## Behaviour
- The empty chat screen (no conversation open) shows 4 question cards in a 2x2 grid (one column on narrow screens), under the existing welcome text.
- Clicking a card **fills the question box**; the user picks a region (if not yet chosen) and presses Send. Same behaviour as the follow-up chips (`QuestionChips`). Reason: the region is required and never defaulted (plan D3), and the user can read or edit the question first.
- The cards disappear once a conversation is open (they are part of the empty state).

## The 4 questions (one per main topic, no region or Act named, so they fit every region)
| Topic | Question | Evidence (Experiment D gold v2, answered in runs 1 and 2) |
|---|---|---|
| Wages | What is the current minimum wage? | SWK-088 (Minimum Wages Order 2024, whole of Malaysia) |
| Leave | How many days of paid maternity leave am I entitled to? | SWK-028; peninsular checked live 2026-12-08 (98 days) |
| Termination | How much notice must my employer give to end my contract? | SBH-040, SWK-023 |
| Dismissal | What can I do if I believe I have been unfairly dismissed? | JPPM-002 (IRA, whole of Malaysia) |

The wording is in the user's voice, not the exact gold wording; not re-run (no paid run). The FAQ list with search stays for later.

## Code
- `QuestionChips`: optional `grid` prop (2x2 cards instead of a wrapped row). Reused, no new component.
- `App.tsx`: `EmptyState` gets `onPick`, renders `QuestionChips` with `QUICK_QUESTIONS`.

## Tests (TDD, `App.test.tsx`)
- The empty state lists the 4 quick questions.
- Clicking one fills the question box and sends nothing.
- The quick questions are gone once a conversation is open.
