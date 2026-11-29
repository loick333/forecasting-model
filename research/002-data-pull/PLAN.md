# PLAN: 002-data-pull

**Stage:** 1 (data pull and quality control) · **Lead:** Claude Code (main session) · **Branch:** `research/002-data-pull` · **Committed before results:** this file's first commit

## Question
What data do we actually have, how good is it, and which signals in the register can it measure?

## Hypotheses tested
None. Stage 1 tests nothing about prices. It measures coverage and quality only, and it draws the exploration / confirmation split (`RESEARCH_PROGRAMME.md`, section 3).

## Target, horizon, sample, data
- **Source:** the read-only connection (constitution 8.2), snapshot dated 2026-11-29.
- **Tables:**
  - market: `events`, `venues`, `performers`, `event_performers`, `id_mapping`, `ticker_tracked`, `ticker_series_daily`, `ticker_snapshots`, `ticker_sales`;
  - section level: `section_snapshots`, `section_sales_daily`, `section_map`, `section_universe`;
  - wholesale: `aq_tracked`, `aq_listings`, `aq_listing_daily`, `aq_listing_changes`;
  - signals: `signals`, `signal_momentum`, `performer_tiers`, `favorite_artists`, `monitor_overrides`;
  - venue calendar: `venue_cal_venues`, `venue_cal_events`, `venue_cal_spotted`.
- **Not pulled:** the owner's book (`indy_*`, `sync_*`), operations tables, Trends task tables. The problem statement is about market prices. The owner's book is for the backlog (risk), so pulling it now would add personal-data risk for no research gain.

## Benchmark and deciding metric
None. The gate (G1) is automated:
- every table pulled with a manifest (row count, columns, SHA-256);
- the SQL files are committed;
- every register signal is marked available, partial or unavailable.

## What counts as yes / no / can't tell
- **Yes:** snapshot complete, checks run, split drawn and committed.
- **No:** a core table (events, ticker_series_daily, signals) fails to pull or has unusable keys.
- **Can't tell:** a check needs information not in the data. It's listed as an open question.

## Specifications planned
None (no models).

## Steps
```
1. Generate SQL from the granted columns (jsonb cast to text; parent tables only, no partitions) -> verify: one SELECT per table, explicit columns, no SELECT * | autonomy: unattended
2. Pull each table to Parquet through a server-side cursor -> verify: rows written = SELECT count(*) on the server; manifest hashes recorded | unattended
3. Quality checks: date ranges, rows per month, keys, duplicates, collection mode (backfill vs live), join rates, time zones, currency, the units of the AQ price -> verify: the script reruns and gives identical output | unattended
4. Signal availability: mark every register signal available / partial / unavailable, with coverage -> verify: every S01 to S24 has a status | unattended
5. Sample split: performers with priced events, stratified by venue tier x country, 50/50, seed 20261129; events with no performer split by event -> verify: committed before any Stage 2 code exists; rerun gives the same split | unattended
6. Write WP-1 v0.1 (data part), with a memo for the PI on top -> verify: referee report | supervised
```

## Assumptions
- **Cutoff C = 2026-11-29**, the snapshot date. The holdout HO-001 is every forecast origin after it. If this is wrong, the holdout boundary moves; that's harmless now, because nothing has been scored.
- **Venue tier comes from the capacity in `venues`.** If capacity is missing, the tier is "unknown" (prior-run D-008).
- **An artist's stratum is the modal tier and country of their events.** If an artist spans tiers, the split is still random within the modal stratum, so it stays balanced on average.
