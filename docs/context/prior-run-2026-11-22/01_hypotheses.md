# Phase 1: Hypothesis register

Sources:
- the brief's starting set (5.2);
- the owner's answers of 2026-11-22 (`docs/OWNER_ANSWERS.md`);
- the Phase 0 audit.

Horizon: 1 week is the headline; 1 month is held until it's testable (D-005). "Perform better" is measured two ways: the market price change after purchase, and the owner's realized net return (descriptive until there are about 250 trades).

| ID | Hypothesis | Expected sign | Measuring variable(s) | Horizon | Source | Testable now? |
|---|---|---|---|---|---|---|
| H1 | Prices follow a lifecycle curve in days to show | Down into the show, steepest in the final week | Days-to-show buckets | 1w | brief; audit 7 | Yes |
| H2 | Rising audience momentum pushes prices up | + | Audience-base index (equal-weight 4-week follower growth, PC1 family); Spotify listener growth | 1w | brief, owner ("following, Spotify") | Yes, 130 artists |
| H3 | Attention spikes lift prices short term | + short, fading | 1- and 4-week Wikipedia view growth (Trends paused) | 1w | brief | Yes |
| H4 | Growing supply pushes prices down | − | 7-day change in listings; tickets ÷ capacity | 1w | brief | Yes (capacity for 50%) |
| H5 | A spotted or confirmed added date lowers the original show's price | − | `venue_cal_spotted` | 1w | owner | **No:** 1 spotted date in the data |
| H6 | Small venues (under 5,000) perform better | + small vs large | Tier dummies, unknown as its own tier | 1w | owner | Partly (50% unknown tier) |
| H7 | Weekend shows carry a premium | + | Fri/Sat show dummy | 1w | brief | Yes |
| H8 | Postponements and status changes hit prices | − | Status-change dummies | 1w | brief | Weak: no status history in the export |
| H9 | The primary price range anchors resale levels | + | Ticketmaster min/max (levels, A1) | levels | brief | Yes (A1) |
| H10 | Canada and the US behave differently | ? | Country interaction | 1w | brief | Yes (88 CA events) |
| H11 | GA performs better than reserved | + | GA share of sales (event level); position GA flag | 1w | owner | Partly: no listing-level asks |
| H12 | Seat quality is priced like real estate | Closer +, obstructed − | A0 | levels | owner | **No:** no listing-level data (D-004) |
| H13 | Better seats appreciate differently over the lifecycle | ? | Seat × days to show | 1w | owner | **No:** as H12 |
| H14 | A recent hit song lifts prices | + | Chart entry or streaming spike in the last 8 weeks (definition pending, Q-05) | 1w | owner (answer 2) | **No:** no track or chart data |
| H15 | A recent collaboration lifts prices | + | Featured on a charting track in the last 8 weeks | 1w | owner (answer 2) | **No:** as H14 |
| H16 | Price stickiness in the history understates volatility | n/a | Zero-change share, backfill vs live | n/a | audit 3 | Yes (data quality) |
| H17 | Asks overstate exits by a stable ratio across the lifecycle | Ratio about 0.66, flat in days to show | Sale ÷ ask by bucket | n/a | audit 9 | Yes, within 30 days of the show |
