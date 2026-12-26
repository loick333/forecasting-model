# 011 Section price filter, longer: about 20 entry days and holds of 1 to 4 weeks (plan, written before any data or result)

Date: 2026-12-26. Asked by Loick: run the section-level price filter with the forecast over a longer horizon. This extends 008 amendment 3 (E-1205 to E-1207, 2 entry days, 1-week hold), which is the only test so far. Trials E-1219 to E-1222. frozen-v1, rule-v1 and paper-v2 are not changed. Entry days after 2026-11-29 are holdout HO-001, watched (D-064/065); logged in `docs/HOLDOUT_LEDGER.md`. Descriptive and confirmatory for the filter rules; not the G6 verdict.

## Data (to be pulled after this plan is committed)

1. **Company snapshot 2026-12-26** (`python -m src.pull 2026-12-26`, tunnel open, Loick logged in; `scripts.verify_snapshot` must report 0 failures). Gives `section_snapshots` from 2026-11-26: AQ wholesale cheapest ask per section per day.
2. **DataIQ daily pull 2026-12-26** under D-067 (at most 1,200 calls, one runner, read-only, 3.1 s between calls). **Deviation from the usual priority order, stated now:** first every DataIQ show that has an AQ section ask on any day from 2026-11-26 and a link (`agree`, `tm_only`, `aq_only`), busiest first; then the usual `scripts.daily_ids 2026-12-26` list. Sales come with their section, so this gives section sales through 2026-12-26.
3. Sales used: all DataIQ pulls (`src.live.pulls()`), deduplicated by sale id. A show enters the test only if its sales arrived complete in the latest pull that covered it (last page shorter than the page limit), as in 008 amendment 3.

## Method (same as 008 amendment 3 unless said)

- **Entry day t:** every day from 2026-11-27 such that the exit week ends before the last full day of sales. **Ask:** the section's cheapest AQ ask on day t - 1 (latest snapshot that day), USD only.
- **Section market price M:** mean log sale price of that section over [t - 7, t), sales inserted before t, at least 3 sales. Sections are matched by normalized label (uppercase letters and digits only), as before.
- **Forecast:** frozen-v1 1-week prediction for the show at t, from `python -m scripts.score_daily <t> data/derived/011/score/<t> --live --snap data/raw/2026-12-26`. FV = M x exp(pred). There is no multi-week model, so the 1-week prediction is used at every hold length (stated, not tuned).
- **Hold h = 1, 2, 3, 4 weeks.** Exit price: the section's mean sale price in the last week of the hold, [t + 7(h - 1), t + 7h), at least 3 sales. The show must be on or after t + 7h. Net = (exit x (1 - 6.8%) - ask x (1 + 1% x 7h/30)) / ask.
- **Rules:** G1: ask < FV x (1 - 6.8%) / (1 + financing). G0: ask < M x (1 - 6.8%) / (1 + financing) (no model). ALL: every section ask.
- **Two ways of counting:** (a) section-days: every qualifying day is a trade (as in 008); (b) **first entry only:** one trade per section per hold length, on the first day the rule says buy (closer to a real book, no double counting).
- The three forward-test artists are excluded.

## Trials and pass rules (fixed now; primary = h = 1 week, first entry only)

- **E-1219, G1 pays:** median net > 0.
- **E-1220, the model adds:** G1 mean > G0 mean and show-bootstrap win share >= 0.90 (2,000 draws, seed 20261226).
- **E-1221, the filter beats buying everything:** G0 mean > ALL mean, win share >= 0.90.
- **E-1222, hold length:** the same three numbers at h = 2, 3, 4 weeks, descriptive. h = 4 has only about 2 entry days; reported, not read.
- Also reported: by entry week; the 2 entry days of 008 vs the new ones; the share of trades on shows flagged "unusual inputs"; section label match rate.

## Known limits, stated now

- All entry days are in the holiday season.
- Entry days overlap (a section can qualify on many days in a row), so section-day counts overstate the evidence; the first-entry count is the primary.
- Outcomes are provisional: about 10% of sales reach DataIQ more than 18 days late.

Output: `research/011-section-filter/outputs/section_filter_facts.json`, `REPORT.md`; rows in `data/derived/011/` (local).
