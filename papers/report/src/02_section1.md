---

# Section 1. The data (Stage 1)

**Abstract.** This section describes where the data comes from, how it was extracted, what each table holds, and how the daily price studied in the rest of the report is built.
- **The snapshot:** a consistent copy of 25 tables (3.17 million rows), taken on 2026-11-29 from the owner's research database.
- **The price panel:** 2,028 shows by 256 headlining artists, 98,803 show-days. It comes from two products of the data vendor Ticker that measure the median ask differently, so they are spliced with a source tag and never mixed within a price change.
- **Wide but short:** 90% of show-days fall between September and November 2026, and most of that history was backfilled on 2026-11-17 rather than collected day by day.
- **Newer tables:** section-level asks, wholesale listings and completed sales open seat-level questions, but most of them are only days old.

The section ends with the random split of artists, the data traps and their handling rules, and what each candidate signal can be tested on.

## 1.A Data sources

The owner's platform calls about ten outside services on a schedule and stores the answers in one PostgreSQL database. Five of them feed this research.

**1. Ticker (findticker.com): the resale market.**
- **What it is:** a data vendor. It sells no tickets; it watches the resale marketplaces and sells their data through a paid API (300,000 units per 30 days on the owner's plan).
- **What we use** (Appendix B, Figures B5 to B9):
  - **The daily series** (`ticker_series_daily`): one row per show, marketplace and day, with the cheapest ask, the median, the quartiles, the all-in versions of each (fees included), and the number of listings and tickets. It reaches **at most 60 days back** from the day it is fetched. That's why a single fetch on 2026-11-17 (the backfill) produced most of the history.
  - **The intraday snapshot** (`ticker_snapshots`): a reading of many marketplaces at once (Vivid Seats, StubHub, SeatGeek, Gametime, Ticketmaster resale, Go Tickets and AQ), each with its own as-of time. Collected daily from 2026-11-17.
  - **Completed sales** (`ticker_sales`): each sale with its marketplace, time, section, row, quantity, price and, where known, the time it was listed. Vivid Seats from 2026-10-08, StubHub from 2026-11-06.
  - **Section-level asks** (`section_snapshots`): the cheapest, median and highest ask per section, from 2026-11-26. The row field is always empty.
  - **The pre-show archive:** about two days before each show, the platform stores its full price history. It started with shows dated 2026-11-23.
- **The marketplace we model** is Vivid Seats (vividseats.com), one of the largest US and Canadian retail resale sites. All prices are in the show's own currency (US or Canadian dollars) and never converted.

**2. AQ (Automatiq): the wholesale market.**
- **What it is:** a broker-to-broker marketplace, where the owner buys.
- **What we use:** the platform reads AQ's listings and stores:
  - each listing's section, row, quantity, price and "retail price" (`aq_listings`);
  - its daily state (`aq_listing_daily`);
  - every observed change: new, repriced, removed or back (`aq_listing_changes`).
- **Period:** from 2026-11-26.
- **Units:** prices in these three tables are in **cents**. AQ prices that come through Ticker are in dollars.
- **Not pulled:** the owner's own orders and inventory (his point-of-sale system).

**3. Ticketmaster Discovery API (developer.ticketmaster.com): the event calendar.**
- **What it is:** Ticketmaster's public API, the source of the event list for Canada and the United States.
- **What we use:** each show's name, date and time, venue, status (on sale, off sale, rescheduled, cancelled, postponed), published price range, on-sale and presale dates, and the artists on the bill (`events`, `venues`, `performers`, `event_performers`).
- **Period:** the status history is recorded from 2026-11-12.

**4. Soundcharts (soundcharts.com): artists' audiences.**
- **What it is:** a music-industry data vendor (paid; 10,000 queries a month).
- **What we use:** for each artist:
  - Spotify monthly listeners;
  - Spotify, Instagram, YouTube and TikTok followers;
  - Spotify listeners by city, for 556 cities.
- **Refresh:** each artist every 3 to 7 days.
- **Format:** values are stored in `signals`, one row per measurement, dated by the day they refer to, not the day they were collected.

**5. Wikimedia, Wikidata and Google Trends: attention and venue size.**
- **Wikimedia's page-view API:** daily human views of each artist's English Wikipedia article.
- **Wikidata:** venue seat capacities.
- **Google Trends,** bought task by task through DataForSEO: the relative search interest in each artist, nationally and by metro area. It is an index from 0 to 100 within each query's window, so only its shape and percentage changes can be compared. The data in the snapshot runs from 2026-08-20 to 2026-11-15; collection was paused on 2026-11-18.

**Links between sources.** The `id_mapping` table links the platform's own ids to Ticketmaster, Ticker, Wikipedia and Soundcharts ids, with the matching method and a confidence score (Figure B12).

## 1.B The database and the snapshot

**Access.** A read-only database role (`research_loick_ro`), reached through a Cloudflare Access tunnel. Grants are column by column, so the owner's private tables and columns are not readable.

**The pull** (`src/pull.py`; manifest `docs/snapshots/2026-11-29.md`):
- one read-only transaction at repeatable-read isolation, so every table reflects the same moment: **2026-11-29 18:02 UTC** (13:02 Toronto);
- 25 tables, **3,170,433 rows**, in 1.6 minutes, streamed in chunks of 50,000 rows;
- every row count checked against the server.

**Integrity:** the manifest records the full SHA-256 hash of every data file and every SQL query. `scripts/verify_snapshot.py` re-checks them (25 of 25 match) and regenerates the data dictionary (`docs/DATA_DICTIONARY.md`).

**Personal data:**
- email addresses and phone numbers in free-text listing notes were removed on the server before transfer (2 notes affected);
- a scan of every text column finds no email-like strings;
- the owner's trading tables were not pulled.
- Three owner-related flags do sit inside pulled tables (`section_universe.indy_event_id`, `from_inventory`, and `aq_listings.my_listing`); none is personal data, and none is used in this report.

## 1.C The tables

The research uses the following tables. Appendix B shows a few real rows of each, and Appendix C lists all 25 with their sizes.

{{TABLE papers/WP-1-data/paper.md | | Area | Tables | Scale | Period |}}

**Price basis.** The target is the Vivid Seats **median asking price before fees** (constitution 11). All-in prices (fees included) are kept for robustness only and never mixed with before-fee prices; all-in is never below before-fee in the data. These are **asks, not trades**. Trades come from `ticker_sales`.

## 1.D Building the daily price panel

The daily Vivid Seats price is recorded in two Ticker products, and they don't agree perfectly.

**Construction** (`src/panel.py`, D-027 and D-028). For each show and day:
- keep the daily-series row if one exists;
- otherwise keep the **last** snapshot read of that day (Toronto date), taken as a whole row, so that the median and quartiles come from the same read;
- tag every row with its source (`origin` = series or snapshot) and its collection mode (backfill before 2026-11-18, live from then on).

Figure B13 shows a few panel rows.

**Scale:**
- 98,803 show-days for 2,028 shows: 83,328 from the series and 15,475 from snapshots;
- 529 shows are priced only in snapshots;
- from 2026-11-18, the series covers 18 to 335 shows a day, while snapshots cover 1,393 to 1,459. The series shrank after the backfill, for reasons not yet explained (Q-007).

**Agreement where both exist** (3,081 show-days):
- the two are exactly equal 55% of the time;
- the absolute log difference is 0 at the median, 0.04 at the 90th percentile and 0.19 (about 21%) at the 99th.

**They measure differently:**
- 80% of snapshot medians are whole dollars, against 55% in the series;
- 16% of retained snapshot rows carry a Vivid as-of time on the previous day;
- the snapshot price is unchanged from one day to the next far more often:

{{TABLE papers/WP-1-data/paper.md | | Days to show | Series | Snapshot |}}

**Rules that follow:**
- never compute a price change across a switch between the two sources (1,179 of 96,739 daily changes are excluded);
- report results by source where it matters;
- no duplicate show-days exist;
- 3.5% of consecutive observations skip at least one day.

## 1.E Depth of the history

**Calendar:**
- 90% of show-days fall in September to November 2026;
- the median show has 59 days of series (10th percentile 5, 90th percentile 73, maximum 399). For most shows the ceiling is the 60-day backfill;
- the first price is a median 87 days before the show;
- 334 shows had already been played by the snapshot.

**When was it collected?** The backfilled history was fetched on or after 2026-11-17, a median of 19 days after the date it describes (31 days for the Vivid rows used here; Section 4.C). So "known on date t" in this report means *dated* on or before t, not necessarily *fetched* by t.

**The pre-show archive** began with shows dated 2026-11-23:
- 137 of the 163 shows dated 2026-11-23 to 2026-11-29 have a history longer than 60 days, against 0 of the 198 shows dated 2026-11-17 to 2026-11-22;
- the archive rewrites rows, so stored values were retrieved late in each show's life.

**The 212-concert history** that the earlier run used is not in the database (Q-003).

**Can each horizon be tested fairly?**
- **The definitions:**
  - a **forecast origin** is a Monday on which a show has a price;
  - an origin is **scoreable** if a same-source price exists within a day of the target date;
  - an **embargo-testable** week has at least 4 earlier dense weeks whose outcomes were known by then.
- **The thresholds:** "at least 100 pairs a week" is a programme choice; the verdict holds at 50 or 150.

{{TABLE papers/WP-1-data/paper.md | | Horizon | Country | Events |}}

- **One month:** with only 3 embargo-testable weeks, the forecast track can't be judged out of sample, which is why G0 dropped this horizon (D-029).
- **One week:** testable but thin.
- **Canada:** very thin at every horizon (167 shows).

## 1.F Seat-level, wholesale and sales data

**Section-level asks** (`section_snapshots`, Figure B8):
- 12 read slots from 2026-11-26 to 2026-11-29, on 1,601 shows, from Vivid Seats (172,193 rows) and AQ (107,677);
- a median of 20 sections per show read;
- the row field exists but is empty, so the section is the finest seat unit for asks;
- median section median: Vivid $155.50, AQ $180.25.

**AQ wholesale** (Figures B10 and B11):
- **Listings:** `aq_listings` holds 153,063 listings, with section and row on every one and seller notes on 96%; 0.03% are the owner's own.
- **Daily state:** `aq_listing_daily` holds 421,996 listing-days on 1,532 shows.
- **Changes in four days:** `aq_listing_changes` logs 257,068 of them: 162,914 price changes, 68 quantity changes, 48,581 removals, 45,366 new listings and 184 returns.
- **Unit check:** the cheapest daily AQ price divided by Ticker's AQ get-in has a median of 100.0, confirming that the listing tables are in cents.

**Completed sales** (`ticker_sales`, Figure B7):
- 45,386 sales on 910 shows (Vivid 26,821, StubHub 18,565);
- section on 97.8% and row on 93.9%;
- listing time on 51.8%, which gives the time to sell: median 36 hours, quartiles 7 and 134;
- sales sit close to the show, a median of 18 days before it (90th percentile 40). So trade evidence covers the last six weeks of a show's life, not the owner's typical buying point (a median of 154 days before the show, from the earlier run).

## 1.G Audience and attention data

Coverage of the 256 priced headliners (`signals`, Figure B9):

{{TABLE papers/WP-1-data/paper.md | | Signal | Artists covered | With ≥ 1 year of history | Period |}}

**Dating:** signals carry the date a value refers to, not when it was collected. So every audience and attention signal is lagged **7 days** before use (the earlier run's rule, D-007).

**Event-level series** start on 2026-11-12: Ticketmaster status (on 2,025 priced shows) and face-value range (on 43).

## 1.H Venues and size tiers

**Venue size** comes from Wikidata or manual entry. Only 11% of venues have a capacity on file (378 from Wikidata, 20 by hand). Each priced show gets a **tier**:
- small (under 5,000 seats);
- medium (5,000 to 20,000);
- large (over 20,000);
- unknown.

| Tier | Priced shows |
|---|---|
| Unknown | 1,114 (55%) |
| Medium | 620 |
| Small | 213 |
| Large | 81 |

**Missing capacity:**
- 583 of the 819 venues with priced shows lack a capacity;
- the 50 such venues with the most shows hold only 330 of the 1,114 unknown-tier shows, so a few manual fills won't solve it (Q-004);
- "unknown" stays its own tier and is never imputed.

## 1.I Data traps and handling rules

{{TABLE papers/WP-1-data/paper.md | | Issue | Evidence | Rule |}}

**Added at Stage 4 (D-049):** a show's completed-sales signal exists only from its first recorded sale. The earlier rule used whether the show *ever* had a sale, which looked ahead (Section 4.D).

## 1.J The sample split

**The draw** (`research/SAMPLE_SPLIT.md`) was made before any price relationship was computed. The unit is the headlining artist, stratified by the artist's most common venue tier × country, in two append-only steps:
- **draw 1** (seed 20261129) assigned the 205 performers priced in the daily series;
- **draw 2** (seed 20261130) assigned the 51 priced only in snapshots.

**Totals:**
- exploration (X): 132 artists and 1,145 shows;
- confirmation (K): 124 artists and 883 shows.

`split.py --check` reproduces both draws from their seeds.

**What had been looked at before the split:** a structure preview of the tables, a scan of listing notes for personal data, and a column type check. No relationship between a signal and a price was computed.

**Cutoff:** C = 2026-11-29. Every forecast origin after it belongs to the holdout HO-001.

## 1.K What the data can support, and its limits

**Availability at G1** (Appendix D has the full register):
- **Available on the whole sample:** the lifecycle (S01), supply (S06), weekend shows (S10), country (S13; Canada thin), last week's price move (S18), the cheapest-to-median gap (S19), competing shows (S23).
- **On a subset:**
  - audience signals (S02 to S04): about 180 to 200 artists, a year of history for about 70;
  - venue tier (S09): 45% of shows;
  - Google Trends (S05): 2026-08-20 to 2026-11-15;
  - completed-sales signals (S20, S26): the last six weeks before shows.
- **Growing week by week:** seat quality and GA (S14, S15), the AQ discount (S21), price cuts (S27), status changes (S11), face value (S12).
- **Parked for lack of data:** added dates (S08), hit songs (S16), collaborations (S17), seller concentration (S22).

**Limits that run through the whole report:**
1. **About three months of dense history.** Every result reflects the market of autumn 2026.
2. **Most history was backfilled**, so it is point in time only on observation dates.
3. **The target is an ask, not a trade,** spliced from two sources that measure it differently.
4. **Coverage is selected:** the shows Ticker tracks for the platform lean toward bigger, better-covered events.
5. **Signals carry no collection time stamp,** so later revisions can't be ruled out.
