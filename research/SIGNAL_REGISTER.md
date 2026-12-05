# Signal register

The programme's master list of candidate signals (`RESEARCH_PROGRAMME.md`, Stage 0). Each signal moves through the stages, and its status records where it stands. **Rows are never deleted.** A rejected signal stays here with the gate and the reason.

**Status values:** `candidate` → `available` / `partial` / `unavailable` (G1) → `to-test` (G2) → `passed G3` / `rejected at G3` → `feature` (G4) → `in model` (G5) → `holds OOS` / `rejected at G6` → `accepted` (G7). Parked signals: `parked (reason)`.

**Source values:**
- `owner`: the owner's hunches (call of 2026-11-21, answers of 2026-11-22);
- `theory`: economics or the brief;
- `prior-run`: found or tested in the run of 2026-11-22. Those results are contaminated for K and can only be confirmed in time (programme, section 3);
- `data-found`: found in Stage 2 on X, or proposed after the data arrived. Tested on K at |t| ≥ 3.

**Approved at G0 by Loick on 2026-11-29 (D-032).** The signals, expected signs and base measures below are locked. Changing one now needs a logged decision and counts as a departure from pre-registration.

**G1 availability** is from snapshot 2026-11-29, revised after the referee report (D-027; `research/002-data-pull/outputs/2026-11-29/qc_facts.json`):
- "Priced performers" means the 256 performers with a price in the Vivid panel (`src/panel.py`);
- "priced events" means the 2,028 events in it.

## Signals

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

## Additions approved at G0 (2026-11-29; held to the data-found standard, D-027 and D-032)

Proposed from the table structures seen in Stage 1. No price relationship had been looked at, but they were written after the data arrived, so they are held to the data-found standard (tested on K only, |t| ≥ 3).

| ID | Signal | Family | Hypothesis | Mechanism | Exp. sign | Proposed base measure | Source | Data | Status |
|---|---|---|---|---|---|---|---|---|---|
| S25 | Spotify listeners in the show's city | Audience (local) | new (H25) | Demand is local: fans near the venue matter more than global listeners | + | Share of the artist's listeners in the show's metro, and its 4-week change | data-found (structure) | signals (`spotify_city_listeners`, 556 cities, 16 dates from 2026-10-12 to 2026-11-24; possibly paused, Q-007) | approved (data-found standard); **partial**: 200 of 256 |
| S26 | Time to sell | Market (liquidity) | new (H26) | Listings that sell fast signal demand above the ask; slow sales signal the opposite | - (slower sales, lower prices) | Median hours from listing to sale over the last 7 days | data-found (structure) | ticker_sales (`listed_at` on 52%) | approved (data-found standard); **partial** |
| S27 | Price-cut intensity | Market (seller pressure) | new (H27) | Sellers cutting their asks reveals pressure before the median moves | - | Share of listings with a price cut in the last 7 days; average cut size | data-found (structure) | aq_listing_changes (from 2026-11-26; 162,914 price changes); ticker_sales `price_changes` | approved (data-found standard); **partial** |

H18 to H27 are new hypotheses proposed with this register. H1 to H17 are as in `docs/context/prior-run-2026-11-22/01_hypotheses.md`.

## Summary at G1 (revised, D-027)
- **Available:** 7 (S01, S06, S10, S13, S18, S19, S23).
- **Partial:** 13 (S02, S03, S04, S05, S07, S09, S11, S12, S14, S15, S20, S21, S24), plus the 3 proposed additions.
- **Unavailable or parked:** 4 (S08, S16, S17, S22).

## Stage 3 list (G2, 2026-12-01; D-033, D-034, D-036)

| Signal | Base measure | Stage 3 status | Sample |
|---|---|---|---|
| S01 | Days-to-show buckets | control in every model | X+K |
| S02 | Spotify listener 4-week log growth, lag 7 | to-test (prior-run signal: time-based confirmation only) | X+K |
| S03 | Mean 4-week growth of 4 follower series, at least 2 of 4, lag 7 | to-test | X+K |
| S04 | 1-week AND 4-week growth of 7-day Wikipedia sums, lag 7 (both registered at G0; both in the BH family, D-036) | to-test | X+K |
| S05 | Google Trends national index, 4-week % change, lag 7 | to-test (Aug 20 to Nov 15 only) | X+K |
| S06 | 7-day log change in listings (same source) | to-test (prior-run signal) | X+K |
| S07 | Listings / venue capacity | to-test (45% coverage) | X+K |
| S09 | Venue tier dummies, unknown kept | to-test | X+K |
| S10 | Friday/Saturday dummy | to-test | X+K |
| S11 | Status change in the last 7 days | not estimable yet (history from Nov 12) | |
| S12 | Log Ticketmaster minimum face value | not estimable yet (2.1% of priced events) | |
| S13 | US dummy | to-test (Canada thin) | X+K |
| S14 | GA vs reserved price premium within the event-day (completed sales) | to-test on sales only (near-show), premium against zero | X+K |
| S15 | Within-section, same-day row-bucket premium on completed sales | to-test on sales only (near-show), premium against zero, event-clustered | X+K |
| S18 | 7-day log change in median (same source) | to-test (prior-run signal). Fair check within artist. The one-day-earlier variant is robustness only | X+K |
| S19 | log(median / cheapest) | to-test. Fair check within artist. The one-day-earlier variant is robustness only | X+K |
| S20 | 7-day completed sales / listings | to-test (break on Nov 6) | X+K |
| S21 | log(AQ get-in / Vivid median) | not estimable yet (AQ from Nov 17) | |
| S23 | Other shows, same city and month | to-test | X+K |
| S24 | Month-of-show dummies | not estimable yet (about 3 months of data) | |
| S25 | Local Spotify listener share | not estimable yet (city mapping needed) | K |
| S26 | Median hours to sell, last 7 days | to-test (data-found standard) | K |
| S27 | Share of listings cut, last 7 days | not estimable yet (4 days of AQ changes) | K |
| S08, S16, S17, S22 | | parked | |

## Stage 3 results (2026-12-04; D-037, D-038). **G3 passed (Loick, D-041 to D-044)**

**G3 statuses:**
- **passed G3:** S19, S02 (provisional), S18 (provisional, knife-edge), dS06 (driver, provisional), dS03 (driver, provisional, knife-edge), S14 (level, mechanism open);
- **rejected at G3:** S20 (after the look-ahead fix, D-049, D-050), dS02 (drop rule), S03, S04_1w, S04_4w, S05, S06, S07, S09, S10, S13_us, S23, dS04, S26;
- **can't tell:** S15.

The status column of the main table is superseded by this list from G3 on.

Effects are points of price change per standard deviation at 1 week (headline), from `research/004-hypothesis-tests/outputs/2026-11-29/tests_facts.json`. "Knife-edge": fails BH under the stricter df (D-038).

| Signal | Track | Verdict (pre-registered rule) | 1-week effect (t) | Notes | Recommendation |
|---|---|---|---|---|---|
| S19 | forecast | passes | −2.06 (−6.6) | robust everywhere; cheapest ask +1.22 (gap closes from both ends) | pass |
| S02 | forecast | passes; prior-run | +0.53 (+3.4) | survives stricter df; cheapest ask +0.54 | pass, provisional |
| S18 | forecast | passes; prior-run | −0.66 (−2.3) | knife-edge; no effect on the cheapest ask; weak from t + 1 | pass, provisional and knife-edge (basis for Stage 4 AR variants, D-039) |
| S20 | forecast | rejected after the look-ahead fix (D-049, D-050) | 2 weeks +1.58 (+2.6), adjusted p 0.147 | coverage now from the event's first sale; was passing at 2 weeks on the flawed coverage | rejected at G3 |
| dS06 | driver | passes; prior-run | −2.76 (−5.8) | robust; mechanics not separable | pass as a driver, provisional |
| dS03 | driver | passes; prior-run | +0.53 (+2.4) | knife-edge | pass, provisional and knife-edge |
| dS02 | driver | passes; prior-run | +0.37 (+2.9) | drop rule triggered: K +0.04, one-per-artist −0.06 | drop |
| S14 | level | passes | +43.4 log points (ratio +54%) | location (floor, pit) not separable from the registered mechanism | passes the registered test; mechanism unresolved (question at G3) |
| S15 | level | can't tell (27 artists) | +7.2 log points | | can't tell |
| S03, S04_1w, S04_4w, S05, S06, S07, S09, S10, S13_us, S23 | forecast | rejected | | S06 significant at 1 day but below the 0.25-point bar | |
| dS04 | driver | rejected | | | |
| S26 | forecast (K) | rejected | +0.07 (+0.2) | | |
