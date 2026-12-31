# 011 Section price filter plus forecast, holds of 1 to 4 weeks (report)

Plan: `PLAN.md` (commit 78f4839, written before any result). Scripts: `aq_ids.py`, `section_filter.py`. Facts: `outputs/section_filter_facts.json`. Trials E-1219 to E-1222. Descriptive read of 008 amendment 3 extended; not G6. frozen-v1, rule-v1 and paper-v2 unchanged. Outcomes are provisional: about 10% of sales reach DataIQ more than 18 days late.

## Abstract

On each entry day from 27 Nov to 19 Dec 2026 (23 days), we "bought" a section's cheapest AQ (wholesale marketplace) ask from the day before and "sold" at the section's average sale price at the exit, net of the 6.8% fee and financing. Three books: **G1** buys only when the ask is below the section's past-week sale price times the frozen-v1 forecast (after fee and financing); **G0** uses the same filter without the forecast; **ALL** buys every section. On the primary measure (1-week hold, one trade per section), G1 returns a median **+1.7%** (804 trades), G0 **+1.2%** (850), ALL **-7.0%** (2,152). All three registered tests pass. The filter does most of the work; the forecast adds a little on top at 1 week.

## Data

- AQ shows linked to DataIQ: 2,511 (2,510 with complete sales). Shows with at least one scorable section-day: 784.
- Section-days with both an ask and a past-week market price (at least 3 sales): 31,316.
- The cheapest section ask sat a median **3.8% above** the section's past-week sale price.
- Section label match between AQ and DataIQ: 32% to 41% of AQ sections per day. Most sections are therefore not scored; results speak for the matched ones only.
- Three excluded artists dropped from scoring.

## A. Primary: 1-week hold, first entry per section (E-1219 to E-1221)

| Book | Trades | Median net | Mean net | Share positive | Unmeasurable |
|---|---|---|---|---|---|
| G1 filter + forecast | 804 | +1.71% | +4.59% | 55.3% | 913 |
| G0 filter only | 850 | +1.19% | +3.98% | 53.1% | 900 |
| ALL | 2,152 | -6.97% | -6.70% | 28.2% | 3,069 |

- **E-1219 (G1 median > 0): pass.**
- **E-1220 (G1 beats G0 in at least 90% of 2,000 bootstrap draws): pass, 98.8%.** 116 G1 trades were not G0 trades.
- **E-1221 (G0 beats ALL): pass, 100%.**
- Counting every qualifying section-day instead (as in 008, overlapping): G1 +2.8%, G0 +2.4%, ALL -6.1%; G1 beats G0 in 88.5% of draws (below the 90% bar, but this count is secondary).
- "Unmeasurable" = no sale in the section during the exit window, so no exit price. These are excluded, not counted as losses; it is the largest caveat (more unmeasurable than measured trades).

## B. Longer holds (E-1222, descriptive)

| Hold | Entry days | G1 median (trades) | G0 median (trades) | ALL median | G1 beats G0 (bootstrap) |
|---|---|---|---|---|---|
| 1 week | 23 | +1.7% (804) | +1.2% (850) | -7.0% | 98.8% |
| 2 weeks | 16 | +3.2% (497) | +3.3% (511) | -4.9% | 76.3% |
| 3 weeks | 9 | +3.4% (293) | +2.2% (288) | -5.2% | 95.6% |
| 4 weeks | 2 | +8.2% (108) | +7.2% (93) | -2.2% | 27.4% |

Longer holds earn more for both filtered books, and buying blindly loses less. Fewer entry days fit as the hold lengthens (the data ends 26 Dec), so 3 and 4 weeks rest on 9 and 2 entry days: read as direction, not size.

## C. What it means

1. **The filter is the edge.** Never paying more than the section actually sells for turns a -7% book into a small positive one.
2. **The forecast helps a little on top at 1 week**, the first time it shows value beyond the filter. At 2 weeks it adds nothing visible.
3. **Supports adding the filter to the daily run** as a second paper book (separate plan, not yet written).

## Deviations from the plan

1. The 2026-12-26 snapshot is partial: the pull dropped after `section_snapshots` (connection abort), 11 of 26 tables missing. The tables this study uses were complete, but no `verify_snapshot` run and no manifest exist for it.
2. DataIQ IDs were requested AQ-linked shows first (`aq_ids.py`, 2,468 AQ shows then 2,455 others) within the 1,200-call cap, so non-AQ shows are thinner. This does not change what is scored (AQ shows only).
