---
type: synthesis
tags: [bas-canada, econometrics, forecasting, backtesting, risk, var, brief]
created: 2026-11-21
updated: 2026-11-21
sources: []
---

# Bas Canada: Price Modelling and Risk Brief (v6)

**Audience:** the Claude Code agent working in the Recherche Bas-Canada repository.
**From:** Loick (econometrics background). He will review your work in batches, not continuously.
**Built on:** the owner's platform document "Recherche Bas-Canada, Data Platform & Endpoints" (Nov 20, 2026). Read `docs/DATA_SOURCES.md` and `db/schema.sql` before starting.
**Companion:** `docs/MODELLING_PRIMER.md` explains how every method named here works, with sources. Read the sections you need before implementing a method.
**Main risk reference:** Danielsson, J. (2011), *Financial Risk Forecasting*, Wiley. Chapter references below ("D. ch. 5") point to it.

> **How the owner should use this:** save this file as `docs/MODELLING_BRIEF.md` and the primer as `docs/MODELLING_PRIMER.md`. Open Claude Code in the repo and say: *"Read docs/MODELLING_BRIEF.md and docs/MODELLING_PRIMER.md, then run the whole brief end to end in autonomous mode (section 11)."* Answer the short list of business questions it asks you at the start.

## Plain-language overview (for the owner)
This brief is written for the AI agent, so it uses technical terms. You don't need them. Each section starts with an **"In plain words"** line, section 15 is a glossary, and the primer explains every method with everyday examples.

What the agent will do, in five steps:
1. **Check your platform and data first.** It lists what's missing or broken and proposes fixes before building anything.
2. **Turn your experience into testable statements.** "Small venues do better", "GA does better", "added dates push prices down", "row matters like in real estate": each becomes a statement the data can confirm or reject.
3. **Build simple forecasting models** for 1 week and 1 month ahead. Two questions: how much will the price move, and what's the chance it clears break-even (about 7.5% in a week after the 6.8% fee and loan interest) or reaches your +20% sell point?
4. **Test them fairly.** Each model is only judged on forecasts it made without seeing the future, and it must beat a simple rule of thumb: "prices follow their usual path to the show". If it doesn't, the agent says so. That's a useful answer too.
5. **Measure the risk of the tickets you hold.** On a bad day or a bad week (the worst 1 in 20), how much could you lose, and which shows drive that risk? It also checks the loan: how much room is left under the $200,000 limit.

To keep the work manageable, it studies the **150 artists your platform monitors**, always including every artist you've traded (section 3.7).

What you get at the end: a short summary for Loick, a log of every judgment call the agent made, and a list of open questions with the default it used meanwhile.

### What changed in v6 (Loick reviewed the live dashboard, 2026-11-21)
1. **New section 4.0** records what the live dashboard shows: the owner's book, sales, purchases, data sources, refresh schedules and the fields stored per listing. Start from it, then check it against the database.
2. **The owner's trading history is about 10 days old** (first purchase shown: Nov 12, 2026). Anything built on his past trades (realized performance, A0 on his sales, backtesting risk on past books) is thin or not estimable yet. The risk backtest now holds today's book fixed and replays market history (section 9.8).
3. **Scope adjusted:** the platform monitors **150 artists**, and Soundcharts signals only exist for them. Signal-based models use the monitored artists plus every traded artist; market-only pieces can still go up to 500 artists (section 3.7).
4. **The book is concentrated:** P!NK's Las Vegas run is about 72% of the book at cost. New stress scenario for a whole artist run (section 9.7).
5. **Dashboard margins are before the 6.8% fee and financing, and margin % is on the sale price, not on cost** (section 3.6).
6. **The owner buys at or near on-sale, 3 to 14 months before the show, and resells within days.** Phase 0 must check how much price data exists that early in the lifecycle (section 3.3).
7. New data traps: seasonally adjusted signals on the dashboard, stale event status after the show, parking passes in the inventory, seat restrictions only in free-text notes (section 3.4). Three new owner questions (section 5.2).
8. **PCA added as a diagnostic, plus supervised dimension reduction as a robustness check** (Loick, 2026-11-21). PCA shows which signals carry the same information (audit item 16, section 7.2). It does not rank signals by usefulness, because it never looks at prices; that job goes to Model A3 (targeted predictors, scaled PCA, three-pass regression filter), scored in the same walk-forward harness.

### What changed in v5
1. **Plain language:** this overview, an "In plain words" line in every section, and a glossary (section 15). The primer is rewritten for non-specialists.
2. **Scope limited to 500 artists** to keep computation manageable, with a selection rule that avoids biasing the results (section 3.7).

### What changed in v4 (after a call with the owner, 2026-11-21)
1. **Phase 0 starts with a platform and data review**: flag issues and propose methodology changes before modelling (section 4.1, 4.3).
2. **Owner answers recorded** (section 5.1): fees, financing, sell threshold, holding, added dates, cancellations, venue and GA hunches. Fewer questions left to ask (5.2).
3. **Seat quality is priced like real estate**: hedonic seat model and a quality-adjusted price index (sections 3.2, Model A0).
4. **Three venue tiers**: under 5,000; 5,000 to 20,000; over 20,000 (section 3.5).
5. **Exact costs and hurdles**: 6.8% seller fee plus 1% per month on the margin loan (section 3.6). Used in the logit thresholds, the economic backtest and the risk model.

### What changed in v3
1. **Horizons cut to 1 week and 1 month** for all forecasting models (section 3.3). Risk horizons: 1 day and 1 week.
2. **Correlation:** the headline dependence model is now a **characteristics-based factor model** (market, geography, artist, show period), estimated on the whole market so positions without their own history still get correlations (section 9.5).
3. **Bootstrap clarified:** what a "row" is and what gets resampled (section 6.4).

### What changed in v2
1. **Autonomous mode.** No more stopping at checkpoints for Loick. Run everything, keep a running decision log, report at the end (section 11).
2. **Horizons clarified.** Prices are aligned in event time (days to show). The 60-day limit is a Ticker API backfill limit, not a property of concerts. Measure the real series lengths (section 3.3).
3. **Risk rewritten.** Portfolio VaR/ES on the tickets the company owns. Each concert is an asset, each ticket a share in it. No artist-level VaR reporting. Methods: historical simulation (histogram), parametric Student-t, comparison methods, and Monte Carlo last (section 9, 10).
4. **Dependence ladder.** Five ways to handle correlation between many events, from most demanding to simplest (section 9.5).
5. **Bootstrap** added to backtesting, done correctly for dependent data (section 6.4).
6. **References** section (section 14).

---

## 1. Mission

Build a small set of **explainable** econometric models that help explain, and where possible forecast, how resale ticket prices move. Backtest them honestly, add a VaR / ES risk view of the ticket portfolio the company owns, and produce outputs Loick can read, question and refine.

The owner has good hunches. The aim is **not** to replace those hunches with a black box. It is to:
1. write the hunches down as testable hypotheses,
2. measure which ones hold in the data and how strongly,
3. find signals the owner isn't using yet,
4. say clearly how much money the current book could lose.

### Guiding principles (in priority order)
1. **Explainability first.** Every model comes with a plain-English reading of every coefficient ("a 10% rise in 7-day Spotify listener growth is associated with a 1.8% higher price 30 days later, holding X constant"). If a relationship can't be explained in one sentence, it doesn't go in a base model.
2. **Honesty over results.** A model that doesn't beat a naive benchmark is a valid finding. Never tune on the test set, never drop inconvenient periods, never hide a failed diagnostic. If a horizon or a risk level can't be estimated with the data that exists, say so instead of producing a number.
3. **Point-in-time discipline.** Every feature must be something the owner could have known at the forecast date. Look-ahead leakage is the most likely way this project produces fake good results.
4. **Small before big.** Few variables tied to hypotheses first. Complexity only when it earns its place out of sample (D. ch. 2.5: parsimonious models usually forecast better out of sample).
5. **Every judgment call is logged.** Loick reviews in batches, so the decision log (section 11.2) is how he reconstructs and challenges what you did.

---

## 2. Ground rules (non-negotiable)

- **Read-only on production.** Use the read-only database role. Never write to production tables, never alter `db/schema.sql`, collectors, flows, scheduled tasks, the dashboard or the morning report. Analysis tables go to local Parquet under `analysis/data/` (or a separate `analysis` schema, only if the owner approves).
- **No paid API calls.** Use data already in the database. If more history would materially help (e.g. a Ticker series backfill), estimate units and cost, write it in `QUESTIONS_FOR_LOICK.md`, ask the owner, and do not run it without a yes. Budget caps and pause switches stay authoritative.
- **Personal data stays out.** Never select encrypted buyer, billing or barcode columns. Outputs contain only aggregates, event-level data and the owner's own costs and margins.
- **Secrets.** Don't read, print or copy `.env` values.
- **Separate workspace.** Branch `analysis/modelling`, top-level folder `analysis/`. Run `python -m tests.run_all` before your first commit and before your last.
- **Environment.** Separate virtual environment for `analysis/`. If `statsmodels`, `linearmodels`, `arch`, `scipy` or `scikit-learn` lack wheels for Python 3.14, use Python 3.12 for the analysis venv and log it. Pin versions in `analysis/requirements.txt`.
- **Reproducibility.** One config file (`analysis/config.yaml`) holds horizons, thresholds, feature lists, windows, probability levels and seeds. One command reruns everything. Each run writes to a timestamped folder with the data snapshot date and git commit.

---

## 3. Framing the problem correctly

> **In plain words:** before modelling, agree on what "the price" is, which shows and artists are in, how far ahead we forecast, and what it costs to hold a ticket. Getting these wrong would make every later result wrong.

### 3.1 The unit of analysis is an event, aligned in event time
A ticket is a perishable asset: it exists from listing until the show, then it's worth zero. So the data is a **panel**: event *i* observed on date *t*, with *days to show* `d = show_date - t`. Align every event on this event-time clock (like an event study): day 0 is the show, day -30 is 30 days before. Most of the variation in price changes is likely explained by where the event sits on its lifecycle, so every model controls for `d`, and the main benchmark (section 6.2) is the average lifecycle curve.

Levels used in this brief:
- **Event-day** (event *i*, date *t*): regression and logit models.
- **Artist-week** (artist *a*, week *w*): the VAR, because demand signals live at artist level.
- **Portfolio-day**: the owner's ticket book, for risk.

### 3.2 Define the price target once, and use it everywhere
- **Price basis.** Ticker stores before-fee and all-in prices separately; AQ wholesale is before fees. **Default: before-fee**, closest to what a seller lists at and consistent with AQ. All-in as robustness only. Never mix them.
- **Price statistic.** Per event-day: (a) the **quality-adjusted price index** from Model A0 if listing-level data exist, else the **median listed price**, (b) **get-in price** (cheapest listing, secondary), (c) listing count (supply). Check what `ticker_series_daily`, `ticker_snapshots` and `ticker_raw` contain before committing.
- **Seat quality matters, like real estate (owner, 2026-11-21).** Row, section, general admission (GA) vs reserved, obstructed view and accessible seating change a ticket's price, and maybe its trajectory. Two consequences:
  1. *Composition bias.* An event's median listed price moves when the mix of listed seats changes (good seats sell first, so the median falls) even if no seat changed price. It's the same problem as house-price indices.
  2. *Marks.* A front-row ticket and a back-row ticket are different assets.

  **Fix:** if listing-level data with section and row exist (check `ticker_raw`, Indy and Automatiq inventories and sold tickets), build a **quality-adjusted (hedonic) price index** per event-day (Model A0) and use it as the price target. If not, use the median within a fixed seat class (GA only, or the same zone) and log the composition risk. **Obstructed-view and accessible seats** are separate markets (accessible seats often carry resale restrictions): exclude them from the market index and price them with their own premium.
- **Asks vs trades.** Listed prices are asking prices. Validate conclusions on completed sales (`ticker_sales`, Vivid Seats only) and the owner's realized sales (`indy_invoices`, `indy_sold_tickets`). Report the ask-to-trade gap.
- **Currency.** Work in log changes within an event (currency-free). Level regressions get a currency/country dummy. Risk is reported in separate CAD and USD books unless the owner approves adding an FX source.
- **Time zones.** Compute `d` and day-of-week in venue local time.
- **Ticketmaster price ranges** are features (primary-price anchor), never targets. On the dashboard they are face-value ranges (lowest to highest), often blank, and moves under 1% are hidden as fee rounding.

### 3.3 Horizons and how long the price series really are
**Horizons: 1 week and 1 month only**, for every forecasting model (regression, logit/probit, VAR). Loick dropped 6 and 12 months on 2026-11-21. Don't add other horizons. Three facts still matter for what is testable:

1. **The 60 days is an API limit, not a concert property.** `GET /events/{id}/series` returns at most 60 days back *per request*. Events the platform has tracked daily since early in their life have stored series as long as the tracking period. Events first pulled late only have about 60 days. So series length per event = from the earlier of (first daily snapshot stored, first backfilled day) to the show.
2. **Resale prices only exist once tickets are listed**, typically after the on-sale, so a series can never be longer than on-sale to show. Ticketmaster events are collected up to 365 days ahead, which bounds lead times for most events.
3. **A forecast at horizon *h* needs an observed price at *t + h*.** A 1-month forecast can only be scored on events observed for at least about 5 weeks, and only at origins at least 1 month before the show. Check how many events qualify.
4. **The owner trades far earlier in the lifecycle than most stored series start (dashboard, 2026-11-21).** His purchases are made 91 to 434 days before the show (median about 154), usually in the presale or on-sale week, and his sales so far happened 0 to 4 days later. The most relevant window is the first weeks after on-sale, well beyond the 60-day backfill. Report how many events have Ticker prices more than 90 days before the show, and add **"first 14 days after on-sale"** as a backtest segment (section 6.1). `ticker_sales` (completed sales) only covers events in the next 30 days, so the ask-to-trade check at the owner's trading point must use his own sales (Indy).

**In Phase 0, measure and report:** the distribution of series length per event (days from first observed price to show or to today), the distribution of on-sale lead time, the date the platform started storing daily Ticker data, and for each horizon the number of distinct events and (event, origin) pairs with a realized target, split CA/US.

**Feasibility rule:** a horizon is **estimable** with at least ~150 distinct events with realized targets spanning at least one seasonal cycle of calendar time; **thin** between 50 and 150 (report with a warning, wide intervals); **not estimable yet** below 50 (don't fit; report the date it becomes estimable at the current collection rate). Log the verdicts in the decision log.

### 3.4 Data traps
- **Google Trends** is relative (0 to 100 within an 84-day window): shapes and % changes only. **Paused** (dashboard, 2026-11-21: last successful pull Nov 16 at 00:00): values after Nov 16 are missing, add a missingness flag, check results with and without Trends.
- **Wikipedia** is English-only and most small acts have no article: add a "has article" dummy, never silently impute.
- **Soundcharts** refreshes each artist every 3 or 7 days: forward-fill with a "signal age in days" variable; use a value only after its collection timestamp.
- **`signal_momentum`**: verify it uses only past data; if unsure, recompute from `signals` using collection timestamps.
- **Survivorship.** Keep cancelled, postponed and rescheduled events. Exclude them from price-change targets (flagged) but keep them in risk scenarios.
- **Duplicates.** Deduplicate events across marketplaces and venue ids; document how.
- **Seasonally adjusted signals (dashboard, 2026-11-21).** The dashboard shows Soundcharts series seasonally adjusted (weekly and yearly) by default. An adjustment estimated on the full history uses future data. Use raw values from the database; if you adjust, estimate the adjustment only on data available before each forecast origin.
- **Stale event status.** Past events can still show "onsale" (a Nov 20 show was still "onsale" on Nov 21). Decide that an event is past from its date in venue local time, never from the status field.
- **Non-ticket items.** The owner's inventory includes parking passes ("Ashe - Ashlyn Rae Willson Parking"). Exclude them from price models and treat them as a separate position type in risk.
- **Seat restrictions live in free text.** Obstructed or limited view only appears in a listing's public notes (e.g. "Limited view of Sphere screen"). Parse the notes with a keyword list and log it. No accessible-seat flag or note was seen in the current inventory.

### 3.5 Venue tiers
- Three tiers, used everywhere "venue size" appears (lifecycle benchmark, segments, volatility buckets, factor model, hypotheses): **small** under 5,000 seats; **medium** 5,000 to 20,000; **large** over 20,000.
- Capacity comes from the Wikidata seat counts (weekly). Report coverage. Missing capacity: use any mapping the owner has, else Ticketmaster venue information; still unknown becomes its own "unknown tier" category, logged. Configured capacity can differ from the venue maximum (GA floor, stage setups): note it where visible.
- Owner's hunch: small venues perform better (H6).

### 3.6 Costs, financing and hurdles (owner, 2026-11-21)
- **Seller fee:** 6.8% of the resale price.
- **Financing:** purchases are funded by a $200,000 margin loan at **1% per month** on the amount drawn. The minimum charged draw is 25% of the facility ($50,000, so at least $500 of interest per month); above that, interest is on what is used. Treat the minimum as a fixed cost and only interest above it as a marginal holding cost. Log this; if usage is often below $50,000, the marginal financing cost is zero in those periods.
- **Break-even rise** for a ticket bought at `C`, sold at `P_s` after `m` months: `P_s × (1 - 0.068) >= C × (1 + 0.01 m)`. That's about **7.3%** for an immediate sale, **7.5%** at 1 week, **8.4%** at 1 month. These are the break-even hurdles in Model B.
- **Owner's sell rule:** sell when the price is 20 to 25% above cost, "minus fees". Unclear whether that's gross or net (question 5.2). Default: gross, i.e. sell when price >= 1.20 × cost, which nets about 10.7% after the fee and 1 month of financing; robustness at 1.25. **Dashboard check (2026-11-21):** the Sales page's margin is before marketplace fees and financing, and its margin % is margin divided by the **sale price**, not by cost. A 20% dashboard margin is therefore 25% above cost. Always say which base you use. Sales from Nov 16 to 20 show dashboard margins of 15% to 43%, median about 20%.
- **Holding:** varies but is usually short, to limit interest. The dashboard agrees for sales so far: 0 to 4 days held, 24 of 29 orders after 1 day (Nov 16 to 20). But the unsold book (244 tickets) is for shows 3 to 12 months away, so tickets that don't sell quickly can be held for months. **1 week stays the headline forecast horizon** and 1 month secondary; also report how long unsold positions have been held.

### 3.7 Scope: 500 artists (Loick, 2026-11-21)
The platform has far more artists than needed (8,908 with a Ticketmaster event in the next 180 days), and analysing all of them would be computationally expensive. But it only **monitors 150** (dashboard, 2026-11-21), and Soundcharts signals exist only for monitored artists and Favorites (history: 2 years for monitored artists, full for Favorites; about 32 queries per artist per month against a 7,000 monthly target). So:
- **Signal-based models** (A1, A2, B, C and anything using Spotify, social or Wikipedia growth) use the **monitored artists plus every artist the owner has traded**. Don't add artists to the monitor list yourself: that spends Soundcharts budget (section 2).
- **Market-only pieces** (lifecycle benchmark, volatility by days to show, the factor model in 9.5) use up to **500 artists**, selected with the rule below and using Ticker and Ticketmaster data only.
- Three of the five artists in the current book (Oasis, Sasha Keable, Ashe) are **not monitored**, so they have no Soundcharts signals. Ask the owner (question 10 in 5.2); meanwhile, model them with market-only features and log it.

**Selection rule, in this order:**
1. **Every artist the owner currently holds or has ever bought** (Indy / Automatiq), so the risk model covers the whole book and the models are tested where he actually trades. These are always in, even if that pushes the total above 500; log the count.
2. **Every artist on the Favorites list.**
3. **Fill the remaining places** with the artists that have the most tracked events with usable price history, **spread across the three venue tiers** (roughly a third each, adjusted to what exists), so small-venue acts aren't crowded out by stadium acts.

**Don't select on outcomes.** Never pick artists because their prices rose, or by Spotify growth measured after the backtest period starts: that builds the answer into the sample (selection bias) and makes the models look better than they are. Use data coverage and the owner's trading history only, measured as of the start of the backtest period where possible.

**Market-wide pieces** (the market factor in 9.5, the lifecycle benchmark, volatility by days to show) are estimated on the selected artists' events. If they turn out too thin (e.g. fewer than 20 events in a venue tier on many days), widen only those pieces to more artists and log it.

**Report in Phase 0:** the list (in `share_with_loick/`), how many artists come from each rule, the venue-tier mix, and the share of all tracked events and price observations they cover.

**If computation is still slow,** cut cost in this order before cutting artists: monthly instead of weekly re-estimation, 1,000 instead of 2,000 bootstrap replications, 20,000 Monte Carlo draws. Log each cut.

---

## 4. Phase 0: Platform review and data audit

> **In plain words:** look at the platform and the data first, list what's missing or broken, and propose changes before building anything.

### 4.0 What the live dashboard shows (Loick, 2026-11-21)
> **In plain words:** Loick opened the live dashboard and wrote down what it shows. Use it as a starting point and check every number against the database: it is a snapshot, not a source of truth.

Snapshot taken Saturday Nov 21, 2026, about 12:30 to 12:45 ET. Read-only: nothing was refreshed or changed.

**The owner's book (Inventory page, from Indy and Automatiq)**

| Item | Value |
|---|---|
| Listings and tickets held | 88 listings, 244 tickets (86 listings in 25 shows within the default date filter) |
| Book at cost / at list price | $70,937 / $104,187. List is 47% above cost, but it is an ask, not a market price |
| Show dates | Feb 16, 2027 to Nov 6, 2027 (about 3 to 12 months away) |
| Artists | 5: P!NK, Oasis, Sam Fender, Sasha Keable, Ashe |
| Concentration | P!NK, 11 Las Vegas dates (Sep 29 to Nov 6, 2027): about $51,100, 72% of the book at cost. The top 5 shows (all P!NK) are about 52% |
| Country | all US except one Sam Fender show in Toronto ($145 at cost): the CAD book is almost empty |
| Seat type | 52 of 86 listings are GA (sections such as GA1, GENERAL ADMISSION, GA FLOOR, UDGA02); 34 are reserved (section and row) |
| Delivery | 83 listings mobile transfer, 3 AXS; all "ACTIVE, not in hand" |
| Marketplace errors | 29 listings, all mapping errors (`no_mapping` on Ticketmaster, Ticket Network or StubHub International): these listings are missing from some marketplaces |
| Loan | book at cost is about 35% of the $200,000 limit and above the $50,000 minimum draw |

**Fields per listing:** section, row, seat numbers, quantity, unit cost, list price, marketplace sync status, status, public notes (free text, holds view restrictions), tags, stock type, in-hand date, Indy inventory number, Exchange POS number, Automatiq event id. There is no obstructed or accessible flag: those must come from the notes. Private notes contain buyer emails (redacted on screen): never extract them.

**Purchases (last 60 days):** 104 purchases, $75,279 paid, all through Automatiq B2B, all marked "UNPAID" in Indy, none for cancelled or postponed events. **The earliest purchase shown is Nov 12, 2026**; 97 of the 104 were made Nov 16 to 20. Lead time: 91 to 434 days before the show, median about 154. P!NK is about 73% of spend.

**Sales (last 30 days):** 29 orders, all Nov 16 to 20: $5,597 revenue, $1,254 margin (22% of revenue), 5 with a delivery problem. Days held 0 to 4. Margin is **before marketplace fees and financing**; cost comes from Indy when it has the invoice, otherwise Automatiq. After the 6.8% fee the $1,254 becomes about $873, roughly 20% on cost. Marketplaces seen in order references: TickPick and Vivid Seats, through Automatiq B2B.

**Data sources and schedules (Data Sources and API usage pages)**
- Ticketmaster: all events 365 days ahead every 12 h; events in the next 14 days every 4 h.
- Soundcharts: runs every 6 h; each artist refreshed every 3 or 7 days by tier. 2,493 of 7,000 queries used this month.
- Google Trends (DataForSEO): paused; last successful pull Nov 16.
- Wikipedia views: hourly, each artist rechecked after 20 h. Venue capacity from Wikidata: weekly, with gaps (no capacity shown for MGM Music Hall at Fenway, for example).
- Ticker: `ticker_snapshot` every 24 h; `ticker_sales` every 24 h **for events in the next 30 days only**; `ticker_archive` hourly, about 2 days before each show; venue calendars around Favorites' shows. 22,461 of 250,000 units used this billing cycle (renews Nov 28, 2026).
- Automatiq: orders, purchases, tickets and transfers hourly (quick refresh every 15 min), listings every 6 h. Indy: invoices of the last 120 days, hourly.
- Venues' own event pages: daily, for added-date checks; many can't be read (robots.txt, connection errors, pages drawn by scripts).

**Market pages:** Events lists 13,990 events in the next 60 days; its "price history" is the Ticketmaster face-value range, not resale. Artist pages show audience numbers (seasonally adjusted by default) and **possible added dates with a strength label**: open and confirmed; not verified on the venue site; spotted on resale but not on Ticketmaster ("likely speculative"); possible playoff hold. These labels are ready-made inputs for H5. Resale prices per event were not visible on the pages checked: confirm in the database whether Ticker data is listing-level or aggregate (4.1).

### 4.1 Platform and data review (before any modelling)
The owner asked for a fresh look: review the platform and the data, flag issues, and propose methodology changes where the data or the business differs from this brief's assumptions.
- **What to review:** the dashboard and its code (`app.bas-canada.ca` is behind Cloudflare Access: review the Streamlit code in the repo and, if possible, run it locally on the read-only connection; don't try to get through Cloudflare; Loick's snapshot of the live pages is in 4.0), the collectors' definitions of prices and fields, `db/schema.sql`, `docs/`, and the data itself.
- **Look specifically for:**
  - which seat-level fields exist (section, row, GA flag, obstructed, accessible) and in which tables;
  - venue capacity coverage for the three tiers;
  - whether Ticker prices are listing-level or aggregates;
  - how the dashboard computes margin, and whether it includes the 6.8% fee and financing;
  - whether loan usage history exists anywhere;
  - data errors: duplicates, stale prices, currency mix-ups, time zones, cancelled events still priced;
  - anything in this brief that the data contradicts.
- Results go in 4.3.

### 4.2 Data audit
Write `outputs/<run>/00_data_audit/data_audit.md` with tables and charts:
1. **Coverage over time** per relevant table: first/last date, rows, distinct events/artists/venues (events, signals, ticker_series_daily, ticker_snapshots, ticker_sales, indy_invoices, indy_inventories, sync_inventories, venue_cal_spotted).
2. **Series length and lead time** (section 3.3), with the date daily Ticker storage started.
3. **Horizon feasibility table** with verdicts.
4. **Signal coverage**: % of artists and event-days with each signal; typical signal age.
5. **Join quality**: match rates between Ticketmaster, Ticker, Soundcharts and Indy events via `id_mapping`; quantify what unmatched rows exclude.
6. **Price basics**: distribution of daily log changes by days-to-show bucket; share of zero-change days; missing days; outliers (flag, don't delete).
7. **Lifecycle curve**: mean and median log price relative to price at `d = -30`, by `d`, split by venue size and country.
8. **Volatility by days to show**: standard deviation of daily log changes per `d` bucket. This feeds the risk model (section 9.2).
9. **Ask vs trade gap** where both exist.
10. **The owner's book**: tickets bought/sold, realized margin distribution, days held, sell-through by days before show, number of distinct events held at once over time. Expect only about 10 days of history (first purchase Nov 12, 2026, section 4.0): describe it, don't model it, and say when it becomes usable.
11. **Seat attributes**: coverage of section, row, GA, obstructed and accessible in market data and in the owner's inventory and sales; share of GA listings by venue tier.
12. **Venue tiers**: events and owner positions by tier; capacity coverage.
13. **Owner's realized performance** (Indy): realized return net of the 6.8% fee and financing, by venue tier, GA vs reserved, and days held. A direct first test of the owner's hunches.
14. **Financing**: loan usage reconstructed from purchases outstanding at cost over time, against the $200,000 limit and the $50,000 minimum.
15. **Artist selection** (section 3.7): the list, counts per selection rule, venue-tier mix, coverage of all tracked data.
16. **Signal structure (PCA, diagnostic only).** Which demand signals move together, before any model uses them.
    - *Purpose.* Find redundant signals (e.g. Spotify listeners vs followers, Wikipedia views vs Trends), check that the signals split into the families the hypotheses assume (audience, attention, supply), and propose the weights of the demand index in 7.2. **Not** to decide which signals predict prices: PCA ignores the target, and low-variance components can matter as much as high-variance ones in a regression (Jolliffe 1982). Predictive usefulness is tested in Model A3.
    - *Data.* Artist-week panel of the monitored artists (section 3.7). Use **growth rates** (7- and 28-day log changes), never levels: trending levels make the first component a trend. Point-in-time values only (collection timestamps, raw not seasonally adjusted, section 3.4).
    - *Scaling.* Standardize every signal (PCA on the correlation matrix): the signals have very different units and variances (Jolliffe and Cadima 2016).
    - *Missing data.* Trends stops on Nov 16; many small acts have no Wikipedia article. Headline: PCA on the complete-case subset, reporting how many artist-weeks and artists are excluded. Robustness: Trends dropped; or the EM approach for unbalanced panels (Stock and Watson 2002). Never impute silently.
    - *Number of components.* Scree plot, share of variance explained, and the Bai and Ng (2002) information criteria (report them, but with roughly 10 to 15 signals they are only a guide). Keep a component only if it has a one-sentence plain-English reading.
    - *Stability.* Re-estimate on each walk-forward training window (section 6.1), never once on the full sample, which would leak future information. Plot loadings over windows; flipping or reshuffled loadings mean the structure isn't stable enough to use in a model. Report by country and venue tier if samples allow.
    - *Output.* Correlation heatmap, scree plot, loadings table with a plain-English label per component, loading stability chart, and the proposed signal families and demand-index weights. Log every choice (signals included, transformations, number of components) in the decision log.

### 4.3 Issues and methodology proposals
Write `00_data_audit/review_and_proposals.md`. For each finding: issue, evidence, impact on this brief, proposed change, adopted or not.
- **Adopt** changes that stay within Loick's fixed choices: explainable models, 1-week and 1-month horizons, portfolio VaR/ES, ML deferred, read-only, no paid APIs. Log each in the decision log with "Loick review: required".
- **Propose only** anything that contradicts those fixed choices: put it in `QUESTIONS_FOR_LOICK.md` and continue with the brief's approach.

Continue to Phase 1 without waiting. Log key findings and every data-handling choice in the decision log.

---

## 5. Phase 1: Hypotheses (owner input, batched)

> **In plain words:** turn the owner's experience into a list of statements the data can confirm or reject.

### 5.1 Already answered (owner and his partner Mathieu, call with Loick, 2026-11-21)
- Seat quality matters like real estate: row, obstructed view, accessible seats (section 3.2).
- Small venues (under 5,000) tend to perform better. General admission tends to perform better.
- When a show is cancelled, the marketplace refunds (details to confirm, 5.2).
- Holding period varies but is usually short, to limit margin-loan interest.
- Sell threshold: 20 to 25% "minus fees". Fees: 6.8% of the resale price plus 1% per month on the drawn margin loan (section 3.6).
- Added dates usually lower prices (supports H5).

### 5.2 Remaining questions
At the very start of the session (before Phase 0 runs), ask the owner and Mathieu **all** of these in one message:
1. When do prices usually peak and bottom relative to the show? Different by venue tier, genre, country?
2. Which signals do you watch before buying? Which have fooled you?
3. Is the 20 to 25% sell threshold measured before or after the 6.8% fee and the interest?
4. When a show is cancelled, what exactly is refunded (face value, what you paid, fees?) and how fast? Is it different for tickets you hold vs tickets you already sold?
5. Does the cost recorded in Indy include the fees you paid when buying?
6. Can you share the loan balance history (or monthly statements) and roughly the equity in the business, so risk can be shown as a share of capital? In which currency is the loan?
7. "Under 5,000 performs better": did you mean venues under 5,000 seats?
8. Do you hold accessible seats? Any resale restrictions on them?
9. Approve adding a free FX source (Bank of Canada) to combine CAD and USD risk? (Yes/no.)
10. Three artists you hold (Oasis, Sasha Keable, Ashe) aren't on the platform's monitor list, so they have no Spotify or social signals. Do you want them, and any artist you plan to trade, added? (About 32 Soundcharts queries a month each.)
11. Every purchase shows "UNPAID" in Indy. What does that mean: not yet paid to the seller, or not yet drawn on the loan? It changes how loan usage is reconstructed.
12. The dashboard shows margin as a share of the sale price (22% recently). Is your 20 to 25% sell threshold measured the same way, or as a rise above cost?

If an answer is missing, use the default, log it as an assumption, and keep going. Defaults: sell threshold is gross (1.20 × cost); a cancellation refunds cost and the loss is the financing accrued; Indy cost excludes buying fees; no loan history (reconstruct usage from purchases); "under 5,000" means venue capacity; accessible seats excluded from market indices and flagged; no FX source (separate books); monitor list unchanged (unmonitored artists get market-only features); "UNPAID" purchases still count as loan usage; the sell threshold is a rise above cost.

**"Perform better"** is measured two ways: the owner's realized return net of fee and financing (Indy), and the market price change after purchase.

Write `01_hypotheses.md`: ID, statement, expected sign, measuring variable(s), horizon, source ("owner", "Loick", "data audit"). Starting set (replace or extend with the owner's):

| ID | Hypothesis | Expected sign | Measured by |
|---|---|---|---|
| H1 | Prices follow a lifecycle curve in days to show | curve shape | days-to-show buckets or spline |
| H2 | Rising audience momentum pushes prices up | + | 7- and 28-day growth in Spotify listeners; follower growth |
| H3 | Attention spikes lift prices short-term | + short, fading | 7-day change in Wikipedia views / Trends |
| H4 | Growing supply pushes prices down | - | change in listing count; listings / capacity |
| H5 | A spotted or confirmed added date lowers the original show's price (owner-confirmed) | - | venue_cal_spotted strength, days since spotted |
| H6 | Small venues (under 5,000) perform better than medium and large (owner) | + small vs large | venue tier dummies; interaction with H2 |
| H7 | Weekend shows carry a premium | + | Fri/Sat dummy |
| H8 | Postponements and status changes hit prices | - | status-change dummies |
| H9 | Primary price range anchors resale levels | + | Ticketmaster min/max |
| H10 | Canada and US markets behave differently | ? | country interaction |
| H11 | General admission performs better than reserved seating (owner) | + | GA flag (listing or position level); share of GA listings |
| H12 | Seat quality is priced like real estate: closer rows and better sections cost more, obstructed view less, accessible seats are a separate market (owner) | row closer +, obstructed - | Model A0 |
| H13 | Better seats appreciate differently over the lifecycle | ? | seat quality × days to show, in A0 / A2 |

---

## 6. Phase 2: Backtest harness and benchmarks (build before any model)

> **In plain words:** set up a fair test. Every model is judged only on forecasts it made without seeing the future, and it must beat a simple rule of thumb. Error bars show how much of a result could be luck.

### 6.1 Walk-forward design
- **Forecast origins:** weekly (one observation per event per week). Cuts overlap and autocorrelation compared to daily rows.
- **Expanding training window**, re-estimated at each origin (or monthly to save time), minimum training length in config.
- **Embargo:** at test origin *T*, training uses only rows whose target was realized by *T* (`t + h <= T`). Unit-test it.
- **Point-in-time test:** unit-test that no feature uses data collected after its origin date.
- **Locked final holdout:** the most recent ~20% of calendar time. Untouched during development. Evaluate once, at the end (D. ch. 8.5: re-using the test window to refine a model is data mining).
- **Segments:** report by venue tier, GA vs reserved, days-to-show bucket, country, artist tier.

### 6.2 Benchmarks every model must beat
1. **No change** (random walk): predicted log change = 0.
2. **Lifecycle curve:** average log change for the same days-to-show bucket (and venue tier) in the training data. This is the real bar.
3. For binary models: **base rate**.

### 6.3 Metrics
- Continuous: MAE, RMSE of log change, directional hit rate, out-of-sample R² relative to the lifecycle benchmark (`1 - SSE_model / SSE_benchmark`), Diebold-Mariano test vs benchmark with HAC variance.
- Binary: log loss, Brier score, AUC, calibration curve and slope.
- **Economic backtest:** a simple rule (e.g. "buy when predicted probability of clearing the break-even hurdle > p") with the owner's real costs: 6.8% seller fee on the sale price, 1% per month financing on cost pro rata over the holding period (above the $50,000 minimum draw), and his sell rule (sell when price >= 1.20 × cost, robustness 1.25; otherwise sell at the horizon end at market). Compare against "buy everything eligible" and, where possible, the owner's actual trades. P&L, hit rate, worst drawdown, trades. Illustrative only (asks aren't fills).

### 6.4 Bootstrap for uncertainty (dependent-data versions only)
Use the bootstrap to put **confidence intervals on backtest metrics and model comparisons**. It complements the walk-forward, it does not replace it.
- **What a row is.** The walk-forward produces a table of **forecast records**: one per (event *i*, origin week *t*, horizon *h*), holding the forecast, the realized log change `log(P[t+h] / P[t])`, and the loss (squared error, Brier term, hit/miss, P&L). The bootstrap resamples these records. It never resamples prices.
- **Never resample individual records.** They are serially correlated (a 1-month target measured weekly overlaps the next three) and cross-sectionally correlated (same week, same artist). Record-by-record resampling gives falsely narrow intervals.
- **Resample blocks of consecutive calendar weeks**, taking every record in each week together. Inside a block the weeks keep their original order; blocks are drawn with replacement and placed end to end until the resampled series is as long as the original. Then recompute the metric. This keeps the cross-sectional correlation inside each week and the serial correlation inside each block. Use the **stationary bootstrap** (Politis and Romano 1994) over the sequence of weeks so serial correlation is kept too; choose the expected block length with the Politis-White (2004) automatic rule on the weekly aggregate loss series (`arch.bootstrap.optimal_block_length`). Robustness: moving block bootstrap with the same length.
- **What to bootstrap:** each metric in 6.3, the difference in loss between each model and the lifecycle benchmark (report the share of bootstrap draws where the model wins), and the economic backtest P&L.
- 2,000 replications by default; log runtime.
- **When resampling for risk** (VaR estimation uncertainty in section 9), resample **returns** (daily log changes, standardized by days-to-show volatility), never price levels. Levels are non-stationary, differ across events and expire at the show. If a price path is needed, rebuild it from today's price by cumulating the resampled returns.
- **State the limits** in the report: the bootstrap only reshuffles the history you have. It can't create tail events that never happened and doesn't fix structural breaks.

---

## 7. Econometric hygiene (applies to every model)

> **In plain words:** checks that stop the models from fooling us: too many variables, signals that say the same thing twice, and error bars that look tighter than they really are.

### 7.1 Overfitting
- Base models use roughly **8 to 12 regressors**, each tied to a hypothesis ID.
- **Effective sample size is events and artists, not rows.** Report distinct events and artists per model; keep at least ~10 to 20 distinct events per parameter.
- Report the gap between in-sample and walk-forward fit.
- **Coefficient stability:** re-estimate per walk-forward window, plot each coefficient over time. Sign flips are red flags.
- **BIC** for lag length and nested model choice.
- **LASSO / elastic net** with time-ordered CV on the wider candidate set, as a challenge only. Report which variables survive across folds (stability selection). The reported model stays a plain regression.
- Report how many specifications were tried; treat p-values near 0.05 as weak evidence.

### 7.2 Correlation between regressors (multicollinearity)
Correlation matrix and **VIFs** for every model; flag VIF > 5, act on VIF > 10. Fix by keeping one variable per signal family, or by a **demand index** (average of z-scored growth rates, written as a formula). PCA as diagnostic only (audit item 16): use it to group signals into families and set the index weights, not to put unlabelled components into a base model. If the first component's loadings are close to equal across a family, keep the simple average; it is easier to explain.

### 7.3 Serial correlation
- Panel models: cluster standard errors by **artist**; also **two-way by artist and week**, or **Driscoll-Kraay**. Headline the most conservative.
- Time-series models: **Newey-West (HAC)** with lags at least the overlap (h/7 for weekly data and an h-day target).
- Diagnostics: Wooldridge panel test or Breusch-Godfrey; Ljung-Box on time-series residuals; Portmanteau on VAR residuals.

### 7.4 Heteroskedasticity
- Model log prices / log changes.
- Robust standard errors by default (cluster-robust covers this; HC3 for unclustered OLS).
- Report Breusch-Pagan and White tests; plot residual spread by days to show and venue size.
- For the logit/probit, heteroskedasticity biases coefficients, not just SEs: run a heteroskedastic probit as a robustness check.
- For forecast intervals and risk, model volatility explicitly (EWMA, section 9.2).

### 7.5 Stationarity (VAR and any time-series model)
ADF and KPSS on every series; difference where needed. If levels look cointegrated (Johansen), report it and log a VECM as a proposal, but don't build it.

---

## 8. Phase 3: The models

> **In plain words:** the forecasting models, from simplest to richest: what seats are worth (A0), what makes a show expensive and how prices move (A), the chance of clearing break-even or hitting +20% (B), and how demand signals and prices feed each other week to week (C). Every result comes with a plain-English reading.

Libraries: `statsmodels`, `linearmodels`, `scikit-learn`, `arch`, `scipy`. Write a model card for each model and horizon (section 12.2).

### Model A0: Hedonic seat model (run first, if listing-level data exist)
- `log(listing price) = event-day effect + seat attributes + error`, with seat attributes = row (or row bucket), section tier, GA, obstructed, accessible, number of tickets in the listing. The event-day effects are the **quality-adjusted price index**: the target for A2, B and C, and the basis for marks in risk.
- Also estimate it on the owner's realized sales (Indy), relative to that day's event index: the seat premiums he actually gets.
- Plain-English output, e.g. "rows 1 to 5 sell at +X% vs row 20+; obstructed view -Y%; GA +Z% at small venues".
- If only aggregate prices exist: skip A0, use the fallback in 3.2, and log it.

### Model A: Regressions
- **A1, levels / "what makes a show expensive"** (cross-sectional): log price index at a fixed point (e.g. `d = -30`) on log listeners, venue tier dummies (log capacity within tier as robustness), GA share, weekend dummy, country, primary price anchor, artist tier. The explainability baseline.
- **A2, changes / predictive** (panel): `log(P[t+h] / P[t])` on hypothesis variables at *t* (including venue tier and GA), days-to-show buckets and month dummies. Pooled OLS with clustered SEs as headline; event fixed effects as robustness. One regression per estimable horizon.

### Model A3: Supervised dimension reduction (robustness, after A2)
- **Question:** do the demand signals, combined, forecast price changes better than A2's hand-picked hypothesis variables? And which signals carry the predictive weight?
- **Same target, horizons, sample and harness as A2** (1 week and 1 month, walk-forward, embargo, locked holdout). Lifecycle variables (days-to-show buckets, venue tier, month) stay in every specification as controls; only the signal block is reduced. Every step (screening, scaling, components) is re-estimated inside each training window.
- **Variants, simplest first:**
  1. *Plain PCA regression* (diffusion index, Stock and Watson 2002): regress the target on the first k components of the standardized signals. The baseline for the others.
  2. *Targeted predictors* (Bai and Ng 2008): screen signals first on their predictive power for the target in the training window (hard threshold: t-statistic from a single-signal regression with clustered SEs; soft threshold: LASSO/elastic net), then run PCA on the survivors. Bai and Ng find the selected set changes with the horizon and sample period, so run 1 week and 1 month separately and report how often each signal is selected across windows.
  3. *Scaled PCA* (Huang, Jiang, Li, Tong and Zhou 2022): multiply each standardized signal by its slope from a single-signal predictive regression on the target (training window only), then run PCA. Signals with no predictive slope shrink toward zero.
  4. *Three-pass regression filter / partial least squares* (Kelly and Pruitt 2015): builds components that are relevant for the target by construction; needs only the number of relevant factors (start with 1).
- **Number of components:** k = 1 to 3, chosen by time-ordered cross-validation inside the training window; report all k.
- **Report:** out-of-sample R² vs the lifecycle benchmark and vs A2, Diebold-Mariano tests, block-bootstrap intervals (section 6.4); loadings or weights per signal with plain-English readings; selection frequency per signal across windows.
- **Reading the result.** If a variant beats A2 out of sample, A2 is missing information: name the signals that drive it and propose adding them, or the demand index, to A2 (logged, Loick review: required). If none beats A2, A2's simpler variables are enough: that is the expected and useful outcome. A3 never becomes the headline model: its components are harder to explain (principle 1).
- **Effective sample:** count parameters including the screening and scaling steps; keep the 10 to 20 events per parameter rule (7.1).

### Model B: Logit / probit for "price goes up"
- Three targets, each for 1 week and 1 month:
  1. **Break-even:** `1{ P[t+h] / P[t] > 1 + hurdle_h }`, with hurdle 7.5% at 1 week and 8.4% at 1 month (section 3.6).
  2. **Owner's sell target:** the price **reaches** +20% at any point within the horizon (a "touch" target, since he sells as soon as it does); robustness at +25%.
  3. **Zero threshold**, for reference.
- Same regressors as A2. Logit headline (odds ratios), probit robustness.
- Report **average marginal effects**, calibration plot, Brier, AUC vs base rate, class balance per horizon.

### Model C: VAR for artist-level dynamics
- Artist-week variables, 3 to 5 of them: (1) artist price index (weekly change in median log price across the artist's upcoming shows, after removing the lifecycle curve), (2) Spotify listener growth, (3) Wikipedia view growth (or Trends), (4) change in listing supply.
- The artist index only exists while an artist has upcoming shows. Treat gaps between tours as missing, don't interpolate; report the distribution of uninterrupted series lengths.
- Main specification: **pooled panel VAR** with artist fixed effects. With short series per artist, fixed effects in a dynamic panel are biased (Nickell 1981, bias of order 1/T): report the average T per artist; if T < 30, also estimate with forward orthogonal deviations (Arellano and Bover 1995) and log the comparison.
- Lag length by BIC, maximum 4 weeks.
- Outputs: **Granger causality**, **impulse responses** with bands, **forecast error variance decomposition**.
- Forecasts for **1 week and 1 month** (1 and 4 weekly steps ahead), scored in the same walk-forward harness as the other models.

### Model D: Machine learning benchmark (deferred)
Gradient boosting is not outdated and is strong on tabular data, but **don't build it** in this round. Later, if Loick asks, use it to measure how much accuracy the explainable models give up.

---

## 9. Phase 4: Portfolio risk (VaR and ES)

> **In plain words:** how much the tickets currently held could lose on a bad day or a bad week (the worst 1 in 20), which shows drive that risk, and how close the loan is to its limit.

Goal: how much could the **current ticket book** lose, at a stated probability and horizon, and which positions drive that? Loick wants **portfolio-level** risk. Do not report VaR per artist. Artists only matter as a driver of correlation (9.5).

### 9.1 Framing: each concert is an asset, each ticket a share
- A **position** is (event, seat class), where seat class is GA or a section and row bucket, with quantity `q` tickets and unit cost. Its market price `P` per ticket comes from comparable seats: the same section and nearby rows if listing data exist; else the event's quality-adjusted index (A0) times the seat premium; else the event median (logged). Value `V = q x P`. Portfolio value = sum of position values. Accessible seats are marked separately and flagged.
- Positions: unsold inventory (`indy_inventories`, falling back to `sync_inventories`) plus purchased tickets not yet listed. Parking passes and other non-ticket items are kept apart: valued at cost and reported separately.
- **Loss** over horizon *h*: `L = V_now - V_{now+h}` **plus financing carry** (1% per month on cost above the minimum draw, pro rata: about 0.23% of cost per week), per currency book (CAD, USD).
- **Where the equity analogy breaks, and what to do about it:**
  1. **Expiry.** The asset dies at the show, and its risk changes as the show nears, like a bond whose risk shrinks as maturity approaches (D. ch. 6). A show 30 days out is not the same asset as one 5 days out. So returns must be **standardized by days-to-show volatility** (9.2), not pooled raw.
  2. **Thin trading.** Prices are asks, many days have no change, some have no listings. Report the share of zero-change and missing days per position; carry the last price forward at most 3 days, after that mark the position "stale" and log it.
  3. **Terminal liquidity.** An unsold ticket near the show can only be dumped. That loss is not captured by daily VaR: cover it with the "stuck at the show" stress scenario (9.7).
  4. **Herding near the show.** Many brokers cutting prices at once can amplify falls (D. ch. 10, endogenous risk). Treat historical tails as a floor, not a ceiling.

### 9.2 Return construction
- Daily log change of each position's price: `r_t = log(P_t / P_{t-1})`.
- **Volatility by days to show:** estimate an EWMA volatility (λ = 0.94, 30-day burn-in, D. ch. 2.2 and 5.5) per days-to-show bucket and venue tier, on all tracked events of the selected artists. Standardized return `z_t = r_t / σ_t`. This is what makes events at different points of their life comparable, and it is the input to filtered historical simulation.

### 9.3 Methods (implement in this order)
For each method, compute **VaR and ES (ES = CVaR = expected loss beyond VaR)**. The primer explains each.

1. **Historical simulation, "histogram" (D. ch. 5.2), headline.** Take the history of portfolio returns obtained by applying past daily returns to **today's positions**, sort them, read VaR as the p-quantile and ES as the mean of the losses beyond it. Most positions won't have enough own history, so the headline version is **factor historical simulation** (section 9.5): replay past factor returns and add idiosyncratic draws. Two versions:
   - *Plain HS*: past raw returns.
   - *Filtered HS* (Barone-Adesi et al. 1999; Hull and White 1998): past standardized returns `z` rescaled by each position's **current** volatility for its current days to show. Preferred, because it adjusts to where each event is in its lifecycle.
2. **Parametric Student-t (D. ch. 5.3.3).** Fit ν (degrees of freedom) by maximum likelihood on standardized returns. Portfolio P&L = `x' r` with `x` the dollar exposures; its scale is `sqrt(x' S x)` where `S` comes from the dependence approach in 9.5. VaR and ES from the t formulas in the primer. Remember the variance adjustment: a t with scale `s` has variance `s² ν / (ν - 2)` (D. eq. 5.5).
3. **Comparison methods** (cheap, report next to the main two):
   - *Parametric normal* (D. ch. 5.3.2): a baseline that will likely understate tail risk; its gap to the t result shows how much fat tails matter.
   - *Age-weighted HS* (Boudoukh, Richardson and Whitelaw 1998): HS with exponentially declining weights on older days.
   - *Cornish-Fisher VaR*: normal VaR adjusted for observed skewness and kurtosis.
   - *EVT* (D. ch. 9): **not now.** It needs roughly 1,000+ observations and probabilities of 0.4% or smaller to be reliable (D. ch. 9.3.3). Log it as "not feasible yet" with the date it might become feasible.
4. **Monte Carlo**: last, see section 10.

### 9.4 Horizons and probability levels
- **Horizons:** 1 day (headline) and 1 week. For 1 week use **direct 1-week returns** (overlapping) in HS, and report square-root-of-time scaling of 1-day VaR only as a comparison, flagged: D. ch. 4.6 shows the square-root rule is only valid for IID normal returns, and VaR loses meaning at long holding periods. No 1-month VaR: too few independent observations.
- **Probability levels:** 5% (95% confidence) is the headline. 1% only where data allows: HS needs at least `3 / p` observations (300 for 1%, D. ch. 5.2.2), and HS-based ES needs at least ~10 tail observations (about 1,000 for 1%, D. ch. 5.2.1). Where history is shorter, report 1% from the Student-t only and flag it.

### 9.5 Dependence between events
The book may hold many events at once, and most pairs will **not** have a long history of being priced together: events go on sale at different times and many are tracked for only weeks. So a full event-by-event correlation matrix can't be estimated (with N events and far fewer overlapping days, the sample matrix is singular and noisy). The solution is to **borrow history from the whole market**: describe each event by its characteristics, estimate how events with those characteristics move together using every tracked event, and derive correlations from that.

#### 9.5.1 Headline: characteristics-based factor model (Loick's proposal)
- **Factors** (each is a 0/1 membership, known from the event's characteristics, not estimated per event):
  1. *Market*: all tracked events. Captures the calendar date: a common shock on a given day.
  2. *Country* (Canada, US).
  3. *City* (only cities with at least 20 tracked events; others fall back to country).
  4. *Artist* (only artists with at least 2 tracked events; others have no artist factor).
  5. *City-month* (shows in the same city within the same calendar month): captures show-date proximity. Shows close together in one city compete for the same buyers. This factor can turn out negative; let the data say.
  6. *Final fortnight* (events within 14 days of the show): a common lifecycle shock near shows. Optional; keep it only if it improves the risk backtest.
  7. *Venue tier* (small, medium, large): events at small venues may move together. Optional, same rule.
- **Estimation.** Each date, regress the standardized returns (section 9.2) of **all tracked events of the selected artists (section 3.7), not just held ones**, on the membership dummies (a cross-sectional regression, as in Fama-MacBeth or fundamental factor models). The coefficients are that day's factor returns. Use a ridge penalty for factors with few members, so thin factors shrink toward zero. Store the factor return history.
- **Covariance.** `S = B Σ_F B' + D`: `B` = membership matrix of the held positions, `Σ_F` = covariance of factor returns (EWMA, λ = 0.94; Ledoit-Wolf shrinkage if the factor history is short), `D` = each position's idiosyncratic variance for its days-to-show bucket and venue tier. Positive semi-definite by construction.
- **Why it works here.** A brand-new event has exposures on its first day (it already has an artist, a city and a date), so it gets correlations with no own history.
- **Explainability output.** A table of implied correlations by pair type, e.g. "same artist, same city: 0.6; same country only: 0.1; different country: 0.05". Put it in the risk report.
- **Use it in two methods.** (a) Student-t: portfolio scale `sqrt(x' S x)`. (b) **Factor historical simulation**: replay each past date's factor returns jointly (keeping their real co-movement and tails), add an idiosyncratic draw per position from its bucket's empirical standardized residuals, rescale by current volatility, revalue the book.
- **Guard against overfitting:** start with factors 1 to 4, add 5, 6 and 7 one at a time, keep each only if the 1-day VaR backtest (9.8) does not get worse. Log each choice.

#### 9.5.2 Validation: pair-level correlation regression
For the pairs that **do** have at least 60 common trading days: compute their correlation of standardized returns, apply the Fisher z transform, and regress it on pair features (same artist, same city, same country, absolute days between show dates, both in final month). Compare these predicted correlations with the factor-implied ones from 9.5.1, by pair type. Large gaps mean a missing factor: log and investigate. Don't use this regression directly as the risk matrix (it isn't guaranteed positive semi-definite); if you test it as a robustness variant, project it with Higham's nearest-correlation-matrix algorithm and log that.

#### 9.5.3 The ladder (compare all on the same book)

| Level | Approach | How dependence enters | Data / compute | Use |
|---|---|---|---|---|
| 1 | **Full multivariate model + Monte Carlo** (DCC-GARCH or Student-t copula, D. ch. 1.8, 3.4, 7.4) | estimated dynamic correlations | most data, most compute, least explainable | section 10, flagged |
| 2 | **Characteristics factor model** (9.5.1), Student-t and factor HS | shared membership in market, country, city, artist, city-month factors | low compute, explainable, needs no own history | **headline** |
| 3 | **Event-level HS on common calendar dates** | past joint moves replayed as they happened (D. ch. 5.2) | needs long overlapping history | robustness, on the subset of positions that have it |
| 4 | **Shrunk sample covariance** (Ledoit and Wolf 2004) | sample correlations pulled toward a simple target | needs long overlap | robustness, same subset |
| 5 | **Block correlation**: 1 within an artist, one common ρ across artists | one or two numbers | trivial | sanity check |
| 6 | **Bounds**: perfect correlation (sum of standalone ES) and independence | none | trivial | report always |

ES is subadditive, VaR not always (D. ch. 4.4), so use **sum of standalone ES** as the conservative bound. Log which level drives the headline and why.

### 9.6 Attribution (by position, not by artist)
- **ES contribution** of each position: its average loss in the scenarios beyond VaR (from HS). Contributions add up to total ES.
- Top 10 positions by contribution, and concentration (share of exposure in the top 5 events).

### 9.7 Stress scenarios
- *Show cancelled*: the marketplace refunds (owner, 2026-11-21). Default loss = financing accrued since purchase plus any fees not refunded; confirm with question 4 in 5.2.
- *Added date announced*: apply the empirical price response to spotted/confirmed added dates (from Model A2, H5) to all positions at that artist and city.
- *Market-wide shock*: replay the worst observed week and month of the market index.
- *Artist run hit* (added in v6): the whole P!NK Las Vegas run (11 dates, about 72% of the book at cost on 2026-11-21) cancelled, postponed or repriced together. Report it on its own: with this much concentration, the artist and city factors drive the headline numbers.
- *Stuck at the show*: positions unsold near the show valued at the owner's historical end-of-life sell-through and discount. He has no end-of-life history yet (section 4.0): until he does, use the market's get-in price path over the final 14 days, and log it.
- Optionally combine scenarios with the model distribution using the Berkowitz (2000) mixture (D. ch. 8.6.3), with the scenario probability logged as an assumption.

### 9.8 Backtesting the risk model (D. ch. 8)
- The owner's book only has about 10 days of history (section 4.0), far too short to backtest on reconstructed past books. **Headline backtest:** hold today's book composition fixed and replay it on past market data (comparable events at the same days to show); each day, compare 1-day VaR with the next day's mark-to-market P&L. Log it as "Loick review: required". Once the real book has about 250 trading days of history, add the backtest on reconstructed past books.
- **Violation ratio** = observed / expected violations. Rule of thumb (D. ch. 8.1.4): 0.8 to 1.2 good, below 0.5 or above 1.5 poor.
- **Coverage test** (Kupiec, D. ch. 8.3.1). With few violations, use the **exact binomial p-value** instead of the asymptotic chi-squared.
- **Independence test** (Christoffersen, D. ch. 8.3.2) and the **joint test** (D. ch. 8.3.4).
- **ES backtest**: average normalized shortfall on violation days should be about 1 (D. ch. 8.4).
- Bootstrap confidence bands for the violation ratio (section 6.4 method).
- State the number of tail observations behind each number. Expect thin samples: say so plainly.

### 9.9 Output
`04_risk/risk_report.md`: book at cost and at market; **loan metrics** (book at cost vs the $200,000 limit, current draw vs the $50,000 minimum, weekly financing cost, 1-week ES as a share of remaining headroom and, if the owner shares it, of equity); VaR and ES per method, horizon and level, the implied-correlation table, the dependence-ladder comparison, the pair-level validation, position attribution, stress results, backtest verdicts, caveats. Optionally (only with the owner's approval, since it changes production) propose how a short risk line could join the morning Discord report.

---

## 10. Phase 5: Monte Carlo VaR (last, flagged as expensive)

> **In plain words:** a heavier, simulation-based risk estimate, run last, to check whether it changes the picture from the simpler methods.

Run only after everything else is done and reported. **Flag it in every output as computationally expensive and as the least explainable method.**
- **What:** simulate many joint scenarios of tomorrow's (and 1-week) returns for all positions from a fitted multivariate model, revalue the book in each, read VaR and ES from the simulated losses (D. ch. 7.3 to 7.4).
- **Model options, simplest first:** (a) multivariate Student-t with the factor covariance from 9.5.1; (b) Student-t copula with empirical marginals per days-to-show bucket; (c) DCC-GARCH with t innovations, only if series are long enough.
- **Before running:** time 1,000 simulations, extrapolate, and log the estimate. Default 100,000 simulations; if the estimate exceeds 30 minutes, run 20,000 and log it.
- **Convergence check:** increase simulations until VaR stops changing at the third significant digit (D. ch. 7.5.2). Fix seeds.
- Compare with HS and Student-t. If Monte Carlo doesn't change the picture, say so: that is a useful result.

---

## 11. Autonomous mode (how to run this)

> **In plain words:** the agent runs everything on its own, writes down every judgment call, and only stops for a short list of serious reasons (spending money, touching the live system, personal data, broken tests).

### 11.1 Run order
Owner questions (section 5.2) → Phase 0 (review 4.1, audit 4.2, proposals 4.3) → Phase 1 → Phase 2 → Phase 3 (A, B, C) → Phase 4 → Phase 5 → locked holdout evaluation → final summary. Do not wait for Loick between phases. After each phase: write its report, update the decision log, commit.

### 11.2 Decision log (`analysis/DECISIONS.md`, append-only)
Every judgment call gets an entry. Examples: price basis, outlier rule, dedup rule, horizon verdicts, default assumptions, variable dropped for VIF, lag choice, block length, dependence level used, simplifications, anything that failed and what you did instead.

```
### D-012 | 2026-11-24 | Phase 3 / Model A2
Decision: dropped Instagram follower growth from A2.
Why: VIF 14 with Spotify listener growth; kept Spotify (better coverage, 96% vs 71%).
Alternatives considered: demand index (tried, D-013); keep both (rejected, unstable signs across folds).
Evidence: outputs/2026-11-24/03_models/A2_30d/diagnostics.csv
Impact: headline A2 coefficient on Spotify growth rose from 0.11 to 0.15.
Reversible: yes, config flag `features.a2.drop`.
Loick review: recommended
```

Mark entries **Loick review: required** when the decision materially changes a headline number or rests on an unverified assumption.

### 11.3 Stop conditions (the only reasons to stop and ask)
- A paid API call or backfill would be needed.
- Any change to production code, tables, schedules, dashboard or reports.
- Anything touching personal data.
- The existing test suite fails after your changes.
- A core data problem makes the whole brief meaningless (e.g. price series too short for any horizon). In that case finish Phase 0, write the findings, and stop.

Everything else: decide, log, continue.

### 11.4 Questions without blocking
Put open questions in `analysis/QUESTIONS_FOR_LOICK.md` (question, why it matters, default used meanwhile, decision log ID). Keep going with the default.

---

## 12. Outputs and reporting

> **In plain words:** which files come out, and what Loick reads first.

### 12.1 Folder structure
```
analysis/
  README.md                 how to run, environment, data snapshot
  DECISIONS.md              decision log (11.2)
  QUESTIONS_FOR_LOICK.md    open questions with defaults used
  config.yaml               horizons, hurdle, features, windows, levels, seeds
  requirements.txt          pinned versions
  src/                      extraction, features, harness, models, risk
  tests/                    leakage, point-in-time, embargo tests
  outputs/<YYYY-MM-DD_run>/
    00_data_audit/
    01_hypotheses.md
    02_harness/             benchmarks, folds, bootstrap settings
    03_models/<model_id>/   model_card.md, coefficients.csv, diagnostics.csv, predictions.csv, charts
    04_risk/                risk_report.md, var_backtest.csv, positions_risk.csv, ladder_comparison.csv
    05_monte_carlo/         mc_report.md, runtime log
    SUMMARY_FOR_LOICK.md
    share_with_loick/       copy of all .md, .csv, .png, DECISIONS.md, QUESTIONS_FOR_LOICK.md; no personal data, no secrets
```
Charts as PNG with titles, labelled axes and units. Tables as CSV **and** rendered in Markdown.

### 12.2 Model card (one per model and horizon)
1. Question it answers, in one sentence. 2. Target: definition, price basis, horizon. 3. Sample: dates, rows, distinct events, artists; exclusions. 4. Variables: hypothesis ID, definition, expected sign. 5. Estimation method and SE type, with why. 6. Results: coefficient or marginal effect, robust SE, CI, p-value, **plain-English effect**, expected vs observed sign. 7. Diagnostics (pass / warn / fail). 8. Out-of-sample metrics vs benchmarks with bootstrap intervals, by segment; holdout once available. 9. Verdict per hypothesis. 10. Limits and doubts. 11. Decision log IDs that shaped this model.

### 12.3 `SUMMARY_FOR_LOICK.md`
Two pages max at the top, detail below:
- Data snapshot, window, what ran and what didn't (with reasons).
- Headline table: model x horizon x (OOS metric with bootstrap interval, benchmark metric, beats benchmark?).
- Hypothesis scorecard with plain-English effect sizes.
- Risk snapshot: VaR and ES by method at 1 day and 1 week, the implied-correlation table, the ladder comparison, top position contributions, backtest verdicts.
- **Decisions requiring review**: every "Loick review: required" entry, one line each with its ID.
- Red flags, and what you're unsure about.
- Proposed next refinements, ranked.

---

## 13. Definition of done
- [ ] Owner questions asked once; answers or defaults logged.
- [ ] Artist selection (500 + book) documented, with coverage.
- [ ] Platform review with issues and methodology proposals (adopted vs proposed only).
- [ ] Data audit with series-length facts, horizon verdicts, seat-attribute and venue-tier coverage, owner's realized performance by tier and GA.
- [ ] Hedonic seat model (A0), or the logged fallback.
- [ ] Hypothesis register.
- [ ] Walk-forward harness with embargo and point-in-time tests passing; block bootstrap intervals.
- [ ] Signal-structure PCA (audit item 16) with loading stability.
- [ ] Models A (A0 to A3), B, C for every estimable horizon, each with a model card.
- [ ] Every model compared to the no-change and lifecycle benchmarks out of sample.
- [ ] Overfitting, multicollinearity, serial correlation and heteroskedasticity addressed in every card.
- [ ] Portfolio VaR/ES: factor and plain HS, Student-t, comparison methods, characteristics factor model with its validation, dependence ladder, attribution, stress tests, backtests.
- [ ] Monte Carlo run last, flagged, with runtime and convergence log.
- [ ] Locked holdout evaluated once.
- [ ] `DECISIONS.md`, `QUESTIONS_FOR_LOICK.md`, `SUMMARY_FOR_LOICK.md` and `share_with_loick/` complete.
- [ ] Existing test suite passes; no production code, table or schedule changed.

---

## 14. References
Full annotated list in the primer. Core texts:
- Danielsson, J. (2011). *Financial Risk Forecasting*. Wiley. VaR, ES, HS, EWMA, GARCH, Monte Carlo, backtesting, EVT, endogenous risk.
- Wooldridge, J. M. (2010). *Econometric Analysis of Cross Section and Panel Data*, 2nd ed. MIT Press. Panels, clustering, binary response.
- Hamilton, J. D. (1994). *Time Series Analysis*. Princeton University Press. VARs, unit roots, HAC.
- Lütkepohl, H. (2005). *New Introduction to Multiple Time Series Analysis*. Springer. VAR estimation, Granger, impulse responses.
- Cameron, A. C. and Trivedi, P. K. (2005). *Microeconometrics: Methods and Applications*. Cambridge University Press. Bootstrap, clustering, binary models.
- Stock, J. H. and Watson, M. W. (2019). *Introduction to Econometrics*, 4th ed. Pearson. HAC, pseudo out-of-sample forecasting.
- Hastie, T., Tibshirani, R. and Friedman, J. (2009). *The Elements of Statistical Learning*, 2nd ed. Springer. LASSO, cross-validation.
- Lahiri, S. N. (2003). *Resampling Methods for Dependent Data*. Springer. Block bootstraps.
- McNeil, A. J., Frey, R. and Embrechts, P. (2015). *Quantitative Risk Management*, revised ed. Princeton University Press. Student-t ES, factor models, risk contributions.
- Grinold, R. C. and Kahn, R. N. (2000). *Active Portfolio Management*, 2nd ed. McGraw-Hill. Characteristics-based (fundamental) factor risk models.
- Rosen, S. (1974). Hedonic prices and implicit markets. *Journal of Political Economy*, 82(1). Hedonic pricing.
- Eurostat (2013). *Handbook on Residential Property Price Indices*. Hedonic and repeat-sales price indices, composition bias.
- Jolliffe, I. T. (1982). A note on the use of principal components in regression. *Journal of the Royal Statistical Society Series C (Applied Statistics)*, 31(3), 300-303. Low-variance components can matter for prediction.
- Jolliffe, I. T. and Cadima, J. (2016). Principal component analysis: a review and recent developments. *Philosophical Transactions of the Royal Society A*, 374, 20150202. Standardization, interpretation, variants.
- Stock, J. H. and Watson, M. W. (2002). Macroeconomic forecasting using diffusion indexes. *Journal of Business & Economic Statistics*, 20(2), 147-162. PCA factors as forecasting predictors; unbalanced panels.
- Bai, J. and Ng, S. (2002). Determining the number of factors in approximate factor models. *Econometrica*, 70(1), 191-221. Information criteria for the number of components.
- Bai, J. and Ng, S. (2008). Forecasting economic time series using targeted predictors. *Journal of Econometrics*, 146(2), 304-317. Screening predictors on the target before PCA.
- Huang, D., Jiang, F., Li, K., Tong, G. and Zhou, G. (2022). Scaled PCA: a new approach to dimension reduction. *Management Science*, 68(3), 1678-1695. Scaling predictors by their predictive slope.
- Kelly, B. and Pruitt, S. (2015). The three-pass regression filter: a new approach to forecasting using many predictors. *Journal of Econometrics*, 186(2), 294-316. Target-relevant factors; partial least squares as a special case.

---

## 15. Glossary (plain words)

**Watch out:** **VaR** (value at risk, a loss measure) and **VAR** (vector autoregression, a forecasting model) are different things with nearly the same name.

- **AUC:** how well a model ranks shows. Pick one show that went up and one that didn't: AUC is the chance the model rated the riser higher. 0.5 = coin flip, 1 = perfect.
- **Backtest:** replaying the past to see how a model would have done if it had been used then.
- **Benchmark (lifecycle curve):** the simple rule every model must beat: "each show moves like the average show at the same number of days before the concert".
- **Bootstrap:** reshuffling past weeks many times to see how much a result could change by luck. Gives error bars.
- **Break-even hurdle:** the price rise needed to cover the 6.8% fee and the loan interest: about 7.5% in a week, 8.4% in a month.
- **Brier score:** the average squared miss of probability forecasts. Lower is better.
- **Calibration:** whether "70% chance" really happens about 70% of the time.
- **Clustered / robust standard errors:** honest error bars that allow for related observations (shows by the same artist) and uneven noise.
- **Composition bias:** a median price that moves because the mix of seats listed changed, not because any seat got cheaper or dearer.
- **Days to show (event time):** counting each show's life backwards from the concert (day 0), so every show can be compared at the same stage.
- **Decision log:** the agent's written record of every judgment call, for Loick to review.
- **Embargo:** a rule that stops the model from training on outcomes not yet known at the time of the forecast.
- **ES (expected shortfall, also CVaR):** the average loss on the bad days beyond VaR.
- **EWMA:** a volatility estimate where recent days count more than old ones.
- **Factor model:** describing each show by what it shares with others (same artist, city, month, venue tier) to estimate how shows move together.
- **Fat tails:** big moves happen more often than a normal bell curve predicts.
- **Hedonic model:** pricing a ticket like a house, as the show's value plus premiums for row, section, GA, view.
- **Heteroskedasticity:** the noise level isn't constant (prices are jumpier close to the show).
- **Historical simulation:** replaying past days' price moves on today's tickets to see what losses they would cause.
- **Holdout:** the most recent data, locked away and used only once at the end, like an exam paper kept in a drawer.
- **Hypothesis:** a statement the data can confirm or reject, e.g. "GA tickets rise more".
- **Logit / probit:** models that give a probability (e.g. the chance a price clears break-even).
- **MAE:** the average size of a forecast miss, ignoring direction.
- **Monte Carlo:** simulating many possible futures from a model and counting the losses. Flexible but slow.
- **Multicollinearity (VIF):** two signals that say almost the same thing (Spotify listeners and Spotify followers), which confuses the model about which one matters.
- **Overfitting:** a model that memorizes the past instead of learning from it, and fails on new data.
- **Panel:** data on many shows, each observed over many days.
- **PCA (principal component analysis):** combining many signals that move together into a few summary scores. Good for spotting signals that say the same thing; it does not say which ones predict prices.
- **Supervised dimension reduction:** like PCA, but the summary scores are built to forecast the price, so signals that don't help get little weight.
- **Regression:** estimating how much each factor moves the price, holding the others fixed.
- **Serial correlation:** today's observation resembles yesterday's, so counting both as independent evidence overstates confidence.
- **Stationarity:** a series whose behaviour doesn't drift over time; trending series can fool models.
- **Stress test:** asking "what if?" for a specific bad event (a show cancelled, a market drop).
- **Student-t:** a bell curve with fatter tails, used to model rare big moves.
- **VaR (value at risk):** the loss you'd exceed only on the worst 1 day (or week) in 20.
- **VAR (vector autoregression):** a model where several weekly series (price, Spotify growth, supply) each help forecast the others.
- **Volatility:** how much a price typically jumps around.
- **Walk-forward:** testing by moving through time: train on the past, forecast the next week, move forward, repeat.
