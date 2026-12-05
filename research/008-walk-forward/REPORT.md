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
