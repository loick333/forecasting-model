# Stage 5 model cards (in sample, development data to 2026-11-29)

## Model A2, 1 day ahead (show level)
Rows 12,904; artists 314; origins 270. R-squared 0.0269 (lifecycle only 0.0022).

| Feature | Coefficient | t (artist-clustered) | Reading |
|---|---|---|---|
| P19_R | -0.0178 | -5.51 | -1.78 points per SD |

- Selection path: lifecycle only BIC -15455.5; + P19_R BIC -15759.4 (kept).
- Sign stability (share of windows with the expected sign): expanding {'P19_R': 1.0}, rolling 3 months {'P19_R': 1.0}.
- Diagnostics: {'residual_autocorr_lag1_within_show': 0.376, 'breusch_pagan_p': 1.9512524631647245e-64, 'adf_stat_mean_y_by_origin': -6.81, 'adf_p': 2.108240553473514e-09, 'origins': 270}.
- In-sample checks (optimistic): mean IC 0.16 over 15 periods, positive in 1.0; quintile means {1: -3.78, 2: -2.23, 3: -0.79, 4: -0.32, 5: 2.59}; top minus bottom 6.37 points.
- Economic test after 7.5%: {'trades_fitted_above_7_5pct': 5, 'share_beating_hurdle': 0.6, 'median_net_pct': 6.52, 'top_quintile_rows': 2581, 'top_quintile_share_beating_hurdle': 0.249, 'top_quintile_median_net_pct': -6.27, 'all_rows_share_beating_hurdle': 0.213}.
- Model B (logit, beats 7.5%): {'P19_R': {'coef': -0.1932, 't': -4.05, 'marginal_points_per_sd': -3.21}, 'share_beating_hurdle': 0.213}.

## Model A2, 1 week ahead (show level)
Rows 3,919; artists 257; origins 39. R-squared 0.0834 (lifecycle only 0.0038).

| Feature | Coefficient | t (artist-clustered) | Reading |
|---|---|---|---|
| R5_R | -0.0226 | -6.57 | -2.26 points per SD |
| P19_R | -0.0151 | -3.98 | -1.51 points per SD |

- Selection path: lifecycle only BIC -4991.7; + R5_R BIC -5189.9 (kept); + R1_R BIC -5176.4 (dropped); + P19_R BIC -5285.0 (kept).
- Sign stability (share of windows with the expected sign): expanding {'R5_R': 1.0, 'P19_R': 1.0}, rolling 3 months {'R5_R': 1.0, 'P19_R': 1.0}.
- Diagnostics: {'residual_autocorr_lag1_within_show': 0.058, 'breusch_pagan_p': 3.8390669452775616e-60, 'adf_stat_mean_y_by_origin': -2.48, 'adf_p': 0.11975472283890903, 'origins': 39}.
- In-sample checks (optimistic): mean IC 0.3261 over 18 periods, positive in 1.0; quintile means {1: -6.82, 2: -2.57, 3: -0.58, 4: 0.47, 5: 3.98}; top minus bottom 10.8 points.
- Economic test after 7.5%: {'trades_fitted_above_7_5pct': 9, 'share_beating_hurdle': 0.444, 'median_net_pct': -0.39, 'top_quintile_rows': 784, 'top_quintile_share_beating_hurdle': 0.302, 'top_quintile_median_net_pct': -4.73, 'all_rows_share_beating_hurdle': 0.202}.
- Model B (logit, beats 7.5%): {'R5_R': {'coef': -0.4753, 't': -4.14, 'marginal_points_per_sd': -7.44}, 'P19_R': {'coef': -0.2742, 't': -4.11, 'marginal_points_per_sd': -4.29}, 'share_beating_hurdle': 0.202}.

## Section model, 1 day ahead: which sections beat their show
Rows 5,155 from 98 artists (shows with at least two sections). Z3 coefficient -0.1631 (t -4.86): a section priced 10% above its comparables changes about 1.63 points less than its show. Kept by BIC: True. Selection: [{'step': 'lifecycle only', 'bic': -4336.2, 'r2': 0.0001}, {'step': '+ Z3', 'bic': -4353.3, 'r2': 0.0067, 'beta': -0.16307, 't': -4.86, 'kept': True}]. Sign stability: {'expanding': {'Z3': 1.0}, 'rolling_3m': {'Z3': 1.0}}.

## Section model, 1 week ahead: which sections beat their show
Rows 4,009 from 115 artists (shows with at least two sections). Z3 coefficient -0.1271 (t -5.58): a section priced 10% above its comparables changes about 1.27 points less than its show. Kept by BIC: True. Selection: [{'step': 'lifecycle only', 'bic': -3981.0, 'r2': 0.0002}, {'step': '+ Z3', 'bic': -3999.9, 'r2': 0.009, 'beta': -0.12711, 't': -5.58, 'kept': True}]. Sign stability: {'expanding': {'Z3': 1.0}, 'rolling_3m': {'Z3': 1.0}}.
