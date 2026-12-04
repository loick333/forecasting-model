# What Moves Resale Concert Ticket Prices?

## A pre-registered study of the Bas-Canada market data. Research report, Stages 0 to 4

**Bas-Canada Research Unit** · Principal investigator: Loick · Prepared by the lead researcher (Claude Code), with an independent referee at every stage
**Version 1.0 draft · 2026-12-04** · Data snapshot of 2026-11-29 · Repository `loick333/forecasting-model`

This report replaces Working Papers 1 to 3 as the document to read. They stay in `papers/` with their referee reports, as the record of how each stage was reviewed (Appendix F). Every number in this report is produced by code in the repository and can be regenerated with the commands in Appendix G.

---

## Abstract

We ask which data signals explain or predict changes in the resale prices of concert tickets, using the market data collected by the Recherche Bas-Canada platform. The price we study is the median asking price on Vivid Seats, before fees, for each show and day. It is measured by the data vendor Ticker for 2,028 shows by 256 headlining artists, mostly between September and November 2026. The research follows a pre-registered programme: 27 candidate signals and their expected effects were written down and approved before any relationship was examined, and the artists were split at random into an exploration half and a confirmation half.

**Stage 1** documents the data. The daily price comes from two Ticker products that measure it differently, so they are spliced without ever mixing them within a price change. The history is wide (about 2,000 shows) but short: about 90% of observations fall in three months.

**Stage 2** describes how prices behave on the exploration half:
- the median ask falls about 11.5% from 30 days before the show to show day;
- completed sales sit at about two thirds of the median ask, mostly because cheaper seats sell first;
- front rows sell about 8.5% above their section.

**Stage 3** tests the registered signals formally on both halves, with panel regressions, three kinds of clustered standard errors and a correction for testing 55 hypotheses at once. Sixteen tests are significant.
- **The robust result:** a wide gap between the median and the cheapest ask predicts that the median falls, by about 2 points per standard deviation over a week. The cheapest ask also rises, by about 1 point, but that half of the result is weaker: it is an uncorrected robustness result, outside the 55-test family.
- **Provisional results** (the programme's earlier run had already seen them):
  - Spotify listener growth predicts slightly higher prices;
  - recent price rises partly reverse (borderline: it fails a stricter count of independent weeks, and it does not show up in the cheapest ask);
  - more listings move together with lower prices in the same week.
- **What fails:** most attention, calendar and venue signals.

**Stage 4** turns the surviving signals into eight model inputs. An automated test, built to catch any use of future data, found and corrected a flaw in the completed-sales signal, which was then rejected.

Nothing yet shows that these signals beat a "no change" forecast on unseen data. That is the job of Stages 5 and 6.

---

## Summary for the team (plain language)

- **The question.** What makes resale concert ticket prices go up or down, and can we see it coming?
- **The data.**
  - **Prices:** daily asking prices on Vivid Seats for about 2,000 concerts from about 250 artists, mostly from September to November 2026, plus completed sales and seat locations.
  - **Artists' audiences:** Spotify, Instagram, YouTube, TikTok, Wikipedia and Google searches.
- **What we found so far.**
  1. **The clearest pattern is inside the market itself.** When a show's typical asking price sits far above its cheapest ticket, the typical asking price tends to drop over the next days and weeks. There is also some evidence, weaker and less certain, that the cheapest ticket gets dearer.
  2. **Artists gaining Spotify listeners** see their shows' prices rise a little more than others.
  3. **Shows whose price just jumped** tend to give some of it back in the typical asking price. This result is borderline, and it doesn't appear in the cheapest ticket's price, so it may be a shift in which listings are on offer rather than a reversal anyone could use.
  4. **When more tickets are listed for a show, its price drops** in the same week. That explains moves but comes too late to act on.
  5. **Seat location matters, but the evidence is thin.** Within the same section on the same day, front rows sold for about 8.5% more than the section's typical sale (compared across sections, about 3%). Floor standing (general admission) sold for much more than the day's typical sale, but whether that is the location or the ticket type can't be told yet. Both seat results rest on few artists.
  6. **Most other ideas didn't hold:** Wikipedia views, Google searches, follower counts, venue size, weekend shows and competing shows in the same city.
- **What it means for buying and selling.** Nothing yet that clears the roughly 7.5% needed to break even on a quick resale; the largest forecasting effect is about 2% a week for a typical difference between shows (one same-week effect, which can't be traded, is larger). The value will come from combining signals in a model, and that model must first prove itself on data it hasn't seen.
- **How sure we are.**
  - The median half of point 1 holds in every check we ran; the cheapest-ticket half is weaker, and in the live-collection-only check (11 days) the median result is too thin to tell.
  - Points 2 to 4 were also seen by an earlier analysis, so only new data (after 29 November 2026) can confirm them.
  - Most of the data covers one autumn.
- **What's next.** Build the smallest model that explains price changes (Stage 5), then test it once on data collected after 29 November (Stage 6). The end goal is a daily ranking of shows by expected price change.

---

## Contents

- **Section 0. Introduction and pre-registration (Stage 0)**
  - 0.A The question; 0.B The business setting; 0.C The research programme; 0.D How the data is split, and the fair test; 0.E The signal register; 0.F Related literature
- **Section 1. The data (Stage 1)**
  - 1.A Data sources; 1.B The database and the snapshot; 1.C The tables; 1.D Building the daily price panel; 1.E Depth of the history; 1.F Seat-level, wholesale and sales data; 1.G Audience and attention data; 1.H Venues and size tiers; 1.I Data traps and handling rules; 1.J The exploration/confirmation split; 1.K What the data can support, and its limits
- **Section 2. How prices behave, and a first look at the signals (Stage 2)**
  - 2.A Design; 2.B The lifecycle of a price; 2.C How much prices move; 2.D Asks and completed sales; 2.E The signals, explored; 2.F Seat quality; 2.G What went to Stage 3; 2.H Limitations
- **Section 3. Hypothesis tests (Stage 3)**
  - 3.A Design; 3.B Results; 3.C Robustness; 3.D Segmentation by genre and artist size; 3.E Discussion; 3.F Gate G3; 3.G Limitations
- **Section 4. Features (Stage 4)**
  - 4.A Methods; 4.B The default feature set; 4.C Gate G4; 4.D The look-ahead the test found; 4.E Diagnostics; 4.F Limitations
- **Section 5. Conclusions and next steps**
- **References**
- **Appendices**
  - A. Glossary; B. What the tables look like; C. Table inventory; D. The signal register; E. Decisions and trials; F. Review history; G. Reproducibility

**Figures:**
- Figure 1. The lifecycle of the median ask (Section 2.B)
- Figure 2. Spread of daily price moves (Section 2.C)
- Figure 3. Exploration: rank correlation of each signal at one week (Section 2.E)
- Figure 4. Stage 3: one-week effect of each signal (Section 3.B)
- Figures B1 to B25. What each data table looks like (Appendix B)

---

## How to read this report

- **Each section is one stage** of the research programme and can be read on its own. It opens with a short abstract, then lettered subsections.
- **Terms** are defined the first time they are used, and again in the glossary (Appendix A). If you are new to ticket resale, read Section 0.B first.
- **Points** means percentage points of price change. "−2 points" means the price ends about 2% lower than it otherwise would.
- **Signal codes** (S02, S19, ...) refer to the signal register (Section 0.E, Appendix D).
- **Decision numbers** (D-027, ...) refer to the decision log, `DECISIONS.md` (Appendix E). D-001 to D-017 belong to the owner's earlier analysis (D-007 is its rule to lag audience data 7 days); the log here starts at D-018.
- **Question numbers** (Q-003, ...) refer to the open questions for the principal investigator in `QUESTIONS_FOR_LOICK.md`.
- **The constitution** is `CONSTITUTION.md`, the rulebook for the research agents (what counts as a fair test, how data may be accessed, when to stop and ask). **The brief** is the owner's earlier price-modelling brief (`docs/context/`).
- **Corrections are shown, not hidden.** Where a later stage found an error in an earlier one, the earlier section says so in a dated note.


---

# Section 0. Introduction and pre-registration (Stage 0)

**Abstract.** This section states the question, describes the business it serves and sets out the research programme that answers it:
- seven stages, each closed by a gate;
- a sample design that keeps exploration and confirmation apart;
- a register of 27 candidate signals with their expected effects, approved before any relationship was examined (gate G0, 2026-11-29).

The pre-registration is what lets the later sections tell a real pattern from one found by searching.

## 0.A The question

The problem statement, as set by the principal investigator:

> **What data signals are statistically relevant to be turned into explainable mathematical models to understand the underlying reasons behind price changes in ticket prices?**

The programme reads it as three requirements (`RESEARCH_PROGRAMME.md`, section 1):
1. **Statistically relevant.** A signal counts only if three things hold:
   - it is significant after accounting for how many signals were tried;
   - it is economically material (large enough to matter against the cost of trading);
   - it is stable across time and market segments.
2. **Explainable mathematical models.** Parametric models whose every coefficient reads as one sentence: log-linear regressions, logit and probit models, panel vector autoregressions. Machine learning is out of scope.
3. **Underlying reasons.** Each result must name a mechanism (demand, supply, attention, the countdown to the show, competition between shows), not only a correlation.

The programme splits every result into two **tracks**:
- **Driver track:** what moves *together with* the price (explains, can't be traded on).
- **Forecast track:** what moves *before* it (could be acted on).

A signal can be a valid answer on the driver track while failing the forecast track.

## 0.B The business setting

The research serves a ticket broker (the "owner") who buys concert tickets and resells them.
- **Where he buys and sells:** he buys mainly on **AQ (Automatiq)**, a wholesale marketplace where brokers trade with each other, and resells on **retail** marketplaces where fans buy: Vivid Seats, StubHub, SeatGeek, Gametime and Ticketmaster resale.
- **What a resale costs:** the seller pays a fee of **6.8% of the sale price**. So a ticket bought and resold at once must sell about **7.3% above cost** to break even, and about **7.5%** if it is financed for a week. That is the hurdle any trading signal must clear.

**The words the rest of the report uses:**
- **Listing:** one seller's offer, e.g. "2 tickets, Section 104, Row F, $180 each".
- **Ask:** the price on a listing, what the seller wants.
- **Sale:** a listing that sold, at the price actually paid.
- **Section and row:** where the seat is. A section is an area of the venue (Floor 1, Section 333); a row is a line of seats within it. **General admission (GA)** tickets have no assigned seat, often standing on the floor near the stage.
- **The cheapest ask** (Ticker calls it the "floor" or "get-in" price): the lowest asking price for a show at a moment.
- **The median ask:** line up all asking prices for one show at one moment and take the middle one. **This is the price the research studies** (D-030). It is not any one ticket's price. Because it is a middle value, it moves when the mix of listings changes even if no seller changes a price: if the cheap tickets sell first, the median rises. This is the **composition effect**, and it matters for several results.
- **Days to show:** how many days before the concert a price is observed (0 is show day). A show's price path from on-sale to show day is its **lifecycle**.

## 0.C The research programme

Each stage ends at a **gate**:
- **Supervised** gates are signed by the principal investigator.
- **Unattended** gates pass on automated or referee checks.

At every stage, an independent referee (an agent that did not do the work) checks the numbers against the code's outputs and the claims against the evidence (Appendix F).

| Stage | What it does | Gate | Gate rule | Status |
|---|---|---|---|---|
| 0 Framing | Register the candidate signals, their mechanisms and expected signs; fix the thresholds | G0, supervised | Register and thresholds approved | Passed 2026-11-29 |
| 1 Data | Pull an immutable snapshot, check its quality, draw the sample split | G1, unattended | Quality checks pass; availability of every signal marked | Passed |
| 2 Identification | Explore the signals on the exploration half only | G2, unattended | Each candidate has a mechanism, expected sign and one base measure | Passed 2026-11-30 |
| 3 Hypothesis tests | One pre-committed test per signal on all artists, corrected for multiple testing | G3, supervised | Significant after correction, expected sign, material | Passed 2026-12-04 |
| 4 Features | Turn passing signals into clean, non-redundant, point-in-time model inputs | G4, unattended | Point-in-time and embargo tests pass, VIF ≤ 10, traceable | Passed 2026-12-04 |
| 5 In-sample models | The smallest explainable model, fitted walk-forward | G5, supervised | Stable signs, diagnostics pass, ≤ 12 regressors | Next |
| 6 Out-of-sample | Score the model once on the locked holdout | G6, the PI only | Beats the benchmarks (forecast) or holds (driver) | Not started |
| 7 Robustness and forward test | Decay, stability, tradability; commit forecasts before outcomes arrive | G7, supervised | Synthesis approved | Not started |

## 0.D How the data is split, and the fair test (the "sample design")

This is not sampling to save effort: all the data is used. It is a **split**, to keep the data that is used to find patterns apart from the data used to check them. Exploring data to find signals and then testing them on the same data guarantees false discoveries: with enough ideas tried, some will fit by luck. So the data is split once, before any relationship is computed (`research/SAMPLE_SPLIT.md`):
1. **By artist, into two halves,** stratified by venue size and country, because shows by the same artist share demand shocks:
   - the **exploration half (X)**, used in Stage 2 to look for patterns;
   - the **confirmation half (K)**, kept aside.
2. **A locked holdout in time (HO-001):** everything after the cutoff of 2026-11-29. It is opened once, at Stage 6, by the principal investigator only.
3. **A prospective forward test** (Stage 7): forecasts committed to the repository before their outcomes are known.

**Which signals are tested where:**
- **Pre-registered signals** (written down before the data arrived) are tested on both halves (X+K).
- **Data-found signals** (proposed after seeing the data) are tested on K only, at a stricter bar (|t| ≥ 3).
- **Signals seen by an earlier run.** The owner's earlier analysis of 2026-11-22 had already examined three of them (Spotify listener growth, falling supply, mean reversion) on data that covers every artist. K cannot confirm those; only the holdout or the forward test can.

**The fair test** (constitution, section 4):
- forecasts are scored walk-forward;
- training uses only outcomes realized by the forecast date (the **embargo**);
- every model is compared with "no change" and with the average price path for the show's point in its lifecycle, on the same rows.

## 0.E The signal register

The register (`research/SIGNAL_REGISTER.md`; full table in Appendix D) lists 27 candidate signals. Each has a family, a hypothesis, a mechanism, an expected sign, a base measure and a source:
- **the owner's hunches,** from calls on 2026-11-21 and 2026-11-22: Spotify growth, venue size, added dates, seat quality, hit songs;
- **economic theory:** the lifecycle, supply, attention, competition between shows;
- **the earlier run.**

**What G0 fixed (2026-11-29, D-029 to D-032):**
- **Horizons:** 1 day and 1 week, with 2 weeks secondary. A 1-month horizon was dropped because the history cannot test it fairly (Section 1.E).
- **Price target:** the change in the log of the Vivid Seats median ask before fees, between two dates, always from the same Ticker product (Section 1.D).
- **Materiality:** a one-standard-deviation move in a signal must shift the expected price change by at least **0.25 points**, or the probability of clearing break-even by at least 1 point.
- **Three further signals** (S25 to S27), proposed after the data structure was seen, are held to the data-found standard.

## 0.F Related literature

- **Resale markets** are a standard setting for perishable goods:
  - Courty (2003) sets out the economics of ticket resale: underpriced primary sales, broker arbitrage and the timing of demand;
  - Leslie and Sorensen (2014) estimate the welfare effects of resale in concert markets;
  - Sweeting (2012) finds that sellers of Major League Baseball tickets cut prices as the game approaches, consistent with a declining option value of waiting to sell. That is the lifecycle every test here controls for.
- **Seat differences** are handled with hedonic methods (Rosen 1974), with the composition problem familiar from house-price indices (Eurostat 2013).
- **Short-horizon price reversal** in financial markets (Jegadeesh 1990; Lehmann 1990), often read as temporary liquidity pressure (Grossman and Miller 1988), is the analogue of signal S18.
- **The statistical standards follow** Petersen (2009) and Cameron, Gelbach and Miller (2011) for clustered errors, Driscoll and Kraay (1998) for dependence within dates, Benjamini and Hochberg (1995) for multiple testing, and Harvey, Liu and Zhu (2016) for the stricter bar on data-found signals.


---

# Section 1. The data (Stage 1)

**Abstract.** This section describes where the data comes from, how it was extracted, what each table holds, and how the daily price studied in the rest of the report is built.
- **The snapshot:** a consistent copy of 25 tables (3.17 million rows), taken on 2026-11-29 from the owner's research database.
- **The price panel:** 2,028 shows by 256 headlining artists, 98,803 show-days. It comes from two products of the data vendor Ticker that measure the median ask differently, so they are spliced with a source tag and never mixed within a price change.
- **Wide but short:** 90% of show-days fall between September and November 2026, and most of that history was backfilled on 2026-11-17 rather than collected day by day.
- **Newer tables:** section-level asks, wholesale listings and completed sales open seat-level questions, but most of them are only days old.

The section ends with the random split of artists, the data traps and their handling rules, and what each candidate signal can be tested on.

## 1.A Data sources

The owner's platform calls about ten outside services on a schedule and stores the answers in one PostgreSQL database. Services in five groups feed this research.

**1. Ticker (findticker.com): the resale market.**
- **What it is:** a data vendor. It sells no tickets; it watches the resale marketplaces and sells their data through a paid API (300,000 units per 30 days on the owner's plan).
- **Both price products come from Ticker,** not from AQ: the end-of-day daily series (the "series") and the intraday reading (the "snapshot") are two endpoints of the same vendor. Ticker watches Vivid Seats, StubHub, SeatGeek, Gametime, Ticketmaster resale, Go Tickets **and AQ**, so AQ appears in Ticker's data as one marketplace among others (the `aq_get_in` column of the snapshot), while the platform's own AQ listing tables (below) are a separate source.
- **What we use** (Appendix B, Figures B5 to B9):
  - **The daily series** (`ticker_series_daily`): one row per show, marketplace and day, with the cheapest ask, the median, the quartiles, the all-in versions of each (fees included), and the number of listings and tickets. It reaches **at most 60 days back** from the day it is fetched. That's why a bulk fetch on 2026-11-17 (the backfill) produced most of the history: 63% of the Vivid rows dated before that day were fetched on it, and the rest were fetched or re-fetched between 2026-11-18 and 2026-11-29.
  - **The intraday snapshot** (`ticker_snapshots`): a reading of many marketplaces at once (Vivid Seats, StubHub, SeatGeek, Gametime, Ticketmaster resale, Go Tickets and AQ), each with its own as-of time. Collected daily from 2026-11-17.
  - **Completed sales** (`ticker_sales`): each sale with its marketplace, time, section, row, quantity, price and, where known, the time it was listed. Vivid Seats from 2026-10-09 (UTC; the first sale is 2026-10-08 in Toronto), StubHub from 2026-11-06.
  - **Section-level asks** (`section_snapshots`): the cheapest, median and highest ask per section, from 2026-11-26. The row field is always empty.
  - **The pre-show archive:** about two days before each show, the platform stores its full price history. It started with shows dated 2026-11-23.
- **The marketplace we model** is Vivid Seats (vividseats.com), one of the largest US and Canadian retail resale sites. All prices are in the show's own currency (US or Canadian dollars) and never converted.

**2. AQ (Automatiq): the wholesale market.**
- **What it is:** a broker-to-broker marketplace, where the owner buys.
- **How the platform gets it:** the owner's endpoint list of 2026-11-20 doesn't cover these tables, which began on 2026-11-26. The collection route is a question for the owner (Q-013).
- **What we use:** the platform stores:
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

**Access.** A read-only database role, reached through a Cloudflare Access tunnel. Grants are column by column, so the owner's private tables and columns are not readable.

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

| Days to show | Series | Snapshot |
|---|---|---|
| 0 to 3 | 10% (1,164) | 44% (61) |
| 4 to 7 | 15% (656) | 36% (537) |
| 8 to 14 | 27% (340) | 46% (1,870) |
| 15 to 30 | (none) | 48% (3,259) |
| 31 to 60 | (none) | 49% (1,474) |
| over 60 | (none) | 54% to 57% (6,504) |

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

**Can each horizon be tested fairly?** Three ideas, with an example.
- **Forecast origin:** the "today" of a forecast, the day it is made from.
  - **Why Mondays:** a 1-week forecast started every day would overlap its neighbours (Monday to Monday and Tuesday to Tuesday share six of seven days), counting nearly the same evidence seven times. One start day a week keeps each week's forecasts separate. Monday is arbitrary.
  - **What this does not mean:** every day's price is still used, to build the signals, to measure outcomes, and for the 1-day horizon (every day is an origin, since 1-day windows don't overlap). Only the starting points of the weekly forecasts are Mondays. A daily ranking in real use would forecast every morning.
- **Scoreable:** a forecast counts only if we can see how it turned out. The show must still have a price one week later (a day either side is accepted), **from the same Ticker product**. *Example:* a forecast from Monday 2 November for a show on 5 November is not scoreable at 1 week, since the show is over by 9 November. Neither is one whose 2 November price came from the daily series while the 9 November price exists only in a snapshot.
- **Embargo:** when a model is fitted in order to forecast at date T, it may learn only from past examples **whose answer is already known at T**.
  - **For a 1-week forecast:** an example made on day d has its answer on day d + 7, so it can be used at T only if d + 7 is on or before T. In other words, the *outcomes* the model learns from must be at least one week old. (The signal values of an example can be as recent as the day it was made; what has to be old enough is the outcome.)
  - **Example:** at Monday 16 November, a 1-week example made on 9 November has its answer on 16 November, so it is usable. One made on 12 November has its answer on 19 November, so it isn't.
  - **For 1-month forecasts:** the outcomes must be a month old, so only examples made by mid-October can be used.
  - **Why it exists:** without it, a model would be "trained" on answers it couldn't have had yet, and would look better than it could be in real use.
- **Busy week:** a forecast Monday on which at least **100 scoreable forecasts** exist across shows. That is roughly what a weekly cross-section needs to estimate a handful of coefficients, and it is a judgment call made at Stage 1 (D-027), not a derived number. Counting weeks with at least 50, 100 or 150 forecasts gives 26, 15 and 10 busy weeks at 1 week, so the verdict doesn't hinge on the 100.
- **Embargo-testable:** a busy Monday is embargo-testable if **at least 4 earlier busy Mondays have answers known by then**. The 4 is also a judgment call: the least training history we judged a first fit would need. I haven't tested how the 1-month verdict changes if the rule were 2 or 3 instead.

| Horizon | Country | Events | Origin pairs | Weeks spanned by realized targets | Weeks with ≥ 100 pairs | Share of pairs in those weeks | Embargo-testable dense weeks | Literal rule | Effective |
|---|---|---|---|---|---|---|---|---|---|
| 1 week | All | 1,703 | 11,936 | 54 | 15 | 91.5% | 11 | estimable | thin |
| 1 week | US | 1,584 | 11,191 | 54 | 15 | 91.6% | 11 | estimable | thin |
| 1 week | CA | 119 | 745 | 54 | 0 | 0% | 0 | thin (< 150 events) | very thin |
| 1 month | All | 1,147 | 6,721 | 56 | 11 | 84.9% | **3** | estimable | thin; **forecast track not testable** |
| 1 month | US | 1,076 | 6,324 | 56 | 11 | 85.1% | 3 | estimable | thin; not testable |
| 1 month | CA | 71 | 397 | 56 | 0 | 0% | 0 | thin | very thin |

- **One month:** each outcome takes a month to arrive, so the usable history lags too far behind: only 3 embargo-testable weeks remain, too few to judge, which is why G0 dropped this horizon (D-029).
- **One week:** 11 testable weeks, so testable but thin.
- **Canada:** very thin at every horizon (167 shows).

## 1.F Seat-level, wholesale and sales data

**Section-level asks** (`section_snapshots`, Figure B8):
- 12 read slots from 2026-11-26 to 2026-11-29, on 1,601 shows, from Vivid Seats (172,193 rows) and AQ (107,677);
- a median of 20 sections per show read;
- the row field exists but is empty, so the section is the finest seat unit for asks;
- median section median: Vivid $155.50, AQ $180.25.

**AQ wholesale** (Figures B10 and B11):
- **Listings:** `aq_listings` holds 153,063 listings, with section and row on every one and seller notes on 96%.
- **Daily state:** `aq_listing_daily` holds 421,996 listing-days on 1,532 shows.
- **Changes in four days:** `aq_listing_changes` logs 257,068 of them: 162,937 repricings or other changes (162,914 of them price changes and 68 quantity changes), 48,581 removals, 45,366 new listings and 184 returns.
- **Unit check:** the cheapest daily AQ price divided by Ticker's AQ get-in has a median of 100.0, confirming that the listing tables are in cents.

**Completed sales** (`ticker_sales`, Figure B7):
- 45,386 sales on 910 shows (Vivid 26,821, StubHub 18,565);
- section on 97.8% and row on 93.9%;
- listing time on 51.8%, which gives the time to sell: median 36 hours, quartiles 7 and 134;
- sales sit close to the show, a median of 18 days before it (90th percentile 40). So trade evidence covers the last six weeks of a show's life, not the owner's typical buying point (a median of 154 days before the show, from the earlier run).

## 1.G Audience and attention data

Coverage of the 256 priced headliners (`signals`, Figure B9):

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

| Issue | Evidence | Rule |
|---|---|---|
| Two price sources, measured differently | Section 1.D | Splice with a source tag; never difference across sources; report by source |
| Stale event status | 6,781 started events still "onsale" | Past or future comes from `event_date` in venue local time, never from `status` |
| Duplicate events | 524 groups (1,066 rows) share artist, venue and start time. 439 groups contain an add-on name. 120 contain a priced event, and 8 have more than one priced event | Keep every priced event. Exclude add-on products (package, hotel, VIP, parking, upgrade, suite, reservation, "day pass", "N-day ticket", "N-day pass", add-on) from the main sample, with a robustness check that includes them. This flags 8 priced events: a 2-day pass, 6 suite reservations and a 3-day ticket |
| Units | Section 1.F | Divide by 100 only for the AQ listing-table price columns listed there |
| Archive rewrites | Section 1.E | Stored values aren't first-seen values. Collection mode is date-based |
| Face value mostly missing | Ticketmaster range on 24.5% of all events but 2.1% of priced events | S12 is thin; never imputed |
| `events.currency` is the face-value currency | Null on 76% | Use the venue's country and the currency of the price series |
| Asks vs trades | | Exits are judged on trades where possible (`ticker_sales`) |

**Added at Stage 4 (D-049):** a show's completed-sales signal exists only from its first recorded sale. The earlier rule used whether the show *ever* had a sale, which looked ahead (Section 4.D).

## 1.J The exploration/confirmation split (the "sample design")

This is a split of the data we have, not a sample taken from it to save effort. Section 0.D explains why.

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


---

# Section 2. How prices behave, and a first look at the signals (Stage 2)

**Abstract.** On the exploration half of the artists only (132 artists, 1,138 shows), this section describes how resale prices behave and takes a first, untested look at each registered signal.
- **The lifecycle:** the median ask is about 4% to 6% above its 30-days-out level two to three months before the show, flat in between, and 11.5% below it on show day.
- **Volatility:** daily moves are largest in the last three days.
- **Asks vs sales:** completed sales sit at about two thirds of the median ask, mostly because cheaper seats sell first.
- **Seats:** within the same section and day, front rows sell about 8.5% above the section's typical sale.

Among the signals, two show-level price signals stand out when an artist's shows are compared with each other: the cheapest-to-median gap and last week's price move. Spotify listener growth is promising. These are exploration statistics, not tests: Stage 2 produces no verdicts, and every statistic is counted as a trial.

## 2.A Design

- **Sample:** the exploration set X, with the 7 priced add-on products excluded (D-028). Confirmation rows are dropped before any computation, and the code checks against the split file that every artist reaching the targets is in X.
- **Target:** the same-source log change of the Vivid median ask before fees (`src/targets.py`). The horizons are 1 day (every day an origin), and 1 week and 2 weeks (Monday origins). That gives 50,435, 6,494 and 5,002 origin-target pairs.
- **Lifecycle adjustment:** each change has the average change for its horizon × days-to-show bucket × venue tier subtracted, computed on X. That is acceptable for exploration, not for testing.
- **Signals:** the registered base measures from `src/signals.py`. Audience and attention signals are lagged 7 days.
- **Statistics, per signal and horizon:**
  - **the information coefficient (IC):** each week, the shows are ranked by the signal and by their later price change, and the Spearman rank correlation between the two rankings is computed. The IC is its average over weeks, reported with its t-ratio;
  - **fair checks:** the IC at artist level for artist-level signals (each artist counts once), and within artist for show-level signals (an artist's shows compared with each other);
  - **the quintile spread:** the top fifth of shows by signal minus the bottom fifth;
  - **the effect in points** per one-standard-deviation move, raw and winsorized (extremes clipped at the 1st and 99th percentiles);
  - **at 2 weeks,** a Newey-West t-ratio for the overlap of consecutive Monday origins.

## 2.B The lifecycle of a price

**The reference.** Using the daily series, each show's reference is its price on the day nearest 30 days before the show (day 30 itself for 401 of 424 shows). The median ask relative to that reference:

| Days before the show | 90 | 76 | 60 | 45 | 30 | 19 | 14 | 7 | 3 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Median vs reference | +3.9% | +6.3% | +4.3% | +1.5% | 0 | 0 | 0 | −1.4% | −4.5% | −8.6% | −11.5% |
| Events | 70 | | 328 | 368 | 401 | 279 | 186 | 182 | 184 | 180 | 171 |

![Figure 1. The lifecycle: median log price relative to about 30 days before the show, by days to show (exploration half, daily series)](figures/lifecycle.png)

*Figure 1. The lifecycle: median log price relative to about 30 days before the show, by days to show (exploration half, daily series)*

- **The decline into the show** is consistent with a declining option value of waiting to sell (Sweeting 2012): unsold sellers cut prices as the show nears.
- **The flat stretch from 43 to 12 days** is a property of the median, not of stable prices. On each day between 43 and 19 days, 12% to 35% of shows sit exactly at their reference price, and rises and falls balance around them.
- **By venue size on show day:** small −13.7% (18 shows), medium −12.2% (68), unknown −12.3% (79), large +5.3% (6, not interpreted).

## 2.C How much prices move

The standard deviation of daily same-source changes in the daily series:

| Days before the show | Std. dev. of daily changes |
|---|---|
| 1 to 3 | 0.21 |
| 4 to 7 | 0.13 |
| 8 to 90 | 0.05 to 0.07 |
| 181 and over | 0.12 |

![Figure 2. Spread of daily moves in the median ask, by days to show (exploration half)](figures/volatility.png)

*Figure 2. Spread of daily moves in the median ask, by days to show (exploration half)*

- **Zero changes:** between 8 and 90 days, 27% to 39% of series days show no change at all; snapshot prices are unchanged on 38% to 54% of days.
- **The 1-day horizon** is therefore dominated by zeros, which is why it mainly serves the driver track.

## 2.D Asks and completed sales

**The comparison:** on 1,582 show-days (224 shows) with at least 3 priced Vivid sales:
- the median sale price is **0.67 times** the median ask, and **1.41 times** the cheapest ask;
- the ratio to the median stays between 0.64 and 0.68 at every distance from the show.

**The reading:** this is mainly **selection**. Cheaper seats sell more often and sooner, so the typical sale sits below the typical listing. It doesn't show that a seller asking the median price gets a third less, and neither ask is a direct estimate of what a given ticket would fetch. An economic test must model exits at the seat level, or at least scale them.

## 2.E The signals, explored

Mean weekly IC with the lifecycle-adjusted change, with the t-ratio in brackets. "Fair check" is the within-artist IC for show-level signals and the artist-level IC for artist-level signals. The effect is winsorized, in points per standard deviation, at 1 week.

| Signal (base measure) | Exp. | 1 day | 1 week | 2 weeks | Fair check, 1 week | Effect, 1 week |
|---|---|---|---|---|---|---|
| S18 Last week's price move (show-level) | − | −0.021 (−1.3) | −0.090 (−3.0) | −0.048 (−1.3) | within artist −0.139 (−4.3) | −1.21 |
| S18, measured a day earlier | − | −0.006 (−0.5) | −0.062 (−2.4) | −0.054 (−1.7) | within artist −0.114 (−3.1) | +0.04 |
| S19 log(median / cheapest ask) (show-level) | ? | −0.031 (−2.5) | −0.059 (−2.0) | −0.099 (−3.3; NW −3.2) | within artist −0.084 (−3.3) | −1.41 |
| S19, measured a day earlier | ? | −0.004 (−0.3) | −0.047 (−1.7) | −0.079 (−2.8) | within artist −0.064 (−2.5) | −1.04 |
| S02 Spotify listener growth, 4 weeks, lag 7 (artist-level) | + | +0.040 (2.4) | +0.090 (3.2) | +0.109 (2.9; NW 3.1) | artist +0.088 (1.9) | +0.50 |
| S04 Wikipedia, 4-week growth (artist-level) | + | +0.041 (2.2) | +0.070 (1.8) | +0.072 (1.7) | artist −0.019 (−0.4) | +0.15 |
| S04 Wikipedia, 1-week growth (artist-level) | + | +0.039 (2.2) | +0.044 (1.7) | +0.030 (1.1) | artist −0.037 (−0.7) | +0.06 |
| S05 Google searches (artist-level) | + | −0.008 (−0.5) | +0.027 (0.9) | +0.053 (2.7) | artist −0.012 (−0.3) | +0.24 |
| S03 Follower growth index (artist-level) | + | +0.019 (1.1) | +0.005 (0.1) | −0.044 (−0.8) | artist +0.065 (1.1) | −0.71 |
| S06 Listings change, last week (show-level) | − | −0.021 (−1.7) | −0.000 (−0.0) | −0.039 (−1.2) | within artist −0.009 (−0.3) | +0.25 |
| S26 Time to sell (show-level; K-only in Stage 3) | − | −0.024 (−1.5) | −0.036 (−0.9) | −0.046 (−0.9) | within artist −0.074 (−1.9) | +0.22 |
| S07, S10, S13, S20, S23 (show-level) | −, +, ?, +, − | between −0.04 and +0.05, all \|t\| < 1.3 | | | within artist all \|t\| < 1.8 | |

![Figure 3. Exploration: mean weekly rank correlation (IC) of each signal with the one-week price change (exploration half). Signals are estimated on different rows, since coverage varies by signal](figures/signal_ic_1w.png)

*Figure 3. Exploration: mean weekly rank correlation (IC) of each signal with the one-week price change (exploration half). Signals are estimated on different rows, since coverage varies by signal*

**Reading the table:**
- **The two show-level price signals hold within artist** at 1 and 2 weeks, including measured a day earlier:
  - **S18**, last week's move: within artist −0.139, t −4.3;
  - **S19**, the cheapest-to-median gap: within artist −0.084, t −3.3.

  The day-earlier version of S19 vanishes at 1 day.
- **S02 (Spotify listener growth)** keeps its size at artist level at 1 week (0.088), but its artist-level t stays below 2.
- **Wikipedia (S04) and Google searches (S05)** lose their sign when each artist counts once.
- **Effect sizes are fragile** for several signals (S06, S26, S20, and S18 measured a day earlier), whose effect disagrees in sign with their IC even after winsorizing. G3 therefore judges size on the winsorized effect, and only where its sign agrees with the IC (D-036).
- **Driver track** (a signal's change over the same window as the price change):
  - **listing growth (dS06)** is the strongest pattern: IC −0.13, −0.22 and −0.23 at the three horizons (t −9.3, −8.3, −6.5), and as strong within artist;
  - **follower growth (dS03)** is weaker: +0.08 at 1 week.

**Decay of Spotify growth:** the IC of S02 at the 1-week horizon, by how old the signal is when used:

| Lag (days) | 0 | 1 | 7 | 14 | 28 |
|---|---|---|---|---|---|
| IC | 0.072 | 0.080 | 0.090 | 0.074 | 0.049 |

**Redundancy:**
- only one pair of signals with at least 30 shared rows correlates at 0.5 or more: S19 and S21, the AQ discount (−0.82), partly by construction;
- after the Stage 4 correction of S20 (Section 4.D), a second pair appears: S07 and S20 (−0.59), both divided by the listing count.

**Multiple looks:** 12 of 48 forecast statistics reach |t| ≥ 2, against 3.4 expected by chance. So there is real structure, but every statistic rests on 5 to 19 weeks of data.

## 2.F Seat quality

**The sample:**
- 12,115 priced sales on 181 shows, on show-days with at least 5 sales;
- a median of 15 days before the show (10th and 90th percentiles: 1 and 32);
- 57.5% have a purely numeric row.

**The comparison:** a sale's price against the median of its own section on the same day (groups of at least 3 sales): 758 sales on 49 shows.

| Rows | Within section and day: mean (sales) | 95% interval, resampling events | Within the event-day, across sections: median |
|---|---|---|---|
| 1 to 5 | **+8.5%** (110) | +3.9% to +13.8% | +3.4% |
| 6 to 10 | +4.0% (130) | +1.1% to +7.8% | 0 |
| 11 to 20 | +0.4% (294) | −1.6% to +2.2% | 0 |
| 21 and beyond | +0.5% (224) | −0.8% to +2.3% | −2.7% |

**The reading:**
- **The front-row premium** is material, and its 95% interval (resampling whole shows) excludes zero.
- **General admission vs reserved,** within the show-day: +1.1% in Stage 2's descriptive comparison. Stage 3's formal test, on both halves, gives a much larger premium driven by floor standing (Section 3.C).
- **The limits:** this is measured near the show and on a modest sample.

## 2.G What went to Stage 3

- **Gate G2** passed: every signal going to Stage 3 has a mechanism, an expected sign and a single base measure (the register's Stage 3 list, Appendix D).
- **S04** enters with both of its registered measures (1-week and 4-week growth), because choosing one after seeing X would be a selection (D-036).
- **The day-earlier variants of S18 and S19** are robustness checks only.
- **No new data-found signal** was added.

## 2.H Limitations

- 5 to 19 weeks per statistic, within one autumn, on the exploration half only.
- The lifecycle adjustment is computed on the same half.
- The lifecycle curve mixes backfilled and archived rows, which were retrieved late.
- **Same-day overlap:** sales, AQ and status signals use everything dated on day t, which can overlap the 1-day target window.
- **S23** counts every event in the snapshot, including events announced after the origin.

> **Correction (2026-12-04, D-049).** S20 (completed-sales volume) used future information in Stage 2: it scored a show 0 rather than missing if the show had any sale in the snapshot, including later ones. After the fix, every Stage 2 statement about S20 still holds. Its ICs are 0.046, −0.008 and −0.038 at the three horizons, all |t| ≤ 1.02, and |t| ≤ 1.58 within artist.


---

# Section 3. Hypothesis tests (Stage 3)

**Abstract.** Each registered signal gets one pre-committed test on both halves of the artists (244 artists, 1,952 shows):
- **the regression:** a panel regression of the price change on the signal, controlling for days to show, venue size and calendar month;
- **the uncertainty:** the most cautious of three standard errors;
- **the correction:** Benjamini-Hochberg across 55 tests at q = 0.10.

Sixteen tests are significant.
- **The robust result:** the cheapest-to-median gap (S19). A gap one standard deviation wider than usual comes before a median ask 2.1 points lower one week later. It holds on the confirmation half, within artist, untrimmed, with date fixed effects and under a stricter count of independent weeks. The cheapest ask also tends to be about 1 point *higher* (so the gap would close from both ends), but that half is weaker (t of 2 to 3) and is an uncorrected robustness result, outside the 55-test family.
- **Pass but provisional** (the earlier run had seen them):
  - Spotify listener growth (+0.5 points a week);
  - last week's price move (−0.7, borderline);
  - listing growth in the same week (a driver, −2.8);
  - follower growth in the same week (a driver, borderline).
- **Seats:** the GA premium passes, with its mechanism unresolved.
- **Rejected:** completed-sales volume (after a correction found in Stage 4), and most attention, calendar and venue signals.
- **Segmentation:** by genre and by artist size, no Simpson's paradox is flagged: adding genre effects changes no estimate's sign. Some subgroups do show opposite-sign estimates (Section 3.D), so the pattern isn't uniform.

## 3.A Design

The plan (`research/004-hypothesis-tests/PLAN.md`) was committed before any Stage 3 result. Later additions were each committed before their own results (D-038, D-040).

**The regression.** For a signal s, a show e, a forecast origin t and a horizon h ∈ {1, 7, 14} days:

$$\Delta \log P_{e,t+h} = \alpha_{d(e,t)} + \gamma_{\text{tier}(e)} + \delta_{m(t)} + \beta\, z_{e,t} + \varepsilon_{e,t+h}$$

- **ΔlogP** is the same-source log change of the Vivid median ask.
- **α** are days-to-show bucket effects: 0 to 3, 4 to 7, 8 to 14, 15 to 30, 31 to 60, 61 to 90, 91 to 180, and 181 days or more.
- **γ** are venue-tier effects, and **δ** calendar-month effects of the origin.
- **z** is the signal, winsorized and standardized, so **100β is the effect in points per standard deviation**. The price change is winsorized too.
- **Dummy signals** (weekend, US) enter as 0 or 1, so 100β is the gap between the groups.
- **On the driver track,** z is the signal's change over the same window [t, t+h].

**Standard errors.** Three are computed and the largest is used:
1. clustered by artist;
2. two-way clustered by artist and week (Cameron, Gelbach and Miller 2011);
3. Driscoll and Kraay (1998) over dates.

Each was checked against a reference library (`tests/test_inference.py`). p-values are two-sided, from a t distribution with G − 1 degrees of freedom, G being the smaller number of clusters.

**Seat tests (completed sales, near the show):**
- **S14:** a sale's price against its show-day median, regressed on a GA dummy with show-day fixed effects;
- **S15:** the mean premium of rows 1 to 5 over their section-day median.

**Multiple testing and the verdict.**
- **The correction:** Benjamini-Hochberg at q = 0.10 over the 55 pre-specified tests (14 forecast and 4 driver measures at 3 horizons, plus S14).
- **A signal passes if,** at 1 day or 1 week:
  1. its adjusted p is at most 0.10;
  2. it has the expected sign;
  3. it is material: at least 0.25 points per standard deviation, or at least 1 point of probability of clearing break-even.
- **Data-found signals** need |t| ≥ 3 on K.
- **Coverage:** fewer than 30 artists or 4 weeks of data gives "can't tell".

**Rules fixed before the revised results** (D-038):
- **Knife-edge flag:** the adjusted p recomputed with degrees of freedom equal to the number of weeks that hold 90% of the rows. The data spans up to 56 weeks, but most rows sit in 6 to 18 of them.
- **Drop rule:** a passing signal is recommended for dropping if, on K alone, within artist or untrimmed, its estimate has the opposite sign or is under a third of the headline.

## 3.B Results

Each cell shows the effect in points per standard deviation (or the group gap for dummies), then (t), then [the adjusted p].

**Table 3.1. Forecast track, both halves (244 artists).**

| Signal | Code | 1 day | 1 week | 2 weeks | Verdict (pre-registered rule) |
|---|---|---|---|---|---|
| Spotify listener growth | S02 | +0.08 (+2.5) [0.070] | +0.53 (+3.4) [0.009] | +1.25 (+3.0) [0.025] | passes; in development only, confirmation only in time |
| Follower growth index | S03 | -0.01 (-0.1) [0.994] | -0.03 (-0.1) [0.994] | +0.12 (+0.1) [0.994] | rejected |
| Wikipedia views, 1-week growth | S04_1w | +0.07 (+1.5) [0.295] | -0.15 (-0.9) [0.571] | -0.30 (-1.4) [0.304] | rejected |
| Wikipedia views, 4-week growth | S04_4w | -0.01 (-0.2) [0.994] | -0.20 (-0.9) [0.588] | -0.26 (-0.6) [0.751] | rejected |
| Google Trends change | S05 | +0.00 (+0.0) [0.994] | +0.41 (+1.5) [0.327] | +0.65 (+1.1) [0.539] | rejected |
| Listing-count change (past week) | S06 | -0.20 (-5.0) [<0.001] | -0.51 (-2.0) [0.154] | -0.67 (-1.9) [0.160] | rejected (significant at 1 day but below the bar) |
| Listings / venue capacity | S07 | +0.05 (+1.5) [0.282] | +0.29 (+1.0) [0.517] | +0.46 (+0.9) [0.571] | rejected |
| Small venue (vs large) | S09 | -0.30 (-1.9) [0.167] | +0.29 (+0.2) [0.994] | +0.54 (+0.2) [0.994] | rejected |
| Weekend show | S10 | -0.01 (-0.3) [0.970] | -0.08 (-0.3) [0.948] | -0.60 (-1.5) [0.295] | rejected |
| US show (vs Canada) | S13_us | -0.13 (-1.2) [0.402] | +0.12 (+0.1) [0.994] | -0.00 (-0.0) [0.999] | rejected |
| Last week's price move | S18 | -0.11 (-2.1) [0.125] | -0.66 (-2.3) [0.093] | -1.08 (-2.3) [0.093] | passes; in development only, confirmation only in time |
| Cheapest-to-median gap | S19 | -0.51 (-6.2) [<0.001] | -2.06 (-6.6) [<0.001] | -3.45 (-6.9) [<0.001] | passes |
| Completed-sales volume | S20 | -0.00 (-0.0) [0.994] | +0.22 (+0.4) [0.948] | +1.58 (+2.6) [0.147] | rejected (after the look-ahead fix, D-049, D-050) |
| Other shows, same city and month | S23 | +0.02 (+0.9) [0.573] | -0.07 (-0.4) [0.948] | -0.03 (-0.1) [0.994] | rejected |

**Table 3.2. Driver track (not tradable).**

| Signal | Code | 1 day | 1 week | 2 weeks | Verdict (pre-registered rule) |
|---|---|---|---|---|---|
| Spotify listener change, same window | dS02 | +0.05 (+2.0) [0.154] | +0.37 (+2.9) [0.029] | +0.67 (+2.8) [0.034] | passes; in development only, confirmation only in time (dropped at G3, D-042) |
| Follower change, same window | dS03 | +0.02 (+0.6) [0.751] | +0.53 (+2.4) [0.089] | +0.88 (+1.9) [0.167] | passes; in development only, confirmation only in time |
| Wikipedia change, same window | dS04 | -0.02 (-0.6) [0.769] | +0.29 (+1.2) [0.439] | +0.40 (+1.6) [0.263] | rejected |
| Listing-count change, same window | dS06 | -0.86 (-8.2) [<0.001] | -2.76 (-5.8) [<0.001] | -3.38 (-3.8) [0.004] | passes; in development only, confirmation only in time |

**Table 3.3. Data-found signal, confirmation half only** (|t| ≥ 3 needed; unadjusted p).

| Signal | Code | 1 day | 1 week | 2 weeks | Verdict |
|---|---|---|---|---|---|
| Time to sell | S26 | +0.06 (+1.2) [0.262] | +0.07 (+0.2) [0.878] | -0.16 (-0.2) [0.876] | rejected (78 artists, 8 weeks at 1 day) |

**Table 3.4. Seat premia on completed sales.** Log points × 100, with the ratio in brackets.

| Test | Premium | t | p | Sales | Artists | Events | Status |
|---|---|---|---|---|---|---|---|
| S14: GA vs reserved, same event-day (X+K) | +43.4 (ratio +54%) | 3.23 | adjusted 0.014 | 5,093 | 38 | 94 | passes |
| S14 on K | +58.9 | 5.04 | unadjusted <0.001 | 2,810 | 19 | 41 | can't tell (under 30 artists) |
| S14, GA not on the floor or pit (X+K) | +10.5 | 0.73 | unadjusted 0.473 | 1,012 | 23 | 33 | can't tell |
| S14, floor GA vs reserved floor (X+K) | -2.5 | -0.50 | unadjusted 0.625 | 318 | 13 | 23 | can't tell |
| S15: rows 1 to 5 vs the section-day median (X+K) | +7.2 (ratio +7.4%) | 3.87 | not in family | 209 | 27 | 49 | can't tell (under 30 artists) |
| S15 on K | +5.7 | 4.01 | unadjusted 0.002 | 99 | 13 | 23 | can't tell |

![Figure 4. Stage 3: one-week effect of each pre-registered signal, with unadjusted 95% intervals (they do not include the correction for testing 55 hypotheses). Dotted lines mark the 0.25-point materiality bar](figures/stage3_effects_1w.png)

*Figure 4. Stage 3: one-week effect of each pre-registered signal, with unadjusted 95% intervals (they do not include the correction for testing 55 hypotheses). Dotted lines mark the 0.25-point materiality bar*

**In plain English:**
- **S19:** a cheapest-to-median gap one standard deviation wider than usual comes before a median ask about 2.1% lower one week later, against similar shows at the same point in their countdown.
- **S18:** a show whose median rose one standard deviation more than usual last week ends the next week about 0.7% lower.
- **S02:** an artist whose Spotify listeners grew one standard deviation faster over four weeks (measured a week ago) sees their shows' median ask rise about 0.5% more over the next week.
- **dS06:** in a week when a show's listings grow one standard deviation more than usual, its median ask falls about 2.8% in that same week.

**Break-even.** On all rows, 3.5% of 1-day changes, 10.7% of 1-week changes and 14.8% of 2-week changes clear the 7.5% break-even. Table 3.5 shows how each signal shifts that probability. It is descriptive: the probability depends on how widely prices move as well as on their average.

**Table 3.5. Probability of clearing break-even:** points of probability per standard deviation, [unadjusted p].

| Signal | 1 day | 1 week | 2 weeks |
|---|---|---|---|
| S02 | -0.52 [0.002] | -0.64 [0.132] | +1.13 [0.352] |
| S03 | -0.03 [0.904] | +0.90 [0.280] | +2.20 [0.140] |
| S04_1w | -0.11 [0.530] | -0.33 [0.417] | -0.09 [0.863] |
| S04_4w | +0.05 [0.690] | +0.20 [0.697] | -0.18 [0.811] |
| S05 | -0.21 [0.187] | +0.24 [0.727] | +0.25 [0.838] |
| S06 | -0.14 [0.359] | -1.00 [0.067] | -1.81 [0.004] |
| S07 | -1.64 [<0.001] | -4.50 [<0.001] | -5.81 [<0.001] |
| S09 | +0.60 [0.601] | -2.70 [0.455] | -4.64 [0.328] |
| S10 | -0.14 [0.590] | +0.01 [0.988] | -0.36 [0.759] |
| S13_us | -2.04 [<0.001] | -4.51 [0.027] | -3.84 [0.254] |
| S18 | -0.68 [<0.001] | -1.97 [0.001] | -2.02 [0.024] |
| S19 | -0.35 [0.059] | -1.03 [0.042] | -2.31 [0.006] |
| S20 | +2.37 [<0.001] | +3.81 [0.014] | +6.89 [0.004] |
| S23 | +0.17 [0.229] | +1.69 [<0.001] | +1.64 [0.006] |
| dS02 | -0.39 [<0.001] | -0.29 [0.456] | +0.96 [0.142] |
| dS03 | +0.05 [0.740] | +1.49 [0.060] | +3.43 [0.004] |
| dS04 | -0.11 [0.408] | -0.06 [0.910] | +0.45 [0.573] |
| dS06 | -0.36 [0.142] | -2.63 [<0.001] | -3.80 [<0.001] |

**Notable rows:**
- **Listings relative to venue size (S07) and US shows (S13)** see big rises markedly less often, though their mean effects are not significant.
- **Competing shows (S23)** go against their expected sign.

## 3.C Robustness

**Knife-edge and drop rule.** Table 3.6 applies the two rules fixed in advance to every passing signal and horizon.

| Signal | Horizon | Headline adjusted p | Weeks holding 90% of rows | Adjusted p with that df | Knife-edge | K only | Fair check | Untrimmed | Drop rule |
|---|---|---|---|---|---|---|---|---|---|
| S02 | 7 days | 0.009 | 12 | 0.035 | no | +0.44 | +0.69 | +0.54 | no |
| S02 | 14 days | 0.025 | 16 | 0.051 | no | +0.69 | +0.88 | +1.14 | no |
| S18 | 7 days | 0.093 | 14 | 0.146 | yes | -0.84 | -1.26 | -1.04 | no |
| S18 | 14 days | 0.093 | 14 | 0.146 | yes | -1.14 | -1.98 | -1.51 | no |
| S19 | 1 day | <0.001 | 12 | <0.001 | no | -0.63 | -0.59 | -0.82 | no |
| S19 | 7 days | <0.001 | 14 | <0.001 | no | -2.02 | -2.56 | -2.47 | no |
| S19 | 14 days | <0.001 | 15 | <0.001 | no | -3.53 | -4.23 | -3.58 | no |
| dS02 | 7 days | 0.029 | 9 | 0.102 | yes | +0.04 | -0.06 | +0.32 | triggered |
| dS02 | 14 days | 0.034 | 8 | 0.122 | yes | -0.00 | +0.03 | +0.62 | triggered |
| dS03 | 7 days | 0.089 | 9 | 0.160 | yes | +0.40 | +0.55 | +0.45 | no |
| dS06 | 1 day | <0.001 | 12 | <0.001 | no | -0.87 | -0.69 | -1.40 | no |
| dS06 | 7 days | <0.001 | 14 | <0.001 | no | -1.87 | -1.69 | -4.83 | no |
| dS06 | 14 days | 0.004 | 14 | 0.018 | no | -2.06 | -2.08 | -4.68 | no |

**Further checks.** Table 3.7 shows the passing signals and S06 on the confirmation half alone, within artist, untrimmed and measured a day earlier.

| Signal | h | Headline, X+K | K only | Fair check | Untrimmed | Extra |
|---|---|---|---|---|---|---|
| S19 | 1 | -0.51 (-6.2) | -0.63 (-5.7) [<0.001] | -0.59 (-8.7) [<0.001] | -0.82 (-4.0) [<0.001] | a day earlier: -0.29 (-6.0) [<0.001] |
| S19 | 7 | -2.06 (-6.6) | -2.02 (-6.8) [<0.001] | -2.56 (-8.2) [<0.001] | -2.47 (-4.4) [<0.001] | a day earlier: -1.67 (-7.0) [<0.001] |
| S19 | 14 | -3.45 (-6.9) | -3.53 (-5.3) [<0.001] | -4.23 (-8.3) [<0.001] | -3.58 (-4.9) [<0.001] | a day earlier: -3.10 (-7.1) [<0.001] |
| S18 | 1 | -0.11 (-2.1) | -0.16 (-2.5) [0.017] | -0.26 (-5.2) [<0.001] | -0.33 (-3.6) [<0.001] | a day earlier: -0.09 (-2.3) [0.027] |
| S18 | 7 | -0.66 (-2.3) | -0.84 (-2.3) [0.026] | -1.26 (-4.8) [<0.001] | -1.04 (-2.8) [0.007] | a day earlier: -0.53 (-2.3) [0.029] |
| S18 | 14 | -1.08 (-2.3) | -1.14 (-2.5) [0.016] | -1.98 (-5.6) [<0.001] | -1.51 (-2.8) [0.007] | a day earlier: -0.78 (-2.3) [0.029] |
| S02 | 1 | +0.08 (+2.5) | +0.09 (+2.0) [0.049] | +0.08 (+0.9) [0.362] | +0.10 (+1.9) [0.070] |  |
| S02 | 7 | +0.53 (+3.4) | +0.44 (+2.3) [0.026] | +0.69 (+1.8) [0.075] | +0.54 (+3.0) [0.005] |  |
| S02 | 14 | +1.25 (+3.0) | +0.69 (+1.0) [0.341] | +0.88 (+1.3) [0.208] | +1.14 (+2.5) [0.017] |  |
| S20 | 1 | -0.00 (-0.0) | +0.06 (+0.5) [0.603] | -0.04 (-0.5) [0.664] | +0.13 (+0.8) [0.471] |  |
| S20 | 7 | +0.22 (+0.4) | +1.01 (+1.1) [0.302] | +0.54 (+1.0) [0.344] | -0.18 (-0.4) [0.706] |  |
| S20 | 14 | +1.58 (+2.6) | +2.24 (+3.8) [0.013] | +1.76 (+2.5) [0.053] | +0.70 (+0.7) [0.524] |  |
| dS06 | 1 | -0.86 (-8.2) | -0.87 (-6.1) [<0.001] | -0.69 (-7.5) [<0.001] | -1.40 (-4.1) [<0.001] | on the cheapest ask: -1.23 (-21.7) [<0.001] |
| dS06 | 7 | -2.76 (-5.8) | -1.87 (-4.4) [<0.001] | -1.69 (-5.2) [<0.001] | -4.83 (-6.8) [<0.001] | on the cheapest ask: -3.26 (-11.6) [<0.001] |
| dS06 | 14 | -3.38 (-3.8) | -2.06 (-2.4) [0.023] | -2.08 (-3.3) [0.002] | -4.68 (-3.9) [<0.001] | on the cheapest ask: -4.78 (-12.1) [<0.001] |
| dS03 | 1 | +0.02 (+0.6) | +0.04 (+0.7) [0.504] | +0.03 (+0.6) [0.548] | +0.11 (+1.4) [0.156] |  |
| dS03 | 7 | +0.53 (+2.4) | +0.40 (+1.7) [0.102] | +0.55 (+2.6) [0.013] | +0.45 (+1.7) [0.101] |  |
| dS03 | 14 | +0.88 (+1.9) | +1.06 (+1.9) [0.068] | +1.09 (+2.7) [0.010] | +0.98 (+1.9) [0.058] |  |
| dS02 | 1 | +0.05 (+2.0) | -0.03 (-0.4) [0.708] | +0.05 (+0.9) [0.351] | +0.03 (+0.9) [0.390] |  |
| dS02 | 7 | +0.37 (+2.9) | +0.04 (+0.2) [0.809] | -0.06 (-0.2) [0.832] | +0.32 (+2.4) [0.020] |  |
| dS02 | 14 | +0.67 (+2.8) | -0.00 (-0.0) [0.996] | +0.03 (+0.1) [0.953] | +0.62 (+2.5) [0.018] |  |
| S06 | 1 | -0.20 (-5.0) | -0.18 (-4.6) [<0.001] | -0.12 (-3.2) [0.003] | -0.30 (-3.8) [<0.001] |  |
| S06 | 7 | -0.51 (-2.0) | -0.81 (-2.3) [0.027] | -0.41 (-1.2) [0.229] | -0.43 (-0.8) [0.412] |  |
| S06 | 14 | -0.67 (-1.9) | -1.08 (-2.2) [0.033] | -0.58 (-1.3) [0.197] | -0.63 (-1.0) [0.300] |  |

**Checks added after the first referee round** (Table 3.8):
- the change in the cheapest ask as the target;
- origin-date effects instead of month effects;
- the exploration half alone;
- live collection only;
- the S19 shared-price checks.

| Check | Signal | 1 day | 1 week | 2 weeks |
|---|---|---|---|---|
| Cheapest-ask target | S19 | +0.29 (+4.4) [<0.001] | +1.22 (+2.6) [0.012] | +1.89 (+2.2) [0.036] |
| Cheapest-ask target | S18 | +0.14 (+4.4) [<0.001] | +0.10 (+0.3) [0.789] | -0.07 (-0.2) [0.852] |
| Cheapest-ask target | S02 | +0.04 (+0.8) [0.438] | +0.54 (+2.0) [0.055] | +1.12 (+3.0) [0.004] |
| Cheapest-ask target | S20 | +0.28 (+3.1) [0.017] | +0.50 (+0.7) [0.517] | +1.56 (+2.4) [0.060] |
| Common rows | S19 | -0.44 (-6.2) [<0.001] | -2.00 (-6.6) [<0.001] | -3.48 (-6.9) [<0.001] |
| Common rows, a day earlier | S19_skip | -0.29 (-5.9) [<0.001] | -1.61 (-6.6) [<0.001] | -3.00 (-6.7) [<0.001] |
| With S18 as control | S19 | -0.24 (-8.5) [<0.001] | -1.26 (-6.7) [<0.001] | -2.42 (-6.5) [<0.001] |
| Target from t+1 | S19 |  | -1.36 (-6.5) [<0.001] | -2.54 (-7.0) [<0.001] |
| Target from t+1 | S18 |  | -0.37 (-1.4) [0.174] | -0.90 (-2.3) [0.027] |
| Origin-date effects | S19 | -0.51 (-6.2) [<0.001] | -2.07 (-6.7) [<0.001] | -3.45 (-7.0) [<0.001] |
| Origin-date effects | S18 | -0.12 (-2.2) [0.030] | -0.68 (-2.4) [0.023] | -1.10 (-2.3) [0.026] |
| Origin-date effects | S02 | +0.08 (+2.6) [0.011] | +0.57 (+3.4) [0.001] | +1.25 (+3.1) [0.003] |
| Origin-date effects | S20 | +0.00 (+0.0) [0.978] | +0.26 (+0.5) [0.649] | +1.61 (+2.7) [0.043] |
| Origin-date effects | dS06 | -0.85 (-8.0) [<0.001] | -2.74 (-5.8) [<0.001] | -3.36 (-3.8) [<0.001] |
| Origin-date effects | dS03 | +0.02 (+0.6) [0.570] | +0.53 (+2.3) [0.023] | +0.85 (+1.8) [0.076] |
| Origin-date effects | dS02 | +0.05 (+2.1) [0.042] | +0.39 (+3.3) [0.002] | +0.67 (+2.8) [0.007] |
| X only | S19 | -0.43 (-4.3) [<0.001] | -2.13 (-4.0) [<0.001] | -3.42 (-4.7) [<0.001] |
| X only | S18 | -0.07 (-1.0) [0.325] | -0.53 (-1.4) [0.177] | -1.06 (-2.0) [0.055] |
| X only | S02 | +0.08 (+1.9) [0.061] | +0.67 (+2.9) [0.006] | +1.79 (+3.2) [0.003] |
| X only | S20 | -0.08 (-0.8) [0.439] | -0.70 (-1.6) [0.153] | +1.02 (+0.9) [0.417] |
| X only | dS06 | -0.84 (-6.4) [<0.001] | -3.71 (-5.3) [<0.001] | -4.52 (-3.9) [<0.001] |
| X only | dS03 | +0.01 (+0.2) [0.874] | +0.53 (+1.6) [0.114] | +0.53 (+0.8) [0.447] |
| X only | dS02 | +0.07 (+2.7) [0.011] | +0.55 (+3.2) [0.003] | +1.06 (+3.3) [0.002] |
| Live collection only (last 11 days) | S19 | -0.50 (-3.8) [0.165] thin |  |  |
| Live collection only (last 11 days) | S18 | -0.22 (-1.2) [0.453] thin |  |  |
| Live collection only (last 11 days) | S02 | +0.10 (+1.7) [0.340] thin |  |  |
| Live collection only (last 11 days) | dS06 | -1.31 (-2.6) [0.231] thin |  |  |
| Driscoll-Kraay, 5 lags | S18 | -0.11 (-2.1) [0.039] |  |  |
| Driscoll-Kraay, 5 lags | dS03 | +0.02 (+0.7) [0.513] |  |  |
| Sales in (t-8, t-1] | S20 | | | +1.48 (+2.0) [0.107] |
| Cheapest-ask target, common rows (D-040) | S19 | +0.28 (+3.9) [<0.001] | +1.16 (+2.4) [0.018] | +1.78 (+2.0) [0.051] |
| Cheapest-ask target, common rows, a day earlier (D-040) | S19_skip | +0.20 (+3.3) [0.002] | +0.97 (+2.1) [0.041] | +1.55 (+1.8) [0.079] |
| Cheapest-ask target from t+1 (D-040) | S19 | | +1.07 (+3.1) [0.004] | +1.76 (+2.2) [0.032] |

**What the robustness says, signal by signal:**
- **S19 (the gap)** survives every variant. Part of its headline is short-lived noise shared with the day-t price: measured a day earlier, with last week's move as a control, or with the target starting the next day, it shrinks to about −1.3 to −1.6 points (t of −6.5 or beyond). **Against the cheapest ask the sign flips:** +1.22 at one week (t 2.6), and +0.97 to +1.16 after the same shared-price checks. So a wide gap predicts the typical asking price falling and, with weaker evidence, the entry price rising. That half rests on t-ratios of 2 to 3 against 6 to 7 on the median side, is outside the corrected family, and at 2 weeks reaches p 0.079 when the gap is measured a day earlier. In the live-collection-only check (11 days) the median result is too thin to tell (p 0.165).
- **S18 (last week's move)** is knife-edge (adjusted p 0.146 under the stricter count), stronger on K than on X, and has no effect on the cheapest ask at 1 or 2 weeks. That reads more like temporary composition moves in the median than an overreaction a buyer could exploit.
- **S02 (Spotify growth)** survives the stricter count (adjusted p 0.035), origin-date effects, both halves at one week, and raises the cheapest ask too. It weakens at 2 weeks on K.
- **dS06 (listing growth, same week)** holds everywhere. It is at least as strong on the cheapest ask, the price most exposed to mechanics (new listings can undercut it), so supply and mechanics can't yet be told apart.
- **dS03 (follower growth, same week)** is knife-edge (0.160) but consistent in sign and size.
- **dS02 (Spotify change, same week)** is near zero on K and with one weight per artist, so the drop rule fires.
- **GA (S14):**
  - **What it measures:** 75% of the GA sales are floor or pit standing near the stage.
  - **Separating location from mechanism:** GA off the floor (+10.5, 23 artists) and floor GA against reserved floor seats (−2.5, 13 artists) are too thin to tell location apart from the registered "GA trades more easily" mechanism.

## 3.D Segmentation by genre and artist size

At G3 the principal investigator asked whether the relationships hold within genres, with Simpson's paradox in mind: a relationship can hold in pooled data and reverse inside every subgroup when groups differ in both signal and outcome.

**The groups,** set before any result (D-041):
- **genre,** from the artist's category, in 5 groups: Rock (with metal, alternative and folk) 67 artists, Country 34, Hip-Hop/R&B 43, Pop/Dance 41, Other 59;
- **artist size,** from Spotify listener terciles across the platform's whole tier table: small up to 2.0 million, medium up to 9.0 million, large; 113 artists have no listener count.

**Table 3.9. Segmentation:** points per standard deviation (t), robustness only.

| Signal, horizon | Pooled | With genre effects | Rock | Country | Hip-Hop/R&B | Pop/Dance | Other | Genre heterogeneity p | Size: small | Size: medium | Size: large | Size: unknown | Size heterogeneity p | Simpson flag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S19, 1 days | -0.51 (-6.2) | -0.52 (-6.9) | -0.59 (-5.2) | -0.57 (-2.6) | -0.69 (-4.5) | -0.29 (-2.5) | -0.57 (-5.4) | 0.209 | -0.52 (-3.5) | -0.46 (-4.8) | -0.45 (-2.8) | -0.69 (-4.1) | 0.663 | no |
| S19, 7 days | -2.06 (-6.6) | -2.11 (-6.7) | -2.24 (-5.3) | -2.53 (-1.5) | -3.52 (-5.7) | -1.24 (-3.2) | -2.32 (-3.7) | 0.031 | -1.75 (-2.5) | -2.85 (-4.0) | -1.62 (-4.2) | -2.76 (-3.5) | 0.334 | no |
| S19, 14 days | -3.45 (-6.9) | -3.52 (-6.9) | -3.55 (-5.0) | -4.53 (-1.8) | -5.62 (-5.3) | -2.23 (-3.0) | -4.31 (-4.0) | 0.111 | -3.03 (-2.4) | -4.35 (-3.8) | -3.10 (-4.3) | -4.52 (-4.2) | 0.605 | no |
| S02, 7 days | +0.53 (+3.4) | +0.53 (+3.4) | +0.75 (+2.3) | +2.75 (+1.4) | +0.64 (+1.3) | +0.27 (+0.9) | -0.05 (-0.2) | 0.266 | +0.74 (+2.0) | +1.29 (+2.6) | +0.29 (+1.4) | +0.46 (+0.6) | 0.252 | no |
| S02, 14 days | +1.25 (+3.0) | +1.19 (+2.6) | +1.33 (+1.6) | +8.30 (+1.9) | +1.62 (+1.4) | +0.96 (+1.5) | +0.02 (+0.0) | 0.389 | can't tell | +2.67 (+2.8) | +0.67 (+1.5) | +0.82 (+0.8) | 0.164 | no |
| S18, 7 days | -0.66 (-2.3) | -0.67 (-2.3) | -0.87 (-2.9) | +0.12 (+0.1) | -2.18 (-3.1) | -0.20 (-0.5) | -0.45 (-1.0) | 0.132 | -1.42 (-2.4) | -0.14 (-0.3) | -0.90 (-1.9) | -0.74 (-2.1) | 0.437 | no |
| S18, 14 days | -1.08 (-2.3) | -1.10 (-2.4) | -1.69 (-3.8) | +0.17 (+0.1) | -2.46 (-2.8) | -0.53 (-1.0) | -0.62 (-0.9) | 0.168 | -2.99 (-2.8) | -0.66 (-0.9) | -0.87 (-1.9) | -0.94 (-1.8) | 0.289 | no |
| S20, 14 days | +1.58 (+2.6) | +1.61 (+2.9) | +1.88 (+2.2) | -3.01 (-0.9) | +1.86 (+1.4) | +2.05 (+1.4) | +1.33 (+0.5) | 0.670 | can't tell | -1.33 (-1.1) | +1.98 (+1.7) | +2.31 (+1.9) | 0.061 | no |
| dS06, 1 days | -0.86 (-8.2) | -0.86 (-8.1) | -0.65 (-5.0) | -1.38 (-5.4) | -1.26 (-3.9) | -0.88 (-3.2) | -0.69 (-4.7) | 0.054 | -1.08 (-5.7) | -0.72 (-3.6) | -0.92 (-4.6) | -0.74 (-4.4) | 0.484 | no |
| dS06, 7 days | -2.76 (-5.8) | -2.77 (-5.8) | -1.84 (-3.1) | -6.58 (-3.9) | -2.71 (-2.4) | -3.16 (-4.6) | -2.05 (-2.3) | 0.088 | -2.93 (-4.2) | -2.70 (-2.3) | -2.30 (-5.1) | -3.13 (-3.9) | 0.774 | no |
| dS06, 14 days | -3.38 (-3.8) | -3.38 (-3.8) | -2.29 (-2.1) | -6.97 (-2.2) | -2.35 (-1.4) | -5.36 (-6.3) | -1.66 (-1.1) | 0.062 | -3.77 (-4.1) | -3.44 (-2.0) | -3.13 (-3.5) | -2.67 (-2.0) | 0.913 | no |
| dS03, 7 days | +0.53 (+2.4) | +0.54 (+2.4) | +0.89 (+1.9) | +0.94 (+2.0) | +0.88 (+1.5) | +0.73 (+2.1) | -0.24 (-1.2) | 0.011 | -0.03 (-0.0) | +0.53 (+1.3) | +0.54 (+1.9) | +0.59 (+1.5) | 0.965 | no |

**What it shows:**
- **No Simpson's paradox.** Genre effects leave every estimate essentially unchanged; no flag is raised.
- **S19** has the same sign in every genre and size group. Its strength varies by genre (Pop/Dance −1.24, Hip-Hop/R&B −3.52 at one week; heterogeneity p 0.031).
- **S02** is clearest for medium (+1.29, t 2.6) and small (+0.74, t 2.0) artists, and weak for large ones (+0.29). That fits the idea that audience growth matters more for smaller audiences, but heterogeneity isn't significant (p 0.252).
- **S18** comes mostly from Hip-Hop/R&B and Rock.
- **Caution:** 24 heterogeneity tests were run, so about 1.2 would fall below 0.05 by chance; two did.

## 3.E Discussion: what the results say about why prices move

1. **The ask distribution corrects itself.** A median far above the cheapest ask means many listings priced well above what has to clear. The likely mechanism is that, as the show nears, those listings are cut or withdrawn (Sweeting 2012), while the cheapest tickets sell and the next-cheapest becomes the new floor. The effect grows with the horizon on both prices, which fits that story, but the data doesn't observe the cutting directly: that needs AQ's listing-level changes over a longer period. And it is internal to the market: it says how prices adjust, not why demand is high or low.
2. **Short-term moves in the median partly reverse,** but the result is borderline, much of it is the shared day-t price (it is not significant at one week when the target starts the next day: −0.37, t −1.4), and the cheapest ask doesn't reverse. That is more consistent with the composition effect than with an overreaction a buyer could use.
3. **Supply moves prices at the same time.** More listings, lower prices, in the same week; not tradable, and not yet separable from mechanics.
4. **Audience growth matters a little.** Lagged Spotify growth predicts both prices; the same-week follower change moves with them. The two patterns don't fit one simple story, and both are provisional.
5. **Attention, calendar and venue size** don't predict mean price changes once the countdown is controlled for, though US shows and shows with large supply relative to the room see big rises less often.
6. **Seat location matters for price levels.** The GA premium is large, and the front-row premium is clear but rests on too few artists. The owner's "real estate" view needs section- and row-level asks over time to be tested properly (Q-009).

## 3.F Gate G3

The principal investigator signed G3 on 2026-12-04, one decision at a time (D-041 to D-044, revised by D-050):
- **Passed:**
  - S19 (forecast);
  - S02 (forecast, provisional);
  - S18 (forecast, provisional, knife-edge);
  - dS06 (driver, provisional);
  - dS03 (driver, provisional, knife-edge);
  - S14 (seat level, mechanism open).
- **Rejected:**
  - dS02 (drop rule);
  - S20 (after the look-ahead correction of Section 4.D);
  - S03, S04 (both measures), S05, S06, S07, S09, S10, S13, S23, dS04;
  - the data-found S26.
- **Can't tell:** S15 (front rows; 27 artists, under the 30 required).
- **Seat-premium materiality bar:** 1%.

## 3.G Limitations

1. **One season.** About 90% of rows date from September to November 2026. The provisional signals can only be confirmed on the holdout or in the forward test.
2. **Mostly backfilled data:** 83% of 1-day, 90% of 1-week and 100% of 2-week rows. Collection mode is confounded with time, since live collection starts on 2026-11-18.
3. **Asks, not trades,** and the two asks (median, cheapest) can move in opposite directions. Which price matters for the business is an open question (Q-011).
4. **Few effective weeks,** hence the knife-edge flags.
5. **Seat tests** rest on near-show sales and few artists.
6. **Event facts are as of the snapshot:** 69 priced shows had a "rescheduled" or "postponed" status at some point.


---

# Section 4. Features (Stage 4)

**Abstract.** The signals that passed G3 are turned into model inputs ("features"). Each one must meet four conditions:
- known at the forecast date;
- free of the countdown and of market-wide moves;
- not redundant with the others;
- traceable to a tested hypothesis.

**The catalogue:** 32 features (27 from passing signals, plus 5 from the rejected S20, kept for the record). A default set of 8 was fixed by rule before any result:
- for forecasting: the cheapest-to-median gap, Spotify listener growth, the 1-day and 7-day price moves, a longer-term reversal index, and Spotify growth × small venue;
- as drivers: listing growth and follower growth over the same window.

**Gate G4** is automated, and its look-ahead test failed on its first run: it caught a flaw in the completed-sales signal that had been there since Stage 2. After the fix, every feature passes at three cutoff dates, on observation dates. The largest overlap between default features (VIF) is 1.97, against a limit of 10.

## 4.A Methods

All transforms are in `src/features.py`, fixed in the plan (`research/005-features/PLAN.md`, committed before any result).

- **Normalize (N):** a z-score among shows at the same point of their countdown on the same day. The programme's wording said "within the calendar week", but for daily forecasts a weekly cell would use later days of the same week, which is look-ahead (D-047).
- **Neutralize (R):** at each date, regress the signal on days-to-show bucket and venue-tier dummies and keep the residual. The daily intercept removes the market-wide level, so the feature can't secretly encode the countdown or a market move.
- **The autoregressive set** (requested by the principal investigator, D-039), same source only:
  - the median's own log change over the last 1, 7 and 14 days;
  - the median against its own 28-day average.
- **Combine rule:** a pair of default features with a rank correlation of at least 0.7 is replaced by an equal-weight index. It fired once: the 14-day move and the 28-day level (0.84) became the "longer-term index" (D-048).
- **Interactions:**
  - Spotify growth × small venue, from the owner's venue-size hypothesis;
  - Spotify growth × small or medium artist, labelled data-informed because Stage 3's segmentation suggested it. It gets no credit as evidence.
- **Cross-sections:** features are computed for every show-day in the price panel, not only rows with a later price change, so that the comparison group on date t is known on date t.

## 4.B The default feature set

| Feature | Signal (hypothesis) | What it is | Point-in-time rule | 1-week rows | Artists |
|---|---|---|---|---|---|
| S19_R | S19 (H19) | residual of log(median/cheapest) on bucket and tier dummies, per origin date | same-day prices; same-date cross-section | 11,520 | 223 |
| S02_R | S02 (H2) | residual of 4-week log growth of Spotify listeners (lag 7) | audience data up to t-7 | 6,913 | 175 |
| S18_r1_R | S18 (H18) | S18_r1 neutralized | prices up to t | 11,481 | 216 |
| S18_r7_R | S18 (H18) | S18_r7 neutralized | prices up to t | 9,082 | 173 |
| S18_long_idx | S18 (H18) | mean of the within-date z-scores of S18_r14_R and S18_lvl_R | prices up to t; same-date cross-section | 7,759 | 161 |
| S02xSmall | S02 (H2 x H6) | S02_R x small venue (under 5,000 seats) | audience data up to t-7; static venue | 6,913 | 175 |
| dS06_N | dS06 (H4) | z-score of the listing change over [t, t+h] within horizon x bucket x date | driver: uses the target window by design | 11,836 | 223 |
| dS03_N | dS03 (H2) | z-score of the follower change over [t, t+h] within horizon x bucket x date | driver: uses the target window by design | 9,559 | 175 |

The full catalogue, with coverage at each horizon, is `research/005-features/outputs/2026-11-29/feature_catalogue.csv`.

## 4.C Gate G4

1. **Point in time (the truncation test).**
   - **How it works:** every feature is rebuilt from the raw tables cut off at 2026-10-15, 2026-11-10 and 2026-11-20. For every date before the cutoff, each feature must equal its full-data value.
   - **The result:** all forecast features match on 38,297, 70,791 and 85,242 show-days; all driver features match on rows whose window ended before the cutoff.
   - **The first run failed** (Section 4.D).
   - **What it doesn't prove:** the test works on the dates printed on the data. The archive before 2026-11-17 was backfilled: all of it was fetched on or after that day, a median of 19 days after its date (31 days for the Vivid rows used here). And 735 of 942 Vivid series rows dated 2026-11-18 to 2026-11-20 were fetched after 2026-11-20. So the test proves the code uses no later-dated row, not that every value was available in real time (D-051). A test on fetch times inside the live window is planned for Stage 7.
2. **Embargo.** A helper keeps a training row only if its outcome is known by the forecast date; it has a unit test and is applied for real in Stage 5.
3. **Redundancy (VIF ≤ 10).** On complete cases, with countdown and venue controls:

| Horizon | Rows | S19_R | S02_R | S18_r1_R | S18_r7_R | S18_long_idx | S02xSmall |
|---|---|---|---|---|---|---|---|
| 1 day | 35,046 | 1.02 | 1.04 | 1.17 | 1.97 | 1.85 | 1.05 |
| 7 days | 4,376 | 1.01 | 1.04 | 1.09 | 1.94 | 1.88 | 1.04 |
| 14 days | 3,203 | 1.02 | 1.06 | 1.07 | 1.86 | 1.83 | 1.05 |

   For the drivers, the VIF is 1.00 and 1.01 (9,559 rows). Before the combine rule, the maximum was 7.29.
4. **Traceability.** Every feature usable in a model traces to a hypothesis that passed G3 (asserted in code). The 5 S20 features are kept for the record and can't enter a model.

## 4.D The look-ahead the test found

**The flaw.** The completed-sales signal (S20) set a show's value to 0, rather than missing, if the show had *any* sale in the snapshot, including sales after the forecast date. A show whose first sale came later was scored "0 sales" before then. That is a use of future information, present since Stage 2.

**The fix (D-049).** S20 now exists from a show's first recorded sale on, using only sales dated on or before the forecast date. The rejected alternative was "0 for every show after the sales feed started": the tracking table only goes back to 2026-11-17, so whether a show's sales were being collected earlier is unknowable.

**The consequences:**
- **Stage 2:** every statement about S20 still holds (Section 2.H).
- **Stage 3:** at 2 weeks, S20's adjusted p went from 0.013 to 0.147, on 1,679 rows instead of 6,337. It no longer passes, and the principal investigator rejected it (D-050). Sixteen tests are significant instead of 17. No other verdict changed, and other adjusted p-values moved by at most 0.019.
- **A smaller issue:** the artist-size groups were computed over the artists in the sample, so they shifted with it. They now use the whole platform tier table.

## 4.E Diagnostics

For each feature, Table 4.3 repeats Stage 3's regression: points of price change per standard deviation (t), both halves. **These numbers are descriptive.** They were never used to choose features: doing so across 96 variants would be data mining.

| Feature | Default | 1 day | 1 week | 2 weeks |
|---|---|---|---|---|
| S19_R | yes | -0.45 (-6.1) | -1.78 (-6.7) | -2.96 (-7.1) |
| S02_R | yes | +0.10 (+3.5) | +0.64 (+3.8) | +1.00 (+2.6) |
| S18_r1_R | yes | -0.20 (-2.6) | -0.05 (-0.1) | +0.07 (+0.1) |
| S18_r7_R | yes | -0.12 (-2.5) | -0.66 (-2.4) | -1.09 (-2.3) |
| S18_long_idx | yes | -0.20 (-5.0) | -0.83 (-3.9) | -1.33 (-3.7) |
| S02xSmall | yes | +0.04 (+1.4) | +0.37 (+1.9) | +0.44 (+1.0) |
| dS06_N | yes | -0.76 (-8.8) | -2.43 (-6.7) | -2.93 (-3.8) |
| dS03_N | yes | +0.00 (+0.1) | +0.29 (+1.4) | +0.64 (+1.7) |
| S19_N | no | -0.46 (-7.1) | -1.87 (-8.0) | -3.14 (-7.8) |
| S19_ma7_R | no | -0.21 (-6.8) | -1.44 (-7.4) | -2.47 (-7.3) |
| S02_lag14 | no | +0.07 (+2.2) | +0.49 (+3.4) | +0.86 (+1.6) |
| S02xSizeSM | no | +0.08 (+3.1) | +0.62 (+3.7) | +0.94 (+3.5) |
| S18_r14_R | no | -0.16 (-4.8) | -0.75 (-3.6) | -1.31 (-3.8) |
| S18_lvl_R | no | -0.22 (-5.3) | -0.92 (-4.2) | -1.34 (-3.7) |
| S20_R | no | +0.01 (+0.1) | +0.26 (+0.5) | +1.57 (+2.7) |
| S20_prev | no | -0.05 (-0.2) | +0.77 (+2.0) | +1.48 (+2.0) |

**Readings:**
- **The gap feature** keeps its strength when neutralized (−1.78, t −6.7 at one week).
- **The longer-term reversal index** is clearer than last week's move; the 1-day move matters only at 1 day.
- **Follower change** is weak once each show is compared with others on the same day.
- **Missing values:** on complete cases, the six forecast features keep 4,376 of 11,836 one-week rows, from 128 of 223 artists. Spotify data (175 artists) and the longer-term index (which needs 14 days of history) are the limits, so Stage 5 must handle missing values explicitly.

## 4.F Limitations

1. **Point in time on observation dates only** (Section 4.C).
2. **Static tables** (show dates, venue capacity, artist size) are as of the snapshot, which makes the data-informed size interaction not point in time. It is not in the default set.
3. **Neutralizing removes the market-wide level** of each signal. If that level carried information, the default set loses it (the base variants keep it).
4. **The diagnostics are in-sample** and repeat Stage 3's test 96 times. They are counted as trials, not as evidence.


---

# Section 5. Conclusions and next steps

**Where the answer stands.** Against the problem statement (Section 0.A):
1. **Statistically relevant signals.** One market-structure signal is robust: the gap between the median and the cheapest ask, which predicts that the gap closes. Spotify listener growth, short-term reversal, same-week listing growth and same-week follower growth pass but await confirmation in time (reversal and follower growth are also borderline). Most attention, calendar and venue signals are not relevant to price *changes*.
2. **Explainable models.** The eight inputs are ready. No model exists yet.
3. **Underlying reasons.**
   - **The likeliest mechanism** is that sellers adjust an over-stretched ask distribution as the show approaches. The data fits it but doesn't observe it directly.
   - **Demand (audience growth)** and **supply (new listings)** leave smaller or same-week traces.
   - **Seat location** matters for price levels.

**What it means for the business today.** Nothing clears the 7.5% break-even on its own: the largest forecasting effect is about 2% a week for a typical difference between shows. A seller should read the gap result as "an ask far above the cheapest ticket tends not to hold". For a buyer there is weaker evidence that the entry price tends to rise when the gap is wide, which still needs confirming. Whether combining the signals clears break-even for the best-ranked shows is the question for Stages 5 to 7.

**Next steps, in order:**
1. **Stage 5, in-sample models.** The smallest explainable model on the default features:
   - fitted walk-forward with the embargo;
   - compared with three benchmarks: "no change", the lifecycle curve and an autoregressive benchmark (D-039);
   - with an explicit rule for missing values.
2. **Stage 6, out-of-sample.** The principal investigator opens the holdout of data after 2026-11-29, once. This is also where the provisional signals are confirmed or rejected.
3. **Stage 7, robustness and the forward test.** Decay, stability by segment and collection mode, a fetch-time look-ahead test, and the **daily ranking**. Each morning, after the data delivery, every live show is scored and the ranking committed before outcomes are known, in shadow mode until G7.
   - **Still open:** which buy price and which sell price define the gain (Q-011). Stage 3 shows the two asks can move in opposite directions.
4. **Data that would change the answer:**
   - the 212-concert history (Q-003);
   - venue capacities (Q-004);
   - longer and Canadian price histories (Q-008);
   - seat-level asks over time (Q-009);
   - possibly DataIQ (Automatiq), whose sales feed and cross-marketplace price history are under assessment (Q-012).


---

# References

- Benjamini, Y. and Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society, Series B*, 57(1), 289-300.
- Cameron, A. C., Gelbach, J. B. and Miller, D. L. (2011). Robust inference with multiway clustering. *Journal of Business and Economic Statistics*, 29(2), 238-249.
- Courty, P. (2003). Some economics of ticket resale. *Journal of Economic Perspectives*, 17(2), 85-97.
- Driscoll, J. C. and Kraay, A. C. (1998). Consistent covariance matrix estimation with spatially dependent panel data. *Review of Economics and Statistics*, 80(4), 549-560.
- Eurostat (2013). *Handbook on Residential Property Prices Indices (RPPIs)*. Publications Office of the European Union.
- Grossman, S. J. and Miller, M. H. (1988). Liquidity and market structure. *Journal of Finance*, 43(3), 617-633.
- Harvey, C. R., Liu, Y. and Zhu, H. (2016). ... and the cross-section of expected returns. *Review of Financial Studies*, 29(1), 5-68.
- Jegadeesh, N. (1990). Evidence of predictable behavior of security returns. *Journal of Finance*, 45(3), 881-898.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *Quarterly Journal of Economics*, 105(1), 1-28.
- Leslie, P. and Sorensen, A. (2014). Resale and rent-seeking: an application to ticket markets. *Review of Economic Studies*, 81(1), 266-300.
- Petersen, M. A. (2009). Estimating standard errors in finance panel data sets: comparing approaches. *Review of Financial Studies*, 22(1), 435-480.
- Quant Enthusiasts (2026). How quant hedge funds actually build and vet trading signals. Substack, 13 April 2026. A secondary source, cited only for the rule of thumb that an IC of about 0.05 is meaningful in equity research; the programme's stage design draws on it.
- Rosen, S. (1974). Hedonic prices and implicit markets: product differentiation in pure competition. *Journal of Political Economy*, 82(1), 34-55.
- Sweeting, A. (2012). Dynamic pricing behavior in perishable goods markets: evidence from secondary markets for Major League Baseball tickets. *Journal of Political Economy*, 120(6), 1133-1172.

Page ranges are cited from memory and not verified against the journals.

---

# Appendices

## Appendix A. Glossary

| Term | Meaning |
|---|---|
| AQ (Automatiq) | A wholesale, broker-to-broker ticket marketplace, where the owner buys. Its listing tables store prices in cents |
| Ask | The price a seller asks on a listing |
| Busy week | A forecast Monday with at least 100 scoreable forecasts (Section 1.E) |
| Backfill | History fetched after the fact (most of it on 2026-11-17), as opposed to collected day by day ("live", from 2026-11-18) |
| Benjamini-Hochberg (BH) | A correction for testing many hypotheses at once. Among results called significant, on average at most q (here 10%) are false alarms |
| Break-even | The price rise needed to cover the 6.8% seller fee: about 7.3% for an immediate resale, about 7.5% with a week of financing |
| Cheapest ask | The lowest asking price for a show at a moment ("floor" or "get-in" in Ticker's terms) |
| Composition effect | A median that moves because the mix of listings changed, not because any seller changed a price |
| Driver vs forecast | A driver moves in the same window as the price (explains, not tradable); a forecast is known before the price change |
| Embargo | In a fair forecast test, a model is fitted only on past examples whose answer was already known at the forecast date |
| Embargo-testable | A busy Monday with at least 4 earlier busy Mondays whose answers were known by then |
| Exploration (X) / confirmation (K) | The two random halves of the artists: X to look for patterns, K kept aside to check them |
| Feature | A signal turned into a model input, with an exact formula and a rule on which data it may use |
| Gate (G0 to G7) | The check that closes each stage; supervised gates are signed by the principal investigator |
| GA (general admission) | Tickets without an assigned seat, often standing on the floor near the stage |
| Holdout (HO-001) | All data after 2026-11-29, locked until Stage 6 and opened once |
| IC (information coefficient) | The weekly rank correlation between a signal and the later price change, averaged over weeks |
| Knife-edge | A result that passes the multiple-testing correction normally but fails when only the weeks holding most of the data are counted as independent |
| Forecast origin | The day a forecast is made from. For 1-week and 2-week horizons, one origin a week (Mondays) keeps each week's forecasts separate |
| Lifecycle | A show's price path from on-sale to show day, measured by days to show |
| Listing | One seller's offer of one or more tickets |
| Log change | The change in the logarithm of a price; 0.05 is about a 5% change |
| Materiality | Whether an effect is big enough to matter: here, at least 0.25 points per standard deviation |
| Median ask | The middle asking price across a show's listings at one moment. **The price this research studies** |
| Neutralized / normalized | A feature compared only with shows observed on the same day (normalized: as a z-score within countdown buckets; neutralized: after removing countdown and venue-size effects) |
| Point in time | A value at date t uses only data dated on or before t |
| Points | Percentage points of price change |
| Prior-run signal | A signal the owner's earlier analysis (2026-11-22) had already examined; it can only be confirmed on later data |
| Scoreable | A forecast whose outcome can be checked: a same-source price exists one horizon later (a day either side accepted) |
| Section / row | Where a seat is: an area of the venue, then a line of seats within it |
| Snapshot (data) | An immutable, hashed copy of the database at one moment (here 2026-11-29 18:02 UTC) |
| Snapshot vs series (Ticker) | Ticker's intraday reading vs its end-of-day daily series; they round differently and are never mixed in one price change |
| Standard deviation | The usual spread of a signal across shows; effects are given per standard deviation |
| Ticker | The data vendor (findticker.com) that watches the resale marketplaces |
| t-ratio | An effect divided by its uncertainty; above 2 in absolute value is roughly "unlikely to be luck" |
| VIF (variance inflation factor) | How much of a feature is already explained by the others; 1 is none, above 10 is a red flag |
| Vivid Seats | The retail resale marketplace (vividseats.com) whose median ask is the research target |
| Winsorizing | Capping the most extreme 1% of values at each end, so a few wild moves can't drive a result |


## Appendix B. What the tables look like

Each figure shows a few real rows and the main columns of one table from the snapshot of 2026-11-29 (`scripts/table_pictures.py` draws them). Where possible the rows follow one show (event 9877) and its artist, so the tables can be read together.
- **Not shown:** free-text notes, listing and seller identifiers, URLs and the owner's own-listing flag.
- **Time stamps** are in UTC.

**B1. Shows.** One row per show, from Ticketmaster. `event_date` is in UTC, with the venue's time zone alongside. `status` is Ticketmaster's and can be stale, so whether a show is past or future comes from its date.

![Figure B1. events](figures/tables/events.png)

*Figure B1. events*

**B2. Venues.** One row per venue. `capacity` is known for only 11% of venues (Section 1.H).

![Figure B2. venues](figures/tables/venues.png)

*Figure B2. venues*

**B3. Artists.** One row per artist. `category` is the genre used in Section 3.D.

![Figure B3. performers](figures/tables/performers.png)

*Figure B3. performers*

**B4. Tracked artists.** The platform's watch list, with Spotify monthly listeners as of the snapshot (used for the artist-size groups).

![Figure B4. performer_tiers](figures/tables/performer_tiers.png)

*Figure B4. performer_tiers*

**B5. The daily price series (Ticker).**
- **One row per show, marketplace (`source`; vs = Vivid Seats) and day.**
- **Prices:** `floor` is the cheapest ask, `median` the research target, `p25` and `p75` the quartiles, all before fees; the all-in versions sit in other columns.
- **`fetched_at`** shows when the row was collected: often well after `day`, because of the backfill.

![Figure B5. ticker_series_daily](figures/tables/ticker_series_daily.png)

*Figure B5. ticker_series_daily*

**B6. The intraday snapshot (Ticker).**
- **One row per show per read.**
- **Prefixes name the marketplace:** vs Vivid Seats, sh StubHub, sg SeatGeek, plus columns for Gametime, Ticketmaster resale, Go Tickets and AQ (`aq_get_in`, in dollars).
- **59 columns** in all.

![Figure B6. ticker_snapshots](figures/tables/ticker_snapshots.png)

*Figure B6. ticker_snapshots*

**B7. Completed sales (Ticker).**
- **One row per sale:** marketplace (vs or sh), sale time, section, row, quantity, price before fees and all-in.
- **`listed_at`,** when known, gives the time to sell.

![Figure B7. ticker_sales](figures/tables/ticker_sales.png)

*Figure B7. ticker_sales*

**B8. Asks by section.** The cheapest, median and highest ask per section per read, from 2026-11-26. The row is always empty.

![Figure B8. section_snapshots](figures/tables/section_snapshots.png)

*Figure B8. section_snapshots*

**B9. Audience and attention signals.**
- **One row per measurement:** source (soundcharts, wikipedia, google_trends), the artist (`entity_id`), the metric, the date it refers to (`ts`) and the value.
- **`dimension`** holds a country or city where relevant.

![Figure B9. signals](figures/tables/signals.png)

*Figure B9. signals*

**B10. AQ wholesale listings.** One row per listing on the broker marketplace: section, row, quantity, price and "retail price" in **cents**, and when it was first seen and removed.

![Figure B10. aq_listings](figures/tables/aq_listings.png)

*Figure B10. aq_listings*

**B11. AQ listing changes.** One row per observed change: `kind` is new, changed, removed or back. Prices in cents, with the previous price and quantity.

![Figure B11. aq_listing_changes](figures/tables/aq_listing_changes.png)

*Figure B11. aq_listing_changes*

**B12. Identifier links.** How the platform's ids are matched to Ticketmaster, Ticker, Wikipedia and Soundcharts ids, with the method and a confidence score.

![Figure B12. id_mapping](figures/tables/id_mapping.png)

*Figure B12. id_mapping*

**B13. The research price panel** (built, not pulled; `src/panel.py`). One row per show and day:
- **`origin`** says which Ticker product the price came from (series or snapshot);
- **`mode`** says backfill or live.

Price changes are never computed across a change of `origin`.

![Figure B13. The daily price panel](figures/tables/price_panel.png)

*Figure B13. The daily price panel*

**Other tables.** The remaining non-empty tables, for completeness. `section_map`, the cross-source section mapping, is empty.

**B14. Artists on each show.** One row per artist on a show's bill, with billing position.

![Figure B14. event_performers](figures/tables/event_performers.png)

*Figure B14. event_performers*

**B15. Completed sales by section and day.** Sales summarized by show, marketplace, section and day, from 2026-10-08.

![Figure B15. section_sales_daily](figures/tables/section_sales_daily.png)

*Figure B15. section_sales_daily*

**B16. AQ listings, daily state.** The daily state of each AQ listing, prices in cents (listing identifiers not shown).

![Figure B16. aq_listing_daily](figures/tables/aq_listing_daily.png)

*Figure B16. aq_listing_daily*

**B17. Shows tracked on AQ.** Which shows are matched to AQ and collected.

![Figure B17. aq_tracked](figures/tables/aq_tracked.png)

*Figure B17. aq_tracked*

**B18. Shows tracked on Ticker.** Which shows are matched to Ticker and collected (from 2026-11-17).

![Figure B18. ticker_tracked](figures/tables/ticker_tracked.png)

*Figure B18. ticker_tracked*

**B19. Shows whose section-level asks are collected.** The universe for the section tables (owner flags not shown).

![Figure B19. section_universe](figures/tables/section_universe.png)

*Figure B19. section_universe*

**B20. Audience momentum.** One-, 7- and 28-day changes of each audience signal, computed by the platform.

![Figure B20. signal_momentum](figures/tables/signal_momentum.png)

*Figure B20. signal_momentum*

**B21. Watched artists.** The owner's favourite artists.

![Figure B21. favorite_artists](figures/tables/favorite_artists.png)

*Figure B21. favorite_artists*

**B22. Watch-list overrides.** Manual additions or removals from the watch list.

![Figure B22. monitor_overrides](figures/tables/monitor_overrides.png)

*Figure B22. monitor_overrides*

**B23. Watched venues.** Buildings covered by the venue calendar.

![Figure B23. venue_cal_venues](figures/tables/venue_cal_venues.png)

*Figure B23. venue_cal_venues*

**B24. Venue calendar listings.** Every listing at a watched building (URLs and seller fields not shown).

![Figure B24. venue_cal_events](figures/tables/venue_cal_events.png)

*Figure B24. venue_cal_events*

**B25. Spotted added dates.** Added dates seen before they are announced (links not shown). One row only so far.

![Figure B25. venue_cal_spotted](figures/tables/venue_cal_spotted.png)

*Figure B25. venue_cal_spotted*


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


## Appendix D. The signal register

The full register, as approved at G0 (D-032), with each signal's availability at G1. **Statuses after G3 are in Section 3.F**; the register file (`research/SIGNAL_REGISTER.md`) records them too.

**Terms in the register.** "Brief 3.3, 3.4, 9.5.1" cite the owner's earlier price-modelling brief (`docs/context/Price Modelling Brief.md`). "Model A0" is that brief's seat-price model (a hedonic model of seat premiums). "Prior-run D-012" is a decision of the owner's earlier analysis. "Rev. D-027" means the status was revised by decision D-027. H1 to H17 are the hypotheses of the earlier run (`docs/context/prior-run-2026-11-22/01_hypotheses.md`); H18 onward are new.

| ID | Signal | Family | Hypothesis | Mechanism | Exp. sign | Proposed base measure | Source | Data (platform tables) | Status (G1, 2026-11-29, rev. D-027) |
|---|---|---|---|---|---|---|---|---|---|
| S01 | Days to show | Lifecycle | H1 | Perishable asset: as the show nears, unsold sellers cut prices to avoid ending with worthless tickets | Down into the show, steepest in the final week | Days-to-show buckets (control in every model) | theory, prior-run | Vivid panel, events | **available**: 2,028 events; time zone on 100% |
| S02 | Spotify monthly listener growth | Audience | H2 | More listeners means more potential buyers for a fixed seat supply | + | 4-week log growth, lagged 7 days | owner, prior-run | signals (Soundcharts) | **partial**: 201 of 256 priced performers; 70 with a year of history |
| S03 | Follower growth index (Spotify, Instagram, YouTube, TikTok) | Audience | H2 | A larger committed fan base raises willingness to pay | + | Equal-weight average of 4-week log growth, lagged 7 days (prior-run D-012) | owner, prior-run | signals | **partial**: 174 to 201 of 256; 64 to 69 with a year of history |
| S04 | Wikipedia page-view growth | Attention | H3 | News and attention spikes bring short-lived demand | + short-lived | 1-week and 4-week log growth of 7-day sums | theory, prior-run | signals (Wikimedia) | **partial**: 182 of 256; 119 with a year of history |
| S05 | Google Trends change | Attention | H3 | Search interest is a direct proxy for intent to buy | + short-lived | 4-week % change (relative index, shapes only) | theory | signals | **partial**: 141 of 256, Aug 20 to Nov 15, 2026 only; kept with a missingness flag (brief 3.4) |
| S06 | Listing-count change | Supply | H4 | More tickets offered for the same demand lowers the clearing price | - | 7-day log change in listings | theory, prior-run | Vivid panel (`listings`) | **available**: all priced events |
| S07 | Listings relative to capacity | Supply | H4 | Supply overhang measured against the room size | - | Listings ÷ venue capacity | theory | Vivid panel, venues | **partial**: capacity for 45% of priced events |
| S08 | Added date spotted or confirmed | Supply / competition | H5 | An extra date at the same city adds supply and splits the fan base | - | Strength label (speculative / likely real / confirmed), days since spotted | owner | venue_cal_spotted | **unavailable**: 1 spotted date; parked until there are at least 30 |
| S09 | Venue tier | Venue | H6 | Small rooms have scarce seats and more devoted fans | + small vs large | Tier dummies (small / medium / large / unknown) | owner | venues | **partial**: 55% of priced events in the "unknown" tier (583 of 819 venues lack capacity) |
| S10 | Weekend show | Calendar | H7 | Friday and Saturday shows draw more travelling and casual buyers | + | Fri/Sat dummy (venue local time) | theory, prior-run | events | **available** |
| S11 | Status change (postponed, rescheduled, off sale) | Event risk | H8 | Uncertainty about whether the show happens lowers value | - | Status-change dummy in the window | theory | signals (`ticketmaster/status`, event level) | **partial**: status history from 2026-11-12, on 2,025 priced events |
| S12 | Primary price range | Primary market | H9 | Face value anchors what buyers consider fair | + (levels) | Log Ticketmaster min and max | theory | events; signals (`ticketmaster/price_min`, `price_max`) | **partial (thin)**: face range on 2.1% of priced events; price history on 43 priced events |
| S13 | Country | Market | H10 | Different fees, rules and buyer bases | ? | US/CA dummy and interactions | theory, prior-run | venues | **available**, but CA is thin: 167 priced events, 119 with a scoreable 1-week target |
| S14 | General admission share | Seat | H11 | GA tickets are interchangeable, so they trade more easily | + | GA share of listings or sales | owner | ticker_sales, section_snapshots, aq_listings | **partial**: from sales section names (sales sit within about 40 days of the show); listing level from 2026-11-26 |
| S15 | Seat quality (row, section, view) | Seat | H12, H13 | Seats are priced like houses: location premiums | Closer +, obstructed - | Hedonic seat premiums (Model A0) | owner | ticker_sales (section 98%, row 94%); section_snapshots (section only; row empty); aq_listings (section, row, notes) | **partial**: completed sales since 2026-10-09; section asks and AQ listings since 2026-11-26 |
| S16 | Recent hit song | Audience | H14 | A chart hit brings new fans just before the show | + | Chart entry in the last 8 weeks | owner | none yet (paid Soundcharts pull) | **unavailable**: no chart data; parked |
| S17 | Recent collaboration | Audience | H15 | Exposure to a collaborator's fan base | + | Featured on a charting track in the last 8 weeks | owner | none yet | **unavailable**: parked |
| S18 | Past price momentum | Market | new (H18) | Overreaction to recent moves, followed by reversal | - (mean reversion) | 7-day log change in median price (never across an origin switch, D-027) | prior-run | Vivid panel | **available** |
| S19 | Get-in to median spread | Market | new (H19) | A wide spread means a thin low end: the cheapest seats are scarce, or sellers disagree | ? | log(median / get-in price) | theory | Vivid panel (`floor`, `median`) | **available** |
| S20 | Completed-sales volume | Market | new (H20) | Trades reveal real demand, unlike asks | + | 7-day count of completed sales ÷ listings | theory | ticker_sales (Vivid from 2026-10-09, StubHub from 2026-11-06) | **partial**: 910 events; sales concentrated in the last 40 days before the show |
| S21 | AQ wholesale discount | Wholesale | new (H21) | Wholesale below retail signals supply pressure from brokers | - | log(AQ price / Vivid median) | theory, prior-run | ticker_snapshots `aq_*` (dollars, from 2026-11-17); aq_listing_daily (**cents**, from 2026-11-26) | **partial**: 13 days (event level), 4 days (listing level) |
| S22 | Seller concentration | Market | new (H22) | Few sellers can hold prices up; many sellers compete them down | + few sellers | Number of distinct sellers | theory | Ticker seller-concentration (spotted dates only) | **unavailable**: parked |
| S23 | City-month competition | Competition | new (H23) | Other shows in the same city and month compete for the same buyers | - | Count of other tracked shows in the same city and month | theory (brief 9.5.1) | events, venues | **available** |
| S24 | Calendar month and holidays | Calendar | new (H24) | Seasonal demand and buyers' budgets | ? | Month dummies; holiday-week flag | theory | events | **partial**: dense history covers about 3 months, so month effects are confounded with the market of autumn 2026 |

**Added at G0** under the data-found standard (tested on the confirmation half only, at |t| ≥ 3):

| ID | Signal | Family | Hypothesis | Mechanism | Exp. sign | Proposed base measure | Source | Data | Status |
|---|---|---|---|---|---|---|---|---|---|
| S25 | Spotify listeners in the show's city | Audience (local) | new (H25) | Demand is local: fans near the venue matter more than global listeners | + | Share of the artist's listeners in the show's metro, and its 4-week change | data-found (structure) | signals (`spotify_city_listeners`, 556 cities, 16 dates from 2026-10-12 to 2026-11-24; possibly paused, Q-007) | approved (data-found standard); **partial**: 200 of 256 |
| S26 | Time to sell | Market (liquidity) | new (H26) | Listings that sell fast signal demand above the ask; slow sales signal the opposite | - (slower sales, lower prices) | Median hours from listing to sale over the last 7 days | data-found (structure) | ticker_sales (`listed_at` on 52%) | approved (data-found standard); **partial** |
| S27 | Price-cut intensity | Market (seller pressure) | new (H27) | Sellers cutting their asks reveals pressure before the median moves | - | Share of listings with a price cut in the last 7 days; average cut size | data-found (structure) | aq_listing_changes (from 2026-11-26; 162,914 price changes); ticker_sales `price_changes` | approved (data-found standard); **partial** |


## Appendix E. Decisions and trials

**Decisions.** Every choice that departs from the plan, changes a method or needed the principal investigator is logged in `DECISIONS.md` (append-only; corrections are new entries).

| Decision | Date | Subject |
|---|---|---|
| D-018 | 2026-11-28 | Setup |
| D-019 | 2026-11-28 | Setup / context |
| D-020 | 2026-11-28 | Setup / holdout |
| D-021 | 2026-11-28 | Constitution v1.1 |
| D-022 | 2026-11-29 | Research programme v1.0 (constitution v1.3) |
| D-023 | 2026-11-29 | Data access (constitution v1.4) |
| D-024 | 2026-11-29 | Data access via Cloudflare (constitution v1.5) |
| D-025 | 2026-11-29 | Data preview before the sample split (exception, at Loick's request) |
| D-026 | 2026-11-29 | 002-data-pull / Stage 1 handling rules |
| D-027 | 2026-11-29 | 002-data-pull / corrections after referee report v0.1 (supersedes D-026 items 5, 6 and 8) |
| D-028 | 2026-11-29 | 002-data-pull / corrections after referee report v0.2 (refines D-027) |
| D-029 | 2026-11-29 | Horizons (Loick; constitution v1.6) |
| D-030 | 2026-11-29 | Price target confirmed (Loick) |
| D-031 | 2026-11-29 | G0 part a: materiality threshold (Loick) |
| D-032 | 2026-11-29 | Gate G0 passed (Loick) |
| D-033 | 2026-11-30 | 003-signal-identification / Stage 2 choices |
| D-034 | 2026-12-01 | 003-signal-identification / revisions after referee report v0.4 (refines D-033) |
| D-035 | 2026-12-01 | Correction to D-034 item 5 |
| D-036 | 2026-12-01 | 003-signal-identification / revisions after referee report v0.5 |
| D-037 | 2026-12-04 | 004-hypothesis-tests / Stage 3 choices and departures |
| D-038 | 2026-12-04 | 004-hypothesis-tests / revision plan after referee report v0.1 (committed before the revised results) |
| D-039 | 2026-12-04 | Autoregressive terms and the daily ranking (Loick) |
| D-040 | 2026-12-04 | 004-hypothesis-tests / after referee report v0.2 (departures from D-038, logged before running) |
| D-041 | 2026-12-04 | Gate G3, decision 1 of 4: the passing list (Loick), and a segmentation addendum |
| D-042 | 2026-12-04 | Gate G3, decision 2 of 4: dS02 dropped (Loick) |
| D-043 | 2026-12-04 | Gate G3, decision 3 of 4: S14 carried, mechanism open (Loick) |
| D-044 | 2026-12-04 | Gate G3, decision 4 of 4: seat-premium bar, and G3 passed (Loick) |
| D-045 | 2026-12-04 | Segmentation results, and DataIQ assessed |
| D-046 | 2026-12-04 | DataIQ sample pull (Loick's request) |
| D-047 | 2026-12-04 | 005-features / Stage 4 choices (before any result; Loick asked to proceed without decisions from him) |
| D-048 | 2026-12-04 | 005-features / the combine rule fired |
| D-049 | 2026-12-04 | Look-ahead found by the G4 truncation test: S20 coverage and artist-size cutoffs (fix before rerunning) |
| D-050 | 2026-12-04 | S20 rejected at G3 after the look-ahead fix (Loick) |
| D-051 | 2026-12-04 | 005-features / revisions after referee report v0.1 (Stage 4) |

**Trials.** Every statistic computed, including failures and superseded runs, is counted in `research/TRIALS.md` (the basis for multiple-testing corrections):

| Trials | Date | Item | Stage | What |
|---|---|---|---|---|
| E-001 to E-063 | 2026-11-30 | 003-signal-identification | 2 | 16 forecast signals, 4 driver signals, venue tier |
| E-064 to E-078 | 2026-11-30 | 003-signal-identification | 2 | S02, S03, S04_1w decay |
| E-079 to E-162 | 2026-12-01 | 003-signal-identification | 2 | Revision after referee v0.4 (D-034): artist-level ICs, effect sizes, Newey-West t at h = 14, S18/S19 one-day-earlier variants, dS06 vs cheapest ask, S04 4-week decay |
| E-163 to E-246 | 2026-12-01 | 003-signal-identification | 2 | Revision after referee v0.5 (D-036): within-artist ICs, winsorized effect sizes, dS06 vs adjusted cheapest ask, seat bootstrap intervals |
| E-247 to E-481 (first run) | 2026-12-04 | 004-hypothesis-tests | 3 | Same headline specifications as the current run |
| E-482 to E-810 | 2026-12-04 | 004-hypothesis-tests | 3 | 14 forecast signals, 4 driver changes, S14, S15 (pre-specified, X+K); S26 (data-found, K) |
| E-811 to E-942 | 2026-12-04 | 004-hypothesis-tests | 3 (addendum after G3) | S19, S02, S18, S20, dS06, dS03 at their passing horizons |
| (re-estimates) | 2026-12-04 | 002 to 004 | 2, 3 | S20, S20_prev; artist-size groups |
| E-943 to E-1038 | 2026-12-04 | 005-features | 4 | 32 features (27 from passing signals, 5 S20 features kept for the record) (B, N, R, smoothed, lag, autoregressive, shifted, interactions, combined index) of S19, S02, S18, S20, dS06, dS03 |
| E-943 to E-1038 (first run) | 2026-12-04 | 005-features | 4 | Same diagnostics, before the D-049 fix |


## Appendix F. Review history

Every stage was checked by an independent referee: an agent that did not do the work. The referee re-ran the code, compared every number with the outputs, and judged whether the claims follow from the evidence. All reports and responses are kept in `papers/`.

| Stage | Round | Verdict | What changed as a result |
|---|---|---|---|
| 1 | v0.1 | Major revision | 529 snapshot-only shows and 51 missing artists found: the two-source panel was built and the split completed with draw 2 (D-027) |
| 1 | v0.2 | Minor revision | Feasibility computed on same-source pairs only; the add-on rule; the whole-row snapshot splice (D-028) |
| 2 | v0.4 | Major revision | Artist-level checks; effect sizes; the day-earlier variants; the within-section seat premium; corrected readings of the lifecycle and of asks vs sales (D-034) |
| 2 | v0.5 | Minor revision | Within-artist checks (reversing an earlier "S18 fails" reading); winsorized effects; both S04 measures enter the family (D-036) |
| 3 | v0.1 | Major revision | The cheapest-ask target (the buying advice was reversed); knife-edge flags; the drop rule fixed in advance; date effects; S19's shared-price checks (D-038) |
| 3 | v0.2 | Minor revision | Shared-price checks for the cheapest-ask result; the GA mechanism declared unresolved (D-040) |
| 4 | v0.1 | Minor revision | "Point in time" qualified to observation dates, with the backfill fetch lags; the S20 features marked as kept for the record; a real S20 look-ahead test (D-051) |

**What reviews changed in the answer:**
- The "avoid buying where the gap is wide" advice was wrong for a buyer and was reversed (Stage 3).
- Last week's price move was first said to fail, then found to hold within artist (Stage 2).
- The front-row premium went from 3% to 8.5% once rows were compared within their own section (Stage 2).
- Completed-sales volume was rejected after the Stage 4 test found a look-ahead.

## Appendix G. Reproducibility

Everything runs from the repository root with the project's Python environment (Python 3.10, versions pinned in `requirements.txt`). The raw snapshot lives in `data/raw/2026-11-29/` and is never committed.

| Step | Command | Time |
|---|---|---|
| Pull a new snapshot (read-only; new date only) | `.venv\Scripts\python -m src.pull <date>` | about 2 minutes |
| Verify the snapshot hashes and rebuild the data dictionary | `.venv\Scripts\python -m scripts.verify_snapshot 2026-11-29` | seconds |
| Check the sample split from its seeds | `.venv\Scripts\python research\002-data-pull\split.py 2026-11-29 --check` | seconds |
| Stage 1 quality checks | `.venv\Scripts\python research\002-data-pull\qc.py 2026-11-29` | about 1 minute |
| Stage 2 exploration and figures | `.venv\Scripts\python research\003-signal-identification\explore.py 2026-11-29`, then `charts.py` | about 2 minutes |
| Stage 3 tests and segmentation | `.venv\Scripts\python -W ignore research\004-hypothesis-tests\hypothesis_tests.py 2026-11-29`, then `segmentation.py` | about 6 minutes |
| Stage 4 features and the look-ahead test | `.venv\Scripts\python -W ignore research\005-features\features.py 2026-11-29`, then `pit_check.py` | about 10 minutes |
| Unit tests | `.venv\Scripts\python -m pytest -q tests` | seconds |
| This report: table pictures, figures, assembly | `scripts\table_pictures.py 2026-11-29`, `scripts\report_figures.py`, `scripts\build_report.py` | about 1 minute |

**Determinism:** every stage script writes its numbers to a facts JSON and is deterministic. Two consecutive runs give byte-identical files, which each referee re-checked.
