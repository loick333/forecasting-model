## Appendix F. Review history

Every stage was checked by an independent referee: an agent that did not do the work. The referee re-ran the code, compared every number with the outputs, and judged whether the claims follow from the evidence. All reports and responses are kept in `papers/`.

| Stage | Round | Verdict | What changed as a result |
|---|---|---|---|
| 1 | v0.1 | Major revision | 529 snapshot-only shows and 51 missing artists found: the two-source panel was built and the split completed with draw 2 (D-027) |
| 1 | v0.2 | Minor revision | Feasibility computed on same-source pairs only; the add-on rule; the whole-row snapshot splice (D-028) |
| 2 | v0.4 | Major revision | Artist-level checks; effect sizes; the day-earlier variants; the within-section seat premium; corrected readings of the lifecycle and of asks vs sales (D-034) |
| 2 | v0.5 | Minor revision | Within-artist checks (reversing an earlier "S18 fails" reading); winsorized effects; both S04 measures enter the family (D-036) |
| 3 | v0.1 | Major revision | The cheapest-ask target (the buying advice was reversed); knife-edge flags; the drop rule fixed in advance; date effects; S19's shared-price checks (D-038) |
| 3 | v0.2 | Minor revision | Shared-price checks for the cheapest-ask result; the GA mechanism declared unresolved (D-040) |
| 4 | v0.1 | Minor revision | "Point in time" qualified to observation dates, with the backfill fetch lags; the S20 features marked as kept for the record; a real S20 look-ahead test (D-051) |

**What reviews changed in the answer:**
- The "avoid buying where the gap is wide" advice was wrong for a buyer and was reversed (Stage 3).
- Last week's price move was first said to fail, then found to hold within artist (Stage 2).
- The front-row premium went from 3% to 8.5% once rows were compared within their own section (Stage 2).
- Completed-sales volume was rejected after the Stage 4 test found a look-ahead.

## Appendix G. Reproducibility

Everything runs from the repository root with the project's Python environment (Python 3.10, versions pinned in `requirements.txt`). The raw snapshot lives in `data/raw/2026-11-29/` and is never committed.

| Step | Command | Time |
|---|---|---|
| Pull a new snapshot (read-only; new date only) | `.venv\Scripts\python -m src.pull <date>` | about 2 minutes |
| Verify the snapshot hashes and rebuild the data dictionary | `.venv\Scripts\python -m scripts.verify_snapshot 2026-11-29` | seconds |
| Check the sample split from its seeds | `.venv\Scripts\python research\002-data-pull\split.py 2026-11-29 --check` | seconds |
| Stage 1 quality checks | `.venv\Scripts\python research\002-data-pull\qc.py 2026-11-29` | about 1 minute |
| Stage 2 exploration and figures | `.venv\Scripts\python research\003-signal-identification\explore.py 2026-11-29`, then `charts.py` | about 2 minutes |
| Stage 3 tests and segmentation | `.venv\Scripts\python -W ignore research\004-hypothesis-tests\hypothesis_tests.py 2026-11-29`, then `segmentation.py` | about 6 minutes |
| Stage 4 features and the look-ahead test | `.venv\Scripts\python -W ignore research\005-features\features.py 2026-11-29`, then `pit_check.py` | about 10 minutes |
| Unit tests | `.venv\Scripts\python -m pytest -q tests` | seconds |
| This report: table pictures, figures, assembly | `scripts\table_pictures.py 2026-11-29`, `scripts\report_figures.py`, `scripts\build_report.py` | about 1 minute |

**Determinism:** every stage script writes its numbers to a facts JSON and is deterministic. Two consecutive runs give byte-identical files, which each referee re-checked.
