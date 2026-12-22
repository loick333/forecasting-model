# 010 Paper portfolio to date, allocation and Kelly (plan, written before any result)

Date: 2026-12-21. Asked by Loick: "if we had bought the buy recommendations 2 weeks ago and held until today, in addition to the buy recommendations 1 week ago and held until today, with a portfolio of equal weight across buys, where would our portfolio be? Can we use that data to understand how to allocate the money across buy recommendations? Can we use the Kelly criterion?"

Descriptive only. Not the G6 verdict. frozen-v1, rule-v1 and paper-v2 are not changed. Holdout HO-001 is watched (D-064/065); this read is logged in `docs/HOLDOUT_LEDGER.md`. Trials E-1216 to E-1218.

## Part A: the portfolio (E-1216)

- **Buys.** Every 1-week `buy_candidate` at origin 2026-12-07 ("2 weeks ago") and at origin 2026-12-14 ("1 week ago"), scored point in time with the unchanged scorer: `python -m scripts.score_daily <t> data/derived/010/<t> --live --snap data/raw/2026-12-06`. 2026-12-07 is reused from `data/derived/009/2026-12-07`. One position per (origin, show); a show flagged on both days is two positions.
- **Equal weight:** $1,000 per position.
- **Held until today:** marks from the same scorer as of 2026-12-21, i.e. sales made 14 to 20 Dec and inserted before 21 Dec. Days held: 14 and 7. The rule-v1 weekly exit check is ignored (buy and hold, as asked).
- **P&L:** `src.paper.pnl` (paper-v2): value after the 6.8% seller fee, minus cost, minus 1% a month financing pro rata.
  - **Primary, ask basis** (what a buyer actually pays): buy at the cheapest SeatGeek ask the day before the origin (`ask_get_in_sg`); value at the 10th-percentile sale of the last 7 days (`ref_sale_q10_7d`, the cheap-seat level).
  - **Secondary, sale basis:** buy and value at the show's past-week sale level (`ref_sale_price_7d`).
- **Unmarked positions** (fewer than 5 sales in the last 7 days): counted and listed. Portfolio shown (1) on marked positions only and (2) with unmarked positions counted as flat (P&L 0) as a sensitivity.
- **Comparisons, same dates, same P&L:** (a) buy every show with a 1-week view (suggestion not `no_view`/`info_only`), equal weight: "buy the market"; (b) the published 4 Dec paper book (`data/derived/live/2026-12-04`, 15 lines) marked at 21 Dec, 17 days held.

## Part B: can the data tell us how to allocate? (E-1217)

Allocation across buys means weighting more the buys with a bigger predicted gain. That only helps if, among buys, a bigger prediction means a bigger result.
- Live: Spearman between `pred_change_pct` (and `p_beat_hurdle`) and the ask-basis P&L across Part A positions (descriptive; n is small).
- Walk-forward (out of sample, 008 `predictions_h7.parquet`, Monday origins): within each origin's top fifth by `p_A2`, Spearman of `p_A2` vs realized `y`, averaged over origins; and mean `y` of the top half vs bottom half of that fifth.
- Reading rule (fixed now): weighting by the prediction is "supported" only if the walk-forward within-top-fifth Spearman is above 0 in at least 70% of origins and the live sign agrees. Otherwise: equal weight.

## Part C: Kelly (E-1218)

Kelly fraction for a bet with average net return m and variance v (continuous approximation): f* = m / v, the share of capital per bet that maximises long-run growth. Zero if m <= 0.
- Computed on per-position net returns, ask basis: (1) the 77 walk-forward positions (008 Part C) at fixed 1 week and with the exit rule, entry at the SeatGeek ask (t0 - 1), exit at the 10th-percentile sale of the exit week, net of 7.5% (as E-1203); (2) Part A positions.
- Also with m replaced by its 10th percentile from a week-block bootstrap (2,000 draws, seed 20261221): the "cautious" Kelly.
- Half-Kelly reported alongside. Correlation between positions (same week, same artist) is described, not modelled.

Output: `research/010-paper-portfolio/outputs/portfolio_facts.json`, `REPORT.md`.
