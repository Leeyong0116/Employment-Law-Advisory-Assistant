# Devlog 2026-12-09: merge into main, poster charts corrected

## Merge
- `live-steps` (quick questions, source PDF link, live steps) merged into `main` together with the author's poster commit `acb03ec` (merge `699e055`, CLAUDE.md `c2c6178`). Backend 771, frontend 93.

## Poster check (author: "double check the poster any error or wrong info")
No figure was miscomputed, but two charts showed the system before its final configuration:
- **Abstention gate:** drawn at 0.0325; the final gate is 0.01 (author 2026-12-05). The 5-fold 71% / 10% line describes the calibration rule at 0.0325, not 0.01 (`docs/system-guide.md` 6.5). The caption counted out of scope as 17 (with the 3 external items) beside a 5-fold rate over 14.
- **Answer checks:** from the 2026-11-30 m4-v4 run, not the final system.
- **Retrieval modes:** gold v1 on the old index `f31a260399bd`, while the other charts use gold v2.
- Wording: "out of scope notice" (the app says "No matching provision found"); "Answered with citations" above the gate (the answer step can still return insufficient context).

## Regenerated (author: "regenerate with everything correct")
- `retrieval_chart.py` now reads `data/eval/runs/2026-11-30_retrieval_report_gold-v2.json`: gold v2, 60 in scope, index `043b2e106d76`. Rerank 0.667 / 0.900 / 0.766 (hit@1 / hit@5 / MRR).
- `poster_charts.py`:
  - gate at 0.01 with the earlier 0.0325 drawn faint: in scope wrongly declined 7/60 to 1/60, out of scope declined 12/17 at both; AUC 0.948 from the plotted 60 + 17 points (system guide 0.949 is over 60 + 14); the 5-fold line removed.
  - answer tiles read from Experiment D `eval_run1.json` / `eval_run2.json`: in scope answered 55/60, expected provision cited 53/55, out of scope not answered 14/17 (run 2 15/17), 0 region leaks, 0 invalid markers. 5 tiles now (in scope answered added); the image is wider (4500 x 900 instead of 3600 x 900).
  - every caption says gold v2 is the development set.
- Run with matplotlib installed in a throwaway `ml` container (`pip install` inside `docker compose run --rm`); not added to the project's dependencies.
