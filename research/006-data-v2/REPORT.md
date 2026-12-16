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

## Part B. Stage 1 facts for the DataIQ data (`outputs/stage1_facts.json`)
- **Linking:** 22,870 of our 31,124 shows dated on or after 2026-11-30 (73%) match a DataIQ concert by city, local date and name; 1,386 of them are in our price panel. Past shows are not in DataIQ's event list, so shows played before 2026-11-30 cannot be linked.
- **Longer history:** for 1,149 linked panel shows, DataIQ's daily history starts a median of **2026-09-19** (Ticker: 2026-10-21); 10% start before 2026-05-06. Median 71 days of history to the cutoff. SeatGeek appears on 91% of rows, TicketNetwork on 94%.
- **The finished pull** (3,000 calls, 23:13 to 01:34 UTC): daily history for 8,953 shows and sales for 10,387 shows; 689,825 sales known by the cutoff on 9,907 shows. The figures below for panel shows were computed when those shows were complete and are unchanged at the end (the Part C tests were rerun on the finished pull and are byte-identical).
- **Sales (panel shows, at the time of Part C):** 361,199 sales known by the cutoff, on 1,445 shows, from 2025-09-24. By marketplace: StubHub 32%, Go Tickets 16%, SeatGeek 14%, Vivid 12%, Ticketmaster 9%, **Automatiq B2B 7.5%**.
- **Late recording:** half of sales are inserted within 38 minutes, but 10% more than 18 days after the sale. Every analysis counts a sale only from its insertion time.
- **AQ wholesale sales against retail sales** (same show and zone, at least 3 sales each; finished pull: 1,427 show-zones on 696 shows): the AQ sale price is a median **0.965 times** the retail sale price (quartiles 0.87 to 1.07); AQ is cheaper in 59% of show-zones. (On the first 298 shows: 0.95, cheaper in 64%.) Unlike asks (AQ about 24% above Vivid's cheapest), **actual AQ trades are slightly cheaper than retail trades**. Caveat: the fee basis of each marketplace's price in DataIQ is not documented.

## Part C. New candidate signals from DataIQ (trials E-1051 to E-1068)
Specified in `PLAN.md` before any computation (commit 99240c3). Output: `outputs/dataiq_signals.json`, `outputs/dataiq_tests.csv`.

| Signal | Stage 2, X: mean weekly IC, 1 week (t) | Stage 3, K: effect at 1 week, points per SD (t) | Passes (|t| at least 3)? |
|---|---|---|---|
| N1 SeatGeek gap | 0.042 (1.1) | -0.04 (-0.2) | No |
| N2 TicketNetwork gap | 0.046 (2.3) | +0.11 (0.6) | No |
| N3 DataIQ sales pace | **0.106 (4.6)** | +0.26 (1.0); at 2 weeks +1.13 (2.4) | No |

- **None passes.** The feature set of Stage 4 is unchanged.
- **N3 is the one to watch:** strong in exploration (IC 0.11 at 1 week, 0.15 at 2 weeks, on 9 and 7 weeks), weak in confirmation. With only 7 to 9 weeks, the next fair chance is the forward test, not a re-cut of this data.
- **Coverage:** 1,001 to 1,326 panel shows, 155 to 188 artists; K has 58 to 72 artists at 1 week.

## Stage 3 and Stage 4: what changed
- **The registered signals were not rerun:** their inputs are unchanged by the new data, so the numbers would be identical (Plan, Part C).
- **Stage 4:** no new feature; the default set of 8 stays.
