# 009: early read of frozen-v1 on data after the cutoff. Plan

**Written 2026-12-21, before any new data is analysed** (the DataIQ pull of 2026-12-21 was running; no outcome after 2026-12-05 had been looked at).
**Asked by Loick (2026-12-21):** "Can you test the formula on the new data collected since we published? Do we have early results?"

## What this is, and what it is not
- **An early, descriptive read** of the frozen 1-week model on the first two weeks of origins after the cutoff. HO-001 is "watched" by Loick's decision (D-064, D-065), so looking is allowed.
- **Not the G6 verdict.** G6 stays as registered: once, on 4 to 8 weeks of data, opened by Loick. No pass/fail rule is applied here.
- **Nothing is changed:** `frozen-v1` (`models/frozen_v1.json`), `rule-v1` and `paper-v2` are used exactly as frozen on 2026-12-05. If anything is changed after reading this, it is logged in `docs/HOLDOUT_LEDGER.md` and restarts the forward-test clock.

## Data
- DataIQ pulls: `dataiq-2026-12-05`, `dataiq-2026-12-05-sections` and the capped daily pull `data/raw/dataiq-daily/2026-12-21` (D-067: at most 1,200 calls; shows in the priority order of `data/derived/live/daily_ids_2026-12-06.json`: paper book, owner's book, candidates, then the busiest scoreable shows). Shows not reached by the cap have no data after 5 December and drop out (reported).
- Company snapshot `data/raw/2026-12-06` (links only).

## Design
- **Origins:** every day from 2026-11-30 to 2026-12-13 (14 days). Every 1-week window, [t, t + 7), has closed by 2026-12-20.
- **Predictions:** `scripts/score_daily.py <t> data/derived/009/<t> --live --snap data/raw/2026-12-06`, unchanged. Point in time as in the live job: sales inserted before t 00:00 Toronto; daily history row of t - 1.
- **Outcomes:** `scripts/outcomes.py`, unchanged: same-seats change in mean log sale price, [t - 7, t) knowable at t against [t, t + 7), at least 5 matched sales. All provisional: sales arrive up to 18+ days late.
- **Population:** 1-week rows the rule scores (P19 present, at least 15 days to the show) with a realizable outcome.

## What is reported (all descriptive)
1. **Accuracy:** mean squared error of the formula against "no change" (0) and against the formula's own lifecycle term alone; the per-origin difference averaged, with a Newey-West t (6 lags).
2. **Ranking:** rank correlation (Spearman) of prediction and outcome within each origin; mean and share of origins positive. Walk-forward reference: 0.30, 100% of weeks.
3. **Fifths:** mean outcome by prediction fifth (fifths within each origin, pooled). Walk-forward reference: bottom -6.0%, top +3.6%.
4. **Buy candidates (rule-v1), one position per show** (opened on the first day flagged, held 7 days, as in 008 amendment 1):
   - sale basis: realized change minus 7.5%;
   - ask basis: buy at the cheapest SeatGeek ask at t - 1, sell at the 10th-percentile sale of the exit week, after the 6.8% fee and a week's financing (0.23%).
5. **Model B:** Brier score against the development base rate (0.162) and the window's own base rate.
6. **By origin week** (30 Nov to 6 Dec; 7 to 13 Dec), and the "avoid" and "watch" labels' mean outcomes.

## Caveats stated in advance
- Daily origins overlap: 14 origins are about 2 independent weeks. Any number here can move a lot.
- December holiday demand is a market the development data did not contain (July to November).
- Outcomes are provisional; they are rerun as late sales arrive.

Trials: E-1210 to E-1215 (one per reported item).
