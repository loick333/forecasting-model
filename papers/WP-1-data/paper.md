# WP-1: What the Bas-Canada data can and cannot tell us, and how prices behave

**Bas-Canada Research Unit, Working Paper 1** · Version 0.4 (draft) · 2026-11-30
**Principal investigator:** Loick · **Prepared by:** lead researcher (Claude Code)
**Parts:**
- **Part A** (Stage 1): the data. Referee reports v0.1 and v0.2, answered.
- **Part B** (Stage 2): stylized facts and a first look at the signals, on the exploration half of the artists.
**Data:** snapshot 2026-11-29 · **Code:** branches `research/002-data-pull` and `research/003-signal-identification`
**Reruns:**
- Part A: `research\002-data-pull\qc.py 2026-11-29`;
- Part B: `research\003-signal-identification\explore.py 2026-11-29`.

Every number comes from `qc_facts.json` (Part A) or `explore_facts.json` (Part B).

---

## Memo 2 to the PI (Stage 2)

**To:** Loick · **From:** lead researcher · **Re:** first look at what moves prices. Some clear patterns, nothing proven yet

**Bottom line.** On half the artists, prices follow a clear path toward the show, completed sales happen well below the asking prices, and a few signals lean consistently with next week's price move. Spotify listener growth is the most promising. None of this is proven yet. These are first looks, and the formal tests (Stage 3) use all the artists, with corrections for having looked at many signals.

**What I found, in order of importance**
1. **Prices drift down into the show.** Compared with 30 days before the show, the median ask is:

   | Days before the show | Median ask vs 30 days out |
   |---|---|
   | 60 to 90 | about 4% to 6% higher |
   | 30 to 14 | flat |
   | 7 | 1.5% lower |
   | 3 | 4.7% lower |
   | 1 | 8.6% lower |
   | Show day | **12% lower** |

   Based on 424 shows (Figure 1). That's the "lifecycle" every model has to beat.
2. **Sales happen at about two thirds of the median ask.** A completed sale clears at **0.67 times** the median asking price, and at 1.4 times the cheapest listing. That holds at every distance from the show. The median ask overstates what a seller actually gets by about a third. The cheapest listing is a better guide to real prices.
3. **Prices are jumpiest far from the show and in the last days** (Figure 2). A typical daily move is 5% to 7% between two months and two weeks out, about 12% more than six months out, and 21% in the last three days.
4. **The signals that lean with next week's price move** (Figure 3), after removing the usual lifecycle path:
   - **Spotify listener growth (S02):** artists gaining listeners see prices rise more. This holds at 1 day, 1 week and 2 weeks, and in 8 of 10 weeks at 1 week. Its information is strongest about a week after the listener data is dated. The November 22 run found the same thing, but on the same artists, so only future data can confirm it.
   - **Last week's price move (S18):** prices that just rose tend to fall back the following week ("mean reversion"). It also matches November 22.
   - **The gap between the cheapest and the median ask (S19):** when it's wide, the median tends to fall afterwards. This is new. One plausible reading: expensive listings that don't sell get cut or withdrawn.
   - **Wikipedia views and Google searches:** weaker positive leans.
   - **Little or nothing:** follower growth, weekend shows, US vs Canada, sales volume, competing shows in the same city, time to sell, and venue size.
5. **The strongest pattern is a "driver", not a forecast.** When the number of listings grows during a week, the median ask falls in that same week. That was true in every one of the 19 weeks. It isn't tradable as it stands, because you only see it once the week is over. And part of it may be mechanical: new listings change which tickets make up the median.
6. **Your friend's seat idea, on completed sales near the show:**
   - **Rows 1 to 5** sell for about **3% more** than that day's typical sale for the same show;
   - **rows 21 and beyond** sell for about **3% less**;
   - **General admission** sells for about the same.

   Real, but modest, and only measured close to the show.

**How much to trust this.** I computed 78 statistics. Of the 54 that can be scored for strength, 14 look strong, against about 3 expected by pure luck. So there's real structure here, but any single one could still be luck. Two things limit what this can show: everything rests on about 10 to 19 weeks, and only on the exploration half of the artists.

**Decisions I need from you.** None at this stage. The next checkpoint you sign is G3, after Stage 3's formal tests.

**What happens next.** Stage 3 tests each registered signal formally:
- the original signals on all 256 artists, with a correction for testing many at once;
- the three signals added after the data arrived (local listeners, time to sell, price cuts) only on the half of the artists we haven't looked at.

If your friend's 212-concert history arrives first, I'll add it before Stage 3.

---

## How the ticket market works (primer)

- **Marketplaces** are websites where tickets are bought and sold:
  - **Retail**, where fans buy: Vivid Seats (vividseats.com), StubHub, SeatGeek, Gametime and Ticketmaster resale.
  - **Wholesale**, broker to broker: **AQ (Automatiq)**. That's where the owner buys. He then resells on retail sites.
- **Ticker** (findticker.com) is a **data vendor**. It sells no tickets; it watches the marketplaces and sells their price data. The owner's platform buys from Ticker.
- **Listing:** one seller's offer, e.g. "2 tickets, Section 104, Row F, $180 each".
- **Ask:** the price on a listing (what the seller wants).
- **Sale:** a listing that sold, at the price actually paid.
- **Section and row:** where the seat is. Sections are areas of the venue (Floor 1, Section 333); rows are lines within a section.
- **Our price** is the **median ask**: for one show at one moment, line up every Vivid Seats listing from cheapest to dearest and take the middle one. It isn't any one ticket's price. Because it's a middle value, **it moves when the mix of listings changes**, even if no seller changes their price. If the cheap tickets sell first, the median rises (a "composition effect").
- **Two Ticker products report the median ask:**
  - the **daily series**: one value per show per day; we don't yet know at what time of day;
  - the **intraday snapshot**: a reading at a known time.

  They round differently, so we never compare a price from one with a price from the other.
- **Fees and break-even:** the seller pays a 6.8% fee on the sale price, plus loan interest. A ticket must rise about **7.3%** above cost just to break even.

---

# Part A. The data (Stage 1)

## Memo 1 to the PI (Stage 1)

**To:** Loick · **From:** lead researcher · **Re:** Stage 1 done. The data is clean, but the price target comes from two tables and the history is short, which rules out testing 1-month forecasts for now

**Bottom line.** The pull is clean, consistent and free of personal data, and an independent referee checked it twice. Four things shape everything after this:
1. **The daily Vivid price lives in two tables that measure it differently.** They have to be spliced carefully and never mixed within one price change.
2. **The market has only been observed densely for about three months** (September to November 2026).
3. **That's too short to test a 1-month forecast honestly.** The 1-week horizon can be tested; the 1-month one can't, yet.
4. **The new section-level and wholesale tables** open questions that were closed a week ago, but they are four days old.

**What I found, in order of importance**

1. **Two price tables, two measurements.**
   - **Coverage:** from Nov 18, the end-of-day series covers 18 to 335 shows a day, while the intraday snapshots cover 1,393 to 1,459. 529 shows are priced only in snapshots.
   - **Agreement:** where both exist for the same show-day (3,081 cases), they agree exactly 55% of the time. 90% of differences are under 4%, but 1% exceed about 21%.
   - **The snapshots are much stickier.** At the same distance from the show (4 to 7 days out), the snapshot median is unchanged from the day before 36% of the time, against 15% for the series. 80% of snapshot medians are round dollars, against 55% in the series.
   - **Rule:** keep the series when it exists, else the snapshot; tag every row with its source; never compute a price change across a switch between the two; report results by source. This also explains the November 22 run's 6% "live" stickiness: it matches live *series* rows (14% here, close to the show).
2. **Deep in shows, shallow in time.**
   - **Scale:** 2,028 shows from 256 artists have a daily price.
   - **Concentration:** 90% of show-days fall in September to November 2026. Of the scoreable 1-week forecasts, 91.5% sit in just **15 weeks**, and 85% of 1-month forecasts in 11 weeks.
   - **Verdict:** by the brief's literal rule (at least 150 shows, targets spanning a seasonal cycle), both horizons are "estimable", because a thin tail of shows stretches back to October 2025. In substance they are **thin**, and that holds whether "dense" means 50, 100 or 150 forecasts a week.
   - **Canada:** very thin (167 shows; 119 with a scoreable 1-week target).
3. **The 1-month forecast can't be tested out of sample yet.** A fair test only trains on outcomes already known at the time of the forecast (the embargo). Under that rule, only **11 dense weeks can test a 1-week forecast, and only 3 can test a 1-month forecast.** So the 1-month forecast track is exploratory until the history lengthens. The 1-month *driver* questions ("what moved with prices over a month") are unaffected.
4. **The 212-concert history from November 22 is not in the database, and it's the best fix available.**
   - **Where it is:** that run's own folder, not the platform's tables. No show dated before Nov 17 has a stored series.
   - **What it would add:** those concerts average about 147 days of history each over 56 weeks, so roughly 80 are alive in a typical week. Added to today's sparse tail, that's around 100 scoreable 1-week forecasts in a typical week of the past year. That's back-of-envelope arithmetic on the prior run's counts: plausible, not certain.
5. **The long history now grows by itself.**
   - Shortly before a show, the platform archives its full price history. This started with shows dated Nov 23: 137 of the 163 shows dated Nov 23 to 29 carry a long history, against none of the 198 shows dated Nov 17 to 22.
   - **Caveat:** the archive rewrites rows, so stored values are what was retrieved late in the show's life, not what was first seen.
6. **The new tables are real but only days old.**

   | Data | Since | Scale | Unlocks |
   |---|---|---|---|
   | Section-level asks | Nov 26 | 1,601 shows, about 20 sections each, no row | Pricing seats like real estate (Model A0), and the owner's GA and seat hunches |
   | AQ wholesale listings | Nov 26 | 153,063 listings with section, row and seller notes; 162,914 price changes in four days | The AQ entry test; price-cut pressure (S27) |
   | Completed sales by section | Oct 8 | | Seat pricing on trades, not asks |
   | StubHub sales | Nov 6 | | |
   | Ticketmaster status history | Nov 12 | | Status-change hypothesis (H8) |

   **Units:** AQ listing tables are in **cents**. The AQ prices in the snapshot and section tables are already in **dollars**.
7. **Venue size is the weakest link for the owner's top hunch.** 55% of priced shows have no known venue capacity: 583 of the 819 venues involved have none on file. "Small venues do better" (H6) can only be tested on 45% of the sample until capacity is filled in.
8. **Audience signals cover most artists, but the history is short for most.**
   - **Soundcharts:** Spotify for 201 of 256 artists, but only 70 have a full year of history.
   - **Wikipedia:** 182 artists, 119 with a year.
   - **Google Trends:** stopped on Nov 15. It's kept with a missingness flag rather than dropped.

**Decisions I need from you**

| # | Decision | My recommendation |
|---|---|---|
| 1 | **Sign off gate G0:** the signal register (expected signs, base measures) and the materiality threshold (a one-standard-deviation move shifts the expected weekly price change by at least 0.5 points). S25 to S27 are held to the stricter data-found standard | Approve |
| 2 | **Review D-027 and D-028:** the two-source price target; "estimable on the literal rule, effectively thin"; and the 1-month forecast track as exploratory only | Accept all three |
| 3 | **Ask your friend for the 212-concert history folder** (`data/ticker_history/` in his lab) | Yes, first priority |
| 4 | **Ask him to fill venue capacity** for the 583 venues without it | Yes |
| 5 | **Ask him to keep the section-level and AQ collectors running**, and whether the drop in the end-of-day series after Nov 17 is intended (Q-007) | Yes |

**What happens next.** Once G0 is signed, Stage 2 runs on the exploration half (132 artists, 1,145 shows), and its stylized facts go into the next version. The **driver track** ("what moves with prices") will be better powered than the **forecast track** ("what predicts them"), and the 1-month forecast track will be reported as exploratory.

---

## Non-technical summary (for the team)

- **The question.** Before testing what moves resale ticket prices, what does the data contain, and is it good enough?
- **The answer.** We have daily prices for about 2,000 shows from 256 artists, plus audience numbers for most of those artists. The data is clean and contains no personal information. Two cautions:
  - the daily price is recorded in two places that round differently, so we keep track of which one each price came from;
  - for most shows we only have the last three months. That's enough to describe how prices behave and to check what moves *with* them, but not to prove that something *predicts* the price a month ahead.
- **What it means for buying and selling.** Nothing yet: this stage tests nothing. It tells us which hunches we can test now (lifecycle, supply, audience momentum, weekend shows) and which need more data first (venue size for half the shows; seat quality and AQ prices, which are only days old).
- **How sure we are.** Very sure about the data facts. Every number comes from one consistent copy of the database and is recomputed with one command, and an independent reviewer checked them twice.
- **What's next.** A year of history from the November 22 run, plus venue capacities, would make the next stages much stronger. Then comes the first look at what moves prices, on half the artists, with the other half kept aside to check it.

---

## Abstract

We describe the data available to study changes in resale prices of concert tickets in the market universe that Recherche Bas-Canada tracks. It is a consistent snapshot of 25 tables (3.17 million rows) taken on 2026-11-29. The daily Vivid Seats price panel splices an end-of-day series with intraday snapshots: 2,028 events by 256 headliners, 98,803 event-days. The two sources measure the median differently. Snapshots are unchanged from one day to the next far more often at equal days to show, and are mostly round-dollar values. So price changes are never computed across sources, and results are reported by source. The panel is wide in events but short in time: 90% of event-days fall in September to November 2026, and 91.5% of scoreable one-week forecasts fall in 15 weeks. Both horizons are estimable under the programme's literal feasibility rule but effectively thin. Under the embargo, only 3 dense weeks can test a one-month forecast, so that horizon's forecast track is exploratory for now. Section-level asks, listing-level wholesale data and section-level sales make seat-level analysis and a wholesale-entry test possible, from late November 2026 for asks and listings. We document coverage, defects and handling rules. We also assess 27 candidate signals and record the exploration/confirmation split by artist.

## 1. Introduction

The programme asks which data signals are statistically relevant to explain changes in resale ticket prices with explainable models (`RESEARCH_PROGRAMME.md`). Any answer is bounded by the data. This paper fixes those bounds before any relationship is examined: what is measured, over which period, for which events and artists, and with what known defects. It also reports the exploration/confirmation split that separates finding signals from confirming them.

Three results constrain everything after this:
- **The price target is a spliced series** whose two sources differ in measurement.
- **The panel is large in the cross-section and short in time.**
- **The one-month horizon can't yet support a fair out-of-sample forecast test.**

So the evidence will speak more clearly about contemporaneous drivers than about forecastability until the history lengthens.

## 2. Related literature

Resale ticket markets are a standard setting for perishable goods. Courty (2003) sets out the economics of ticket resale: underpriced primary sales, broker arbitrage and the timing of demand. Leslie and Sorensen (2014) estimate the welfare effects of resale and show that brokers' rent-seeking absorbs part of the surplus. Sweeting (2012) studies sellers on a secondary market for Major League Baseball tickets and finds prices fall as the event approaches, consistent with a declining option value of waiting to sell. That is the lifecycle this programme controls for (S01). Seat heterogeneity is handled with hedonic methods (Rosen 1974), with the composition-bias problem familiar from house-price indices (Eurostat 2013). This paper only establishes which of these lenses the data can support.

## 3. Data

**Extraction.**
- A read-only connection to the company's PostgreSQL database through a Cloudflare Access tunnel (constitution 8.2).
- One read-only repeatable-read transaction, so every table reflects one moment: 2026-11-29 18:02 UTC (13:02 Toronto).
- 25 tables, 3,170,433 rows, pulled in 1.6 minutes. Each table was streamed through a server-side cursor in 50,000-row chunks, not chunked by date, which is a departure logged in D-028.
- **Verification:**
  - every row count was checked against the server;
  - the manifest holds the full SHA-256 of every data and SQL file. The data hashes were filled in after the pull, verified against the 16-character prefixes recorded at pull time;
  - `scripts/verify_snapshot.py` re-verifies them all (25 of 25 match).
- **Personal data:**
  - email addresses and phone numbers in free-text note columns were removed on the server before transfer (2 notes affected);
  - a scan of every text column of every table finds no email-like strings;
  - the owner's own trading tables were not pulled. Three owner-related flags and ids do sit inside pulled tables: `section_universe.indy_event_id` and `from_inventory`, and `aq_listings.my_listing`. None is personal data.
- Column types and fill rates are in `docs/DATA_DICTIONARY.md`.

| Area | Tables | Scale | Period |
|---|---|---|---|
| Events and venues | events, venues, performers, event_performers, id_mapping | 39,229 events; 3,630 venues | shows from Jan 2026 to Nov 2027 |
| Daily resale prices, end of day | ticker_series_daily (6 marketplaces; Vivid is the target) | 83,328 Vivid event-days | Oct 2025 to Nov 2026; dense from Sep 2026; thin after Nov 17 |
| Daily resale prices, intraday | ticker_snapshots (Vivid and other marketplaces; AQ event level, in dollars) | 19,230 reads; 2,028 events | Nov 17 to Nov 29, 2026 |
| Completed sales | ticker_sales | 45,386 | Vivid from Oct 9, StubHub from Nov 6, 2026 |
| Section level | section_snapshots (dollars), section_sales_daily | 279,870; 25,014 | asks from Nov 26; sales from Oct 8, 2026 |
| Wholesale (AQ, in cents) | aq_listings, aq_listing_daily, aq_listing_changes | 153,063 listings; 421,996 listing-days; 257,068 changes | Nov 26 to Nov 29, 2026 |
| Audience and attention | signals, signal_momentum, performer_tiers | 1,508,900 | Soundcharts back to 2016 for some artists; Trends Aug 20 to Nov 15, 2026 |
| Venue calendar | venue_cal_venues, venue_cal_events, venue_cal_spotted | 1 spotted added date | |

**Price basis.** The target is the Vivid Seats **median asking price before fees**, per event and day (constitution 11). All-in prices are a robustness check and are never mixed with before-fee prices. All-in is never below before-fee in the data, as expected. These are **asks, not trades**; trades come from `ticker_sales`.

## 4. Coverage and quality

### 4.1 The price panel and its two sources
- **Construction** (`src/panel.py`, D-027 and D-028): for each (event, day), the end-of-day series row is used if it exists, else the last snapshot read of that day (by Toronto fetch date), taken as a whole row.
- **Snapshot dating:** 16% of retained snapshot rows carry a Vivid as-of time on the previous day, so a snapshot row's day can lag the market by a day.
- **Scale:**
  - 98,803 event-days for 2,028 events: 83,328 from the series and 15,475 from snapshots;
  - 529 events are priced only in snapshots;
  - from Nov 18, the series covers 18 to 335 events a day, and snapshots cover 1,393 to 1,459.
- **Agreement where both exist** (3,081 event-days):
  - they are exactly equal 55% of the time;
  - the absolute log difference is 0 at the median, 0.04 at the 90th percentile and 0.19 (about 21%) at the 99th.
- **Measurement difference.** 80% of snapshot medians are whole dollars, against 55% in the series. Comparing live rows with the same source on consecutive days, the share of zero daily changes is:

  | Days to show | Series | Snapshot |
  |---|---|---|
  | 0 to 3 | 10% (1,164) | 44% (61) |
  | 4 to 7 | 15% (656) | 36% (537) |
  | 8 to 14 | 27% (340) | 46% (1,870) |
  | 15 to 30 | (none) | 48% (3,259) |
  | 31 to 60 | (none) | 49% (1,474) |
  | over 60 | (none) | 54% to 57% (6,504) |

  Counts of daily changes are in brackets. In the backfill, series rows have a zero-change share of 36%. The snapshot series is stickier at every comparable horizon, consistent with rounding or a different listing set.
- **Rules:**
  - never compute a change across a source switch (1,179 of 96,739 daily changes are excluded);
  - report results by source;
  - collection mode: "live" from 2026-11-18, the first full day after the Nov 17 backfill.
- **Other checks:** no duplicate event-days; 3.5% of consecutive observations skip at least one day.

### 4.2 Depth of the history
- **Calendar:** 90% of event-days fall in September to November 2026.
- **Series length per event:** median 59 days (10th percentile 5, 90th percentile 73, maximum 399). For most events the ceiling is the 60-day backfill. The low tail is snapshot-only events, which have at most 13 days.
- **First price:** a median 87 days before the show (quartiles 64 and 147). 956 events (47%) have a first price more than 90 days out.
- **Shows played:** 334 events had started by the snapshot time.
- **Pre-show archive:**
  - 9,404 rows dated before September 2026 come from 126 shows dated Nov 23 to 30, fetched Nov 23 to 29;
  - the archive starts with shows dated Nov 23: 137 of the 163 shows dated Nov 23 to 29 have a history longer than the 60-day backfill, against 0 of the 198 shows dated Nov 17 to 22;
  - the archive rewrites rows: 19,871 of the 19,872 stored rows of the 126 archived shows were fetched on or after Nov 23, so those values were retrieved late, not first seen.
- **The 212-concert connector history** of the prior run is not in the database: no show dated before Nov 17 has a stored series (Q-003).

### 4.3 Horizon feasibility (brief 3.3), two readings
- **Origins** are each Monday an event has a price.
- **Scoreable** means a price exists within one day of origin + *h* from the **same source** (D-027). That excludes 1,018 one-week and 850 one-month pairs that would cross a source switch.
- **Embargo-testable** dense weeks are dense origin weeks that have at least 4 earlier dense weeks whose targets were realized by that origin.

| Horizon | Country | Events | Origin pairs | Weeks spanned by realized targets | Weeks with ≥ 100 pairs | Share of pairs in those weeks | Embargo-testable dense weeks | Literal rule | Effective |
|---|---|---|---|---|---|---|---|---|---|
| 1 week | All | 1,703 | 11,936 | 54 | 15 | 91.5% | 11 | estimable | thin |
| 1 week | US | 1,584 | 11,191 | 54 | 15 | 91.6% | 11 | estimable | thin |
| 1 week | CA | 119 | 745 | 54 | 0 | 0% | 0 | thin (< 150 events) | very thin |
| 1 month | All | 1,147 | 6,721 | 56 | 11 | 84.9% | **3** | estimable | thin; **forecast track not testable** |
| 1 month | US | 1,076 | 6,324 | 56 | 11 | 85.1% | 3 | estimable | thin; not testable |
| 1 month | CA | 71 | 397 | 56 | 0 | 0% | 0 | thin | very thin |

**Reading the table.**
- The literal rule asks for at least 150 events with realized targets spanning a seasonal cycle. The US passes it, because a few long-lived events stretch back to October 2025. But almost all the evidence sits in the 11 to 15 dense weeks of autumn 2026, so for inference the seasonal span is nominal.
- **The threshold of 100 pairs a week is a programme choice** (D-027): roughly what a weekly cross-section needs to estimate a handful of coefficients with useful precision. The verdict doesn't depend on it. The number of weeks with at least 50 / 100 / 150 pairs is 26 / 15 / 10 at 1 week and 22 / 11 / 6 at 1 month.
- **With 3 embargo-testable weeks, the 1-month forecast track can't be judged out of sample in the development window** (D-028). Its results will be labelled exploratory. The 1-month driver track doesn't need an out-of-sample forecast and is unaffected.

### 4.4 Section-level and wholesale data
- **Section-level asks** (`section_snapshots`):
  - 12 read slots from Nov 26 to Nov 29;
  - 1,601 events, from Vivid (172,193 rows) and AQ B2B (107,677);
  - a median of 20 sections per event read;
  - the row field exists but is empty on every row, so the section is the finest seat unit for asks;
  - prices are in dollars (median section median: Vivid $155.50, AQ B2B $180.25).
- **AQ listings:**
  - `aq_listings` holds 153,063 listings; `aq_listing_daily` holds 421,996 listing-days for 126,536 listings on 1,532 events;
  - section and row on every listing; seller notes on 96%; 0.03% are the owner's own listings;
  - `aq_listing_changes` logs 257,068 changes in four days: 162,937 "changed" (162,914 of them price changes, 68 quantity changes), 48,581 removed, 45,366 new and 184 back.
- **Units:**
  - in cents: `aq_listings` (`price`, `retail_price`, `face_value`), `aq_listing_daily` (`price`, `retail_price`) and `aq_listing_changes` (`price`, `retail_price`, `prev_price`). On 4,933 event-days, the cheapest `aq_listing_daily` price divided by Ticker's AQ get-in has a median of 100.0;
  - in dollars: `ticker_snapshots.aq_get_in` (median $82.21) and `section_snapshots` AQ B2B rows.
- `section_map` (cross-source section mapping) is empty.

### 4.5 Completed sales
- **Volume:** 45,386 sales on 910 events (Vivid 26,821 from Oct 9; StubHub 18,565 from Nov 6).
- **Fields:** section on 97.8% and row on 93.9%. Listing time on 51.8%, which gives the time to sell: median 36 hours, quartiles 7 and 134.
- **Timing:** sales sit close to the show, a median of 18 days before it (90th percentile 40). Trade evidence is concentrated in the last six weeks of an event's life, not at the owner's buying point (median 154 days out, prior run).

### 4.6 Audience and attention signals
Coverage of the 256 priced headliners:

| Signal | Artists covered | With ≥ 1 year of history | Period |
|---|---|---|---|
| Spotify monthly listeners | 201 | 70 | 2019 to Nov 2026 |
| Spotify followers | 201 | 69 | 2016 to Nov 2026 |
| YouTube subscribers / views | 192 | 68 | 2019 / 2021 to Nov 2026 |
| Instagram followers | 190 | 66 | 2019 to Nov 2026 |
| TikTok followers / likes | 174 | 64 | 2021 to Nov 2026 |
| Wikipedia page views | 182 | 119 | 2015 to Nov 2026 |
| Spotify listeners by city (556 cities, 16 distinct dates) | 200 | 0 | Oct 12 to Nov 24, 2026 |
| Google Trends | 141 | 0 | Aug 20 to Nov 15, 2026 (paused) |

Event-level series start on 2026-11-12: Ticketmaster status (on 2,025 priced events) and face-value range (on 43 priced events). Signals carry the date a value refers to, not when it was collected, so the headline rule stays a **7-day lag** (prior-run D-007). The city-level Spotify series was last read on Nov 24. Whether it's still being collected is an open question (Q-007).

### 4.7 Venues and tiers
- **Capacity on file:** only 11% of venues have one (378 from Wikidata, 20 entered by hand).
- **Priced events by tier:**

  | Tier | Events |
  |---|---|
  | Unknown | 1,114 (55%) |
  | Medium | 620 |
  | Small | 213 |
  | Large | 81 |

- **Missing capacity:** 583 of the 819 venues with priced events lack it.
- **Long tail:** the 50 capacity-less venues with the most priced events hold only 330 of the 1,114 unknown-tier events, so a few manual fills won't do. "Unknown" stays its own tier and is never imputed.

### 4.8 Data traps and handling rules (D-026, revised by D-027 and D-028)
| Issue | Evidence | Rule |
|---|---|---|
| Two price sources, measured differently | Section 4.1 | Splice with a source tag; never difference across sources; report by source |
| Stale event status | 6,781 started events still "onsale" | Past or future comes from `event_date` in venue local time, never from `status` |
| Duplicate events | 524 groups (1,066 rows) share artist, venue and start time. 439 groups contain an add-on name. 120 contain a priced event, and 8 have more than one priced event | Keep every priced event. Exclude add-on products (package, hotel, VIP, parking, upgrade, suite, reservation, "day pass", "N-day ticket", "N-day pass", add-on) from the main sample, with a robustness check that includes them. This flags 8 priced events: a 2-day pass, 6 suite reservations and a 3-day ticket |
| Units | Section 4.4 | Divide by 100 only for the AQ listing-table price columns listed there |
| Archive rewrites | Section 4.2 | Stored values aren't first-seen values. Collection mode is date-based |
| Face value mostly missing | Ticketmaster range on 24.5% of all events but 2.1% of priced events | S12 is thin; never imputed |
| `events.currency` is the face-value currency | Null on 76% | Use the venue's country and the currency of the price series |
| Asks vs trades | | Exits are judged on trades where possible (`ticker_sales`) |

## 5. Sample design
The split was drawn before any price relationship was computed (`research/SAMPLE_SPLIT.md`). The unit is the headliner, stratified by modal venue tier × country. It was drawn in two append-only steps:
- **Draw 1** (seed 20261129, commit `02bddfc`) assigned the 205 performers priced in the end-of-day series.
- **Draw 2** (seed 20261130, commit `02a25d7`) assigned the 51 performers priced only in snapshots.

**Totals:** exploration (X) 132 artists and 1,145 events; confirmation (K) 124 artists and 883 events. The split balances artists within strata, not events.

**Verification:** `split.py --check` redraws both from their seeds without writing: both reproduce, and no priced performer is unassigned.

**Cutoff C = 2026-11-29.** All forecast origins after it form the locked holdout HO-001.

**What was computed before the split.** Before draw 1 was committed, only three things touched the data: the structure preview of D-025, a count of email-like and phone-like strings in AQ notes, and a check of the `sellers` column's type. `qc.py` was written and first run after that commit.

**What `qc.py` computes.**
- Log changes of the median, only for the zero-change share.
- A unit check between two AQ prices.
- Counts of scoreable origins, with no changes computed.
- Descriptive distributions of time to sell and days to sale, with no outcome.

No relationship between a signal and a price is computed.

## 6. What the data can support now
Of the 24 registered signals, 7 are available, 13 partial and 4 unavailable or parked (`research/SIGNAL_REGISTER.md`). Three further signals, proposed after the data arrived (S25 to S27: local Spotify listeners, time to sell, price-cut intensity), are submitted at G0 under the stricter data-found standard.

**Testable now, on the whole sample:**
- the lifecycle (S01);
- supply (S06);
- momentum (S18);
- the get-in spread (S19);
- weekend shows (S10);
- country (S13), though Canada is thin;
- city-month competition (S23).

**Testable on a subset:**
- audience signals (S02 to S04): about 180 to 200 artists, but a year of history for only about 70 (119 for Wikipedia);
- venue tier (S09): 45% of the sample;
- Google Trends (S05): Aug 20 to Nov 15 only;
- completed-sales volume (S20) and time to sell (S26): the last six weeks before shows.

**Growing week by week:**
- seat quality and GA (S14, S15);
- the AQ discount (S21);
- price cuts (S27);
- status changes (S11);
- face value (S12).

**Parked:**
- added dates (S08);
- hit songs (S16);
- collaborations (S17);
- seller concentration (S22).

On every track, the 1-month forecast results are exploratory (section 4.3).

## 7. Limitations
- **About three months of dense history.** The seasonal span is nominal, and every result shares the market conditions of autumn 2026.
- **No honest out-of-sample test of a 1-month forecast** in the development window.
- **The target is spliced from two sources** that measure the median differently. Snapshot days can lag Vivid's as-of time by a day (16% of rows).
- **Archived histories are retrieved late**, not first seen.
- **The target is an ask, not a trade.**
- **Coverage is selected.** The sample is the events Ticker tracks for the platform's universe, which leans toward better-covered (bigger) shows.
- **Signal revisions can't be ruled out**, because signals have no collection timestamp.
- **The section-level and AQ tables are four days old.**

## 8. Next steps
1. **G0 sign-off and review of D-027 and D-028** (memo, decisions 1 and 2).
2. **Requests to the owner** (decisions 3 to 5; Q-003 to Q-005 and Q-007).
3. **Next snapshot:** add the readable `ticker_backfill_log` and `ticker_archive_log` tables, which record each row's collection route.
4. **Stage 2 on X:**
   - stylized facts by source (lifecycle, volatility by days to show, ask-to-trade gap);
   - univariate relationships per available signal;
   - decay profiles;
   - signal redundancy (PCA as a diagnostic only).

# Part B. Stylized facts and a first look at the signals (Stage 2, exploration set)

## B1. Design
- **Sample:** the exploration set X. 132 artists and 1,138 priced events, with add-on products excluded (D-028). The confirmation set K was not loaded (asserted in code).
- **Target:** the same-source log change of the Vivid median ask before fees, at 1 day (every day), and at 1 week and 2 weeks (Monday origins), using `src/targets.py`. That gives 50,435, 6,494 and 5,002 origin-target pairs.
- **Lifecycle adjustment:** each change has the X mean subtracted for its horizon × days-to-show bucket × venue tier.
- **Signals:** the registered base measures (D-032) from `src/signals.py`. Audience and attention signals are lagged 7 days.
- **Statistics:** the mean weekly cross-sectional rank correlation with the adjusted change (the information coefficient, IC), its t-ratio across weeks, the share of positive weeks, and the top-minus-bottom quintile spread.

Stage 2 tests nothing. All 78 statistics are logged as exploration trials (`research/TRIALS.md`).

## B2. The lifecycle
Using the daily series (424 events with a price about 30 days out), the median ask relative to 30 days before the show is:

| Days before the show | 90 | 60 | 45 | 30 | 14 | 7 | 3 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|---|
| Median ask vs day 30 | +4.3% | +4.1% | +1.8% | 0 | 0 | −1.5% | −4.7% | −8.6% | −12.0% |

That's consistent with a declining option value of waiting to sell (Sweeting 2012). The curve is exactly flat from about 43 to 19 days because more than half of the events show no change at all over that stretch, the stickiness of the backfilled series (Part A, 4.1), so the plateau shouldn't be read as stable prices. By tier on show day: small −13.7%, medium −11.7%, unknown −12.3%, large +5.2%. The large-venue figure rests on few events and isn't interpreted.

![Figure 1. Lifecycle](figures/lifecycle.png)

## B3. Volatility
The standard deviation of daily same-source changes in the daily series (`volatility.csv`):

| Days before the show | Daily std. dev. |
|---|---|
| 0 to 3 | 0.21 |
| 4 to 7 | 0.13 |
| 8 to 90 | 0.05 to 0.07 |
| 181 and over | 0.12 |

The snapshot source is unchanged from one day to the next in 38% to 54% of cases (Part A, 4.1).

![Figure 2. Volatility](figures/volatility.png)

## B4. Asks vs trades
On 1,630 event-days (235 events) with at least 3 completed Vivid sales, the median sale price is **0.67 times** the median ask and **1.41 times** the cheapest ask. The ratio to the median stays between 0.64 and 0.68 across days-to-show buckets. The median ask is therefore a biased level for exit prices, while its changes remain informative. Economic tests in Stage 5 must scale exits accordingly (as in prior-run D-011).

## B5. Signals: exploration statistics
Mean weekly IC with the lifecycle-adjusted change. The t-ratio is in brackets. Only cells with at least 5 weeks are shown; blank cells have fewer weeks or no data.

| Signal (base measure) | 1 day | 1 week | 2 weeks | Reading |
|---|---|---|---|---|
| S02 Spotify listener growth, 4 weeks, lag 7 | +0.040 (2.4) | **+0.090 (3.2)** | **+0.109 (2.9)** | Listener growth leans with later rises. Prior-run signal |
| S04 Wikipedia views, 4-week growth | +0.041 (2.2) | +0.070 (1.8) | +0.072 (1.7) | Weak positive |
| S05 Google searches, 4-week change | −0.008 (−0.5) | +0.027 (0.9) | +0.053 (2.7) | 7 weeks only at 2 weeks |
| S18 Last week's price move | −0.021 (−1.3) | **−0.090 (−3.0)** | −0.048 (−1.3) | Mean reversion. Prior-run signal |
| S19 Log of median over cheapest ask | −0.031 (−2.5) | −0.059 (−2.0) | **−0.099 (−3.3)** | A wide spread precedes a falling median |
| S03 Follower growth index | +0.019 (1.1) | +0.005 (0.1) | −0.044 (−0.8) | None |
| S06 Listings change, last week | −0.021 (−1.7) | −0.000 (−0.0) | −0.039 (−1.2) | None as a forecast |
| S07, S10, S13, S20, S23, S26 | between −0.04 and +0.05 | | | No consistent lean |

On the driver track (signal change over the same window): the listings change dS06 has an IC of −0.13 (t −9.3), −0.22 (t −8.3) and −0.23 (t −6.5), negative in every week at 1 day and 1 week. Follower growth dS03 is +0.08 (t 2.2) at 1 week.

![Figure 3. Signal IC at one week](figures/signal_ic_1w.png)

**Decay.** The IC of S02 at h = 7, by signal lag:

| Lag (days) | 0 | 1 | 7 | 14 | 28 |
|---|---|---|---|---|---|
| IC | 0.072 | 0.080 | 0.090 | 0.074 | 0.049 |

The information isn't exhausted within a week. Wikipedia's 1-week growth peaks at lag 7 (0.044) and is gone by lag 14.

**Redundancy.** Among pairs with at least 30 shared rows, only one has a rank correlation of 0.5 or more: S19 and S21 (−0.82). That's partly mechanical, since both use the Vivid median, and S21 isn't estimable yet anyway. A PCA on the six audience growth series puts 32% of the variance in the first component, which loads on Spotify followers and YouTube subscribers. So the audience signals are not near-duplicates.

**Venue tier.** The mean days-to-show-adjusted change differs by tier by less than 1 point at every horizon.

**Not yet estimable:**
- S11 (status changes) and S21 (AQ discount): fewer than 3 usable weeks;
- S25: needs a city mapping;
- S27: 4 days of data.

**Multiple looks.** Of the 54 statistics with a t-ratio, 14 reach |t| ≥ 2, against about 3 expected by chance. Individual results could still be chance. Stage 3 tests each one formally with the programme's corrections (Benjamini-Hochberg for pre-specified signals; |t| ≥ 3 and replication for data-found ones).

## B6. Seat quality on completed sales (near-show trades)
- **Sample:** 13,127 X sales on 187 events, on event-days with at least 5 sales. 57% have a purely numeric row.
- **Rows:** relative to the median sale of the same event and day:

  | Rows | Price vs the day's median sale |
  |---|---|
  | 1 to 5 | +3.1% |
  | 6 to 20 | 0 |
  | 21 and beyond | −2.8% |

- **General admission:** +0.7% vs reserved.

The location premium exists but is modest, and it's measured only in the last weeks before shows (Part A, 4.5). Section-level asks and AQ listings (from Nov 26) will extend it to earlier in a show's life.

## B7. What goes to Stage 3
All registered signals with enough data go to Stage 3 under their locked base measures (G2, D-033). No new data-found candidate is added. Two points carry over:
- the listings driver (dS06) may be partly mechanical through the composition of the median, so Stage 3 also tests it on the cheapest ask;
- S02 and S18 are prior-run signals, so their confirmation can only come from time-based data.

## References
- Benjamini, Y. and Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society B*, 57(1), 289-300.
- Courty, P. (2003). Some economics of ticket resale. *Journal of Economic Perspectives*, 17(2), 85-97.
- Eurostat (2013). *Handbook on Residential Property Prices Indices (RPPIs)*. Publications Office of the European Union.
- Leslie, P. and Sorensen, A. (2014). Resale and rent-seeking: an application to ticket markets. *Review of Economic Studies*, 81(1), 266-300.
- Rosen, S. (1974). Hedonic prices and implicit markets: product differentiation in pure competition. *Journal of Political Economy*, 82(1), 34-55.
- Sweeting, A. (2012). Dynamic pricing behavior in perishable goods markets: evidence from secondary markets for Major League Baseball tickets. *Journal of Political Economy*, 120(6), 1133-1172.

## Appendices
**A. Decisions:**
- D-023 and D-024: data access;
- D-025: the pre-split preview;
- D-026: Stage 1 handling rules;
- D-027: the two-source panel, split draw 2, the feasibility readings;
- D-028: same-source feasibility, embargo-testable weeks, add-on rule, units, logged departures.

**B. Trials:** none. No tests or models were run in Stage 1.

**C. Reproducibility:**
- **Pull:** `.venv\Scripts\python -m src.pull 2026-11-29`. Snapshots are immutable, so a rerun needs a new date.
- **Verify the snapshot and regenerate the data dictionary:** `.venv\Scripts\python -m scripts.verify_snapshot 2026-11-29`. It rewrites the manifest's hash column and the data dictionary each run; both are idempotent.
- **Verify the split without writing:** `.venv\Scripts\python research\002-data-pull\split.py 2026-11-29 --check`.
- **Checks:** `.venv\Scripts\python research\002-data-pull\qc.py 2026-11-29`.
- **Code:** Python 3.10.6, versions pinned in `requirements.txt`.
