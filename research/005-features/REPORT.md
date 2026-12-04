# REPORT: 005-features (Stage 4)

**The write-up is `papers/WP-3-models/paper.md`, Part A (features), with the memo to the PI on top.** This report only records the gate.

## The answer
- **32 features** are catalogued from the signals that passed G3 (`feature_catalogue.csv`).
- **The default set for Stage 5**, fixed by rule in the plan before any result:
  - **forecast:**
    - S19_R (the cheapest-to-median gap, neutralized);
    - S02_R (Spotify growth, neutralized);
    - S18_r1_R and S18_r7_R (1-day and 7-day moves);
    - S18_long_idx (an equal-weight index of the 14-day move and the level against its 4-week average, built because the two correlate at 0.84; D-048);
    - S02 × small venue;
  - **driver:** dS06_N and dS03_N.
- **S20 left the default set** after the truncation test found a look-ahead in it and it no longer passed G3 (D-049, D-050).

## Gate G4 (unattended): passed
| Check | Result |
|---|---|
| Plan committed before results | Pass: `PLAN.md` (commit `902b661`) |
| Point-in-time (truncation) test | Pass: every forecast and driver feature equals its full-data value at cutoffs 2026-10-15, 2026-11-10 and 2026-11-20 (`pit_check.json`). The first run **failed**: S20 coverage and the artist-size cutoffs looked ahead. Both fixed (D-049), and Stages 2 and 3 were rerun |
| Embargo | Pass: `embargo_mask` unit test; every target day is after its origin (asserted) |
| VIF ≤ 10 | Pass: maximum 1.97 on the default set (1.86 to 1.97 for the S18 terms; all others at most 1.17). Before combining, the maximum was 7.29 (7.97 before the D-049 fix) |
| Traceability | Pass: every catalogue row names its register signal and G3 status |
| Unit tests | Pass: 22 of 22 (`tests/`) |
| Deterministic rerun | Pass: byte-identical `features_facts.json`, `feature_diagnostics.csv`, `feature_catalogue.csv` |
| Trials counted | Pass: E-943 to E-1038, plus the D-049 re-estimates (`research/TRIALS.md`) |
| Referee | See `papers/WP-3-models/referee-v0.1.md` |

## Decisions
D-047 (choices), D-048 (combine rule), D-049 (look-ahead fix), D-050 (S20 rejected, Loick).

## Next step
Stage 5 (in-sample models) on the default set, with walk-forward discipline and the autoregressive benchmark (D-039).
