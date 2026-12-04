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
