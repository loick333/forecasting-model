# 006 report (in progress)

## Part A. The sale-price check (D-055), run 2026-12-05
Pre-specified in `PLAN.md` (commit a9b5ae3); output `outputs/sale_mark.json`; trials E-1039 to E-1050.

**Data.** 25,830 Vivid sales up to 2026-11-29; 4,876 show-days with at least 5 sales in the 3 days to that day; 1,120 one-week pairs on the exploration half (91 shows, 31 artists), 867 on the confirmation half (98 shows, 31 artists).

**One week, exploration half (X):**
| Mark | Tracking error (RMSE of log) | "No change" | Correlation | Slope (artist SE) |
|---|---|---|---|---|
| Median ask | 0.287 | 0.285 | 0.19 | 0.43 (0.08) |
| 25th-percentile ask | 0.280 | 0.285 | 0.25 | 0.56 (0.08) |
| Cheapest ask | 0.281 | 0.285 | 0.35 | 0.52 (0.08) |

**Confirmation half (K), one week:** no mark beats "no change" (0.352 for each mark vs 0.350); slopes 0.47 to 0.49; correlations 0.18 to 0.29.

**Reading.**
1. **By the pre-registered rule, no mark is recommended:** the best on X (25th percentile) does not beat "no change" on K.
2. **But ask changes are informative:** about half of an ask change shows up in the sale price (slope about 0.5, at least 4 standard errors from zero in every cell, both halves). The one-for-one rule overstates it.
3. **The sale index itself is very noisy:** a typical one-week change of 28% to 35% in log terms, because a median of 5 or more sales mixes whichever sections sold. Much of the tracking error is noise in the yardstick, not in the ask.
4. **The cheapest ask correlates best** with sale-price changes (0.29 to 0.36), consistent with sales sitting nearer the cheapest ask (1.41 times) than the median (0.67 times).

**Not done (would be data-found, K only):** a scaled rule (apply about half the ask change), or a section-matched sale index that removes the mix of sections. Both are candidates for Loick's decision on Q-015.
