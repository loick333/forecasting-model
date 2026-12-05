# 006: Data v2 (DataIQ + AQ) and the rerun of Stages 1 to 4. Plan, written before any result

**Date:** 2026-12-05. **Decisions:** D-053 (capped DataIQ pull), D-054 (HO-001 stays locked), D-055 (asks are not sales).
**Data:** snapshot 2026-11-29 (unchanged) plus `data/raw/dataiq-2026-12-05/` (pulled 2026-12-05). **Every analysis uses only data dated on or before 2026-11-29**; DataIQ rows after that date are holdout (HO-001) and are filtered out at load, before any computation.
**Trial IDs:** from E-1039, logged in `research/TRIALS.md`.

## Part A. The sale-price check (D-055): which ask tracks what tickets actually sell for?
Pre-specified here in full, before it runs.

**Question.** The price panel holds asks. A co-worker proposes valuing a resale by applying the change in the median ask to the price paid. Does the change in an ask measure track the change in the price tickets actually sell for?

**Data.** Vivid Seats completed sales (`ticker_sales`, marketplace `vs`, price per ticket before fees) and the Vivid daily panel (`src/panel.py`). Days are Toronto dates, as in the panel.

**Definitions.**
- **Sale price index** S(show, t): the median per-ticket sale price over the 3 days ending on day t. Kept only when the window holds at least 5 sales.
- **Ask marks** at day t, from the panel: the **median ask**, the **25th-percentile ask** and the **cheapest ask**.
- **Pairs:** day t and day t + 7 for the same show; both sale windows qualify; both ask readings come from the same panel source (series or snapshot). The 3-day windows of a pair never overlap. 14 days is reported as a secondary horizon.
- **Outcome:** the log change in the sale price index, dS. **Candidates:** the log change in each ask mark, dA.

**Metrics** (one set per mark):
1. **Tracking error (primary):** the root mean square of (dS minus dA). This is exactly the co-worker method's error in log terms. Benchmark: "no change" (dA = 0), RMSE of dS itself. A mark that does not beat "no change" adds nothing.
2. Correlation (Pearson and Spearman) of dS with dA.
3. Slope of dS on dA (OLS), with errors clustered by artist; a slope of 1 means one-for-one transmission.

**Sample.** The exploration half (X) is the primary result; the confirmation half (K) is reported once, as the check. No other subsets are cut. Rows are pooled over days; inference clusters by artist.

**Decision rule (for Q-015, proposed to Loick, not adopted here):** recommend the mark with the lowest tracking error on X, if it also beats "no change" on K. If no mark beats "no change" on K, report that ask changes do not measurably track sale-price changes at this horizon.

**Caveats written in advance.** The sale median is itself a median over whichever tickets sold, so it carries its own composition effect. Shows with 5 sales in 3 days are the liquid ones; thin shows, where the problem is worst, cannot be measured this way.

## Part B. Stage 1 rerun (data)
New sources, with quality checks: DataIQ events, daily history (SeatGeek, TicketNetwork, "td"), sales; the AQ listing tables. Checks: linking rate of DataIQ shows to ours (name, city, local date); currency labels (CAD rows, Q-014); point-in-time use of DataIQ sales via `inserted_at`; history depth; rows after 2026-11-29 removed.

## Part C. New candidate signals from DataIQ (specified 2026-12-05, before any DataIQ relationship is computed)
**Why the registered signals are not simply rerun:** their inputs (Ticker prices, Spotify, Wikipedia, Ticker sales) are unchanged by the new pull, so Stage 3 would return identical numbers. The new data enters through new candidates. They were suggested in the DataIQ assessment (D-045) but are not in the G0 register, so they are held to the **data-found standard**: explored on X (Stage 2), then tested once on K only, passing at |t| at least 3 with the expected sign and the materiality bar.

Rows: the Stage 3 frame (`build` in `004-hypothesis-tests`), restricted to shows linked to DataIQ (`scripts/dataiq_link.py`). DataIQ data enter only through `src/dataiq.py`, which removes rows after 2026-11-29. Point in time: DataIQ daily rows are used **one day late** (row dated t - 1 for origin t), because the hour of the daily reading is unknown (Q-012, item 2); sales count only once inserted (`inserted_at` before 00:00 Toronto on day t).

| ID | Signal | Formula at origin t | Expected sign | Mechanism |
|---|---|---|---|---|
| N1 | SeatGeek gap | log(SeatGeek cheapest ask, row t - 1) minus log(Vivid cheapest ask, day t - 1) | + | When other marketplaces ask more, Vivid's cheap listings sell first and sellers there reprice up |
| N2 | TicketNetwork gap | the same with TicketNetwork | + | Same |
| N3 | DataIQ sales pace | log(1 + DataIQ sales of the show, all marketplaces, inserted in the 7 days before day t) | + | Demand: fast selling drains listings and lifts asks |

- **AQ-to-Vivid gap: not estimable,** as at Stage 3 (S21): AQ prices start on 2026-11-17, too short for a one-week test.
- **Stage 2 (X):** mean weekly IC of N1 to N3 at 1, 7 and 14 days, with t-ratios, as in 003.
- **Stage 3 (K):** `one_test` headline at 1, 7 and 14 days (trial IDs logged), the 7-day result is the decision; the "raw" variant as robustness. The Benjamini-Hochberg family of Stage 3 grows by these 9 tests and is recomputed.
- **Stage 4:** a candidate that passes becomes a feature under the 005 rules; otherwise the default feature set is unchanged.

## Part D. Stage 3 and Stage 4 reruns
Same rules as 004 and 005: one pre-committed test per signal, Benjamini-Hochberg over the enlarged family, the same materiality bars; features point in time, embargo, VIF at most 10, truncation test. Results on my default choices are labelled provisional until Loick's morning decisions.

## Part E. The three artists (D-054)
The Eagles, P!NK and Ella Langley are a **forward test**: their data after 2026-11-29 is never used to estimate anything. Before outcomes arrive, the provisional model's predictions for their shows are committed to the repository.
