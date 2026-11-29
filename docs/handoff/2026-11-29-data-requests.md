# Data requests for the Bas-Canada platform (2026-11-29)

**For:** the owner, or the Claude Code agent on the platform PC.
**From:** Loick's research repository (`loick333/forecasting-model`). We read the database through the read-only role `research_loick_ro` and change nothing on the platform.

Four requests, most valuable first.

## 1. Send the 212-concert history folder
On 2026-11-22, your agent pulled about a year of daily Vivid Seats price history (Oct 2025 to Nov 2026) for 212 concerts that had already happened, through the Ticker connector. It saved them as files in its own lab folder, `data/ticker_history/` (its decisions D-014 and D-017), not in the database. Please send that folder, including `sample.csv` and the validation files. Sending files to Loick is enough: nothing needs to change on the platform.
**Why:** our database history is dense for only about three months (Sep to Nov 2026). This folder adds a year, which we need to see seasonal patterns and to test forecasts fairly.

## 2. Fill in venue capacities
583 of the 819 venues that have resale prices in the database have no capacity in `venues.capacity`. That's 55% of priced shows. Ticker's venue data (`v.capacity`) or Ticketmaster's venue pages could fill most of them.
**Why:** your "small venues do better" hunch (under 5,000 seats) can only be tested on 45% of the shows until capacity is known.

## 3. Track more Canadian shows
Only 8.2% of the shows with resale prices are in Canada (167 of 2,028). If you want to trade Canadian tickets, the research needs a more balanced sample. Two ways: more Canadian events tracked in Ticker, and more Canadian artists on the monitor list, which costs Soundcharts queries, about 32 a month per artist.
**Why:** every Canadian result is currently too thin to rely on.

## 4. Longer histories going forward
- **Keep the pre-show archive on for every tracked show.** Since Nov 23 it saves each show's full price history shortly before the show. That's how the long history now grows.
- **Ask Ticker whether deeper history can be bought**, for shows that have already happened. This may cost money, so it's your call. Please tell us the price before buying anything.

**Why:** longer series let us forecast further ahead and see seasonality.

## Not asked yet
Loick is holding two further questions, about the end-of-day price table's coverage since Nov 18 and the city-level Spotify data. Nothing is needed on those for now.
