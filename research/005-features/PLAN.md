# PLAN: 005-features

**Stage:** 4 (feature engineering) · **Lead:** Claude Code (main session) · **Branch:** `research/005-features` (based on `research/004-hypothesis-tests`, PR #3 open) · **Committed before results:** this file's first commit

## Question
How should the signals that passed G3 be turned into clean model inputs, known at the forecast date, not hiding the lifecycle or a market-wide move, not redundant with each other, and each tied to a tested hypothesis?

## Inputs (G3, D-041 to D-044)
| Signal | Track | Horizons where it passed | Note |
|---|---|---|---|
| S19 cheapest-to-median gap | forecast | 1, 7, 14 days | robust |
| S02 Spotify listener growth | forecast | 7, 14 days | prior-run, provisional |
| S18 last week's move | forecast | 7, 14 days | prior-run, knife-edge; AR variants (D-039) |
| S20 completed-sales volume | forecast | 14 days | weak |
| dS06 listing change, same window | driver | 1, 7, 14 days | not tradable |
| dS03 follower change, same window | driver | 7 days | knife-edge |
| S14 GA premium | level | n/a | catalogued for price-level models only; no change feature |

No rejected signal enters any feature.

## Feature families (every variant is a trial)
For each signal x at origin t (point in time, as in `src/signals.py`):
- **B (base):** the G2 base measure, unchanged.
- **N (normalized):** the z-score of x within days-to-show bucket × **origin date**.
  - **Departure from the programme's "calendar week":** a weekly cell would use later days of the same week for daily origins, which is look-ahead. Logged as D-047.
  - Cells with fewer than 10 shows fall back to the origin-date z-score.
- **R (neutralized):** the residual of x from a cross-sectional regression at each origin date on days-to-show bucket and venue-tier dummies.
  - The per-date intercept absorbs the market factor (the market-wide level of x that day).
  - Same-date data only, so it's point-in-time by construction.
- **Smooth and difference:**
  - **S19_ma7:** the mean of S19 over the last 7 days, same source, at least 4 values.
  - **S02 lags:** Stage 2's decay profile peaks at lag 7 (IC 0.090), then lag 1 (0.080) and lag 14 (0.074). Lag 1 breaks the 7-day point-in-time rule (prior-run D-007), so the variants are lag 7 (base) and **S02_lag14**.
- **Autoregressive set for S18 (D-039),** same source only:
  - **S18_r1** = log(m_t / m_{t-1});
  - **S18_r7** = the base;
  - **S18_r14** = log(m_t / m_{t-14});
  - **S18_lvl** = log m_t minus the mean of log m over t-27 to t (at least 14 values).
- **S20_prev:** S20 with sales in (t-8, t-1]. Sales dated on day t can overlap the 1-day target window.
- **Drivers:** dS06 and dS03, B and N (normalized within bucket × origin date over the same rows).
- **Combine:** any pair of default features with |Spearman ρ| ≥ 0.7 on the 1-week rows is replaced by their equal-weight z-index. The rule uses correlations between features only, never outcomes.
- **Interactions:**
  - **S02 × small venue** (H6; the programme's own example);
  - **S02 × artist size (small or medium)**, labelled **data-informed**: suggested by the Stage 3 segmentation (D-045), allowed in Stage 5 only as a flagged candidate.

## The default feature set for Stage 5 (fixed here, by rule, before any result)
- **Forecast:**
  - S19_R, S02_R, S18_r1_R, S18_r7_R, S18_r14_R, S18_lvl_R, S20_R (2-week models only), S02_R × small venue;
  - controls: days-to-show bucket and venue tier.
- **Driver:** dS06_N, dS03_N.
- **Variants** (B, N, smoothed, lags, S20_prev, the data-informed interaction) are documented for Stage 5 robustness and Stage 7. Stage 5 may not swap a variant in for a default on the basis of fit.

## Gate G4 checks (automated; all must pass)
1. **Point-in-time (truncation) test:**
   - For each cutoff D in {2026-10-15, 2026-11-10, 2026-11-20}, rebuild every feature on raw tables truncated at D (Toronto date):
     - series by `day`;
     - snapshots by `fetched_at`;
     - signals by `ts`;
     - sales by `sold_at`.
   - For every origin t ≤ D, each feature must equal its full-data value (NaN equals NaN; tolerance 1e-9).
   - **Documented exception:** static tables (events, venues, performers, performer tiers) are as of the snapshot (D-034 item 12; WP-2 limitation 6).
2. **Embargo:** a shared helper returns, for a training origin T, only rows whose target was realized by T (t + h ≤ T). A unit test checks it, and a check on the real rows confirms no default feature uses a date after t.
3. **VIF ≤ 10:**
   - **Forecast set:** within each horizon, on the default set with controls.
   - **Driver set:** dS06_N and dS03_N together.

   A failure triggers the combine rule.
4. **Traceability:** every catalogue row names its register signal and its G3 status.

## Diagnostics (reported as trials; never used to choose the default set)
- coverage of each feature (rows, events, artists) by horizon;
- the Spearman correlation matrix of features at the 1-week origins;
- for every feature, the Stage 3 headline regression (X+K) at 1, 7 and 14 days, for comparison with the base measure.

## Steps
```
1. src/features.py (feature_frame, neutralize, normalize, embargo_mask) + tests/test_features.py -> verify: unit tests incl. a leaky fixture | unattended
2. research/005-features/features.py 2026-11-29 -> catalogue, coverage, correlations, VIF, diagnostics -> verify: deterministic rerun | unattended
3. research/005-features/pit_check.py 2026-11-29 -> truncation test at 3 cutoffs -> verify: all features pass | unattended
4. TRIALS, REPORT (G4 checklist), WP-3 Part A v0.1 with memo, referee -> verify: referee | unattended (G4)
```

## Assumptions
- **Observation dates are the point-in-time clock.** The backfilled series has `fetched_at` after the observation day. Using observation dates matches the Stage 3 convention, and the collection-mode limitation stands (WP-2 limitation 2).
- **Neutralizing within the origin date** removes the market-wide level of each signal. If the market-wide level itself carried information, it is lost to the default set but kept in the B variants.
