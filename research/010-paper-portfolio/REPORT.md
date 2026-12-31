# 010 Paper portfolio to date, allocation and Kelly (report)

Plan: `PLAN.md` (commit 5d2d53e, written before any result). Script: `portfolio.py`. Facts: `outputs/portfolio_facts.json`. Trials E-1216 to E-1218. Descriptive only, not G6. frozen-v1, rule-v1 and paper-v2 unchanged. Outcomes are provisional (late sales still arriving).

## A. The portfolio (E-1216)

Every 1-week buy candidate of 7 Dec (7 shows) and 14 Dec (6 shows), $1,000 each, held to 21 Dec. 12 of the 13 were flagged "unusual inputs".

| Book | Positions | Marked | Ask basis (pay the cheapest ask, value at the cheap-seat sale level) | Sale basis (past-week sale level) |
|---|---|---|---|---|
| Buys of 7 and 14 Dec | 13 | 8 ask / 13 sale | **+$1,122 on $8,000 = +14.0%** (median position +6.0%, 5 of 8 up) | +$2,889 on $13,000 = +22.2% (median +3.7%) |
| of which 7 Dec (14 days) | 7 | 3 / 7 | +41.1% | +32.6% |
| of which 14 Dec (7 days) | 6 | 5 / 6 | -2.2% | +10.1% |
| Buy every show with a view, same dates | 2,754 | 2,337 / 2,721 | +0.7% (median -3.7%) | -4.3% |
| Published 4 Dec book (17 days) | 15 | 8 / 13 | -24.2% (median -17.8%) | +23.7% (median +4.5%) |

- One position drives the ask-basis gain: San Francisco Gay Men's Chorus, 24 Dec 20:00, +122.7% (+$1,227). Without it the other 7 marked positions are -$105, about -1.5%. It is a holiday show 3 days away; the real exit rule (sell at least 7 days before the show) would have sold it on 14 Dec.
- Unmarked positions (fewer than 5 sales last week): 5 of 13 on the ask basis. Counting them as flat, the book is +8.6%.
- The 4 Dec book's ask-basis loss comes from two shows whose cheapest SeatGeek ask was far above anything that sold (Godsmack: ask $282.80, cheap-seat sales $72; Def Leppard: $166.39 vs $58).

## B. Can the data tell us how to allocate? (E-1217)

- Walk-forward (15 Monday origins, out of sample, sale-price measure): within each day's top fifth, a bigger prediction did mean a bigger change. Spearman +0.25 on average, positive on 14 of 15 days; top half +7.4% vs bottom half +2.8%.
- Live: 8 marked positions, Spearman -0.24 (prediction vs ask-basis result). Far too few to mean anything.
- Pre-registered reading: not supported (the live sign disagrees). **Equal weight stays.** The walk-forward hint is worth re-testing once there are about 100 live positions.

## C. Kelly (E-1218)

f* = average net return / variance, per bet, as if it were the only bet.

| Returns used | n | Mean | Median | SD | Full Kelly | Half | Cautious (10th-pct mean) |
|---|---|---|---|---|---|---|---|
| Walk-forward, pay the ask, sell after 1 week | 77 | -3.5% | -5.8% | 26% | **0** | 0 | 0 |
| Walk-forward, pay the ask, exit rule | 62 | +8.6% | -0.5% | 36% | 0.66 | 0.33 | 0.22 |
| Walk-forward, sale-price measure (reference only) | 77 | +7.0% | +3.6% | 20% | 1.72 | 0.86 | 1.04 |
| Live portfolio, pay the ask | 8 | +14.0% | +6.0% | 47% | 0.64 | 0.32 | 0 |

- The walk-forward rows reproduce E-1203 exactly (-3.49% / -5.84% and +8.55% / -0.51%).
- With the exit rule the mean is positive but the median is about zero: the gain comes from a few big winners. Kelly depends almost entirely on the mean, so it is fragile here.
- Positions overlap: median 4.5 opened per week in the walk-forward, up to 10. With k bets open at once, a rough per-position stake is the single-bet fraction divided by k (it ignores correlation between them, which makes it too high).
- Reading: Kelly is the right tool once the edge is measured, but today it says "zero" for the one-week trade and something fragile for the exit-rule trade. Not usable for sizing before G6.
