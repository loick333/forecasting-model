# Phases 2 to 3 on the full history (connector backfill merged)

Run 2026-11-22.
- **Data:** snapshot `data/snapshots/2026-11-22/` (re-export, D-016), plus connector history for 212 finished concerts (`data/ticker_history/`, D-014, D-017).
- **Code:** `code/modelling/phase2_3_models.py 7` and `... 30`. Raw results: `results_1w.json`, `results_1m.json`.
- **Supersedes** the stored-data-only cards in `A2_1w/` and `B_1w/` from earlier today, kept for the record.

## Sample

| | 1 week | 1 month |
|---|---|---|
| Event-weeks (weekly origins) | 14,669 | 9,890 |
| Events / artists | 1,581 / 186 | 1,288 / 164 |
| Calendar span | Oct 2025 to Nov 2026 (58 weeks) | Oct 2025 to Nov 2026 |
| Locked holdout | last 12 weeks (from Aug 31) | last 12 weeks (from Aug 10) |
| Feasibility (brief 3.3) | **estimable** (US), thin (CA) | **estimable** (US), thin (CA) |

Development weeks are almost all connector history (about 207 finished concerts). The holdout adds the platform's stored events.

**Signals can only be scored on the holdout.** They join platform events only, which are priced from Sep 18, 2026; the backfilled concerts carry Ticker performer IDs, not ours. The signal-spec coefficients are estimated on those Sep to Nov rows and labelled as such.

## A2 (regression): out of sample, all models scored on the same rows

| Horizon | Window | Rows | RMSE zero | RMSE lifecycle | RMSE A2 | **A2 R² vs zero** |
|---|---|---|---|---|---|---|
| 1 week | development | 3,639 | 0.153 | 0.165 | 0.153 | **-0.011** |
| 1 week | holdout | 7,915 | 0.143 | 0.152 | 0.144 | **-0.014** |
| 1 week | holdout, signal rows | 2,404 | 0.132 | 0.170 | 0.135 (signals 0.137) | -0.047 (signals -0.078) |
| 1 month | development | 2,924 | 0.231 | 0.245 | 0.237 | **-0.056** |
| 1 month | holdout | 2,658 | 0.265 | 0.279 | 0.264 | **+0.007** |

- **No model reliably beats "the price won't change".** The only gain is 1 month on the holdout (+0.7%), which isn't significant against zero.
- **The lifecycle curve is worse than zero** at both horizons, by 10 to 17% in squared error. Its average path is real (see the audit), but it doesn't forecast an individual event's next move.
- **Adding signals makes forecasts slightly worse.**
- **Bootstrap:** with 46 development weeks the Politis-White block length is now estimated (1.5 to 12 weeks). A2 and zero beat the lifecycle curve in 97 to 100% of draws. Against zero, no model has a reliable edge.

## A2: in-sample coefficients (conservative clustered SEs)

| Variable | 1 week (dev) | 1 month (dev) | Signal period, 1 week | Signal period, 1 month | Reading |
|---|---|---|---|---|---|
| Momentum (7-day log change) | -0.153 (t -2.6) | -0.127 (t -3.0) | -0.072 (t -2.9) | -0.121 (t -2.2) | Mean reversion: a 10% rise last week comes with 0.7% to 1.5% lower prices over the next week or month |
| Supply (7-day log change in listings) | -0.102 (t -3.2) | -0.081 (t -2.8) | -0.059 (t -3.0) | -0.077 (t -1.6) | 10% more listings comes with about 0.6% to 1.0% lower prices (H4, expected sign) |
| Fri/Sat show | +0.006 (t 1.1) | **+0.029 (t 2.1)** | -0.004 | -0.033 | Weekend shows gained about 3% more over a month in development; not in the signal period (H7, mixed) |
| US vs CA | -0.004 | -0.014 | -0.002 | -0.076 (t -1.9) | No stable country difference (H10) |
| Spotify listener 4-week growth | n/a | n/a | **+0.042 (t 2.2)** | **+0.81 (t 2.8)** | 10% listener growth comes with about 0.4% higher prices next week and about 8% next month. In-sample only, 267 to 1,060 events (H2, promising) |
| Follower index | n/a | n/a | -0.16 (t -0.3) | -2.9 (t -1.5) | No effect (H2) |
| Wikipedia 4-week growth | n/a | n/a | -0.011 | +0.025 | No effect (H3) |

In-sample R²: 0.02 to 0.09. The relationships exist but explain little of the variance.

## B (probability models)

| Target | 1 week dev AUC | Brier (base) | 1 month dev AUC | Brier (base) |
|---|---|---|---|---|
| Clears break-even (7.5% / 8.4%) | 0.58 | 0.125 (0.123) | 0.52 | 0.197 (0.181) |
| Touches +25% (1.25 × cost) | **0.69** | 0.048 (0.046) | **0.64** | 0.155 (0.146) |
| Rises at all | 0.52 | 0.255 (0.249) | 0.54 | 0.267 (0.250) |

Break-even on the holdout: AUC 0.58 at 1 week and 0.52 at 1 month, with Brier equal to the base rate. **The models rank the +25% "touch" moderately but aren't calibrated.** Their probabilities are no better than the base rate, so they can only be used to order candidates, not to size positions.

## Economic backtest (illustrative: asks, not fills)
Setup: entry at the median ask; exit at the ask after the horizon, or at 1.25 × cost if touched; 6.8% fee and interest. Development predictions.

| Rule | 1 week mean / median / hit | 1 month mean / median / hit |
|---|---|---|
| Buy everything, hold | -6.8% / -7.0% / 14% | -5.6% / -8.0% / 23% |
| Top decile P(break-even), hold | -2.5% / -7.0% / 22% | -1.8% / -8.0% / 30% |
| Top decile P(touch +25%), hold | -2.4% / -7.0% / 25% | **+0.5%** / -7.8% / 31% |
| Top decile P(touch +25%), sell at 1.25 × if touched | -5.2% / -6.5% / 28% | -5.1% / -5.1% / 40% |

- **The only positive mean** (+0.5%, 1 month, top decile, hold) has a median trade of -7.8%. It's carried by a few large winners (90th percentile +31%), which is exactly the brief's red flag.
- **Selling at +25% when touched lowers the mean**, because it caps the winners that carry the average.
- **The edge must come from entry.** Buying at AQ below the market median isn't in this test; the AQ brief's entry-discount leg is the place to look.

## What this means for "what to buy" (the owner's priority)
1. **Timing alone doesn't pay** after the 6.8% fee, at 1 week or 1 month, at the market median.
2. **Two signals rank candidates:** mean reversion (buy after dips, not after run-ups) and falling supply. Spotify listener growth is promising but tested only in-sample on 3 months.
3. **The next test** is the same models with **entry at the AQ price**: section-level AQ prices, AQ brief Q-02. That's where the trade can work.

## Limits
- Asks, not trades: completed sales clear at about 66% of the median ask.
- Vivid only. Event-level medians (composition bias, no hedonic index).
- **Survivorship:** the sample is concerts Ticker covers most closely, so bigger names.
- **Truncation:** 40 of 212 histories are cut at about 233 days, dropping their oldest days.
- The signal results rest on the 3 months where signals exist.
