# Signal register

The programme's master list of candidate signals (`RESEARCH_PROGRAMME.md`, Stage 0). Each signal moves through the stages, and its status records where it stands. **Rows are never deleted.** A rejected signal stays here with the gate and the reason.

**Status values:** `candidate` → `available` / `partial` / `unavailable` (G1) → `to-test` (G2) → `passed G3` / `rejected at G3` → `feature` (G4) → `in model` (G5) → `holds OOS` / `rejected at G6` → `accepted` (G7). Parked signals: `parked (reason)`.

**Source values:**
- `owner`: the owner's hunches (call of 2026-11-21, answers of 2026-11-22);
- `theory`: economics or the brief;
- `prior-run`: found or tested in the run of 2026-11-22. Those results are contaminated for K and can only be confirmed in time (programme, section 3);
- `data-found`: found in Stage 2 on X.

**Draft, awaiting G0.** The expected signs and base measures below are proposals for Loick to approve or change.

## Signals

| ID | Signal | Family | Hypothesis | Mechanism | Exp. sign | Proposed base measure | Source | Data (platform tables) | Status |
|---|---|---|---|---|---|---|---|---|---|
| S01 | Days to show | Lifecycle | H1 | Perishable asset: as the show nears, unsold sellers cut prices to avoid ending with worthless tickets | Down into the show, steepest in the final week | Days-to-show buckets (control in every model) | theory, prior-run | ticker_series_daily, events | candidate |
| S02 | Spotify monthly listener growth | Audience | H2 | More listeners means more potential buyers for a fixed seat supply | + | 4-week log growth, lagged 7 days | owner, prior-run | signals (Soundcharts) | candidate |
| S03 | Follower growth index (Spotify, Instagram, YouTube, TikTok) | Audience | H2 | A larger committed fan base raises willingness to pay | + | Equal-weight average of 4-week log growth, lagged 7 days (prior-run D-012) | owner, prior-run | signals | candidate |
| S04 | Wikipedia page-view growth | Attention | H3 | News and attention spikes bring short-lived demand | + short-lived | 1-week and 4-week log growth of 7-day sums | theory, prior-run | signals (Wikimedia) | candidate |
| S05 | Google Trends change | Attention | H3 | Search interest is a direct proxy for intent to buy | + short-lived | 4-week % change (relative index, shapes only) | theory | signals, trends_* | candidate (paused since 2026-11-16) |
| S06 | Listing-count change | Supply | H4 | More tickets offered for the same demand lowers the clearing price | - | 7-day log change in listings | theory, prior-run | ticker_series_daily, ticker_snapshots | candidate |
| S07 | Listings relative to capacity | Supply | H4 | Supply overhang measured against the room size | - | Listings ÷ venue capacity | theory | ticker_*, venues (Wikidata) | candidate |
| S08 | Added date spotted or confirmed | Supply / competition | H5 | An extra date at the same city adds supply and splits the fan base | - | Strength label (speculative / likely real / confirmed), days since spotted | owner | venue_cal_spotted | candidate |
| S09 | Venue tier | Venue | H6 | Small rooms have scarce seats and more devoted fans | + small vs large | Tier dummies (small / medium / large / unknown) | owner | venues | candidate |
| S10 | Weekend show | Calendar | H7 | Friday and Saturday shows draw more travelling and casual buyers | + | Fri/Sat dummy (venue local time) | theory, prior-run | events | candidate |
| S11 | Status change (postponed, rescheduled, off sale) | Event risk | H8 | Uncertainty about whether the show happens lowers value | - | Status-change dummy in the window | theory | events (history needed) | candidate |
| S12 | Primary price range | Primary market | H9 | Face value anchors what buyers consider fair | + (levels) | Log Ticketmaster min and max | theory | events | candidate |
| S13 | Country | Market | H10 | Different fees, rules and buyer bases | ? | US/CA dummy and interactions | theory, prior-run | events | candidate |
| S14 | General admission share | Seat | H11 | GA tickets are interchangeable, so they trade more easily | + | GA share of listings or sales | owner | ticker_sales, owner inventory | candidate |
| S15 | Seat quality (row, section, view) | Seat | H12, H13 | Seats are priced like houses: location premiums | Closer +, obstructed - | Hedonic seat premiums (Model A0) | owner | ticker_sales (section, row) | candidate (needs listing-level data) |
| S16 | Recent hit song | Audience | H14 | A chart hit brings new fans just before the show | + | Chart entry in the last 8 weeks | owner | none yet (paid Soundcharts pull) | candidate |
| S17 | Recent collaboration | Audience | H15 | Exposure to a collaborator's fan base | + | Featured on a charting track in the last 8 weeks | owner | none yet | candidate |
| S18 | Past price momentum | Market | new (H18) | Overreaction to recent moves, followed by reversal | - (mean reversion) | 7-day log change in median price | prior-run | ticker_series_daily | candidate |
| S19 | Get-in to median spread | Market | new (H19) | A wide spread means a thin low end: the cheapest seats are scarce, or sellers disagree | ? | log(median / get-in price) | theory | ticker_series_daily | candidate |
| S20 | Completed-sales volume | Market | new (H20) | Trades reveal real demand, unlike asks | + | 7-day count of completed sales ÷ listings | theory | ticker_sales (Vivid, last 30 days only) | candidate |
| S21 | AQ wholesale discount | Wholesale | new (H21) | Wholesale below retail signals supply pressure from brokers | - | log(AQ price / Vivid median) | theory, prior-run | ticker_snapshots (AQ from 2026-11-04) | candidate |
| S22 | Seller concentration | Market | new (H22) | Few sellers can hold prices up; many sellers compete them down | + few sellers | Number of distinct sellers | theory | Ticker seller-concentration (spotted dates only) | candidate |
| S23 | City-month competition | Competition | new (H23) | Other shows in the same city and month compete for the same buyers | - | Count of other tracked shows in the same city and month | theory (brief 9.5.1) | events | candidate |
| S24 | Calendar month and holidays | Calendar | new (H24) | Seasonal demand and buyers' budgets | ? | Month dummies; holiday-week flag | theory | events | candidate |

H18 to H24 are new hypotheses proposed with this register. H1 to H17 are as in `docs/context/prior-run-2026-11-22/01_hypotheses.md`.
