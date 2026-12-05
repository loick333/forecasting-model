## Appendix C. Table inventory

All 25 tables of the snapshot of 2026-11-29 (`docs/DATA_DICTIONARY.md` lists every column with its type and fill rate; `docs/snapshots/2026-11-29.md` gives each file's SHA-256 hash).

| Table | What it holds | Rows | Used in this report |
|---|---|---|---|
| `aq_listing_changes` | Every observed AQ listing change (new, changed, removed, back); prices IN CENTS. | 257,068 | yes |
| `aq_listing_daily` | Daily state of each AQ listing: price and retail price IN CENTS, quantity. | 421,996 | yes |
| `aq_listings` | AQ wholesale listings with section, row, seller notes (emails redacted) and price IN CENTS. | 153,063 | yes |
| `aq_tracked` | Which events are tracked on AQ (wholesale). | 1,874 | no |
| `event_performers` | Every artist on an event's bill, with billing position. | 47,537 | yes |
| `events` | Ticketmaster events: date, venue, headliner, status, on-sale window, face-value range (sparse). | 39,229 | yes |
| `favorite_artists` | The owner's Favorites list. | 2 | no |
| `id_mapping` | How entities are matched across sources. | 60,376 | yes |
| `monitor_overrides` | Manual additions to or removals from monitoring. | 10 | no |
| `performer_tiers` | The platform's monitoring tier per artist (watchlist, pool, unmatched). | 244 | yes |
| `performers` | Artists, with Spotify id. | 10,952 | yes |
| `section_map` | Cross-source section mapping (empty in 2026-11-29). | 0 | no |
| `section_sales_daily` | Completed sales aggregated by event, day and section, from 2026-10-08. | 25,014 | yes |
| `section_snapshots` | Section-level asking prices per event and read slot (Vivid and AQ B2B, in dollars), from 2026-11-26. | 279,870 | yes |
| `section_universe` | Events in scope for section-level collection. | 1,632 | no |
| `signal_momentum` | Platform-computed 1/7/28-day changes of signals (not point-in-time verified; recompute from signals). | 8,919 | no |
| `signals` | Long-format audience and attention series per artist (Soundcharts, Wikipedia, Google Trends) and per event (Ticketmaster status and face value from 2026-11-12). No collection timestamp. | 1,508,900 | yes |
| `ticker_sales` | Completed resale sales (Vivid from 2026-10-09, StubHub from 2026-11-06) with section, row, price and listing time. | 45,386 | yes |
| `ticker_series_daily` | End-of-day resale price distribution per event, day and marketplace (vs = Vivid Seats, the target). Holds the backfill and the pre-show archive. | 281,648 | yes |
| `ticker_snapshots` | Intraday reads of each event's resale prices across marketplaces, plus AQ event-level prices (in dollars), from 2026-11-17. | 19,230 | yes |
| `ticker_tracked` | Which events Ticker tracks, and how they were matched. | 2,373 | yes |
| `venue_cal_events` | Every listing seen at watched venues. | 1,469 | no |
| `venue_cal_spotted` | Spotted possible added dates, with strength label. | 1 | no |
| `venue_cal_venues` | Venues watched by the venue calendar. | 10 | no |
| `venues` | Venues: city, country, capacity (11% filled), metro area. | 3,630 | yes |
