# Devlog 2026-12-08: translation layer merged and switched on

## Decision (author, 2026-12-08)
- "convert the translate phase into current system, go merge": the translation layer becomes part of the running system.
- `api.translation` set to **true** in `config/config.yaml` (it was committed false on the branch on 2026-12-07).
- `translation-layer` fast-forwarded into `main` and pushed. This ends the freeze for this change only; nothing else changes.

## What this means for users
- Malay, Chinese and Tamil questions (stopped by the language gate) are translated into English by DeepSeek, shown as "Interpreted as", searched and answered in English.
- A failed or refused translation still gives the language decline.
- English and Manglish questions follow the same path as before (they pass the gate).

## Human check
- New sheet for the author: `data/eval/runs/2026-12-06_translation_layer/human_check_manglish.md` (30 Manglish items, question vs "Interpreted as", both runs; reference translation and answers hidden). Not filled in yet.
- The Malay / Chinese translations of the live check are still read only by Claude.

## Checks
- Backend unit tests run before the commit (see the commit). No paid API run: the API smoke test (Malay question now expects a translation) was not run.
- Earlier recorded results (gold v2, noisy, unseen) stay valid: every one of those questions passes the gate, so none is translated.

## Report wording to decide
- Bahasa Malaysia was future work in CLAUDE.md; the system now accepts Malay / Chinese questions, with English answers only.
