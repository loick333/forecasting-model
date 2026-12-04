## Appendix B. What the tables look like

Each figure shows a few real rows and the main columns of one table from the snapshot of 2026-11-29 (`scripts/table_pictures.py` draws them). Where possible the rows follow one show (event 9877) and its artist, so the tables can be read together.
- **Not shown:** free-text notes, listing and seller identifiers, URLs and the owner's own-listing flag.
- **Time stamps** are in UTC.

**B1. Shows.** One row per show, from Ticketmaster. `event_date` is in UTC, with the venue's time zone alongside. `status` is Ticketmaster's and can be stale, so whether a show is past or future comes from its date.

{{FIGURE figures/tables/events.png | Figure B1. events}}

**B2. Venues.** One row per venue. `capacity` is known for only 11% of venues (Section 1.H).

{{FIGURE figures/tables/venues.png | Figure B2. venues}}

**B3. Artists.** One row per artist. `category` is the genre used in Section 3.D.

{{FIGURE figures/tables/performers.png | Figure B3. performers}}

**B4. Tracked artists.** The platform's watch list, with Spotify monthly listeners as of the snapshot (used for the artist-size groups).

{{FIGURE figures/tables/performer_tiers.png | Figure B4. performer_tiers}}

**B5. The daily price series (Ticker).**
- **One row per show, marketplace (`source`; vs = Vivid Seats) and day.**
- **Prices:** `floor` is the cheapest ask, `median` the research target, `p25` and `p75` the quartiles, all before fees; the all-in versions sit in other columns.
- **`fetched_at`** shows when the row was collected: often well after `day`, because of the backfill.

{{FIGURE figures/tables/ticker_series_daily.png | Figure B5. ticker_series_daily}}

**B6. The intraday snapshot (Ticker).**
- **One row per show per read.**
- **Prefixes name the marketplace:** vs Vivid Seats, sh StubHub, sg SeatGeek, plus columns for Gametime, Ticketmaster resale, Go Tickets and AQ (`aq_get_in`, in dollars).
- **59 columns** in all.

{{FIGURE figures/tables/ticker_snapshots.png | Figure B6. ticker_snapshots}}

**B7. Completed sales (Ticker).**
- **One row per sale:** marketplace (vs or sh), sale time, section, row, quantity, price before fees and all-in.
- **`listed_at`,** when known, gives the time to sell.

{{FIGURE figures/tables/ticker_sales.png | Figure B7. ticker_sales}}

**B8. Asks by section.** The cheapest, median and highest ask per section per read, from 2026-11-26. The row is always empty.

{{FIGURE figures/tables/section_snapshots.png | Figure B8. section_snapshots}}

**B9. Audience and attention signals.**
- **One row per measurement:** source (soundcharts, wikipedia, google_trends), the artist (`entity_id`), the metric, the date it refers to (`ts`) and the value.
- **`dimension`** holds a country or city where relevant.

{{FIGURE figures/tables/signals.png | Figure B9. signals}}

**B10. AQ wholesale listings.** One row per listing on the broker marketplace: section, row, quantity, price and "retail price" in **cents**, and when it was first seen and removed.

{{FIGURE figures/tables/aq_listings.png | Figure B10. aq_listings}}

**B11. AQ listing changes.** One row per observed change: `kind` is new, changed, removed or back. Prices in cents, with the previous price and quantity.

{{FIGURE figures/tables/aq_listing_changes.png | Figure B11. aq_listing_changes}}

**B12. Identifier links.** How the platform's ids are matched to Ticketmaster, Ticker, Wikipedia and Soundcharts ids, with the method and a confidence score.

{{FIGURE figures/tables/id_mapping.png | Figure B12. id_mapping}}

**B13. The research price panel** (built, not pulled; `src/panel.py`). One row per show and day:
- **`origin`** says which Ticker product the price came from (series or snapshot);
- **`mode`** says backfill or live.

Price changes are never computed across a change of `origin`.

{{FIGURE figures/tables/price_panel.png | Figure B13. The daily price panel}}

**Other tables.** The remaining non-empty tables, for completeness. `section_map`, the cross-source section mapping, is empty.

**B14. Artists on each show.** One row per artist on a show's bill, with billing position.

{{FIGURE figures/tables/event_performers.png | Figure B14. event_performers}}

**B15. Completed sales by section and day.** Sales summarized by show, marketplace, section and day, from 2026-10-08.

{{FIGURE figures/tables/section_sales_daily.png | Figure B15. section_sales_daily}}

**B16. AQ listings, daily state.** The daily state of each AQ listing, prices in cents (listing identifiers not shown).

{{FIGURE figures/tables/aq_listing_daily.png | Figure B16. aq_listing_daily}}

**B17. Shows tracked on AQ.** Which shows are matched to AQ and collected.

{{FIGURE figures/tables/aq_tracked.png | Figure B17. aq_tracked}}

**B18. Shows tracked on Ticker.** Which shows are matched to Ticker and collected (from 2026-11-17).

{{FIGURE figures/tables/ticker_tracked.png | Figure B18. ticker_tracked}}

**B19. Shows whose section-level asks are collected.** The universe for the section tables (owner flags not shown).

{{FIGURE figures/tables/section_universe.png | Figure B19. section_universe}}

**B20. Audience momentum.** One-, 7- and 28-day changes of each audience signal, computed by the platform.

{{FIGURE figures/tables/signal_momentum.png | Figure B20. signal_momentum}}

**B21. Watched artists.** The owner's favourite artists.

{{FIGURE figures/tables/favorite_artists.png | Figure B21. favorite_artists}}

**B22. Watch-list overrides.** Manual additions or removals from the watch list.

{{FIGURE figures/tables/monitor_overrides.png | Figure B22. monitor_overrides}}

**B23. Watched venues.** Buildings covered by the venue calendar.

{{FIGURE figures/tables/venue_cal_venues.png | Figure B23. venue_cal_venues}}

**B24. Venue calendar listings.** Every listing at a watched building (URLs and seller fields not shown).

{{FIGURE figures/tables/venue_cal_events.png | Figure B24. venue_cal_events}}

**B25. Spotted added dates.** Added dates seen before they are announced (links not shown). One row only so far.

{{FIGURE figures/tables/venue_cal_spotted.png | Figure B25. venue_cal_spotted}}
