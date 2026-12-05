# Overnight plan, 2026-12-05 (written for Loick)

**Goal:** get DataIQ data on disk (Eagles, P!NK and Ella Langley first, then as many long-dated shows as the cap allows), rewrite and rerun Stages 1 to 4 on the richer data, and have a short list of decisions ready for you in the morning.

**Decisions already made (yours):** D-053 (capped pull, 3,000 read calls), D-054 (HO-001 stays locked; the three artists are a forward test), D-055 (asks are not sales; test which price marks what we could sell for).

## Part 1. Pull the data (`scripts/dataiq_pull.py`)
| Step | What | Calls (rough) |
|---|---|---|
| 1 | The three artists: events, price history, sales, live listings | 100 to 300 |
| 2 | Catalogue of concerts, US and Canada, dated 2026-11-30 to 2028-12-31 | 100 to 400 |
| 3 | Link DataIQ events to our own shows (name, city, date) | none |
| 4 | History and sales for our tracked shows first, then as many other long-dated shows as the cap allows | up to the cap |

**Safety rules:** read-only; no PUT dump endpoints; at least 3.1 seconds between calls (the terms ban faster refreshing); every call logged without the key; stop on any 401, 402, 403 or 429; raw pages saved unchanged under `data/raw/dataiq-2026-12-05/`, which is git-ignored.
**Where the data lives:** on this computer only. Others can open the folder if you give them access; the terms ban reselling, so check with the owner that sharing inside the team is fine (Q-012, item 6).

## Part 2. Rewrite Stages 1 to 4 (only data up to 2026-11-29)
- **Stage 1 (data):** add DataIQ history and sales, the AQ listing tables, and the three artists' show lists. New quality checks: currency (CAD rows), DataIQ-to-Ticker linking rate, the point-in-time timestamps (`inserted_at`) on sales.
- **Stage 2 (identification):** add the **sale-price check** (D-055): on shows with enough sales, which of the median ask, 25th-percentile ask or cheapest ask best tracks the change in the median sale price? Add the DataIQ cross-marketplace gap and AQ gap as candidates (data-found standard: confirmation half only, |t| at least 3).
- **Stage 3 (tests):** the same registered tests, rerun on the longer history; new candidates tested once each and corrected for the larger number of tests.
- **Stage 4 (features):** same rules (point in time, embargo, VIF at most 10); the truncation test runs again.
- **Everything run on my default choices is marked provisional.** Each rerun is a new, dated set of trial IDs; nothing from 2026-12-04 is overwritten.

## Part 3. Tomorrow morning
A short list of decisions, one at a time, in plain words (Q-011, Q-014, Q-015 and any that the rerun raises). I rerun with your answers. Stages 5 to 7 follow after.

## Part 4. Paper trading (not tonight)
A simulated trading platform for the Bas Canada app, using AQ asks as the buy price and the chosen mark as the sell price. **I need to know where the app's code lives** and what it is built with. No real orders, ever.

## What could go wrong
- DataIQ may throttle or start charging: the job stops on the first sign and logs it.
- The new history is SeatGeek and TicketNetwork cheapest asks, not Vivid's median: it extends the signals, not the target.
- Three artists are too few to estimate artist-level signals on their own.
