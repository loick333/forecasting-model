# 007: Predicting actual sale prices, section by section. Plan, written before any test result

**Date:** 2026-12-05. **Decisions:** D-057 (the target becomes the actual sale price, Loick), D-054 (HO-001 locked; the three artists are a forward test), D-055 (asks are not sales).
**Data:** DataIQ sales and daily history in `data/raw/dataiq-2026-12-05/`, loaded only through `src/dataiq.py`, which removes everything after 2026-11-29 (sales: inserted before 00:00 Toronto on 2026-11-30).
**Trial IDs:** from E-1069, logged in `research/TRIALS.md`.
**What was looked at before this plan was written:** counts only (how many shows, weeks and sections qualify under each matching rule), and the descriptive on-sale paths of the Eagles and P!NK (Part E). No relationship between any signal below and any sale-price change has been computed.

## Why
Every test so far predicted the Vivid median **ask**. You can buy at an ask, but you sell at whatever buyers pay, and asks track sale prices only about halfway (006 Part A). DataIQ's sales table holds the transactions themselves: 689,825 sales (1.6 million tickets, 9,907 shows) from 2025-09-24 to 2026-11-29, each with price per ticket, quantity, time, marketplace, **section and zone**. This study predicts the change in **what tickets actually sell for**.

## The target: a "same seats" sale-price change (the real-estate way)
House-price indexes don't compare this month's mansions with last month's flats; they compare the **same house** sold twice (a repeat-sales index). Here the "house" is a cell:
- **Cell** = show x section x marketplace. Same seats, priced on the same marketplace's fee basis (each marketplace's fee basis in DataIQ is undocumented, so mixing marketplaces could fake a change).
- **Origin t:** a Monday. **Horizons h:** 7 days (decides), 14 and 28 days (secondary). One-day changes are not studied: weekly windows are needed to have enough sales.
- **Before window B:** sales sold in [t - 7, t) **and inserted before 00:00 Toronto on t** (what we could have known). **After window E:** sales sold in [t + h - 7, t + h).
- **y (show, t, h)** = the weighted mean, over cells with sales in both windows, of (mean log price in E minus mean log price in B), with weights nB x nE / (nB + nE). This is exactly the two-period regression with a fixed effect per cell.
- **Kept** when the matched cells hold at least 5 sales in each window.
- **Last origins:** t + h no later than 2026-11-12, so that the after window is at least 18 days old at the cutoff (about 90% of sales are reported within 18 days).
- **Pre-registered fallback:** if, at 7 days, K2 rows come from fewer than 30 artists, the cell becomes show x section (marketplaces pooled), and that is reported as the headline.
- **For the IC only,** y is lifecycle-adjusted as in 003: the mean change of the same horizon and days-to-show bucket is subtracted.

## The sample split (draw 3)
- **Unit:** the DataIQ headliner (`primary_performer`, normalized).
- **Excluded:** the Eagles, P!NK and Ella Langley (forward test, D-054).
- **Already seen:** performers in draws 1 and 2 (`research/002-data-pull/sample_split.csv`, matched by normalized name) and headliners of DataIQ shows linked to our panel shows. Their prices were studied in Stages 2 to 4, so they go to **X2** only.
- **Fresh:** every other headliner with a sale by the cutoff. Split 50/50 within strata (country of most shows: US, CA, other; times the tercile of sales by the cutoff), seed **20261206**, into **X2** (explore) and **K2** (confirm).
- Written to `research/007-sales-target/sample_split_v2.csv` and noted in `research/SAMPLE_SPLIT.md` before any test runs.

## Part 1. Show-level signals: is this show's market heating up?
All signals use only sales inserted before 00:00 Toronto on t and the DataIQ history row dated t - 1 (D-045 timing rule).

| ID | Signal | Formula at origin t | Expected sign | Real-estate idea |
|---|---|---|---|---|
| R1 | Sale-price momentum | the target's estimator on windows [t - 21, t - 14) and [t - 7, t) | + | Prices that rose keep rising (housing momentum) |
| R2 | Absorption | log(1 + tickets sold in [t - 7, t)) | + | Homes selling fast |
| R3 | Supply cover | log(1 + SeatGeek tickets listed, row t - 1) minus log(1 + tickets sold in [t - 7, t)) | - | "Months of supply": lots of stock per buyer pushes prices down |
| R4 | Sale-to-list | log(10th-percentile sale price in [t - 7, t)) minus log(SeatGeek cheapest ask, row t - 1); needs at least 5 sales | + | Homes selling above asking means a hot market |
| R5 | Listing change | log(1 + SeatGeek tickets listed, row t - 1) minus log(1 + listed, row t - 8) | - | Shrinking inventory |
| R6 | Absorption acceleration | log(1 + tickets sold in [t - 7, t)) minus log(1 + tickets sold in [t - 14, t - 7)) | + | Demand picking up |

### Amendment 1 (2026-12-05, before any test ran): the signals that passed G3, carried over where the new data allows (Loick)
| ID | Carried from | Formula at origin t | Expected sign | Note |
|---|---|---|---|---|
| P18 | S18 past price change | log(SeatGeek cheapest ask, row t - 1) minus log(SeatGeek cheapest ask, row t - 8) | - (as registered: overreaction, then reversal) | the ask, on SeatGeek, not the Vivid median |
| P19 | S19 middle-to-cheapest spread | log(median sale price in [t - 7, t)) minus log(SeatGeek cheapest ask, row t - 1); at least 5 sales | ? (as registered) | DataIQ has no median ask; the median sale stands in |
| P02 | S02 Spotify listener growth | 4-week log growth of Spotify monthly listeners, lagged 7 days (`src/signals.py`), matched by normalized name | + | **X2 only, not tested on K2:** only 174 of 2,947 DataIQ artists have Spotify data, all of them already studied |

- **Not carried:** the drivers dS06 and dS03 describe changes during the same week as the outcome, so they cannot predict ahead. The rejected signals are not retested on this target (each extra test lowers the power of the others).
- **The family** becomes 12 tests at 7 days (R1 to R6, P18, P19, Z1 to Z4).

## Part 2. Section-level signals: which sections will rise more than the show?
- **Unit:** show x section x origin.
- **Target y_rel:** the section's own change (its marketplace cells, same estimator; at least 3 matched sales in each window) minus the show's y at the same horizon. A positive y_rel means "this section beat its show".

| ID | Signal | Formula at origin t | Expected sign | Real-estate idea |
|---|---|---|---|---|
| Z1 | Demand shift | the section's share of the show's tickets sold in [t - 14, t) minus its share of all the show's sales before t - 14 (at least 20 tickets before t - 14) | + | A neighbourhood heating up |
| Z2 | Relative momentum | the section's R1 minus the show's R1 | + (mean reversion is the alternative) | Hot streets stay hot |
| Z3 | Premium vs comparables | the section's premium P minus the median P of the same section label at the same venue, among shows by **other** artists (at least 3), using sales in [t - 28, t). P = the section's mean log price minus the show's mean log price, same window | - | A house priced above its comps catches down, below its comps catches up |
| Z4 | Desirability | P itself | + | Prime locations appreciate more in a rising market |
| Z5 | Seat level | Floor/GA, lower, middle, upper, other (mapping in code, from the zone label) | none (described, not tested) | Which "neighbourhoods" appreciate most |

**Z4 was suggested by the Part E look** at the Eagles and P!NK, who are excluded from X2 and K2. At the Sphere, the 200s and 300s (the priciest levels, best view of the screen) beat the 100s and 400s in all four batches. Testing it on K2 is therefore still a clean test.

## Stages and standards
- **Stage 2 (X2 only):** mean weekly IC of each signal at 7, 14 and 28 days, as in 003, with t-ratios; Z5 level means.
- **Stage 3 (K2 only, once):** `one_test` from 004, headline variant (winsorized, standardized; controls: days-to-show bucket and month; tier set to one value, since DataIQ venues have no capacity), errors clustered by artist with Driscoll-Kraay lags as in 004. The "raw" variant is robustness.
- **Family:** the 12 tests at 7 days (R1 to R6, P18, P19, Z1 to Z4; Amendment 1). Benjamini-Hochberg at q = 0.10, as in 004.
- **Pass:** significant after BH, with the expected sign, material (at least 0.25 points per SD, or 1 point on the break-even probability) and the raw variant's sign agrees. The |t| at least 3 flag of the data-found standard is reported alongside.
- **Can't tell:** fewer than 30 artists or 4 weeks of rows (as in 004).
- **Stage 4:** a passing signal becomes a feature under the 005 rules. The models of Stage 5 then predict this target.

## Part E. The three artists (forward test, D-054)
**Descriptive, already run** (`three_artists_sections.py`, data to 29 Nov): how the sale price of the same seats moved after each earlier on-sale rush, by seating level.

**Prediction rules, committed here before the new batches' outcomes exist** (this week: the Eagles' 26 and 27 March 2027 dates, P!NK's six February 2028 dates, Ella Langley's tour). "Change" is the same-seats index from the on-sale week to week 1 and week 4:
1. **The Eagles' new dates:** rule A = their own previous added-dates batch (28 Oct rush): **-3% at week 1, -12% at week 4.** Rule B = the mean of their three batches: **+3.4% at week 1, +0.7% at week 4.**
2. **P!NK's new dates:** **+7.5% at week 1** (their 18 Nov batch). Week 4: rule B of the Eagles (+0.7%), since P!NK have no week 4 yet.
3. **Ella Langley:** the X2 base rate, i.e. the median same-seats index at weeks 1 and 4 across X2 shows with an identifiable on-sale rush after 2025-10-01. Computed on X2 only and committed before scoring.
4. **Levels at the Sphere:** the 200s and 300s rise more than the 100s and 400s.

**Scoring** needs sales after 29 Nov for these three artists only, so a new DataIQ pull, which waits on the owner's answers (Q-012, morning decision 4).

## Caveats written in advance
- The pull covers shows dated after 2026-11-30, so we see the early and middle life of shows, rarely the last weeks before the show.
- Sales before the on-sale rush are mostly speculative (resellers selling tickets they don't hold yet); they are kept, as they are real transactions.
- Thin sections: the section part rests on the busiest shows.
- Section labels differ by marketplace ("Section", "SEC 104"); they are used as given, so some true matches are missed (this costs data, not bias).
