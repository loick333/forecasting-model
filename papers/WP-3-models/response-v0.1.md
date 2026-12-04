# Response to referee report v0.1 (WP-3 Part A)

The changes are in WP-3 Part A v0.2, `features.py`, `src/signals.py`, `tests/` and D-051.

## Major comments
1. **"No look-ahead" holds only on observation dates.** Accepted, and verified: 100% of series and sales rows dated on or before both early cutoffs were fetched on or after 2026-11-17; the median series row was fetched 19 days late (31 for Vivid rows); and 735 of 942 Vivid series rows dated 2026-11-18 to 20 were fetched after 2026-11-20. The numbers are now in `features_facts.json` (`fetch_vs_observation`). The memo, A4, REPORT and WP-2's limitation 2 now say "on observation dates" and what the test does and doesn't prove. A fetch-time test inside the live window is planned for Stage 7.
2. **The S20 features in the catalogue.** Accepted. The catalogue now says 27 features from passing signals plus 5 S20 features kept for the record, with a `usable_in_models` column. Traceability is stated as G4's rule and asserted in code for the default set.

## Factual errors
All corrected:
- VIF range 1.83 to 1.97;
- TRIALS: 24 re-estimated rows, and the first diagnostics run logged as superseded;
- the 32 features described as 27 plus 5;
- D-048's 7.97 corrected in D-051 (the log is append-only);
- complete cases: 4,376 for the 6 forecast features, 4,358 with the drivers, from 128 of 223 artists;
- "each is neutralized" corrected (the drivers are normalized, the index is a within-date z-score);
- both docstring run times.

## Minor comments
- **Price basis and units:** stated in A1 and the primer, with the 0.25-point bar.
- **S20_prev's two constructions:** described in A5. They agree on the 1,593 overlapping rows, and S20 is out anyway.
- **The S20 unit test:** replaced. It now calls the production function `sales_window_features` with later-dated sales added.
- **The "leaky fixture":** renamed a date-locality test.
- **The embargo:** described as a helper at Stage 4; it is applied for real in Stage 5's walk-forward.
- **Artist size:** noted as snapshot-based, so the data-informed interaction isn't point in time.
- **First-sale rule:** noted as selecting on demand.
- **The UTC vs Toronto clock:** noted as a limitation.
- **STATUS:** updated.
- **The A1 claim:** reworded to "corrected in `origin_features`".

## Questions
1. **First fetch or last update?** Unknown. Added to Q-007's follow-up for the owner.
2. **Is the backfill survivors only?** Unknown. Also added to Q-007.
3. **VIF on a combined driver and forecast set in Stage 5?** Yes, Stage 5 will check it on any model mixing the two.
4. **S18_long_idx standardized within date:** its two parts are already neutralized on bucket and tier. A within-date z-score puts them on one scale without removing the bucket structure twice.
