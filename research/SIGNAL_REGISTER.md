# Signal register

The programme's master list of candidate signals (`RESEARCH_PROGRAMME.md`, Stage 0). Each signal moves through the stages, and its status records where it stands. **Rows are never deleted.** A rejected signal stays here with the gate and the reason.

**Status values:** `candidate` → `available` / `partial` / `unavailable` (G1) → `to-test` (G2) → `passed G3` / `rejected at G3` → `feature` (G4) → `in model` (G5) → `holds OOS` / `rejected at G6` → `accepted` (G7). Parked signals: `parked (reason)`.

**Source values:**
- `owner`: the owner's hunches (call of 2026-11-21, answers of 2026-11-22);
- `theory`: economics or the brief;
- `prior-run`: found or tested in the run of 2026-11-22. Those results are contaminated for K and can only be confirmed in time (programme, section 3);
- `data-found`: found in Stage 2 on X.

**Draft, awaiting G0.** The expected signs and base measures below are proposals for Loick to approve or change. **G1 availability** was added on 2026-11-29 from snapshot 2026-11-29 (`research/002-data-pull/outputs/2026-11-29/qc_facts.json`). "Priced performers" means the 205 performers with a Vivid price series.

## Signals

| ID | Signal | Family | Hypothesis | Mechanism | Exp. sign | Proposed base measure | Source | Data (platform tables) | Status (G1, 2026-11-29) |
|---|---|---|---|---|---|---|---|---|---|
| S01 | Days to show | Lifecycle | H1 | Perishable asset: as the show nears, unsold sellers cut prices to avoid ending with worthless tickets | Down into the show, steepest in the final week | Days-to-show buckets (control in every model) | theory, prior-run | ticker_series_daily, events | **available**: 1,499 events; time zone on 100% |
| S02 | Spotify monthly listener growth | Audience | H2 | More listeners means more potential buyers for a fixed seat supply | + | 4-week log growth, lagged 7 days | owner, prior-run | signals (Soundcharts) | **partial**: 160 of 205 priced performers; 66 with a year of history |
| S03 | Follower growth index (Spotify, Instagram, YouTube, TikTok) | Audience | H2 | A larger committed fan base raises willingness to pay | + | Equal-weight average of 4-week log growth, lagged 7 days (prior-run D-012) | owner, prior-run | signals | **partial**: 146 to 160 of 205; about 61 to 65 with a year of history |
| S04 | Wikipedia page-view growth | Attention | H3 | News and attention spikes bring short-lived demand | + short-lived | 1-week and 4-week log growth of 7-day sums | theory, prior-run | signals (Wikimedia) | **partial**: 148 of 205; 119 with a year of history |
| S05 | Google Trends change | Attention | H3 | Search interest is a direct proxy for intent to buy | + short-lived | 4-week % change (relative index, shapes only) | theory | signals, trends_* | **parked (paused)**: 127 of 205, Aug 20 to Nov 15, 2026 only |
| S06 | Listing-count change | Supply | H4 | More tickets offered for the same demand lowers the clearing price | - | 7-day log change in listings | theory, prior-run | ticker_series_daily, ticker_snapshots | **available**: all priced events |
| S07 | Listings relative to capacity | Supply | H4 | Supply overhang measured against the room size | - | Listings ÷ venue capacity | theory | ticker_*, venues (Wikidata) | **partial**: capacity for 49% of priced events |
| S08 | Added date spotted or confirmed | Supply / competition | H5 | An extra date at the same city adds supply and splits the fan base | - | Strength label (speculative / likely real / confirmed), days since spotted | owner | venue_cal_spotted | **unavailable**: 1 spotted date in the data; parked until there are at least 30 |
| S09 | Venue tier | Venue | H6 | Small rooms have scarce seats and more devoted fans | + small vs large | Tier dummies (small / medium / large / unknown) | owner | venues | **partial**: 51% of priced events in the "unknown" tier (447 of 648 venues lack capacity) |
| S10 | Weekend show | Calendar | H7 | Friday and Saturday shows draw more travelling and casual buyers | + | Fri/Sat dummy (venue local time) | theory, prior-run | events | **available** |
| S11 | Status change (postponed, rescheduled, off sale) | Event risk | H8 | Uncertainty about whether the show happens lowers value | - | Status-change dummy in the window | theory | signals (`ticketmaster/status`, event level) | **partial**: status history from 2026-11-12 only |
| S12 | Primary price range | Primary market | H9 | Face value anchors what buyers consider fair | + (levels) | Log Ticketmaster min and max | theory | events; signals (`ticketmaster/price_min`, `price_max`) | **partial**: face range on 24.5% of events; history from 2026-11-12 |
| S13 | Country | Market | H10 | Different fees, rules and buyer bases | ? | US/CA dummy and interactions | theory, prior-run | venues | **available**, but CA is thin (88 events) |
| S14 | General admission share | Seat | H11 | GA tickets are interchangeable, so they trade more easily | + | GA share of listings or sales | owner | ticker_sales, section_snapshots, aq_listings | **partial**: from sales section names (sales sit within about 40 days of the show); listing level from 2026-11-26 |
| S15 | Seat quality (row, section, view) | Seat | H12, H13 | Seats are priced like houses: location premiums | Closer +, obstructed - | Hedonic seat premiums (Model A0) | owner | ticker_sales (section 98%, row 94%), section_snapshots (section, no row), aq_listings (section, row, notes) | **partial**: on completed sales since 2026-10-09; section asks and AQ listings only since 2026-11-26 |
| S16 | Recent hit song | Audience | H14 | A chart hit brings new fans just before the show | + | Chart entry in the last 8 weeks | owner | none yet (paid Soundcharts pull) | **unavailable**: no chart data; parked |
| S17 | Recent collaboration | Audience | H15 | Exposure to a collaborator's fan base | + | Featured on a charting track in the last 8 weeks | owner | none yet | **unavailable**: parked |
| S18 | Past price momentum | Market | new (H18) | Overreaction to recent moves, followed by reversal | - (mean reversion) | 7-day log change in median price | prior-run | ticker_series_daily | **available** |
| S19 | Get-in to median spread | Market | new (H19) | A wide spread means a thin low end: the cheapest seats are scarce, or sellers disagree | ? | log(median / get-in price) | theory | ticker_series_daily | **available** |
| S20 | Completed-sales volume | Market | new (H20) | Trades reveal real demand, unlike asks | + | 7-day count of completed sales ÷ listings | theory | ticker_sales (Vivid from 2026-10-09, StubHub from 2026-11-06) | **partial**: 910 events, sales concentrated in the last 40 days before the show |
| S21 | AQ wholesale discount | Wholesale | new (H21) | Wholesale below retail signals supply pressure from brokers | - | log(AQ price / Vivid median) | theory, prior-run | ticker_snapshots (event level from 2026-11-17); aq_listing_daily (listing level from 2026-11-26, **prices in cents**) | **partial**: 13 days (event level), 4 days (listing level) |
| S22 | Seller concentration | Market | new (H22) | Few sellers can hold prices up; many sellers compete them down | + few sellers | Number of distinct sellers | theory | Ticker seller-concentration (spotted dates only) | **unavailable**: parked |
| S23 | City-month competition | Competition | new (H23) | Other shows in the same city and month compete for the same buyers | - | Count of other tracked shows in the same city and month | theory (brief 9.5.1) | events, venues | **available** |
| S24 | Calendar month and holidays | Calendar | new (H24) | Seasonal demand and buyers' budgets | ? | Month dummies; holiday-week flag | theory | events | **partial**: about 3 months of dense history, so month effects are confounded with the market of autumn 2026 |

## Proposed additions (2026-11-29, for G0)

Proposed from the table structures seen in Stage 1, **before any price relationship was looked at**, so they count as pre-specified if approved at G0.

| ID | Signal | Family | Hypothesis | Mechanism | Exp. sign | Proposed base measure | Source | Data | Status |
|---|---|---|---|---|---|---|---|---|---|
| S25 | Spotify listeners in the show's city | Audience (local) | new (H25) | Demand is local: fans near the venue matter more than global listeners | + | Share of the artist's listeners in the show's metro, and its 4-week change | theory | signals (`spotify_city_listeners`, 556 cities, from 2026-10-12) | proposed; **partial** |
| S26 | Time to sell | Market (liquidity) | new (H26) | Listings that sell fast signal demand above the ask; slow sales signal the opposite | - (slower sales, lower prices) | Median hours from listing to sale over the last 7 days | theory | ticker_sales (`listed_at` on 52%) | proposed; **partial** |
| S27 | Price-cut intensity | Market (seller pressure) | new (H27) | Sellers cutting their asks reveals pressure before the median moves | - | Share of listings with a price cut in the last 7 days; average cut size | theory | aq_listing_changes (from 2026-11-26); ticker_sales `price_changes` | proposed; **partial** |

H18 to H27 are new hypotheses proposed with this register. H1 to H17 are as in `docs/context/prior-run-2026-11-22/01_hypotheses.md`.

## Summary at G1
- **Available:** 7 (S01, S06, S10, S13, S18, S19, S23).
- **Partial:** 12 (S02, S03, S04, S07, S09, S11, S12, S14, S15, S20, S21, S24), plus the 3 proposed additions.
- **Unavailable or parked:** 5 (S05, S08, S16, S17, S22).
