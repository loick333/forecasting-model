# PLAN: 003-signal-identification

**Stage:** 2 (signal identification) · **Lead:** Claude Code (main session) · **Branch:** `research/003-signal-identification` (based on `research/002-data-pull`, PR #1) · **Committed before results:** this file's first commit

## Question
On the exploration half of the artists, how do resale prices behave, and which registered signals move with or ahead of price changes, at 1 day, 1 week and 2 weeks?

## Hypotheses explored (not tested)
- **On X only:** S01 to S07, S09 to S13, S18 to S21, S23, S24 and S26, using the base measures locked at G0 (D-032).
- **Seat quality** (S14, S15): described on completed sales (near-show trades only).
- **Coverage only:** S25 (needs a city mapping) and S27 (4 days of data).
- **Parked:** S08, S16, S17 and S22.

Stage 2 produces **no verdicts**. Its statistics are exploration only, and every one is counted in `research/TRIALS.md`.

## Target, horizons, sample, data
- **Snapshot:** 2026-11-29, X only (132 artists, 1,145 events), with add-on products excluded (D-028 item 2).
- **Target:** log change of the Vivid median ask before fees, at h = 1, 7 and 14 days (D-029).
  - The origin and target prices come from the **same source** (D-027, D-030).
  - h = 1 needs the exact next day. h = 7 and 14 accept a target within ±1 day, nearest first.
- **Origins:** every day for h = 1; Mondays for h = 7 and 14.
- **Signals:** point-in-time. Audience and attention values are lagged 7 days (prior-run D-007). Panel-based signals (S06, S18, S19) use only the same source up to the origin.

## Benchmark and deciding metric
None decide anything in Stage 2. The statistics reported:
- weekly cross-sectional rank correlation between signal and later price change (the "information coefficient", IC): mean, t-ratio, share of positive weeks;
- the top-minus-bottom quintile spread;
- coverage.

All are computed on the **lifecycle-adjusted** change: the change minus the X mean for its days-to-show bucket × venue tier × horizon. The raw-change IC is reported alongside.

## What counts as yes / no / can't tell
Not applicable: there is no test. G2 needs, for each candidate going to Stage 3, a mechanism, an expected sign and one base measure. For S01 to S27 these are already locked. A **new** candidate found here enters the register only with a written mechanism, as `data-found` (tested on K at |t| ≥ 3).

## Specifications planned
1. **Stylized facts** on X, by source:
   - the lifecycle curve (median log price vs day 30 by days to show, by tier);
   - volatility of daily changes by days to show;
   - the ask-to-trade gap (median Vivid sale vs median ask, same event-day, by days to show).
2. **Signal exploration:** IC and quintile spread for each signal × horizon. Forecast track: signal at origin. Driver track: the signal's change over the same window, for time-varying signals only.
3. **Decay:** IC at signal lags 0, 1, 7, 14 and 28 days, for the audience and attention signals at h = 7.
4. **Redundancy:** a Spearman correlation matrix of the signals at origin, and PCA on the audience growth signals (diagnostic only).
5. **Seat quality on completed sales (X):** within event-day, sale price relative to the event-day median sale, by numeric-row bucket (1 to 5, 6 to 10, 11 to 20, 21 and up) and for GA vs reserved.

## Steps
```
1. src/targets.py: same-source price changes at h = 1/7/14 -> verify: unit tests on a toy panel (same-source rule, ±1 day, no target across a switch) | unattended
2. src/signals.py: base measures, point-in-time -> verify: a test that no signal value used at origin t is dated after t - lag | unattended
3. research/003.../explore.py on X -> verify: the rerun is byte-identical; X filter asserted; K never loaded | unattended
4. Charts (lifecycle, volatility, IC summary) -> verify: titles, axes, units | unattended
5. WP-1 v0.4 (primer, stylized facts) and REPORT.md (candidates, G2) -> verify: referee report | supervised
```

## Assumptions
- **Trends:** the national index of the venue's country, `US` or `CA`. If an artist has no national series, S05 is missing (no imputation).
- **Ask-to-trade:** Vivid sales only, to match the Vivid ask; same local event-day.
- **Row parsing:** only purely numeric rows are bucketed (about half of sales rows). Letter rows (A, B, AA) are ambiguous across venues and left out.
