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
