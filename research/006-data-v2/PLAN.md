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

## Part C. Stage 2 rerun (identification, X only)
- The registered signals recomputed where the longer DataIQ history adds weeks.
- **Data-found candidates** (tested later on K only, |t| at least 3): the cross-marketplace gap (SeatGeek or TicketNetwork cheapest ask relative to Vivid's), DataIQ sales volume, the AQ-to-Vivid gap.
- The exact specifications are written into this plan, and committed, before Stage 3 runs.

## Part D. Stage 3 and Stage 4 reruns
Same rules as 004 and 005: one pre-committed test per signal, Benjamini-Hochberg over the enlarged family, the same materiality bars; features point in time, embargo, VIF at most 10, truncation test. Results on my default choices are labelled provisional until Loick's morning decisions.

## Part E. The three artists (D-054)
The Eagles, P!NK and Ella Langley are a **forward test**: their data after 2026-11-29 is never used to estimate anything. Before outcomes arrive, the provisional model's predictions for their shows are committed to the repository.
