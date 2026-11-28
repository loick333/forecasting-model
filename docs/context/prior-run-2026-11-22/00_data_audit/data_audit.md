# Phase 0: Data audit

Run 2026-11-22.
- **Data:** read-only snapshot `data/snapshots/2026-11-22/` (25 tables, exported through `research_ro`), plus `docs/OWNER_ANSWERS.md`.
- **Code:** `code/modelling/phase0_audit.py` with `code/modelling/config.yaml`. Rerunning the script reproduces every table and chart here.
- **Price basis:** Vivid Seats (`vs`) median listed price before fees, event level. Decisions are logged as D-xxx in `code/modelling/DECISIONS.md`.

> **Rerun note (later on 2026-11-22):** the CSVs, charts and `facts.json` in this folder have been regenerated on the re-exported snapshot (D-016) **plus the connector history of 212 finished concerts** (D-017). The text below describes the first run on stored data only. Main changes on the merged data:
> - **Panel:** 1,681 events (374 finished). The first price comes a median 90 days before the show; 478 events have a price more than 150 days out.
> - **Horizon feasibility:** 1 week has 1,563 events and 14,480 origins; 1 month has 1,279 events and 9,000 origins. Both span 403 days, so both are **estimable** (US); Canada is thin.
> - **Lifecycle vs day 30:** +3.3% at 60 days, flat from about 45 to 14 days, -3.0% at 7 days, -7.3% at 3 days, -11.7% at 1 day, **-15.3% on show day** (887 events).
> - **Volatility:** daily std of log changes is 0.06 at 31 to 60 days, 0.10 at 181+ days, 0.21 in the final 3 days.
> - **Zero-change share:** 29% overall, 20% in the connector history.
> - **Ask vs trade and the owner tables:** unchanged (no sales in the backfill).

## Headline

1. **The stored price history is 9 weeks long, Sep 18 to Nov 22, 2026.** It was backfilled between Nov 17 and Nov 22 through Ticker's 60-day history route. Daily collection only started on Nov 17.
   - Both horizons have plenty of events: 1,357 at 1 week, 1,073 at 1 month.
   - Neither covers a seasonal cycle, so **both are "thin"** under the brief's rule (3.3).
   - **The 1-month horizon can't be tested out of sample yet.** Targets must be realized before each test origin (the embargo), so a 1-month model would train on 1 to 2 origin weeks. It becomes testable at the current rate in about Feb 2027.
2. **The backfilled history is "stickier" than live data.** 33% of daily median changes are exactly zero from Sep 18 to Nov 16, against 6% since Nov 17. A model trained on the backfill and tested on live data crosses a break in how the data was collected. (D-006)
3. **The owner's own book is almost invisible in the price data.** 2 of his 29 shows have a stored price series (both Sam Fender). P!NK's 11 Sphere dates (77% of the book at cost) are tracked by Ticker but have no stored daily series. Portfolio risk (Phase 4) can't mark the book from market prices. (D-009)
4. **The owner trades earlier in the lifecycle than most of the history.**
   - He buys a median 154 days before the show. The stored series start a median 84 days before.
   - 357 events have prices more than 150 days out, and 214 have prices from their first 14 days after on-sale. Those come from upcoming shows whose outcome isn't known yet.
5. **Completed sales clear far below the median ask.** On days with 3 or more Vivid sales, the median sale price is **66% of the median listed price**, and 148% of the cheapest listing. This holds at every days-to-show bucket (309 events, 2,101 event-days). Asking prices overstate what can be realized by about a third. That supports the AQ brief's rule of using completed sales for exits.
6. **There's no listing-level market data, so no hedonic seat model (A0).** Ticker prices are stored as event aggregates. Only `ticker_sales` (Vivid, about 30 days before the show) has section and row. The fallback is used (D-004).

## 1. Coverage over time (`01_coverage.csv`)
| Table | Rows | Window | Distinct |
|---|---|---|---|
| ticker_series_daily | 255,415 | 2026-09-18 to 2026-11-22 | 1,473 events with vs, 6 sources |
| ticker_snapshots | 8,869 | from 2026-11-17 | 1,705 events (AQ prices on 1,565) |
| ticker_sales | 20,476 | 2026-10-08 to 2026-11-22 | 702 events, Vivid only |
| signals | 1.19M | Soundcharts from 2016 (backfilled), Wikipedia from 2015, Trends Aug 19 to Nov 14 | |
| owner tables (indy_*, sync_*) | 29 to 165 | 2026-11-12 to 2026-11-22 | 104 purchases, 52 sold tickets, 29 shows |

## 2. Series length and lead time (`02_series_per_event.csv`, `02_series_length.png`)
- **Series length per event:** median 61 days, 10th percentile 19 days. The 60-day backfill sets the ceiling.
- **Days to show at the first stored price:** quartiles 67, 84 and 148 days. 644 events have a price more than 90 days out; 357 more than 150 days out.
- **On-sale lead time across tracked events:** median 152 days (10th to 90th percentile: 71 to 285). The on-sale date is known for 89%.
- **Finished events with a stored series:** 166. Of those, none has more than about 60 days of history.

## 3. Horizon feasibility (`03_horizon_feasibility.csv`)
| Horizon | Country | Events | Weekly origin pairs | Calendar span | Verdict |
|---|---|---|---|---|---|
| 1 week | All | 1,357 | 9,903 | 62 days | thin (no seasonal cycle) |
| 1 week | US / CA | 1,269 / 88 | 9,290 / 613 | 60 / 62 | thin |
| 1 month | All | 1,073 | 4,970 | 65 days | thin, and **not testable out of sample** under the embargo |
| 1 month | US / CA | 1,004 / 69 | 4,678 / 292 | 65 / 61 | thin |

Effective time dimension: 9 weekly origins for 1 week and 5 for 1 month. Event counts are large, but they all share the same few weeks of market conditions.

## 4. Signal coverage (`04_signal_coverage.csv`)
- **Monitored artists:** 150. 85% of priced events belong to a monitored performer.
- **Soundcharts coverage of monitored artists:**
  - Spotify listeners and followers: 100%.
  - YouTube: 99%; Instagram: 95%; TikTok: 90%.
  - Typical age: 1 to 3 days.
- **Wikipedia:** 88% of monitored artists. **Google Trends:** 76%, and stopped on Nov 14.
- **Point-in-time risk.** Signals carry only the date the value refers to, not when it was collected. Soundcharts history is backfilled, so values may have been revised after the fact. This can't be verified from the lab (D-007).

## 5. Join quality (`05_owner_event_matching.csv`)
- **Ticker matching:** 1,705 auto (10th-percentile confidence 0.98), 146 duplicate, 91 none, 55 uncertain, 4 pending.
- **Events without a performer:** 17%. These are excluded from signal models.
- **The owner's 29 shows:**
  - 21 match a platform event; 13 are tracked by Ticker; **2 have a stored Vivid series.**
  - Unmatched: P!NK's two January 2028 dates, 5 of the Ashe dates (Ashe has no performer link), and a parking pass.

## 6. Price basics (`06_price_basics.csv`)
| Days to show | Daily changes | Zero-change share | Std of daily log change | Moves over 2x |
|---|---|---|---|---|
| 0 to 3 | 769 | 9% | 0.203 | 15 |
| 4 to 7 | 807 | 17% | 0.099 | 2 |
| 8 to 14 | 2,011 | 26% | 0.095 | 4 |
| 15 to 30 | 8,848 | 31% | 0.073 | 14 |
| 31 to 60 | 22,090 | 34% | 0.060 | 21 |
| 61 to 90 | 11,548 | 35% | 0.066 | 17 |
| 91 to 180 | 13,905 | 33% | 0.081 | 39 |
| 181 to 400 | 5,468 | 31% | 0.127 | 56 |

- **Missing days:** 2.7%. Outliers (daily moves over 2x) are flagged, not deleted.
- **Volatility is U-shaped in days to show.** It's lowest 31 to 90 days out, about doubles far from the show (181+ days) and triples in the final 3 days.
- **Small venues are the most volatile at every stage** (`08_volatility_by_dts.csv`).

## 7. Lifecycle curve (`07_lifecycle_curve.png`, CSVs by tier and country)
For the 713 events with a day-30 price, the median event price relative to day 30 is:

| Days to show | Price vs day 30 |
|---|---|
| 60 | +3.8% |
| 45 | +1.9% |
| 44 to 18 | 0 (flat) |
| 7 | -1.1% |
| 3 | -3.2% |
| 1 | -7.6% |
| 0 (show day) | -11.2% |

Prices drift down into the show, with the drop concentrated in the final week. Small venues fall earlier and deeper (about -5% to -10% from day 14). Large venues hold up or rise between days 30 and 16, but the sample is small. The flat median from day 44 to 18 partly reflects the sticky backfill (headline 2).

## 8. Volatility by days to show
See section 6 and `08_volatility_by_dts.csv`. This feeds the EWMA buckets in Phase 4.

## 9. Ask vs trade gap (`09_ask_vs_trade.csv`)
The median completed sale is 0.62 to 0.67 times the median ask at every days-to-show bucket. Against the cheapest listing it's 1.37 to 1.53 times. Coverage: Vivid only, events within about 30 days.

## 10. The owner's book (`10_owner_book_by_artist.csv`)
- **Size:** 88 active listings, 244 tickets, **$70,937 at cost**, 27 shows from Feb 16, 2027 to Jan 29, 2028.
- **P!NK:** 77% of cost (13 Sphere dates, including 2 in January 2028).
- **Other artists:** Oasis 7.0%, Ashe 6.8%, Sam Fender 6.1%, Sasha Keable 2.9%.
- **GA:** 59% of listings.
- **Parking:** 2 parking-pass listings ($104), kept apart.

## 11. Seat attributes
- **Owner inventory:** section and row on 100% of listings; 59% GA.
- **Ticker sales:** section and row on 97%; 21% GA. 5 of 20,476 sales have an accessible-looking section (ADA or WC).
- **Not in the data:** listing-level market prices, an obstructed-view flag (public notes aren't in the readable columns), and any accessible flag.

## 12. Venue tiers (`12_venue_tiers.csv`)
Events with a Vivid series, by tier: small 141, medium 525, large 69, **unknown 738 (50%)**. Venue capacity is the binding gap for H6 (D-008).

## 13. Owner's realized performance (`13_owner_realized_performance.csv`)
- **52 sold tickets, Nov 16 to 20.** Median net return after the 6.8% fee: **+16.0%** on cost (+16.0% with interest, which is negligible over a median 0.9 days held).
- **Margin and sell rule:** median dashboard margin 19.7% of the sale price. 44% of tickets sold at or above the 1.25 × cost sell rule. All 52 cleared break-even.
- **By segment:** 50 of 52 are GA at unmatched-tier venues (Sasha Keable, Sam Fender). Too few to compare tiers or GA vs reserved: **described, not modelled**. The data becomes usable at about 250 trades.

## 14. Financing (`14_financing.csv`)
- **Book at cost today:** $70,937 (35% of the $200,000 limit).
- **Paid to sellers so far: $0.** All 104 purchases are UNPAID, which the owner says means the seller hasn't been paid yet.
- **The draw would be $0 today**, and the $50,000 minimum is the only interest cost. When AQ's payment terms and the payment dates are known, the draw can be rebuilt (D-010).

## 15. Artist selection (`15_artist_selection.csv`)
- **202 artists have a Vivid series:** 5 traded, 125 monitored, 72 by coverage. All are in, because fewer than 500 artists have Ticker prices at all, so no outcome-based selection was possible.
- **Signal models:** 130 artists (traded plus monitored). 3 traded artists have no signals (Oasis, Sasha Keable, Ashe).

## 16. Signal structure (PCA, diagnostic only) (`16_pca*.csv`, `16_pca.png`)
- **Data:** 4-week log growth of 8 signals, artist-weeks since Jan 2024, monitored and traded artists. Complete-case: 2,429 artist-weeks, 94 artists. 77 to 81% of artist-weeks miss a Soundcharts growth value, mainly because short histories leave no value 4 weeks earlier.
- **Variance shares:** PC1 43%, PC2 14%, PC3 13%, PC4 12%. The Bai and Ng criterion doesn't settle on a number: with only 8 signals it keeps falling, so it's reported, not used.
- **What each component means:**
  - **PC1, "audience base growth"** (stable, correlation 0.99 or higher with the full-sample loadings from 2025 Q2): Instagram, Spotify and YouTube followers or subscribers, and TikTok followers, in nearly equal weights.
  - **PC2, "attention and streaming"**: Wikipedia views (0.70) and Spotify monthly listeners (0.48) against follower counts.
  - **PC3**: TikTok likes against YouTube views. No clear one-sentence reading, so it isn't kept.
- **Stability:** PC2 and PC3 were unstable before 2025 Q4 (correlation 0.08 to 0.48), stable after.
- **Proposed signal families:**
  1. **Audience base:** follower growth averaged with equal weights, since PC1's loadings are nearly equal (brief 7.2).
  2. **Attention:** Wikipedia views and Spotify monthly listeners.
  3. **Supply:** Ticker listings and tickets.
- Follower counts are near-duplicates. Keep one family average, not each count.
