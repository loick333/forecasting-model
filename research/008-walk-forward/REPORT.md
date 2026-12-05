# 008: Stage 6 Part A, walk-forward on the development window. Report

**Plan:** `PLAN.md` (commit 4fe464d, before any result). **Data:** 007 frames, origins May to November 2026 (each month predicted by models fitted only on targets realized before it). **Trials:** E-1169 to E-1194. **Scores:** `outputs/wf_scores.csv`, `outputs/wf_facts.json`.

## In short
1. **The 1-week formula (R5 listings shrinking + P19 sales vs cheapest ask) survives:**
   - it beats all three benchmarks on data it never saw (Diebold-Mariano p 0.004 to 0.02, bootstrap win share 0.97 to 1.00);
   - it passes Hansen's SPA test (p 0.005), so the win isn't luck from comparing several models.
2. **The 1-day formula** beats the benchmarks by the programme's rule (bootstrap win share 0.97 to 1.00), but by very little (1.9% lower squared error), and fails Hansen's test (p 0.24). Not a trading tool.
3. **The ML challenger (gradient-boosted trees) adds nothing.** It is worse than "no change" at 1 day and no better at 1 week. It ranks shows about as well as the formula, but its predicted sizes are too large, so it triggers far too many trades.
4. **The section model fails out of sample:** worse than "the section moves with its show" at 1 day, equal at 1 week. Z3 is a real effect (Stage 3) but too small to predict with.
5. **Money, 1 week ahead:**
   - shows the formula expects to rise more than 7.5%: 25 trades, 64% beat the hurdle, median **+5.8% after costs**;
   - the 1-week logit with probability above one half: 15 trades, 60% beat it, median +8.0%.
   - Few trades, so encouraging, not proof. The holdout (G6) decides.

## Scores (pooled test months)
| | No change | Lifecycle | Own past | **Formula (A2)** | Trees (ML) |
|---|---|---|---|---|---|
| Mean squared error, 1 day (x1000) | 17.95 | 17.98 | 17.88 | **17.61** | 18.61 |
| Mean squared error, 1 week (x1000) | 16.51 | 16.60 | 16.61 | **15.61** | 16.49 |
| Mean IC, 1 day (weeks positive) | | | 0.10 (87%) | 0.16 (100%) | 0.22 (100%) |
| Mean IC, 1 week (weeks positive) | | | 0.11 (69%) | **0.30 (100%)** | 0.28 (100%) |

| 1 week, by prediction fifth | Bottom | 2 | 3 | 4 | Top |
|---|---|---|---|---|---|
| Formula: mean change | -6.0% | -2.5% | -0.2% | +0.1% | +3.6% |

**Probability models (Brier score; lower is better):**
- 1 day: base rate 0.167, logit 0.169, trees 0.171. Both are worse than the base rate.
- 1 week: base rate 0.162, **logit 0.161** (beats the base rate, DM p 0.03), trees 0.168.

## By month (1 week, mean squared error x1000)
| Month | No change | Formula | Trees |
|---|---|---|---|
| Jul | 24.2 | **20.4** | 22.0 |
| Aug | 21.3 | **19.7** | 20.8 |
| Sep | 20.4 | **17.0** | 20.6 |
| Oct | 13.3 | 13.4 | 13.7 |
| Nov | 15.3 | 16.4 | **14.8** |

**The formula's edge is concentrated in July to September.** It ties in October and loses in November, the two busiest months. That is the main caveat, and the holdout (December onwards) will show whether the edge returns or has faded.

## What the trees used (permutation importance)
- **1 day:** P18 (the past change in the cheapest ask, the signal that failed Stage 3 by its sign) first, then selling pace and days to show.
- **1 week:** selling acceleration, listings shrinking, selling pace.

So the flexible model leans on the same mechanism, asks leading sale prices, but doesn't turn it into better predictions.

## What goes forward
- **To the holdout (G6, when Loick opens it and 4 to 8 weeks of data exist after 29 Nov):** the 1-week formula (A2) and the 1-week logit (B).
- **Reported, not recommended:** the 1-day formula.
- **Dropped:** the section model and the trees.
- **For the UI:** only the 1-week formula and logit, labelled "walk-forward tested; holdout pending".

## Amendment 1 results: every day of the week, and an exit rule
Pre-registered in PLAN.md amendment 1 (commit b0757fd). Scripts: `everyday_exit.py` (Parts C and D), `exit_robustness.py` (checks after the test). Facts: `outputs/everyday_exit_facts.json`, `outputs/exit_robustness.json`. Trials E-1195 to E-1202. Check passed: the 3,919 Monday rows rebuilt here equal Part A's exactly (outcome and inputs).

### Part C. The 1-week formula scored on every origin day
The formula and the benchmarks are fitted on Monday rows only (as in Part A), then predict every day: 25,814 show-days, 1,250 shows, 311 artists.

| Test | Gain in MSE | DM t (6 lags) | DM p | Bootstrap win share | Beats? |
|---|---|---|---|---|---|
| E-1195 formula vs no change | 0.44 x1000 | 2.34 | 0.021 | 0.78 | yes (by DM) |
| E-1196 formula vs lifecycle | 0.53 x1000 | 2.96 | 0.004 | 0.92 | yes |
| E-1197 formula vs autoregressive | 0.71 x1000 | 2.82 | 0.006 | 0.99 | yes |
| E-1198 logit vs base rate (Brier) | 0.74 x1000 | 2.81 | 0.006 | 0.87 | yes (by DM) |

**Monday was not a lucky choice: the formula beats all three benchmarks on every-day origins too.** The edge is smaller than on Mondays alone, and it is uneven across the week:

| Origin day | Rows | MSE gain vs no change (x1000) | Days the formula wins | Signals above 7.5% |
|---|---|---|---|---|
| Monday | 3,637 | 0.90 | 72% | 25 |
| Tuesday | 3,640 | 0.76 | 67% | 19 |
| Wednesday | 3,757 | 0.71 | 58% | 27 |
| Thursday | 3,992 | 0.34 | 47% | 20 |
| Friday | 3,549 | -0.20 | 56% | 26 |
| Saturday | 3,609 | -0.36 | 56% | 35 |
| Sunday | 3,630 | 0.91 | 83% | 32 |

Friday and Saturday origins lose to "no change" on average (their next-week windows start on the busiest selling days; this reading is a guess, not tested).

**Positions, counted once per show** (opened the first day a show is flagged, held 7 days, not reopened while held): **77 positions, 69 shows, 43 artists** (against 25 on Mondays only). 60% beat the 7.5% costs; median **+3.6%** net, mean +7.0%. By month: Jul 8 (median +26.0%), Aug 22 (-0.2%), Sep 19 (+7.8%), Oct 25 (+1.4%), Nov 3 (-2.5%). Only 6 open on a Monday, because most shows are flagged first on another day.

### Part D. Exit rule: hold while the predicted next-week change is above a threshold
| | E-1199 threshold 0 (primary) | E-1200 threshold +1% a week |
|---|---|---|
| Positions / measurable at exit | 77 / 50 | 77 / 50 |
| Held longer than a week | 59 | 54 |
| Mean days held | 27.6 | 23.2 |
| Forced out by the end of the data (12 Nov) | 31 | 20 |
| Rule: median / mean net | **+8.7% / +19.1%** | +8.7% / +14.3% |
| Fixed one week, same positions: median / mean net | +3.0% / +7.8% | +4.3% / +8.2% |
| Rule positive | 66% | 66% |
| Mean paired gain of the rule | **+11.3 points** | +6.1 points |
| Week-block bootstrap win share | 1.00 | 0.99 |
| Verdict | **helps** | helps |

**Checks after the test (E-1201, E-1202; not pre-registered):**
- **Overlap.** Dropping the 3 positions opened while the same show was still held changes nothing material (median +8.7% vs +2.4% for one week).
- **Market drift.** Over the same dates, the average other measurable show **fell** (-3.2% over the rule's holdings, -1.2% over one week). So the rule's gain is not the market rising. Net of the market, the rule's holdings gained a median 20.0% gross, one week 10.6%.

**Caveats, which matter more than the p-values here:**
1. **27 of 77 holdings can't be measured at exit** (too few sales in the same sections in the exit week). Their one-week result averaged +5.6% net, close to the measured ones, but what happened when they were held longer is unknown.
2. **31 holdings were cut by the end of the data.** Their true exit is unknown, and could be later and worse (prices fall in the final weeks before many shows).
3. **A few big winners carry the mean** (+65%, +56%): the median gain (+8.7% against +3.0%) is the fairer figure.
4. **Still sale prices, not the asks you would pay or receive.** The ask-versus-sale gap applies at entry and at exit.
5. **Small sample, one season, edge concentrated July to September.**

### What this changes
- The 1-week formula can be run **every day**, not only Mondays; positions roughly triple.
- An **exit rule** goes into paper trading: hold while the predicted next-week change is above 0, sell the first time it isn't, and always sell at least a week before the show. It is a candidate rule, not a proven one.
- Both go to the holdout unchanged.
