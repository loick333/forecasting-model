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

## Amendment 2 results: paying the ask (Part E)
Pre-registered in PLAN.md amendment 2 (commit 3fbcdb6). Script `ask_entry.py`; facts `outputs/ask_entry_facts.json`. Trials E-1203, E-1204.
**The trade:** buy at the show's cheapest SeatGeek ask the day before entry; sell at the 10th percentile of the show's sales in the exit week (the cheap-seat sale level); minus 7.5%. **Baseline:** the same trade on every scoreable show on the same entry date.

| Same 77 entries | Median net | Mean net | Share positive | Random-show baseline (mean) | Mean excess over baseline | Win share |
|---|---|---|---|---|---|---|
| Earlier measure (buy at last week's sale price), fixed 1 week | +3.6% | +7.0% | 60% | | | |
| **Paying the ask, fixed 1 week** | **-5.8%** | -3.5% | 36% | -0.3% | **-3.2 points** | 0.13 |
| Earlier measure, exit rule | +8.7% | +19.1% | 66% | | | |
| **Paying the ask, exit rule** (62 measurable) | **-0.5%** | +8.6% | 48% | +1.9% | +6.7 points (median -2.4) | 0.92 |

**Verdicts.**
- **E-1203, does it pay after paying the ask? No.** The median trade loses with a one-week hold (-5.8%) and is about flat with the exit rule (-0.5%).
- **E-1204, is it better than paying the ask at random?**
  - With a one-week hold: no, it is worse than random (-3.2 points).
  - With the exit rule: yes by the pre-registered rule (mean +6.7 points, win share 0.92). But the median excess is negative (-2.4), so a few large winners carry the mean. The constitution calls that a red flag, not an edge.

**Sensitivities (not verdicts):**
- Buying at the cheapest ask across SeatGeek, TicketNetwork and "td": medians -3.2% (one week), +0.6% (exit rule).
- Selling at the 25th percentile: -2.2% and +5.6%.
- The cheapest-across-three baseline earns +8% on random shows. That is a sign the cross-marketplace minimum often catches stray, unusually low listings, so it is a noisy buy price.

**Why the edge shrinks (my reading, not tested).** One of the formula's two inputs, P19, predicts a rise when last week's sales ran *close to* the cheapest ask. In other words, it flags shows whose cheapest ask is expensive relative to what tickets sell for. That is exactly when buying at the ask costs the most. The formula predicts the sale price; it says nothing about whether the ask today is a good entry.

**What this changes.**
- **Neither the 7.5% rule nor the "+3.6% / +8.7%" figures should be shown as expected profit.** They assumed buying at the sale price.
- **The formula remains a tested forecast of sale prices.** It is useful for **holdings already owned**: when to sell, where the entry price no longer matters. As a stand-alone buy signal, it is not supported once the ask is paid.
- **The section-level test (Part F) still runs forward** on paper trading and the holdout, because section asks may sit much closer to section sale prices than the show's cheapest ask does to its cheap-end sales.

## Amendment 4 results: mix or repricing (AQ listings followed one by one)
Pre-registered in PLAN.md amendment 4 (commit 67f3880). Script `repricing.py`; facts `outputs/repricing_facts.json`. Trials E-1208, E-1209. 1,192 show-origins (455 shows, origins 26 to 28 November, a week ahead each).

| | All shows | Top fifth predicted | Bottom fifth predicted |
|---|---|---|---|
| Survivors' price change, mean | -3.2% | **-0.8%** | **-4.4%** |
| Survivors' price change, median show | 0.0% | 0.0% | 0.0% |
| Shows whose typical survivor was repriced up | 5% | 5% | 5% |
| Mix effect (listings leaving or arriving) | +0.7% | +1.9% | +1.1% |
| Listings still there a week later | 74% | 76% | 74% |

**Verdicts.**
- **E-1208, repricing goes with the forecast: yes.** Mean Spearman 0.21 across shows; bootstrap win share 1.00.
- **E-1209, mix goes with the forecast: no.** Mean Spearman 0.04; win share 0.85, below 0.90.

**What it means.**
1. **Most listings don't change price in a week.** The typical show's survivors keep their price exactly, and only about 5% of shows see their typical listing repriced up.
2. **When sellers move, they mostly cut.** Survivors fall 3.2% on average.
3. **The forecast tracks how hard sellers cut.** Where it predicts a rise, sellers barely cut (-0.8%). Where it predicts a fall, they cut a lot (-4.4%).
4. **So the forecast is mainly about repricing (Story B), not mix (Story A).** But "repricing" here mostly means *less discounting*, not sellers raising prices.
5. **The sale-vs-ask input alone (P19) hardly relates to repricing** (0.03). The link comes mostly from the listing-change input (R5).

**Caveats.** These are asks, not sales; survivors are listings that have not sold yet; one week of market conditions; the AQ collector's coverage is unknown (Q-013).

## Amendment 3 results: fair value, section by section (first look)
Pre-registered in PLAN.md amendment 3 (commit 64218c2). Script `section_fair_value.py`; facts `outputs/section_fair_value_facts.json`. Trials E-1205 to E-1207.

**Forced deviations, reported.**
- The DataIQ pull hit its 300-call cap after 1,060 of the 1,303 shows. The test uses the **1,040 shows whose sales arrived complete**.
- Sales end on 5 December, so only **2 entry days** (27 and 28 November) have a closed week.
- Only 16% of AQ section labels match a DataIQ section with sales in the past week (labels differ or the section did not sell).

**Primary (AQ wholesale cheapest ask in the section):** 1,808 section-days with an ask; 864 with a measurable outcome, from 169 shows. The section's cheapest AQ ask sat a median 4% above its past-week sale price.

| Rule | Trades | Shows | Median net | Mean net | Share positive |
|---|---|---|---|---|---|
| **G1: buy if ask < model fair value after fee** | 188 | 71 | **+2.0%** | +5.2% | 56% |
| G0: same, no model (fair value = last week's section price) | 190 | 75 | +1.8% | +4.7% | 55% |
| ALL: buy every section ask | 864 | 169 | -7.3% | -7.4% | 26% |

Net = sell at the section's mean sale price next week, minus the 6.8% fee and a week's financing, over the ask paid.

**Verdicts.**
- **E-1205, G1 pays: yes.** Median +2.0%.
- **E-1206, the model adds: yes by rule, but barely.** Mean +5.2% vs +4.7%, show-bootstrap win share 0.91 against a bar of 0.90. G1 and G0 pick almost the same tickets: 14 trades are only in G1 and 16 only in G0. The value comes almost entirely from the filter, not from the forecast.
- **E-1207, the filter beats buying everything: yes, clearly.** +4.7% vs -7.4%, win share 1.00.

**Sensitivities (Vivid, only 24 shows):**
- **Cheapest Vivid ask before fees:** every rule looks very profitable (median +14% to +16%), even buying everything. The Vivid price shown excludes buyer fees, so it is not a real buy price.
- **Vivid all-in price:** buying everything loses (median -18%), and the filters leave only 3 trades.

**What this says.**
1. **Buying a section's cheapest ask blindly loses** (-7%): asks sit above where those seats trade.
2. **Buying only when the ask is below what that section has been selling for**, with room for the fee, made money in this first week: median +2%, mean +5%.
3. **The forecast adds little on top of that "cheap versus recent sales" check.** The useful idea is valuation (is this listing cheap for its section?), more than the predicted move.
4. **Very thin evidence:** 2 entry days in one week, 71 shows, outcomes provisional (late sales). It needs weeks of repeats before anyone trades on it. The daily pull (D-067) provides them.
