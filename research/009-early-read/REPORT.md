# 009: early read of frozen-v1 on data after the cutoff. Report

**Plan:** `PLAN.md` (commit 1921440, before any result). **Script:** `early_read.py`. **Facts:** `outputs/early_read_facts.json`. **Trials:** E-1210 to E-1215.
**Status: descriptive early read, not the G6 verdict.** All outcomes are provisional (late sales still arriving). Nothing in frozen-v1, rule-v1 or paper-v2 was changed.

## Data
- DataIQ daily pull of 2026-12-21: 1,200 calls (all HTTP 200), stopped at the cap after 5,680 of 7,854 shows in priority order. The last batch of 20 (low priority) may be incomplete.
- 14 daily origins, 2026-11-30 to 2026-12-13; 18,861 scored show-days, **7,879 with a measurable outcome (931 shows, 300 artists)**.
- **Consistency check:** re-scoring 2026-12-04 from the new data reproduces the published live run: correlation of predictions 0.986, 99.4% of labels identical, 14 of 15 buy candidates again. The small differences come from DataIQ history rows delivered or revised after 4 December (the run uses only sales recorded before the origin).

## Results
| | Early read (30 Nov to 13 Dec) | Walk-forward reference (May to Nov) |
|---|---|---|
| Mean squared error x1000: formula / no change / lifecycle term | **10.22 / 10.38 / 10.57** | 15.61 / 16.51 / 16.60 (Mondays) |
| Days the formula beats no change / lifecycle | **12 of 14 / 14 of 14** | |
| Rank correlation (IC), mean; share of days positive | **0.12; 100%** | 0.30; 100% of weeks |
| Mean change by prediction fifth, bottom to top | **-0.4%, +1.1%, +1.4%, +1.3%, +3.3%** | -6.0%, -2.5%, -0.2%, +0.1%, +3.6% |
| Mean predicted change by fifth | -3.1%, -0.8%, +0.4%, +1.6%, +3.1% | |
| Logit Brier: model / development base rate / window base rate | **0.170 / 0.175 / 0.171** | 0.161 / 0.162 |

- **By week:** 30 Nov to 6 Dec IC 0.11; 7 to 13 Dec IC 0.12. Both weeks the formula is more accurate than "no change".
- **By label (show-days):** avoid -0.4% (1,611), neutral +1.3% (4,698), watch +2.9% (1,536). The order is right.
- **The market rose:** the average show-day gained about 1.3% a week (December demand). The bottom fifth did not fall as predicted; the top fifth rose about as predicted.

**Buy candidates (one position per show, first day flagged, 1 week):** 50 positions, 45 with unusual inputs.
- Sale basis (realized change minus 7.5%): only 12 measurable; median -0.1%, mean +4.2%, half positive.
- Ask basis (buy at the cheapest SeatGeek ask, sell at the exit week's 10th-percentile sale, after fee and financing): 36 measurable; median +1.6%, mean -1.5%, 53% positive; spread from -76% to +43%.
- **The paper book of 4 December (15 positions):** 5 measurable after one week; median -0.6%, mean +12.9%; 2 beat 7.5% (a holiday choir show +59%, Congress the Band +21%).

## Reading
1. **The formula still ranks shows the right way on new data, every single day**, and is slightly more accurate than "no change" and than the countdown curve alone. So far it has not broken.
2. **The edge is smaller than in the walk-forward**: about 1.5% lower error instead of 5.5%, a ranking correlation of 0.12 instead of 0.30. Partly expected (every-day origins and a rising December market differ from the Monday test), partly the November fade seen in 008.
3. **The "avoid" side is weaker now:** the bottom fifth was flat (-0.4%) instead of falling 6%. In a rising market, the model's falls became "rises less".
4. **Buy candidates remain unproven:** few measurable, very noisy, a coin flip at the median on both bases. Nothing here supports buying on the formula alone (consistent with 008 E-1203).

## Caveats
- About two independent weeks (daily origins overlap); provisional outcomes; one holiday season.
- 2,174 lower-priority shows were not refreshed (cap), so they drop out after 5 December.
- The Newey-West t of the accuracy gain (5.7 against no change) is shown in the facts file but overstates certainty with overlapping daily windows; read it as descriptive.
