# Plan: live pipeline steps while an answer is prepared (2026-12-08)

**Request (author, 2026-12-08):** feature 2 of the sub-feature list. Branch `live-steps` (from `source-pdf-link`).

## Behaviour
- While a question waits, the page shows three steps instead of one "Searching..." line: Understanding your question, Searching the statutes, Writing the answer. Done steps get a tick, the current one pulses, later ones are faded. The answer replaces the list when it arrives.
- The frontend asks over `POST /api/ask/stream` (built in M5, plan 2026-10-28 D1, not used by the frontend until now) instead of `POST /api/ask`. The answer event is the same `GeneratedAnswer` (existing test `test_answer_event_equals_json_endpoint`).
- Stages, not tokens (unchanged rule): every citation shown is still a checked one.

## Backend change (stream only)
- New first stage `understanding` before `engine.resolve` (translation, if any, and the resolver); `retrieving` now comes just before `engine.retrieve`, so it is not sent when nothing is searched (clarify / unclear). Event order when answered: stage, stage, retrieval, stage, answer. `/api/ask` unchanged. Smoke check updated to the new order.

## Frontend
- `askQuestion(query, region, history, onStage)` reads the server-sent events (split chunks handled); an `error` event or a stream that ends without an answer becomes the usual readable error.
- `PipelineSteps` component; `App` keeps the current stage of the pending turn.

## Tests
- Backend stream tests updated to the new order. Frontend: client stage order, split chunks, error event, early end; `PipelineSteps` states; App tests now serve the stream.
- Live: through the Vite proxy the events arrive as they happen (understanding 0 s, searching 0.9 s, writing 1.9 s, answer 17 s).
