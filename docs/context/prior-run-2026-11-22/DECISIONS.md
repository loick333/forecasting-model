# Decision log (append-only)

Brief: `docs/MODELLING_BRIEF.md`. Run outputs: `outputs/<date>/modelling/`.

### D-001 | 2026-11-22 | Setup
Decision: repo layout follows this lab's CLAUDE.md, not the brief's `analysis/` folder. Code and config go in `code/modelling/`, outputs in `outputs/<date>/modelling/`, and this log and the questions file in `code/modelling/`. Branch `analysis/modelling`. Analysis libraries are installed in the existing `.venv`, on Python 3.14; all had wheels (`requirements.txt`).
Why: CLAUDE.md is the binding rule for where results go.
Reversible: yes.
Loick review: recommended

### D-002 | 2026-11-22 | Setup
Decision: the platform code review (brief 4.1) is not done. The data review stands in for it.
Why: the platform repo is off-limits to the lab (CLAUDE.md, and a permission rule).
Loick review: required

### D-003 | 2026-11-22 | Owner answers
Decision: the owner's answers replace the brief's defaults, as recorded in `docs/OWNER_ANSWERS.md`:
- sell rule 1.25 × cost (20% of the sale price), with 1.333 as robustness;
- Indy cost includes buying fees;
- interest starts at payment;
- one USD book, no FX source;
- accessible seats kept and priced, no restriction;
- priority: "what to buy".
Loick review: recommended

### D-004 | 2026-11-22 | Phase 0 / price target
Decision: the target is the Vivid Seats median listed price before fees, event level. The hedonic model (A0) is skipped.
Why: no listing-level market data is stored; only `ticker_sales` has section and row, and only for Vivid within about 30 days of the show.
Alternatives: a GA-only sales index from `ticker_sales` near the show, as robustness only.
Impact: H12 and H13 are untestable. Composition bias stays in the target.
Loick review: required

### D-005 | 2026-11-22 | Phase 0 / horizons
Decision:
- **1 week:** "thin", run with warnings.
- **1 month:** "thin, not testable out of sample". Estimated in-sample only, held until about Feb 2027.
Evidence: `03_horizon_feasibility.csv`. 1,357 and 1,073 events, but 62 to 65 days of calendar time. Under the embargo, a 1-month model at the last origin trains on 1 to 2 origin weeks.
Loick review: required

### D-006 | 2026-11-22 | Phase 0 / data quality
Decision: every price row is flagged as backfill (data dates before Nov 17, 2026) or live. Models report backfill-only and live-only results, and backfilled volatility is treated as a floor.
Evidence: zero-change share 33% in the backfill vs 6% live.
Loick review: required

### D-007 | 2026-11-22 | Phase 0 / point in time
Decision: headline features use signal values lagged 7 days from each forecast origin; no lag is the robustness check.
Why: `signals` has no collection timestamp, and Soundcharts history is backfilled, so revisions can't be ruled out.
Loick review: recommended

### D-008 | 2026-11-22 | Phase 0 / venue tiers
Decision: venues with no capacity form their own "unknown" tier (50% of priced events). No imputation.
Loick review: recommended

### D-009 | 2026-11-22 | Phase 0 / risk feasibility
Decision: Phase 4 can't mark the owner's book from market data. 2 of 29 shows have a stored series. Until the platform stores series for the owner's shows, the risk model would use list prices, which are asks.
Loick review: required

### D-010 | 2026-11-22 | Phase 0 / financing
Decision: the loan draw is reconstructed as $0 paid today, since all 104 purchases are UNPAID. Interest runs from purchase as the conservative case until payment dates exist.
Loick review: recommended

### D-011 | 2026-11-22 | Phase 0 / exits
Decision: economic backtests scale ask-based exits by the observed sale/ask ratio for their days-to-show bucket (about 0.66), and also report the raw-ask result.
Evidence: `09_ask_vs_trade.csv`.
Loick review: required

### D-012 | 2026-11-22 | Phase 0 / PCA
Decision: PCA run on 4-week log growth of 8 signals:
- Wikipedia views are compared as 4-week sums, being a flow.
- Complete-case data, standardized.
- Google Trends excluded (paused, 3 months of data).
- Kept: PC1 "audience base" and PC2 "attention and streaming".
- Proposed demand index: an equal-weight average of follower growth (PC1's loadings are near-equal).
- The Bai and Ng criterion is reported but not used: it's uninformative with 8 signals.
Loick review: recommended

### D-013 | 2026-11-22 | Run control
Decision: stop after Phase 0 and Phase 1 under the brief's stop rule (11.3). The data doesn't make the whole brief meaningless, but it leaves:
- 1-month models untestable;
- risk unable to mark 98% of the book;
- the owner's buy window without outcomes.

Building Phases 2 to 5 on 9 weeks of mostly backfilled data would produce numbers that look precise and aren't. Resuming needs the decision in Q-02 (history backfill). Phases 2 to 3 could run for 1 week now if wanted.
Loick review: required

### D-014 | 2026-11-22 | Backfill / sample
Decision: history backfill sample of finished concerts (`data/ticker_history/sample.csv`, built by `code/modelling/backfill/`).
- **Sampling:** 332 sampled by tier × month (Jan to Nov 2026, US and CA, category 2, Ticker's closest-coverage events first, max 2 per performer per month).
- **Cleaning:** dropped non-concerts (auto, home and garden shows, rodeo) and shows on or after Nov 17 (the search's end date is inclusive).
- **Cap:** at most 4 shows per performer overall, evenly spaced in time.
- **Result:** 210 events, 78 performers: 75 small, 66 medium, 69 large.

Why: the platform's finished events all played Nov 17 to 21; the brief needs many months and venue sizes. Selection uses coverage and date only, never price outcome (brief 3.7).

Bias: Ticker's highest-coverage events are bigger names. Results describe well-covered concerts, not the long tail.

History depth: `get_event_chart` with `range: all` returns up to about 233 newest daily points, the longest Ticker exposes. Older points of long-running shows can't be read.
Loick review: required

### D-015 | 2026-11-22 | Run control (overrides D-013)
Decision: at the user's request, Phases 2 and 3 ran on the stored data while the concert backfill (D-014) loads.
- **Horizon:** 1 week only.
- **Split:** 7 development weeks, 2-week locked holdout.
- **Models:** A2 market and signal specs, and B logits (break-even, touch +25%, rise).
- **Not run:** A0 (no listing data), A1, A3, C (VAR) and Phases 4 and 5. They're held for the backfilled data and the owner-book series (Q-03).

Scoring changes:
- **Same rows:** all models are scored on the same rows. A first run compared them on different rows and overstated A2.
- **Two benchmarks:** R² is reported against both zero change and the lifecycle curve. The lifecycle benchmark scores worse than zero change.

The bootstrap has only 3 test weeks: blocks are whole weeks and the shares carry no weight.

Result: nothing beats "no change" out of sample. 1-week flips at the market median lose about 7 to 8% per trade after fees.
Loick review: required

### D-016 | 2026-11-22 | Data / snapshot re-export
Decision: `data/snapshots/` was deleted outside this session at about 14:08. At the user's choice it was re-exported with `scripts/export_snapshots.py` into the same folder (`2026-11-22`).

The new export is a few hours newer than the one the committed Phase 0 to 3 results used:
- ticker_series_daily: 255,561 rows vs 255,415;
- ticker_sales: 20,521 vs 20,476;
- signals: 1,189,985 vs 1,189,909.

Every later run uses the re-export. The Phase 0 to 3 outputs are rerun on it with the backfill, so all published numbers come from one data state.
Loick review: recommended

### D-017 | 2026-11-22 | Backfill merged into the model panel
Decision: the connector history of finished concerts (D-014) is merged into the Vivid price panel (`config.yaml: price.include_backfill: true`).

**What was pulled:**
- 212 concerts, 31,253 daily rows, Oct 2025 to Nov 2026.
- 208 of the 210 sampled concerts plus the 4 test concerts; 2 sampled concerts have no Vivid mapping.

**Validation:** every file passes `validate.py`. Rules and exemptions:
- **Row counts:** 6 files had a meta row count 1 lower than the file. All 6 were re-pulled, matched cell for cell (hand-count slips in the meta), and their meta was corrected.
- **Ordering:** two exemptions. 2026-05-27 is Ticker's first day of quartiles, where its median exceeds its p75. Rows with fewer than 10 listings are skipped: Ticker's quartiles fall below its own floor there. The models use the median only.
- **Truncation:** 40 files are cut at about 233 points. Ticker keeps the newest days: in 29 of 40 the returned window spans fewer days than the total row count, and the truncated files have fewer internal gaps (9%) than complete ones (21%). Ticker reports the start of the returned window as `coverageStart`.

**Panel construction:**
- **Event facts:** for backfilled concerts, show date, tier and country come from `sample.csv`; there's no platform event record.
- **Signals:** Ticker performer IDs aren't platform IDs, so signals can't be joined. Backfilled rows use market features only.
- **Weekday:** taken from the local show date.
- **Lags:** lagged features use the nearest reading within 2 days, and the target the nearest within 1 day. The series have gaps; exact-date matching dropped 75% of development rows.
- **Empty end rows** (0 listings) are dropped.

**Stickiness:** the zero-change share is 20% in the connector history vs 33% in the platform's backfill (D-006).

Results: `outputs/2026-11-22/modelling/03_models/RESULTS_FULL_HISTORY.md`.
Loick review: required
