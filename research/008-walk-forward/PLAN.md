# 008: Stage 6, out-of-sample testing of the 007 models. Plan, written before any result

**Date:** 2026-12-05. **Decisions:** D-060 (G5 signed; parametric models plus one ML challenger), D-058 (1 day and 1 week only), D-054 (HO-001 locked).
**Data:** the 007 frames and features (`data/derived/007/`), development data to 2026-11-29 only. **Trials:** from E-1169.

## Question
Do the 007 models predict the change in the sale price of the same seats better than simple rules, **on data they were not fitted on**? And does a machine-learning model add anything over the explainable formulas?

## Part A. Walk-forward on the development window (now)
**Folds.** One fold per calendar month, from May 2026 to November 2026 (7 test months).
- For test month M: the models are fitted on every row whose target was realized before M starts (t + h before the first day of M: the embargo of `src/features.embargo_mask`).
- They then predict every origin in M.
- Predictions from all folds are pooled for the scores.
- Earlier months are too thin to test (few shows with enough sales before spring 2026).

**Rows.** All development rows of the 007 frames (X2 and K2 together), as in Stage 5.
- 1 day: daily origins. 1 week: Monday origins.
- Section models: shows with at least two matched sections (D-058).
- The three forward-test artists are not in the frames.

**Competing models** (inputs fixed now; every model is refitted in each fold, nothing is tuned on test months):

| ID | Model | Inputs | Predicts |
|---|---|---|---|
| A2-1d | OLS (Stage 5) | days-to-show buckets, P19_R and its missing flag | y at 1 day |
| A2-1w | OLS (Stage 5) | buckets, R5_R, P19_R and their missing flags | y at 1 week |
| B-1d, B-1w | Logit (Stage 5) | as A2 | P(y above log 1.075) |
| S-1d, S-1w | Section OLS (Stage 5) | buckets, Z3 (raw) and its missing flag | y_rel |
| ML-1d, ML-1w | Gradient-boosted trees (scikit-learn `HistGradientBoostingRegressor`; missing values handled natively) | days to show (number), and all eight show-level signals R1 to R6, P18, P19 in the Stage 4 form (neutralized within date on the universe, expanding z-score), computed for this study with the same code | y |
| MLB-1d, MLB-1w | The same trees as a classifier | as ML | P(y above log 1.075) |

**Fixed hyperparameters, set here and never tuned:** learning rate 0.05, 300 iterations, at most 15 leaves, at least 50 rows per leaf, L2 penalty 1.0, early stopping off, random state 20261205. The ML models also see P18 and the other signals that failed Stage 3: the point is to see whether a flexible model finds value the tests missed.

**Benchmarks** (the programme's three, refitted in each fold):
1. **No change:** predicts y = 0 (and, for the probability models, the training share above the hurdle).
2. **Lifecycle curve:** the training mean of y in each days-to-show bucket.
3. **Autoregressive:** OLS of y on the buckets and the show's own past sale-price change (R1 in raw form, with its missing flag). This is the sale-price version of D-039.

For section models, the benchmark is y_rel = 0 (the section moves with its show).

**Scores**, per horizon:
- **Loss:** mean squared error (MSE) on the winsorized target (1st and 99th percentiles of the training rows of each fold), and mean absolute error. Probability models: the Brier score.
- **Diebold-Mariano:** for each model against each benchmark, the loss difference averaged per origin date. Then a t-test on that daily (or weekly) series with Newey-West errors (lags: 5 at 1 day, 1 at 1 week).
- **Block-bootstrap win share:** 2,000 resamples of origin weeks (blocks of one week); the share of resamples in which the model's mean loss beats the benchmark's.
- **Hansen's SPA test** (superior predictive ability), with "no change" as the benchmark and all forecasting models of a horizon as the competitors, so that picking the best of several does not count as evidence (stationary bootstrap, mean block of 5 days at 1 day and 2 weeks at 1 week, 2,000 resamples).
- **Ranking:** mean IC per origin (1 day averaged within the week), share of positive periods, quintile spread.
- **Economic test after 7.5%:** trades where the predicted change exceeds 7.5% (or the predicted probability exceeds 0.5). Reported: count, share beating the hurdle, median net return. Also the top fifth by prediction.

**Verdict rule (from the programme, G6):** a model "beats its benchmarks" at a horizon if it beats all three on MSE with a Diebold-Mariano p below 0.05 or a bootstrap win share of at least 0.90. Its SPA p-value is reported beside it. The ML challenger "adds something" only if it also beats the matching parametric model by the same rule.

**Explanations for the UI:**
- **Parametric models:** each prediction splits exactly into coefficient times input.
- **Trees:** permutation importance on the pooled test predictions (SHAP values are not installed; they can be added later if the UI needs per-show reasons).

## Part B. The holdout HO-001 (later, only when Loick opens it at G6)
- **Same code, same settings.** The models are fitted on all development rows and scored once on origins after 2026-11-29.
- **Needs enough data after the cutoff:** at least 4 weeks of origins at 1 week, ideally 8. It also needs fresh sales, from a DataIQ pull or a new company-database snapshot.
- **The verdict is final.** Whatever it is, no model is changed and retested on the holdout.

## Caveats written in advance
- Seven test months of one year of market conditions; results are reported by month as well as pooled.
- Rows exist only where a target exists (shows with enough sales in both windows), as in every stage.
- The ML inputs include signals that failed Stage 3, so the ML model has had a look at more of the same data; it is still never fitted on a test month.

## Amendment 1 (2026-12-05, written before any result): every-day origins and an exit rule
**Why.** The 1-week trades of Part A were all on Mondays (1-week rows exist only on Mondays, to avoid counting overlapping outcomes as separate evidence). Loick asked whether Monday was a lucky choice, and when to sell. Both tests use the development window only (origins to 2026-11-29; outcomes end by 2026-11-12). The holdout stays locked. **Trials:** E-1195 to E-1200.

### Part C. The 1-week formula on every day of the week
- **Rows.** The 1-week target of 007, recomputed for **every origin day**, not only Mondays: sales knowable before t in [t - 7, t) against all sales in [t, t + 7), same sections and marketplaces, at least 5 matched sales each side, t + 7 at most 2026-11-12, at least 7 days to the show. Inputs from the same signal universe and Stage 4 form (`show_universe.parquet`, neutralized within date, expanding z-score). Check: the Monday rows must equal the Part A rows.
- **Models are the ones tested in Part A, unchanged.** In each monthly fold, A2, B and the three benchmarks are fitted **on Monday rows only** (exactly as in Part A, same embargo), then predict every day of the test month. Nothing is refitted on the new days.
- **Scores.** MSE of A2 against no change, lifecycle and autoregressive; Brier of B against no change. Diebold-Mariano on the daily series of loss differences with Newey-West, **6 lags** (consecutive days share 6 of 7 outcome days), and the week-block bootstrap win share. Same verdict rule as Part A. Trials E-1195 to E-1198.
- **Reported by weekday:** MSE gain and number of trade signals per weekday (descriptive).
- **Trades counted once per show.** A position opens the first day a show's prediction exceeds log 1.075; it is held 7 days, its result is that row's outcome minus 7.5%; the show can open a new position only after the first is closed. Reported: positions, shows, artists, share beating 7.5%, median and mean net, by month and weekday, beside the 25 Monday trades.

### Part D. An exit rule
- **Positions:** the entries of Part C.
- **Return of a holding** from entry day t0 to exit day t1: the same-seats change from sales in [t0 - 7, t0) (knowable at t0) to sales in [t1 - 7, t1), at least 5 matched sales each side, minus 7.5% once. (A 7-day holding gives exactly the Part C outcome.)
- **Rule.** Checks happen every 7 days from t0 + 7. At a check day c, the position is held another 7 days if A2's predicted change for that show at c is above a threshold, and sold at c otherwise. The prediction at c comes from the fold model of c's month (fitted only on Monday rows with outcomes realized before that month), using the show's inputs at c from the signal universe (a show with no input that day gets the missing-input prediction).
- **Thresholds:** 0 (primary: once the fees are paid, holding costs only interest; under either reading of Q-014 the weekly cost is at most about 0.02% if annual, or nothing extra if per holding) and +1% per week (sensitivity). Trials E-1199 and E-1200.
- **Forced sale:** at the last check day at least 7 days before the show, or the last check day whose window ends by 2026-11-12. Positions forced out by the data end are reported separately.
- **Compared against** a fixed one-week hold on the same entries. Reported: mean and median net return, share positive, days held, and the mean paired difference (rule minus one week) with a 2,000-resample week-block bootstrap (blocks by entry week): the rule "helps" if the mean difference is positive with a win share of at least 0.90. Holdings whose exit window has too few sales to measure are counted and reported, not dropped silently.
- **Caveat written in advance:** positions are few (Part A had 25), so this test has little power; it decides whether an exit rule goes into paper trading, not whether it works.

## Amendment 2 (2026-12-05, written before any result): paying the ask
**Why.** Every trade test so far bought at last week's average sale price of the same seats. In reality a buyer pays an **ask** (a seller's listed price). Loick asked to re-run the trade test at the price he would actually pay. **Trials:** E-1203 to E-1204.

**What data allow, checked before writing this (coverage only, no returns computed):**
- **Section-level asks** in the company database (`section_snapshots`, sources `aq_b2b` and `ticker:vs`) exist only from mid-November 2026 (14 days in November before the cutoff). The development outcomes end on 2026-11-12. Of the 77 Part C positions, 0 have a section ask in the 7 days before entry. **A section-level test is impossible on development data.**
- **Show-level cheapest asks** (DataIQ daily history: SeatGeek, TicketNetwork, "td") cover the whole window: 77 of 77 positions have a SeatGeek cheapest ask the day before entry.
- **Calibration:** the median sale of a show sits 38% above its cheapest SeatGeek ask (P19, median 0.32 in log), and its 10th-percentile sale about 5% above (R4, median 0.047). So the cheapest ask must be paired with the **cheap end of sales**, not the average sale: a ticket bought at the cheapest ask is one of the cheapest seats, and it resells at a cheap-seat price.

### Part E. The cheapest-seat trade, on development data (run now)
- **Positions:** the 77 Part C positions (fixed one-week hold), and the same entries under the Part D exit rule (threshold 0).
- **Buy price:** the show's cheapest SeatGeek ask on the day before entry (t0 - 1), the last complete daily row.
- **Sell price:** the 10th percentile of the show's sale prices in the exit week ([t1 - 7, t1)), all sections, at least 5 sales.
- **Net return:** sell / buy - 1 - 7.5%.
- **Baseline:** the same trade on every scoreable show-day of Part C over the same entry dates (equal-weighted mean per entry date, matched to each position's entry date). It measures what buying the cheapest ask and selling at the 10th-percentile sale earns on a random show, which includes the structural gap between asks and sales.
- **Two questions, two verdicts:**
  1. **E-1203, does it pay?** The median net return of the positions after paying the ask. Reported with the share positive and the mean, for fixed one week and for the exit rule.
  2. **E-1204, is it skill?** The mean of (position return - baseline on the same entry date). The formula "beats paying the ask at random" if that mean is positive with a week-block bootstrap win share (2,000 resamples, blocks by entry week) of at least 0.90.
- **Sensitivities (reported, not verdicts):** buy at the cheapest ask across SeatGeek, TicketNetwork and "td"; sell at the 25th percentile.
- **Caveats written in advance:**
  - Whether DataIQ's asks and sale prices include buyer fees is not documented. If the ask excludes buyer fees, the true buy price is higher.
  - The cheapest ask is one listing. It may be 1 or 2 tickets, so this measures a small position.
  - The 10th-percentile sale is the cheap end of the whole show, not the same seat.

### Part F. The section-level trade, forward only (registered now, run later)
- **Buy:** the section's cheapest AQ wholesale ask (`aq_b2b` `price_min`) from the last snapshot before entry. Sensitivity: Vivid's all-in cheapest (`ticker:vs` `aip_min`).
- **Sell:** the mean sale price of that section in the exit week (DataIQ), at least 3 sales.
- **Net:** sell / buy - 1 - 7.5%. Entries and exits follow `src/rules.py` (rule-v1).
- **When:** on the paper-trading log as it accumulates, and once on the holdout when Loick opens it (G6). Data after 2026-11-29 is not used before then.

## Amendment 3 (2026-12-05, written before the data pull and before any result): fair value, section by section
**Why.** Paying the show's cheapest ask removed the buy edge (E-1203). That ask can be in any section, while the market price is measured section by section. Loick asked for a test that buys at a price actually on offer in the section it is compared with. He approved a DataIQ sales pull for it (cap 300 calls) and chose to look at data after the cutoff (D-064). **Trials:** E-1205 to E-1207.

**Data.**
- **Asks:** company snapshot 2026-12-05, `section_snapshots`.
  - **Primary:** AQ wholesale (`aq_b2b`, `price_min`), where the business buys.
  - **Sensitivity:** Vivid (`ticker:vs`), `price_min` and all-in `aip_min`.
  - USD rows only (CAD rows, 5%, are counted and dropped).
  - The ask for entry day t is the last snapshot dated t - 1 (Toronto).
- **Sales:**
  - The bulk pull, plus a new DataIQ sales pull for the 1,303 linked shows that have section asks on 26 to 28 November (about 66 calls, cap 300). Folder `data/raw/dataiq-2026-12-05-sections/`, `/v1/sales` only.
  - The three forward-test artists are excluded.
- **Section labels:** matched between the company and DataIQ after keeping only letters and digits in upper case. The match rate is reported.
- **Model inputs:** at entry day t from sales inserted before t and the history row of t - 1, as in `scripts/score_daily.py`. Entry days are 27 to 29 November, so no input uses data after the cutoff. Only outcomes do.

**Rows.** One per show x section x entry day t, from 27 November to the last t whose window [t, t + 7) has closed in the data. A row needs:
- an ask;
- at least 3 sales in the section in [t - 7, t), knowable before t;
- a scoreable show (frozen-v1 1w: inputs present, at least 15 days to the show).

**Definitions.**
- **Section market price** M = exp(mean log sale price of the section's knowable sales in [t - 7, t)).
- **Fair value** FV = M x exp(show prediction, frozen-v1 1w).
- **Outcome:** sell at the section's mean sale price in [t, t + 7) (exp of the mean log), at least 3 sales. Net return = (sell x (1 - 6.8%) - ask - ask x 1% x 7/30) / ask.

**Rules compared.**
- **G1, model fair value (the test):** buy when ask < FV x (1 - 6.8%) / (1 + 0.23%). This is the expected resale after the fee and a week's financing.
- **G0, no model:** the same rule with FV = M (prediction 0). A pure "cheap compared with recent sales" filter.
- **ALL:** every row (buy everything on offer).

**Verdicts.**
- **E-1205, G1 pays:** median net return of G1 trades above 0.
- **E-1206, the model adds:** G1 trades have a higher mean net return than G0 trades. Bootstrap over entry days x show is unreliable with three entry days, so the 2,000-resample bootstrap is by show (all of a show's rows together); verdict if the win share is at least 0.90.
- **E-1207, filter beats buying everything:** G0's mean net return is above ALL's, same bootstrap.

**Caveats written in advance.**
1. **Short window:** three entry days in one week, one market moment. This is a first look, not a verdict. It is re-run as later weeks close, each pull with Loick's approval.
2. **Provisional outcomes:** about 10% of sales reach DataIQ more than 18 days late.
3. **Ask is not the same seat:** the section's cheapest ask may be its worst seat, sold back at the section's average.
4. **Fees:** whether the AQ ask includes fees is not documented.
5. **Rows are not independent:** many sections of one show.

## Amendment 4 (2026-12-06, written before any result): mix or repricing?
**Why.** Loick asked what a predicted rise in the same-seats sale price means. Either:
- **A, mix:** cheap tickets are gone and pricier listings that were already there now sell, so no ticket becomes more expensive; or
- **B, repricing:** the remaining tickets themselves get more expensive.
The sale data has no row, so it cannot separate the two. The company's AQ collector records **each listing's price every day** since 2026-11-26 (`aq_listing_daily`, snapshot `2026-12-05-pm`), so the same listing can be followed. **Trials:** E-1208, E-1209.

**Data and rows.**
- **Origins** d = 2026-11-26, 27, 28 (d + 7 within the listing data, which ends 2026-12-05).
- **Shows:**
  - linked to DataIQ (`src/links.py`, agree, tm_only or aq_only);
  - scoreable by frozen-v1 at 1 week on day d (`scripts/score_daily.py`, inputs knowable before d, all before the cutoff);
  - the three forward-test artists excluded.
- **Listings:** AQ listings of the show with a price on the snapshot of day d. Prices are in cents.
  - A listing still present on day d + 7 is a **survivor**.
  - Its **repricing** is log(price on d + 7 / price on d).

**Per show and origin** (at least 5 survivors):
- **repricing** = median repricing of its survivors;
- **total change in asks** = mean log price of all listings on d + 7 minus that on d;
- **composition** = total minus mean survivor repricing;
- **survival share** = share of day-d listings still present on d + 7.

**Tests.**
- **E-1208, repricing goes with the forecast (Story B):**
  - the Spearman correlation across shows, within each origin, between the predicted 1-week change and repricing, averaged over the 3 origins;
  - 2,000 resamples of shows (all origins of a show together);
  - verdict "repricing present" if the mean correlation is positive and the win share is at least 0.90.
- **E-1209, mix goes with the forecast (Story A):** the same statistic for composition (verdict by the same rule).

**Described:** the top-fifth and bottom-fifth predicted shows' mean repricing, composition and survival share; the same correlations using the sale-vs-cheapest-ask input (P19_R) alone, sign flipped.

**Caveats written in advance.**
1. Asks, not sales: a listing's raised price is a seller's view, not a buyer's payment. A survivor is also one that has not sold (or was not delisted), which selects for listings priced above what buyers pay.
2. How the AQ collector works is unknown (Q-013).
3. Three origins in one week of market conditions; a first look only.
