# Your "seats are like real estate" idea: what we can test, and what we need

**For:** the owner (plain summary first), then the platform's Claude Code agent (data steps).
**From:** Loick's research, 2026-11-29.

## The short version
Your idea is that a ticket is priced like a house: location matters. Row, section and view change the price, the way a street and a floor change a flat's price. We want to test that properly. Today the data only lets us do part of it, and the fix is mostly to **keep collecting seat-level data for a few more weeks**.

## What we have today
- **Most of our price data doesn't show seats.** For each show, Ticker gives a summary of all the asking prices on Vivid Seats at one moment: the cheapest, the middle (median), the number of listings. That's like knowing the median asking rent on a street without knowing which flats are on offer. When cheap seats sell first, the median goes up even though no seller changed their price. So from this data alone we can't see seat quality, and it even blurs real price moves.
- **Completed sales do show seats.** About 45,000 sales on Vivid Seats (since Oct 9) and StubHub (since Nov 6) record section, row, quantity and price paid. That lets us start testing your idea **on real sales**. But almost all of them happen in the last six weeks before a show, not months out, when you buy.
- **Asking prices by section started on Nov 26** (four days so far). They show the price range per section, but **not per row**.
- **AQ wholesale listings, with section and row, also started on Nov 26.**

## What that means
| Question | Can we answer it now? |
|---|---|
| Do better sections and rows **sell** for more, close to the show? | **Partly, yes:** from completed sales. We'll start here |
| How much are rows and sections worth **months before the show**, when you buy? | **No.** There are no seat-level prices that early |
| Do better seats **gain or lose value differently** as the show approaches? | **Not yet.** It needs several weeks of section-level prices |
| Do obstructed-view or general-admission tickets behave differently? | **Partly:** from sales section names, and from AQ seller notes since Nov 26 |

## What we'd like to arrange (data gathering)
1. **Keep the two new collectors running every day:** section-level prices (`section_snapshots`) and AQ listings (`aq_listing_*`). After 4 to 8 weeks we can build a first "seat-quality price index". After about 3 months we can see how seat values move over a show's life.
2. **Ask Ticker whether it can provide prices row by row**, not just section by section. Today the `row` field in the section data is empty. Please tell us the cost before buying anything.
3. **Collect completed sales further from the show.** Today the platform collects sales only for shows in the next 30 days. If the Ticker allowance permits, widening that to 90 days or more would give sales nearer your buying window. Please confirm the cost in Ticker units first.
4. **Optional, with your permission: your own trades.** Your purchases and sales (section, row, what you paid and sold for) are the best evidence of all, because they're where you actually trade. We would only read seat and price fields, never buyer details. We haven't touched them so far and won't without your yes.
5. **Help us rank sections.** A rough tier per venue for the venues you trade most (floor, lower bowl, upper bowl, obstructed) would let us compare seats across venues. Even a short list helps.

## For the platform agent
- Requests 2 and 3 may spend Ticker units. Estimate the units and the cost, and get the owner's approval before running anything.
- Request 4 needs the owner's explicit yes. If given, grant `research_loick_ro` SELECT on the seat and price columns only, i.e. section, row, quantity, unit cost and sale price in `indy_sold_tickets`, `indy_inventories` and `indy_purchase_lines`. No buyer, billing, barcode or note columns.
- Nothing else on the platform needs to change.
