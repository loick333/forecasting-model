# WP-1: What the Bas-Canada data can and cannot tell us

**Bas-Canada Research Unit, Working Paper 1** · Version 0.2 (draft, Stage 1 part only; revised after referee report v0.1) · 2026-11-29
**Principal investigator:** Loick · **Prepared by:** lead researcher (Claude Code) · **Referee reports:** `referee-v0.1.md` (major revision), and the response in `response-v0.1.md`
**Data:** snapshot 2026-11-29 (manifest `docs/snapshots/2026-11-29.md`) · **Code:** branch `research/002-data-pull` · **Rerun:** `.venv\Scripts\python research\002-data-pull\qc.py 2026-11-29`. Every number in this paper is in `research/002-data-pull/outputs/2026-11-29/qc_facts.json`.

> **Scope.** This version covers Stage 1 only: what data exists, how good it is, and which signals it can measure. It contains **no** findings about what moves prices. The stylized facts (lifecycle curve, volatility, ask-to-trade gap) come in v0.3, after Stage 2, computed on the exploration set only.

---

## Memo to the PI

**To:** Loick · **From:** lead researcher · **Re:** Stage 1 done, with a correction to the draft you may have seen: the price target is built from two tables, and the history is still short

**Bottom line.** The pull is clean, consistent and free of personal data. Three things shape everything that follows:
1. **The daily Vivid price lives in two tables.** Since Nov 18, the end-of-day series covers only a few hundred shows a day, and the rest are in intraday snapshots. The two measure the median differently, so they have to be spliced carefully and never mixed within a single price change.
2. **The market has only been observed densely for about three months** (September to November 2026).
3. **The new section-level and wholesale tables** open questions that were closed a week ago, but they're four days old.

The referee caught the first point in my v0.1 draft. Fixing it raised the sample from 1,499 to **2,028 shows and from 205 to 256 artists**.

**What I found, in order of importance**

1. **Two price tables, two measurements.**
   - **Coverage:** from Nov 18, `ticker_series_daily` holds 18 to 335 shows a day, while `ticker_snapshots` holds 1,393 to 1,464. 529 shows are priced only in snapshots.
   - **They disagree:** where both exist for the same show-day (3,081 cases), they agree exactly 55% of the time. 90% of differences are under 4%, but 1% exceed 19%.
   - **The snapshots are much stickier.** At the same distance from the show (3 to 7 days out), the snapshot median is unchanged from the day before 36% of the time, against 15% for the series. 80% of snapshot medians are round dollars, against 55% in the series.
   - **Rule (D-027):** keep the series when it exists, else the snapshot; tag every row with its source; never compute a price change across a switch between the two; report results by source. This also resolves the apparent contradiction with the November 22 run. Its 6% "live" stickiness matches live *series* rows (14% here, close to the show).
2. **Deep in shows, shallow in time.**
   - **Scale:** 2,028 shows from 256 artists have a daily price.
   - **Concentration:** 90% of show-days fall in September to November 2026. 92% of scoreable 1-week forecasts sit in just **15 weeks**, and 87% of 1-month forecasts in 11 weeks.
   - **Verdict:** by the brief's literal rule (at least 150 shows, targets spanning a seasonal cycle), both horizons are "estimable", because a thin tail of shows stretches back to October 2025. In substance they are **thin**: the evidence is one autumn's market. I report both readings, and every result will say which one it rests on.
   - **Canada:** very thin (167 shows; 119 with a scoreable 1-week target).
3. **The 212-concert history from November 22 is not in the database, and it's the best fix available.**
   - **Where it is:** that run's own folder, not the platform's tables. No show that played before Nov 17 has a stored series.
   - **What it would add:** each of those concerts carries up to about 233 days of history, spread over 56 weeks. At a rough estimate, that's about 120 concerts alive in a typical week. If so, most weeks of the past year would get to around 100 scoreable forecasts, which is what "effectively estimable" needs. I haven't verified this: it's back-of-envelope arithmetic on the prior run's counts.
4. **The long history now grows by itself.**
   - Shortly before a show, the platform archives its full price history.
   - This started with shows on Nov 23: 137 of the 163 shows that played Nov 23 to 29 carry a long history, against none of the 198 that played Nov 17 to 22.
5. **The new tables are real but only days old.**

   | Data | Since | Scale | Unlocks |
   |---|---|---|---|
   | Section-level asks | Nov 26 | 1,601 shows, about 20 sections each, no row | Pricing seats like real estate (Model A0), and the owner's GA and seat hunches |
   | AQ wholesale listings | Nov 26 | 153,063 listings with section, row and seller notes; 162,914 price changes in four days | The AQ entry test; price-cut pressure (S27) |
   | Completed sales by section | Oct 8 | | Seat pricing on trades, not asks |
   | StubHub sales | Nov 6 | | |
   | Ticketmaster status history | Nov 12 | | Status-change hypothesis (H8) |

   **Units:** AQ listing tables are in **cents**. The AQ prices in `ticker_snapshots` and `section_snapshots` are already in **dollars**.
6. **Venue size is still the weakest link for the owner's top hunch.** 55% of priced shows have no known venue capacity: 583 of the 819 venues involved have none on file. "Small venues do better" (H6) can only be tested on 45% of the sample until capacity is filled in.
7. **Audience signals cover most artists, with short history for most.**
   - **Soundcharts:** Spotify for 201 of 256 artists, but only 70 have a full year of history.
   - **Wikipedia:** 182 artists, 119 with a year.
   - **Google Trends:** stopped on Nov 15. It's kept with a missingness flag, as the brief says, rather than dropped.

**Decisions I need from you**

| # | Decision | My recommendation |
|---|---|---|
| 1 | **Sign off gate G0:** the signal register (expected signs, base measures) and the materiality threshold (a one-standard-deviation move shifts the expected weekly price change by at least 0.5 points). S25 to S27 are now held to the stricter data-found standard, since I proposed them after seeing the tables | Approve |
| 2 | **Review D-027:** the two-table price target, and the "estimable on the literal rule, effectively thin" reading | Accept both. They're the honest description of what we have |
| 3 | **Ask your friend for the 212-concert history folder** (`data/ticker_history/` in his lab) | Yes, first priority |
| 4 | **Ask him to fill venue capacity** for the 583 venues without it | Yes. It unlocks H6 for the whole sample |
| 5 | **Ask him to keep the section-level and AQ collectors running** | Yes |

**What happens next.** Once G0 is signed, Stage 2 runs on the exploration half (132 artists, 1,145 shows), and its stylized facts go into v0.3. With the current history, the **driver track** ("what moves with prices") will be better powered than the **forecast track** ("what predicts them"). If the 212-concert history arrives first, I'll fold it in before Stage 2.

---

## Non-technical summary (for the team)

- **The question.** Before testing what moves resale ticket prices, what does the data contain, and is it good enough?
- **The answer.** We have daily prices for about 2,000 shows from 256 artists, plus audience numbers for most of those artists. The data is clean and contains no personal information. Two cautions:
  - the daily price is recorded in two places that round differently, so we keep track of which one each price came from;
  - for most shows we only have the last three months, which is enough to describe how prices behave but thin for proving that something *predicts* a move.
- **What it means for buying and selling.** Nothing yet: this stage tests nothing. It tells us which hunches we can test now (lifecycle, supply, audience momentum, weekend shows) and which need more data first (venue size for half the shows; seat quality and AQ prices, which are only days old).
- **How sure we are.** Very sure about the data facts: every number comes from one consistent copy of the database, recomputed with one command, and an independent check found the problems this version fixes.
- **What's next.** A year of history from the November 22 run, plus venue capacities, would make the next stages much stronger. Then comes the first look at what moves prices, on half the artists, with the other half kept aside to check it.

---

## Abstract

We describe the data available to study resale price changes for concert tickets in Recherche Bas-Canada's market universe. It is a consistent snapshot of 25 tables (3.17 million rows) taken on 2026-11-29. The daily Vivid Seats price panel splices an end-of-day series with intraday snapshots, covering 2,028 events by 256 headliners and 98,803 event-days. The two sources measure the median differently: snapshots are unchanged day to day far more often at equal days to show, and are mostly round-dollar values. So price changes are never computed across sources, and results are reported by source. The panel is wide in events but short in time: 90% of event-days fall in September to November 2026, and 92% of scoreable one-week forecasts fall in 15 weeks. Both horizons are estimable under the programme's literal feasibility rule, but effectively thin. Section-level asks, listing-level wholesale data and section-level sales make seat-level analysis and a wholesale-entry test possible, from late November 2026 for asks and listings. We document coverage, defects and handling rules. We also assess 27 candidate signals and record the exploration/confirmation split by artist.

## 1. Introduction

The programme asks which data signals are statistically relevant to explain changes in resale ticket prices with explainable models (`RESEARCH_PROGRAMME.md`). Any answer is bounded by the data. This paper fixes those bounds before any relationship is examined: what is measured, over which period, for which events and artists, and with what known defects. It also reports the exploration/confirmation split that separates finding signals from confirming them.

Two results constrain everything after this. **The price target is a spliced series** whose two sources differ in measurement, so that difference must be carried through every analysis. **The panel is large in the cross-section and short in time**, so the evidence will speak more clearly about contemporaneous drivers than about forecastability until the history lengthens.

## 2. Related literature

Resale ticket markets are a standard setting for perishable goods. Courty (2003) sets out the economics of ticket resale: underpriced primary sales, broker arbitrage and the timing of demand. Leslie and Sorensen (2014) estimate the welfare effects of resale and show that brokers' rent-seeking absorbs part of the surplus. Sweeting (2012) studies sellers on a secondary market for Major League Baseball tickets and finds prices fall as the event approaches, consistent with a declining option value of waiting to sell. That is the lifecycle this programme controls for (S01). Seat heterogeneity is handled with hedonic methods (Rosen 1974), with the composition-bias problem familiar from house-price indices (Eurostat 2013). This paper only establishes which of these lenses the data can support.

## 3. Data

**Extraction.**
- A read-only connection to the company's PostgreSQL database through a Cloudflare Access tunnel (constitution 8.2).
- One read-only repeatable-read transaction, so every table reflects one moment: 2026-11-29 18:02 UTC (13:02 Toronto).
- 25 tables, 3,170,433 rows, pulled in 1.6 minutes.
- Every row count was checked against the server. The full SHA-256 of every file is in the manifest, and `scripts/verify_snapshot.py` re-verifies them (25 of 25 match).
- Email addresses and phone numbers in free-text notes were removed on the server before transfer (2 notes affected).
- The owner's own trading tables were not pulled, because the question is about market prices.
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
- **Construction** (`src/panel.py`, D-027): for each (event, day), the end-of-day series row is used if it exists, else the last snapshot read of that day.
- **Scale:**
  - 98,803 event-days for 2,028 events: 83,328 from the series and 15,475 from snapshots;
  - 529 events are priced only in snapshots.
- **Agreement where both exist** (3,081 event-days):
  - they are exactly equal 55% of the time;
  - the absolute log difference is 0 at the median, 0.04 at the 90th percentile and 0.19 at the 99th.
- **Measurement difference.** 80% of snapshot medians are whole dollars, against 55% in the series. Comparing live rows with the same source on consecutive days, the share of zero daily changes is:

  | Days to show | Series | Snapshot |
  |---|---|---|
  | 0 to 3 | 10% (1,166) | 44% (63) |
  | 4 to 7 | 15% (661) | 36% (553) |
  | 8 to 14 | 27% (350) | 46% (1,884) |
  | 15 to 30 | (none) | 48% (3,275) |
  | 31 to 60 | (none) | 49% (1,483) |
  | over 60 | (none) | 55% to 57% (6,528) |

  Counts of daily changes are in brackets. In the backfill, series rows have a zero-change share of 36%. The snapshot series is stickier at every comparable horizon, consistent with rounding or a different listing set.
- **Rules:**
  - never compute a change across a source switch (1,179 of 96,739 daily changes are excluded);
  - report results by source;
  - collection mode: "live" from 2026-11-18, the first full day after the Nov 17 backfill.
- **Other checks:** no duplicate event-days; 3.5% of consecutive observations skip at least one day.

### 4.2 Depth of the history
- **Calendar:** 90% of event-days fall in September to November 2026.
- **Series length per event:** median 59 days (10th percentile 5, 90th percentile 73). The low tail is snapshot-only events, which have at most 13 days.
- **First price:** a median 87 days before the show (quartiles 64 and 147). 956 events (47%) have a first price more than 90 days out.
- **Shows played:** 334 events had started by the snapshot time.
- **Pre-show archive:** 9,404 rows dated before September 2026 come from 126 shows that played Nov 23 to 30, fetched Nov 23 to 29. The archive starts with shows from Nov 23: 137 of the 163 shows of Nov 23 to 29 have a history longer than the 60-day backfill, against 0 of the 198 shows of Nov 17 to 22.
- **The 212-concert connector history** of the prior run is not in the database: no show that played before Nov 17 has a stored series (Q-003).

### 4.3 Horizon feasibility (brief 3.3), two readings
Weekly origins are each Monday an event has a price. An origin is scoreable if a price exists within one day of origin + *h*.

| Horizon | Country | Events | Origin pairs | Weeks spanned by realized targets | Weeks with ≥ 100 pairs | Share of pairs in those weeks | Literal rule | Effective |
|---|---|---|---|---|---|---|---|---|
| 1 week | All | 1,733 | 12,954 | 54 | 15 | 92% | estimable | thin |
| 1 week | US | 1,614 | 12,138 | 54 | 15 | 92% | estimable | thin |
| 1 week | CA | 119 | 816 | 54 | 0 | 0% | thin (< 150 events) | very thin |
| 1 month | All | 1,258 | 7,571 | 56 | 11 | 87% | estimable | thin |
| 1 month | US | 1,181 | 7,117 | 56 | 11 | 87% | estimable | thin |
| 1 month | CA | 77 | 454 | 56 | 0 | 0% | thin | very thin |

The literal rule asks for at least 150 events with realized targets spanning a seasonal cycle. The US passes it, because a few long-lived events stretch back to October 2025. But almost all the evidence sits in the 11 to 15 dense weeks of autumn 2026, so for inference the seasonal span is nominal. **The threshold of 100 pairs a week is a programme choice** (logged in D-027 for review): roughly the number needed for a weekly cross-section to estimate a handful of coefficients with useful precision. It isn't a rule from the brief.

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
  - in cents: on 4,933 event-days, the cheapest `aq_listing_daily` price divided by Ticker's AQ get-in has a median of 100.0, and `aq_listings` prices have a raw median of 20,000;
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
| Spotify listeners by city (556 cities) | 200 | 0 | Oct 12 to Nov 24, 2026 |
| Google Trends | 141 | 0 | Aug 20 to Nov 15, 2026 (paused) |

Event-level series start on 2026-11-12: Ticketmaster status (on 2,025 priced events) and face-value range (on 43 priced events). Signals carry the date a value refers to, not when it was collected, so the headline rule stays a **7-day lag** (prior-run D-007).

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

### 4.8 Data traps and handling rules (D-026, revised by D-027)
| Issue | Evidence | Rule |
|---|---|---|
| Two price sources, measured differently | Section 4.1 | Splice with an origin tag; never difference across origins; report by origin |
| Stale event status | 6,781 started events still "onsale" | Past or future comes from `event_date` in venue local time, never from `status` |
| Duplicate events | 514 groups (1,066 rows) share artist, venue and start time. 440 groups contain an add-on name. 120 contain a priced event, and 8 have more than one priced event, each with its own Ticker id | Keep every priced event. Exclude add-on names (package, hotel, VIP, parking, upgrade, suite, reservation, pass, add-on) from the main sample, with a robustness check that includes them |
| Units | Section 4.4 | Divide by 100 only for the `aq_listings`, `aq_listing_daily` and `aq_listing_changes` prices |
| Face value mostly missing | Ticketmaster range on 24.5% of all events but 2.1% of priced events | S12 is thin; never imputed |
| `events.currency` is the face-value currency | Null on 76% | Use the venue's country and the currency of the price series |
| Asks vs trades | | Exits are judged on trades where possible (`ticker_sales`) |

## 5. Sample design
The split was drawn before any price relationship was computed (`research/SAMPLE_SPLIT.md`). The unit is the headliner, stratified by modal venue tier × country. It was drawn in two append-only steps:
- **Draw 1** (seed 20261129, commit `02bddfc`) assigned the 205 performers priced in the end-of-day series.
- **Draw 2** (seed 20261130, D-027) assigned the 51 performers priced only in snapshots, after the referee found them. Draw-1 assignments were verified unchanged.

**Totals:** exploration (X) 132 artists and 1,145 events; confirmation (K) 124 artists and 883 events. Event counts differ because artists differ in how many shows they have: the split balances artists within strata, not events.

**Cutoff C = 2026-11-29.** All forecast origins after it form the locked holdout HO-001.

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

## 7. Limitations
- **About three months of dense history.** The seasonal span is nominal, and every result shares the market conditions of autumn 2026.
- **The target is spliced from two sources** that measure the median differently. The rule in 4.1 contains this but can't remove it, and results may differ by source.
- **The target is an ask, not a trade.**
- **Coverage is selected.** The sample is the events Ticker tracks for the platform's universe, which leans toward better-covered (bigger) shows.
- **Signal revisions can't be ruled out**, because signals have no collection timestamp.
- **The section-level and AQ tables are four days old.**

## 8. Next steps
1. **G0 sign-off and review of D-027** (memo, decisions 1 and 2).
2. **Requests to the owner** (decisions 3 to 5; Q-003 to Q-005).
3. **Stage 2 on X:**
   - stylized facts by source (lifecycle, volatility by days to show, ask-to-trade gap);
   - univariate relationships per available signal;
   - decay profiles;
   - signal redundancy (PCA as a diagnostic only).

   These go into WP-1 v0.3, with candidates for WP-2.

## References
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
- D-027: corrections after the referee report: the two-source panel, split draw 2, the feasibility readings, units, duplicates, register.

**B. Trials:** none. No tests or models were run in Stage 1.

**C. Reproducibility:**
- **Pull:** `.venv\Scripts\python -m src.pull 2026-11-29`. Snapshots are immutable, so a rerun needs a new date.
- **Verify the snapshot and regenerate the data dictionary:** `.venv\Scripts\python -m scripts.verify_snapshot 2026-11-29`.
- **Split:** `research\002-data-pull\split.py 2026-11-29` (append-only; a rerun adds nothing).
- **Checks:** `research\002-data-pull\qc.py 2026-11-29`, output in `research/002-data-pull/outputs/2026-11-29/qc_facts.json`.
- **Code:** Python 3.10.6, versions pinned in `requirements.txt`.
