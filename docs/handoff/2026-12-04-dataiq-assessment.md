# DataIQ (Automatiq): what it contains and how it could help (2026-12-04)

**For:** Loick, and the owner if he decides to buy access. **Status:** desk review of public pages only. No API key yet, and no authenticated call was made.

## Sources read
- **Read:** the API docs (https://api.dataiq.automatiq.com/v1/docs, a Swagger page) and its full spec (https://api.dataiq.automatiq.com/v1/openapi.json); the marketing page (https://www.automatiq.com/dataiq); Automatiq's terms (https://www.automatiq.com/terms-conditions).
- **Couldn't read:** https://dataiq.automatiq.com/ and its pricing and FAQ pages, which sit behind a bot challenge.

## What it contains (from the API spec)
| Endpoint | What it returns | Level | Time stamps |
|---|---|---|---|
| `/v1/events` | Event, venue, date, city, country, performer, category; cross-IDs for Ticketmaster, SeatGeek, Vivid Seats (`vs_id`), TicketNetwork | event | filter "updated after", but no status field |
| `/v1/sales` | Quantity, total price, sale time (UTC), `inserted_at`, exchange, zone, section | sale, down to section (**no row**) | sale time and insertion time: good for point-in-time use |
| `/v1/listings?id=` (live) | Cheapest ask ("get-in") and quantity by section, for AQ (b2b), TicketNetwork, SeatGeek and "td" | section | none: we'd time stamp it ourselves |
| `/v1/listings/historical` | Daily get-in and quantity per event, for SeatGeek, TicketNetwork and "td" | event per day | date only; **no AQ or Vivid Seats columns** |

- **Refresh:** events and sales are updated every 30 minutes (from the docs).
- **Bulk:** events, sales and historical listings have a full export.
- **Authentication:** an API key in a header.
- **Paging:** up to 1,000 rows per page; the live listings call covers one event at a time.
- **Scale** (marketing claims): $8B+ of broker point-of-sale sales; 1.8M historical and 460K current events. No history depth or marketplace list is stated.

## Request limits and price
- **Not published.** No rate limit, quota or price appears in the docs or on the readable pages ("DataIQ Lite" and "Premium" tiers are mentioned elsewhere, without prices).
- **Terms of use:**
  - ban reselling, scraping and building a "similar or competitive" product;
  - ban refreshing ticketing pages more than once per 3 seconds;
  - no research clause.
- **Estimated budget for a daily ranking of about 2,000 live shows:** about 2,050 calls per morning, or about 8,000 if each exchange needs its own call. At one call per 3 seconds, that's 100 minutes to 7 hours, too slow unless the provider allows more. This is an estimate.

## How it could improve the forecasts (ranked)
1. **Longer price history across marketplaces** (historical listings):
   - more weeks for the signals that passed G3 (the gap, listing growth, last week's move);
   - a new cross-marketplace signal: the gap between SeatGeek, TicketNetwork and Vivid prices for the same show.
   - **Caveat:** it's the cheapest ask, not the median, so it wouldn't replace our target directly. Its value depends on how far back it goes.
2. **A second, time-stamped sales source:**
   - sales volume (S20, which passed only at 2 weeks);
   - sell-through (sales ÷ quantity listed);
   - the realized price against the ask;
   - the GA and floor premium at zone level.

   The insertion time stamp allows honest point-in-time tests.
3. **AQ wholesale vs retail prices, by section, live:**
   - exactly the buy-side input the daily ranking needs (Q-011);
   - unlocks S21 (AQ discount).
   - **Caveat:** no AQ history, so it only builds up from the day we start collecting.
4. **Price-cut proxy (S27):** day-to-day drops in section get-in. Not true listing-level cuts: there are no listing IDs.

**Not unlocked:** row-level seat quality (S15), seller concentration (S22), face value (S12), the Vivid median.

## Questions to ask before buying (Q-012)
1. **History depth** of sales and historical listings, for concerts.
2. **Revisions:** can historical rows be revised after the fact? At what time of day is the daily get-in taken?
3. **Coverage:** Canadian shows; the share of market sales the broker data captures; what "td" is.
4. **Limits:** rate limits, daily quota, export format and size.
5. **Price:** which tier includes the API, and any annual minimum.
6. **Terms:** does internal research and a private ranking fall within the terms?
7. **Event status:** where cancellations and postponements appear.
8. **AQ history:** is there any history of AQ (b2b) get-in prices?

## Recommendation
- **Worth pursuing for the research,** mainly for history depth (1) and time-stamped sales (2), but only after answers to questions 1, 4, 5 and 6.
- **No API key yet:** when it arrives, the first step is a one-off, read-only sample pull of a few events, to check history depth and coverage before any bulk export. Paid calls need the owner's approval first (constitution).

## Sample pull (2026-12-04, with the API key): what it looks like
11 read-only calls (events, sales, historical listings), all HTTP 200, about 0.6 seconds each, 3 seconds apart. No bulk export was used. The responses are stored under `data/raw/dataiq-sample-2026-12-04/`, not committed.
- **No rate-limit headers** in any response, so the limits are still unknown (Q-012 item 4).
- **Events:** 589,933 in the catalogue. Fields as documented; `primary_category` is filled (e.g. Theater, Concert), and Ticketmaster IDs use the same format family as ours (e.g. `Z7r9jZ...`).
  - **Matching our shows:** 4 of our shows didn't match by Ticketmaster ID, and 2 past shows didn't match by city and date.
  - **The likely reason:** the events list seems to hold upcoming shows only (a city-and-date search for an upcoming Los Angeles date returned 392 candidates).
  - **Linking past shows** to our panel needs the sales and history endpoints, keyed by DataIQ's own event ID. How to get those IDs for past shows is an open question.
- **Sales:** 651,030 sales since 2026-11-20 (about 46,000 a day).
  - **Each sale has:** quantity, total price, section, zone, marketplace (e.g. "stubhub + viagogo", "go tickets", "Automatiq B2B"), sale time and insertion time (about 15 to 60 minutes later in the sample).
  - **Point in time:** good for honest backtests.
  - **Pulling it:** a full daily pull is about 46 pages of 1,000 rows.
- **Historical listings:** daily get-in and quantity per event for SeatGeek, "td" and TicketNetwork (502,853 rows from one date query). The meaning of `snapshot_date` needs checking: rows came back dated after it.

**What this changes:**
- the data is real and rich;
- the sales feed alone is larger than our current Ticker sales;
- the next step is linking DataIQ event IDs to our shows (through Vivid Seats or Ticketmaster IDs on upcoming shows), and asking the provider how far back sales and history go.
