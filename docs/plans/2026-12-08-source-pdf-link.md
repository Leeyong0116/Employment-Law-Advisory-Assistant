# Plan: open the source PDF at the provision (2026-12-08)

**Request (author, 2026-12-08):** feature 1 of the sub-feature list. The author chose "serve our own PDFs" after Claude reported that the stored `source_url` is weak (EA and IRA: the AGC homepage; Sabah, Sarawak and awards: none) and that `source_page` is the printed page number, not the PDF page.

Branch `source-pdf-link` (from `quick-questions`). No change to chunks, the index, retrieval, the prompt or answers.

## Behaviour
- The source panel gets a second link, "Open the PDF at this provision": the PDF the chunk was parsed from (`data/raw`), served by the API, opened at the page that holds the provision (`#page=N`, honoured by browser PDF viewers). "Open the official source" stays.
- `GET /api/documents/{doc_id}/pdf`: the registered file, `inline`. Only registry ids reach the disk (no path from the request); unknown or missing file: 404 `not_found`.
- `Provision.pdf_url` (new, nullable): built by the server.

## Page mapping
- Statutes print their own page numbers; the PDF page differs where there is a cover or arrangement pages. `src/api/documents.py` maps printed page -> PDF page with the same `extract_document` the parser used, first page from `body_start_page` on (MWO: the Malay text prints the same numbers before the English text). Once per document, under 1 s each, cached.
- Awards and `page_numbers: pdf_index` documents already store the PDF page.

## Checks
- Offline, all statute chunks: the start of the chunk text is on the mapped PDF page (or within its page range) for 2,049 / 2,055; the 6 others are text-probe mismatches (glyph or hand-fixed chunks), not checked one by one.
- Live: 3,198 / 3,198 chunks (statutes and awards) get a link with a page; the served EA file is byte-identical to `data/raw`; `..%2F` path gives 404.
