# Questions for Loick

Each entry gives the question, why it matters, the default used meanwhile and the related decision ID. Move answered questions to "Answered", with the answer and the date.

## Open

### Q-001 | 2026-11-28 | Data access
Question: how does data get from the company's platform to this repository?
Answered (2026-11-29): a read-only connection to the company database (`recherche_bas_canada`, role `research_loick_ro`) over NordVPN Meshnet. Pull rules are in constitution 8.2. Files in `data/inbox/` remain a second channel.
Update (2026-11-29, later): Meshnet never connected (Loick was on a phone hotspot, and the peer showed offline). It was replaced by a Cloudflare Access tunnel. **The connection works:** read-only session, 66 readable tables, column-level grants, no personal-identity columns readable (`scripts/check_connection.py`).
Status: resolved.
Related: D-018, D-023, D-024

### Q-002 | 2026-11-28 | Prior-run questions still open
Question: the prior run left questions open in the company's repository (`code/modelling/QUESTIONS_FOR_LOICK.md`), including Q-02 (history backfill), Q-03 (storing daily series for the owner's shows), Q-04 (payment dates) and Q-05 (Soundcharts charts pull). That file wasn't in the shared folder. Can the owner send it, along with any answers?
Why it matters: Q-03 unblocks risk, and Q-05 would need paid queries.
Default meanwhile: treat them as unanswered.
Related: D-019

### Q-003 | 2026-11-29 | The 212-concert connector history
Question: can the owner send the history the November 22 run pulled for 212 finished concerts (Oct 2025 to Nov 2026, in his lab's `data/ticker_history/`)? It isn't in the database.
Why it matters: it could make most weeks of the past year dense enough to test forecasts (WP-1 v0.2 memo, item 3: a rough estimate, not verified). It's what made both horizons "estimable" in the prior run.
Default meanwhile: work with the database only, and report both horizons as "thin".
Status (2026-11-29): Loick approved sending it (`docs/handoff/2026-11-29-data-requests.md`, request 1). Awaiting the owner.
Related: D-026

### Q-004 | 2026-11-29 | Venue capacity
Question: can the platform fill capacity for the 583 venues with priced events that have none (e.g. from Ticker's venue capacity field)?
Why it matters: 55% of priced events are in the "unknown" tier, so the owner's top hunch (H6, small venues) can only be tested on 45% of the sample.
Default meanwhile: "unknown" stays its own tier.
Status (2026-11-29): sent with Loick's approval (request 2). Awaiting the owner.
Related: D-026

### Q-005 | 2026-11-29 | Keep the new collectors running
Question: will the section-level asks (`section_snapshots`) and AQ listing collection (`aq_listing_*`), both started on 2026-11-26, keep running?
Why it matters: seat-quality pricing (S15, Model A0), GA (S14), the AQ discount (S21) and price cuts (S27) are only as good as the weeks these tables cover.
Default meanwhile: assume yes.
Status (2026-11-29): sent with Loick's approval, as part of the seat-quality note (`docs/handoff/2026-11-29-seat-quality.md`, request 1).
Related: D-026

### Q-006 | 2026-11-29 | Gate G0
Question: do you approve the signal register (expected signs, base measures), the materiality threshold (a one-standard-deviation move shifts the expected 1-week log change by at least 0.5 points, or the probability of clearing break-even by at least 2 points), and the new signals S25 to S27?
Why it matters: Stage 2 can't start until the hypotheses are fixed.
Default meanwhile: Stage 2 waits.
Status (2026-11-29): **answered.** G0 passed: the register is approved as listed, the materiality bar is 0.25 points (D-031), and S25 to S27 are added under the data-found standard (D-032).
Related: D-022

### Q-007 | 2026-11-29 | Two collection questions for the owner
Question:
1. Since Nov 18, `ticker_series_daily` holds only 18 to 335 events a day, against about 1,400 before, and `ticker_snapshots` carries the rest. Is that intended?
2. City-level Spotify listeners (`spotify_city_listeners`) were last read on Nov 24. Is that collection paused?
Why it matters: (1) decides whether the two-source splice (D-027) is permanent. (2) decides whether S25 can be tested.
Default meanwhile: splice both sources and report by source; S25 stays "partial".
Status (2026-11-29): held by Loick, not sent yet.
Follow-up (2026-12-04, D-051): two more questions for the owner. (3) In `ticker_series_daily` and `ticker_sales`, is `fetched_at` the first fetch or the last update? (4) Was the 2026-11-17 backfill limited to shows still tracked that day (survivors only)? Both decide how far the backfilled history can be trusted as point in time.
Related: D-027, D-028

### Q-008 | 2026-11-29 | Data requests from Loick for the owner
Question: two further datasets Loick asked for:
1. **Longer price histories**, to forecast further ahead and to see seasonality. The fastest win is the 212-concert folder (Q-003). Beyond that: keep the pre-show archive running for every tracked show, and ask whether Ticker sells deeper history.
2. **More Canadian shows.** Only 8.2% of priced shows are in Canada (167 of 2,028). Trading Canadian tickets needs a more balanced sample: more Canadian events tracked by Ticker, and more Canadian artists monitored.
Why it matters: (1) the dense history covers one autumn; (2) Canadian results are "very thin" at every horizon.
Default meanwhile: report Canada separately, with its sample size, and draw no Canada-specific conclusions.
Status (2026-11-29): sent with Loick's approval (requests 3 and 4). Awaiting the owner.
Related: D-028, D-029

### Q-009 | 2026-11-29 | Seat-quality data (the owner's "real estate" hypothesis, H12 and H13)
Question: the owner's seat-quality hypothesis needs seat-level prices across a show's life. Requested in `docs/handoff/2026-11-29-seat-quality.md`:
1. keep the section-level and AQ collectors running;
2. row-level prices from Ticker (cost first);
3. completed sales beyond 30 days before the show (cost first);
4. optional, with the owner's yes: read-only access to the seat and price columns of his own trades;
5. section tiers for the venues he trades most.
Why it matters: today seat quality can only be tested on completed sales near the show (S15 partial). Asks by section exist only from Nov 26, with no row.
Default meanwhile: Stage 2 starts the seat analysis on completed sales (`ticker_sales`: section and row on 94%), labelled "near-show trades only".
Related: S14, S15, D-028

### Q-010 | 2026-12-04 | Gate G3: which signals pass
Question: do you sign off the Stage 3 passing list (`research/004-hypothesis-tests/REPORT.md`, WP-2 memo)? Four parts, taken one at a time after the referee:
1. the passing list;
2. dS02 (Spotify change in the same window) passes the headline test but vanishes on K and with one weight per artist: drop it? (recommended: yes);
3. S14 (GA): 75% of the GA sales are floor or pit, so location and the registered mechanism (GA trades more easily) can't be separated. Carry S14 as it stands, with the mechanism unresolved, or wait for seat-level data (Q-009)?
4. the materiality bar for seat premia, 1 point by default (D-031 covers price changes only).
Why it matters: Stage 4 builds features only from signals that pass G3.
Default meanwhile: Stage 4 doesn't start.
Status (2026-12-04): item 1 answered (D-041): S19, S02, dS06, S18, dS03 and S20 go forward. Item 2 answered (D-042): dS02 dropped. Item 3 answered (D-043): S14 carried, mechanism open. Item 4 answered (D-044): 1%. **G3 passed** (D-044). S20 later rejected after the look-ahead fix (D-050).
Related: D-037, D-041

### Q-011 | 2026-12-04 | What price should the daily ranking forecast?
Question: for "which shows have the most upside", which two prices define the gain?
- **Buy price:** the cheapest Vivid ask, the AQ wholesale price (where the owner buys), or a specific section?
- **Sell price:** the median Vivid ask later, the cheapest ask later, or the actual sale price?
Why it matters: the research target is the change in the median ask (D-030), which isn't what the owner pays or receives. Stage 3 shows the difference matters: a wide cheapest-to-median gap predicts the median **down** but the cheapest ask **up**.
Default meanwhile: report both the median-ask and the cheapest-ask change for every forecast signal.
Related: D-030, D-039

### Q-012 | 2026-12-04 | DataIQ (Automatiq) as a new data source
Question: Loick has a new provider in view, DataIQ by Automatiq (API key to come). Before buying or pulling, the provider should answer:
1. history depth;
2. whether rows get revised;
3. coverage, including Canada;
4. rate limits and quota;
5. price and tier;
6. whether the terms allow internal research and a private ranking;
7. where event status appears;
8. whether any AQ price history exists.
Why it matters: it could lengthen the price history and add time-stamped sales, and it gives live AQ section prices for the daily ranking. Its value depends on the answers. See `docs/handoff/2026-12-04-dataiq-assessment.md`.
Default meanwhile: no calls. When the key arrives, a one-off read-only sample of a few events, with no paid calls without the owner's approval.
Related: D-045

### Q-013 | 2026-12-05 | How are the AQ listing tables collected?
Question: the AQ listing tables (`aq_listings`, `aq_listing_daily`, `aq_listing_changes`, from 2026-11-26) come from a collector we do not control. Which source does it read (AQ's own site or feed, or DataIQ), how often, and does it see every listing or a subset?
Why it matters: our own AQ cheapest ask matches Ticker's `aq_get_in` on 83% of show-days. The rest may be timing or a different feed. Knowing the route tells us what the data can be trusted for.
Default meanwhile: treat the tables as descriptive only.
Related: D-045

### Q-014 | 2026-12-05 | Fees and currency
Question: (1) On AQ, is the 6.5% fee taken from the sale price, and is the 1% interest per holding period or per year? (2) Ticker rows labelled CAD (6% of rows, 97 shows, USD rate about 0.71): are the prices native CAD or already in USD?
Why it matters: a 6.5% fee on the sale price needs a 6.95% rise to break even, about 8% with 1% interest; the register uses 7.5%. The panel does not convert CAD; price changes within a show are unaffected, but pooled levels are.
Default meanwhile: break-even 7.5% as registered; CAD rows kept as they are.
Related: D-055

### Q-015 | 2026-12-05 | Which price marks what we could sell for?
Question: a co-worker proposes buying at the ask and applying the change in the median ask to the price paid. Alternatives: the 25th-percentile ask, the cheapest ask, or the median sale price where sales exist. Which do we adopt?
Why it matters: sales sit at 0.67 times the median ask and 1.41 times the cheapest ask, so the mark decides the profit estimate and the daily ranking (Q-011).
Default meanwhile: the Stage 2 rewrite tests all four on shows with enough sales; none is adopted until you choose.
Related: D-055, Q-011

## Constitution proposals

None yet.

## Answered

None yet.

### Q-012, item 6 answered | 2026-12-05
Loick (relayed by the UI session): DataIQ's terms allow business use, so a private ranking for the business is allowed. Items 1 to 5, 7 and 8 stay open (partly answered by the pulls themselves). Recorded in D-063.
