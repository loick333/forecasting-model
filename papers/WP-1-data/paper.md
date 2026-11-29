# WP-1: What the Bas-Canada data can and cannot tell us

**Bas-Canada Research Unit, Working Paper 1** · Version 0.1 (draft, Stage 1 part only) · 2026-11-29
**Principal investigator:** Loick · **Prepared by:** lead researcher (Claude Code) · **Referee report:** `referee-v0.1.md`
**Data:** snapshot 2026-11-29 (manifest `docs/snapshots/2026-11-29.md`) · **Code:** branch `research/002-data-pull` · **Rerun:** `.venv\Scripts\python research\002-data-pull\qc.py 2026-11-29`

> **Scope of v0.1.** This version covers Stage 1 only: what data exists, how good it is, and which signals it can measure. It contains **no** findings about what moves prices. The stylized facts (lifecycle curve, volatility, ask-to-trade gap) come in v0.2, after Stage 2, computed on the exploration set only.

---

## Memo to the PI

**To:** Loick · **From:** lead researcher · **Re:** Stage 1 done; the data is clean but short, and three asks can fix most of it

**Bottom line.** The pull is clean, consistent and free of personal data. But the market has only been observed densely for **about three months** (September to November 2026). That's the same constraint the November 22 run hit, and it caps what Stages 3 to 6 can prove. The good news is that two things already in your friend's hands would lengthen the history a lot, and the new section-level and wholesale tables open questions that were closed a week ago.

**What I found, in order of importance**

1. **The price history is deep in events but shallow in time.**
   - We have 1,499 shows with a daily Vivid Seats price series, from 205 artists.
   - But 89% of the daily rows fall in September to November 2026. Only **14 calendar weeks** have at least 100 scoreable 1-week forecasts; the 1-month horizon has 11.
   - Under the brief's rule (3.3), both horizons are **"thin"**: plenty of shows, but no seasonal cycle. Canada is very thin (88 shows).
2. **The 212-concert history from the November 22 run is not in the database.** That run pulled a year of history for 212 finished concerts (October 2025 to November 2026) into its own folder, and those rows never went into the platform's tables. **Getting that folder is the single most valuable ask:** it is what made both horizons "estimable" last time.
3. **The long history is now growing by itself.** Shortly before each show, the platform archives that show's full price history (up to about a year). 126 shows that played between Nov 24 and Dec 1 already carry 9,404 rows of long history. Every week of shows adds more.
4. **The new tables are real, but only days old.** Each fills a gap the November 22 run could not close:

   | Data | Since | Scale | What it unlocks |
   |---|---|---|---|
   | Section-level asking prices | Nov 26 | 1,601 shows, about 20 sections each | Pricing seats like real estate (Model A0), and with it the owner's GA and seat hunches |
   | AQ wholesale, listing by listing | Nov 26 | 127,000 listings, with section, row and seller notes | The AQ entry test, and the notes give seat restrictions |
   | Completed sales by section | Oct 8 | | Seat pricing on trades, not asks |
   | StubHub completed sales | Nov 6 | Joins Vivid | |
   | Ticketmaster status and face-value history | Nov 12 | | The status-change hypothesis (H8) |

   AQ prices are stored **in cents** (confirmed against Ticker's AQ prices on 4,933 show-days).
5. **Venue size is the weakest link for the owner's top hunch.** 51% of priced shows have no known venue capacity: 447 of the 648 venues involved have none on file. "Small venues do better" (H6) can only be tested on half the sample until capacity is filled in.
6. **Audience signals cover most artists, but history is short for most.** Spotify and other Soundcharts signals exist for 145 to 160 of the 205 artists. Only about 65 have a full year of history; Wikipedia does better (119). Google Trends stopped on Nov 15 and is parked.

**Decisions I need from you**

| # | Decision | My recommendation |
|---|---|---|
| 1 | **Sign off gate G0:** the signal register (expected signs, base measures), the materiality threshold (a one-standard-deviation move shifts the expected weekly price change by at least 0.5 points), and the 3 new signals S25 to S27 | Approve. S25 to S27 were proposed from table structure only, before any price relationship was seen |
| 2 | **Ask your friend for the 212-concert history folder** (`data/ticker_history/` in his lab) | Yes, first priority. It's the cheapest way to get a year of history |
| 3 | **Ask him to fill venue capacity** for the 447 venues without it (Ticker's venue capacity field was proposed on Nov 22) | Yes. It unlocks H6 for the whole sample |
| 4 | **Ask him to keep the section-level and AQ collectors running** | Yes. Each week adds the data that seat pricing and the AQ test need |

**What happens next.** Once G0 is signed, Stage 2 runs on the exploration half (104 artists, 837 shows): the stylized facts and first-look relationships, written up as WP-1 v0.2. With the current history, I expect the **driver track** ("what moves with prices") to be much better powered than the **forecast track** ("what predicts them"). If the 212-concert history arrives first, I'll fold it in before Stage 2 starts.

**Risks I'm watching**
- **Stickiness.** Prices that don't change from one day to the next are as common in live data (31%) as in backfilled data (35%). The November 22 run had live data at only 6% (its D-006). I can't yet tell whether that run's figure was an early-days artefact or mine is (13 live days so far). Until it's settled, all results will be split by collection mode.
- **Packages.** 514 shows have a duplicate listing that is a hotel or VIP package. A de-duplication rule is set for Stage 2.
- **Stale status.** Show status goes stale: 6,777 past shows still say "onsale". Past or future is always decided from the show date, never from the status field.

---

## Non-technical summary (for the team)

- **The question.** Before testing what moves resale ticket prices, what does the data actually contain, and is it good enough?
- **The answer.** We have prices for about 1,500 shows from 205 artists, recorded day by day, plus audience numbers for most of those artists. The data is clean and contains no personal information. But for most shows we only have about the last three months of prices. That's enough to describe how prices behave, but thin for proving that something *predicts* a price move.
- **What it means for buying and selling.** Nothing yet: this stage doesn't test anything. It tells us which of your hunches we can test now (lifecycle, supply, audience momentum, weekend shows) and which need more data first. Venue size is only known for half the shows, and seat quality and AQ prices are only a few days old.
- **How sure we are.** Very sure about the data facts: every number in this paper comes from one consistent copy of the database, and it can be recomputed with one command.
- **What's next.** A year of history from the November 22 run, plus venue capacities, would make the next stages much stronger. Then the first look at what moves prices, on half the artists, with the other half kept aside to check it.

---

## Abstract

We describe the data available to study resale price changes for concert tickets sold by Recherche Bas-Canada's market universe. It is a consistent snapshot of 25 tables (3.17 million rows) taken on 2026-11-29. The resale price panel covers 1,499 events by 205 headliners, with daily Vivid Seats asking-price distributions. It is wide in events but short in calendar time: 89% of event-days fall in September to November 2026, and only 14 weekly forecast origins carry at least 100 scoreable one-week forecasts. Under the programme's feasibility rule, both forecast horizons are thin. New section-level asks, listing-level wholesale (AQ) data and section-level completed sales make seat-level (hedonic) analysis and a wholesale-entry test possible, but only from late November 2026 for asks and listings. We document coverage, quality issues and handling rules, assess each of 27 candidate signals as available, partial or unavailable, and record the exploration/confirmation split by artist used in the rest of the programme.

## 1. Introduction

The programme asks which data signals are statistically relevant to explain changes in resale ticket prices with explainable models (`RESEARCH_PROGRAMME.md`). Any answer is bounded by the data. This paper fixes those bounds before any relationship is examined: what is measured, over which period, for which events and artists, with what known defects. A companion step, also reported here, draws the exploration/confirmation split that separates finding signals from confirming them.

The main result is a constraint. The panel is large in the cross-section and short in time, so the evidence will speak more clearly about *contemporaneous drivers* than about *forecastability*, at least until the history lengthens.

## 2. Related literature

Resale ticket markets are a standard setting for studying perishable goods. Courty (2003) sets out the economics of ticket resale: underpriced primary sales, arbitrage by brokers and the timing of demand. Leslie and Sorensen (2014) estimate the welfare effects of resale and show that brokers' rent-seeking absorbs part of the surplus. Sweeting (2012) studies sellers on a secondary market for Major League Baseball tickets and finds prices fall as the event approaches, consistent with a declining option value of waiting to sell. That is the "lifecycle" this programme controls for (S01). Seat heterogeneity is handled with hedonic methods (Rosen 1974), with the composition-bias problem familiar from house-price indices (Eurostat 2013). This paper only establishes which of these lenses the data can support.

## 3. Data

**Source and extraction.** A read-only connection to the company's PostgreSQL database, through a Cloudflare Access tunnel (constitution 8.2):
- one read-only, repeatable-read transaction, so every table reflects the same moment: server time 2026-11-29 18:02 UTC (13:02 Toronto);
- 25 tables, 3,170,433 rows, pulled in 1.6 minutes;
- every table's row count was checked against the server, and each file's SHA-256 is in the manifest;
- free-text notes had email addresses and phone numbers removed on the server (2 notes affected);
- the owner's own trading tables (Indy, Automatiq sync) were not pulled, because the question is about market prices.

**Tables used.**

| Area | Tables | Rows (main table) | Period |
|---|---|---|---|
| Events and venues | events, venues, performers, event_performers, id_mapping | 39,229 events; 3,630 venues | shows from Jan 2026 to Nov 2027 |
| Daily resale prices | ticker_series_daily (6 marketplaces; Vivid is the target) | 83,328 Vivid event-days | Oct 2025 to Nov 2026, dense from Sep 2026 |
| Event snapshots | ticker_snapshots (incl. AQ event-level prices) | 19,230 | Nov 17 to Nov 29, 2026 |
| Completed sales | ticker_sales | 45,386 | Vivid from Oct 9, StubHub from Nov 6, 2026 |
| Section level | section_snapshots, section_sales_daily | 279,870; 25,014 | asks from Nov 26; sales from Oct 8, 2026 |
| Wholesale (AQ) | aq_listings, aq_listing_daily, aq_listing_changes | 126,536 listings; 421,996 listing-days; 257,068 changes | Nov 26 to Nov 29, 2026 |
| Audience and attention | signals, signal_momentum, performer_tiers | 1,508,900 | Soundcharts back to 2016 for some artists; Trends Aug 20 to Nov 15, 2026 |
| Venue calendar | venue_cal_venues, venue_cal_events, venue_cal_spotted | 1 spotted added date | |

**Price basis.** The default target is the Vivid Seats **median asking price before fees**, per event and day (constitution 11). All-in prices are kept as a robustness check and are never mixed with before-fee prices; all-in is never below before-fee in the data, as expected. These are **asks, not trades**. Trades come from `ticker_sales`.

## 4. Coverage and quality

### 4.1 Depth of the price history
- **Events and artists:** 1,499 events with a Vivid series, from 205 headliners. 291 of them have already played.
- **Series length per event:** median 61 days (10th percentile 19, 90th percentile 66). The ceiling is the 60-day limit of the backfill route.
- **When the first price appears:** a median 93 days before the show (quartiles 74 and 161). 784 events (52%) have a first price more than 90 days out.
- **Calendar concentration:** 89% of Vivid event-days fall in September to November 2026.
- **Collection mode:** live daily collection started on 2026-11-16. Of the 83,328 Vivid rows, 2,891 were collected live and 80,437 were backfilled.
- **The pre-show archive** saves a show's full history shortly before it plays. The 9,404 rows from before September come from 126 shows that played Nov 24 to Dec 1, all fetched Nov 23 to 29. Long histories therefore accumulate at the pace shows take place.
- **Gaps:** 4% of consecutive observations inside a series skip at least one day. **Duplicate keys:** none.

### 4.2 Horizon feasibility (brief 3.3)
Weekly forecast origins are each Monday an event has a price. An origin is scoreable if a price exists within one day of origin + *h*.

| Horizon | Country | Events | Origin pairs | Origin weeks | Weeks with ≥ 100 pairs | Verdict |
|---|---|---|---|---|---|---|
| 1 week | All | 1,387 | 10,755 | 51 | 14 | **thin** (no seasonal cycle of dense data) |
| 1 week | US | 1,299 | 10,106 | 51 | 14 | thin |
| 1 week | CA | 88 | 649 | 50 | 0 | thin (very) |
| 1 month | All | 1,147 | 6,721 | 46 | 11 | **thin** |
| 1 month | US | 1,076 | 6,324 | 46 | 11 | thin |
| 1 month | CA | 71 | 397 | 46 | 0 | thin (very) |

The event counts pass the brief's threshold (150). The calendar coverage does not: about three months of dense origins share one autumn's market conditions. This repeats the November 22 finding (prior-run D-005). That run reached "estimable" only after merging its 212-concert connector history, which is not in the database (Q-003).

### 4.3 Section-level and wholesale data
- **Section-level asks** (`section_snapshots`):
  - 12 read slots from Nov 26 to Nov 29;
  - 1,601 events, from Vivid (172,193 rows) and AQ B2B (107,677);
  - a median of 20 sections per event read;
  - no row field, so the section is the finest seat unit for asks.
- **AQ listings:**
  - 126,536 listings on 1,532 events, each with section and row;
  - seller notes on 96% of them, usable to flag restricted views;
  - 257,068 listing changes in four days: 162,937 price or quantity changes, 48,581 removals, 45,366 new listings, 184 relistings.
- **AQ price units:** prices are stored **in cents**. On 4,933 matching event-days, the cheapest AQ listing divided by Ticker's AQ get-in price has a median of exactly 100.
- `section_map` (the cross-source section mapping) is empty.

### 4.4 Completed sales
- **Volume:** 45,386 sales on 910 events (Vivid 26,821; StubHub 18,565).
- **Fields:** section on 97.8% and row on 93.9%. Listing time on 51.8%, which gives the time to sell: median 36 hours, quartiles 7 and 134.
- **Timing:** sales sit close to the show, a median of 18 days before it (90th percentile 40 days). Trade evidence is therefore concentrated in the last six weeks of an event's life, not at the owner's buying point (median 154 days out, prior run).

### 4.5 Audience and attention signals
Coverage of the 205 priced headliners:

| Signal | Artists covered | With ≥ 1 year of history | Period |
|---|---|---|---|
| Spotify monthly listeners | 160 | 66 | 2019 to Nov 2026 |
| Spotify followers | 160 | 65 | 2016 to Nov 2026 |
| YouTube subscribers / views | 154 | 65 | 2019 / 2021 to Nov 2026 |
| Instagram followers | 154 | 63 | 2019 to Nov 2026 |
| TikTok followers / likes | 146 | 61 | 2021 to Nov 2026 |
| Wikipedia page views | 148 | 119 | 2015 to Nov 2026 |
| Spotify listeners by city (556 cities) | 160 | 0 | Oct 12 to Nov 24, 2026 |
| Google Trends | 127 | 0 | Aug 20 to Nov 15, 2026 (paused) |

Event-level series also exist from 2026-11-12: Ticketmaster status (43,458 rows) and face-value range (about 10,700 rows each for min and max). Signals carry the date a value refers to, not when it was collected, so the headline rule stays a **7-day lag** (prior-run D-007).

### 4.6 Venues and tiers
- **Capacity on file:** only 11% of venues have a capacity (378 from Wikidata, 20 entered by hand).
- **Among priced events:** 447 of the 648 venues lack capacity, so 51% of priced events fall in the "unknown" tier. That tier is kept as its own category and never imputed.
- **Long tail:** the 50 capacity-less venues with the most priced events account for only 247 of those 759 events, so filling capacity by hand for a few venues isn't enough.

### 4.7 Data traps and handling rules (decision D-026)
| Issue | Evidence | Rule |
|---|---|---|
| Stale event status | 6,777 past events still "onsale" | Past or future is decided from `event_date` in venue local time, never from `status` |
| Packages listed as separate events | 514 groups (1,066 rows) share artist, venue and start time; e.g. "Official Ticket + Hotel Package" | In Stage 2, flag names containing package, hotel, VIP, parking or upgrade; keep the plain event |
| AQ prices in cents | ratio to Ticker's AQ get-in = 100 | Divide `aq_*` prices by 100 |
| Face value often missing | Ticketmaster range on 24.5% of events | S12 is partial; never imputed |
| `events.currency` is the face-value currency | null on 75% | Use the venue's country, and the currency of the price series |
| Stickiness | zero-change share of the daily median: 35% backfilled vs 31% live | Report results by collection mode (contradicts prior-run D-006, which found 6% live; see the memo) |
| Asks vs trades | | Exits are judged on trades where possible (`ticker_sales`) |

## 5. Sample design
The exploration/confirmation split was drawn **before any price relationship was computed**, and committed in its own commit (`research/SAMPLE_SPLIT.md`, seed 20261129). The unit is the headliner, stratified by modal venue tier × country:
- **Exploration (X):** 104 artists, 837 events. **Confirmation (K):** 101 artists, 662 events.
- The event counts differ because artists differ in how many shows they have. The split balances artists within each stratum, not events.
- Every priced event has a headliner, so no event-level split was needed.
- **Cutoff C = 2026-11-29.** All forecast origins after it form the locked holdout HO-001 (`docs/HOLDOUT_LEDGER.md`).

## 6. What the data can support now
Of the 24 registered signals, 7 are available, 12 partial and 5 unavailable or parked (`research/SIGNAL_REGISTER.md`, G1 column). Three new signals, proposed from the table structures before any relationship was seen, are submitted for approval at G0:
- **S25:** Spotify listeners in the show's own city;
- **S26:** time to sell;
- **S27:** price-cut intensity.

**Testable now, on the whole sample:**
- the lifecycle (S01);
- supply (S06);
- momentum (S18);
- the get-in spread (S19);
- weekend shows (S10);
- country (S13), though Canada is thin;
- city-month competition (S23).

**Testable now, on a subset:**
- audience signals (S02 to S04): about 150 artists, but a year of history for only about 65;
- venue tier (S09): half the sample;
- completed-sales volume (S20) and time to sell (S26): the last six weeks before shows.

**Growing week by week:**
- seat quality and GA (S14, S15);
- the AQ discount (S21);
- price cuts (S27);
- status changes (S11);
- face value (S12).

**Parked:**
- Google Trends (S05);
- added dates (S08);
- hit songs (S16);
- collaborations (S17);
- seller concentration (S22).

## 7. Limitations
- **About three months of dense history.** No seasonal cycle, and every result shares the market conditions of autumn 2026.
- **The target is an ask, not a trade.**
- **Coverage is selected.** The sample is the events Ticker tracks for the platform's universe, which leans toward better-covered (bigger) shows.
- **Signal revisions can't be ruled out**, because signals have no collection timestamp.
- **The new section-level and AQ tables are four days old.** Whatever they show now is anecdotal.

## 8. Next steps
1. **G0 sign-off** (memo, decision 1).
2. **Requests to the owner** (decisions 2 to 4). These are logged as Q-003 to Q-005.
3. **Stage 2 on X:** stylized facts (lifecycle, volatility by days to show, ask-to-trade gap), univariate relationships per available signal, decay profiles, and signal redundancy (PCA as a diagnostic only). These go into WP-1 v0.2, with candidates for WP-2.

## References
- Courty, P. (2003). Some economics of ticket resale. *Journal of Economic Perspectives*, 17(2), 85-97.
- Eurostat (2013). *Handbook on Residential Property Price Indices*. Publications Office of the European Union.
- Leslie, P. and Sorensen, A. (2014). Resale and rent-seeking: an application to ticket markets. *Review of Economic Studies*, 81(1), 266-300.
- Rosen, S. (1974). Hedonic prices and implicit markets: product differentiation in pure competition. *Journal of Political Economy*, 82(1), 34-55.
- Sweeting, A. (2012). Dynamic pricing behavior in perishable goods markets: evidence from secondary markets for Major League Baseball tickets. *Journal of Political Economy*, 120(6), 1133-1172.

## Appendices
**A. Decisions:**
- D-023 and D-024: data access;
- D-025: the pre-split preview;
- D-026: Stage 1 handling rules, cutoff C and the tables not pulled.

**B. Trials:** none. No tests or models were run in Stage 1.

**C. Reproducibility:**
- **Pull:** `.venv\Scripts\python -m src.pull 2026-11-29`. Snapshots are immutable, so a rerun needs a new date.
- **Split:** `research\002-data-pull\split.py 2026-11-29` (deterministic; rerun verified identical).
- **Checks:** `research\002-data-pull\qc.py 2026-11-29`, output in `research/002-data-pull/outputs/2026-11-29/qc_facts.json`.
- **Code:** Python 3.10.6, versions pinned in `requirements.txt`.
