# 007: Predicting actual sale prices, section by section. Report

**Plan:** `PLAN.md` (commits 258afd4 and 71fe919, both before any test). **Data:** DataIQ sales and history up to 2026-11-29. **Trials:** E-1069 to E-1144.
**Effects** are in percentage points of sale-price change per one standard deviation (SD) of the signal. Example: an effect of -2.8 means a show whose signal sits one SD above the average saw its sale price change about 2.8 points less over the next week.

## In short
1. **Four signals passed** on artists never looked at before (K2, 1 week). They describe one market mechanism: **sale prices chase asks.**
   - R5: listings shrinking, so sale prices rise.
   - R1: sale prices that rose keep rising (borderline).
   - P19: sales far above the cheapest ask fall back.
   - Z3: a section priced above the same section at the same venue for other artists falls back relative to its show (provisional).
2. **The strongest relationship failed by rule.** When SeatGeek's cheapest ask rose over the past week, sale prices rose the following week: +3.9 points per SD (t 5.8 on K2; IC +0.26, t 7.3, on X2). We had registered the opposite (Vivid asks fell back, S18), so it does not pass. Its sign was set before the test and it stays failed. It needs a fresh test: the forward test, then the holdout.
3. **Sections, real-estate style:** no seat level reliably beats its show, and "prime" sections do not rise more (Z4, the Sphere hint, is not confirmed: its sign is the opposite). What matters is **price against comparables** (Z3).
4. **Each effect is small next to fees:** 2 to 4 points per SD against a 7.5% to 8% hurdle. No single signal pays for a trade; the Stage 5 models must combine them.
5. **The 1-month horizon** is mostly "can't tell" on K2 (fewer than 30 artists).

## What was done
- **Target:** the change in the sale price of the same seats (same show, section and marketplace) from the week before a Monday to the week ending 7, 14 or 28 days later. Only sales already reported on the Monday count for the before-week.
- **Split (draw 3):** 1,365 fresh artists for confirmation (K2). X2 holds 1,367 fresh artists plus 212 already studied. The Eagles, P!NK and Ella Langley are excluded (forward test).
- **Data that qualified:**

| | X2, 1 week | K2, 1 week | K2, 2 weeks | K2, 1 month |
|---|---|---|---|---|
| Show-weeks | 3,249 | 670 | 422 | 210 |
| Artists | 172 | 85 | 56 | 38 |
| Section rows | 4,891 | 795 | 438 | 177 |

The data is thinner than the first counts: requiring the same marketplace as well as the same section roughly halved the rows.

## Stage 3 on K2 (1 week decides; Benjamini-Hochberg over 11 testable signals)
| Signal | Expected | Effect per SD | t | Artists | Adjusted p | Verdict |
|---|---|---|---|---|---|---|
| R1 sale-price momentum | + | +1.9 | 3.1 | 30 | 0.016 | **passes** (knife-edge: exactly the 30-artist minimum) |
| R5 listing change | - | -2.8 | -3.6 | 52 | 0.006 | **passes** |
| P19 median sale vs cheapest ask | ? | -2.3 | -2.7 | 67 | 0.020 | **passes** |
| Z3 section vs comparables | - | -2.0 | -4.1 | 57 | 0.006 | **passes, provisional** (see robustness) |
| P18 past ask change | - | **+3.9** | **5.8** | 52 | <0.001 | fails: opposite sign |
| R4 low-end sale vs cheapest ask | + | -3.0 | -3.3 | 67 | 0.007 | fails: opposite sign |
| R6 selling speeding up | + | -1.7 | -2.5 | 85 | 0.031 | fails: opposite sign |
| R2 selling pace | + | +1.7 | 1.7 | 85 | 0.15 | not significant |
| R3 listings per ticket sold | - | -1.5 | -1.6 | 67 | 0.16 | not significant |
| Z1 demand shifting to a section | + | +0.7 | 1.4 | 46 | 0.20 | not significant |
| Z4 premium section | + | -0.9 | -1.3 | 76 | 0.20 | not significant (sign opposite) |
| Z2 section momentum | + | | | 25 | | can't tell |

- All raw-variant signs agree with the headline.
- **At 2 weeks:** P18 again +3.2 (t 3.0); Z3 -2.0 (t -2.3); R5 -2.3 (t -1.9).
- **At 1 month:** Z4 -1.5 (t -3.1); the rest can't tell or aren't significant.
- **P02 Spotify (X2 only, not testable):** IC +0.03 at 1 week, +0.25 (t 3.6) at 1 month on 8 weeks.

**Stage 2 on X2 (mean weekly IC, 1 week):**
- P18 +0.26 (t 7.3); R3 -0.16 (t -6.0); R5 -0.20 (t -5.6); Z3 -0.22 (t -6.2); P19 -0.13 (t -4.3); R4 -0.13 (t -3.8); Z2 -0.19 (t -3.5).
- R2 +0.10; R1 +0.04; Z1 0.00.
- **Exploration and confirmation agree in sign** for every signal that passed.

## Robustness added after the test (labelled; E-1141 to E-1144)
About 35% of section rows come from shows where only one section sold in both weeks. Their "section minus show" is zero by construction, which pulls section effects toward zero but cannot create one. Without them:
- Z3 rests on 24 artists, below the minimum, so it can't be told apart. **Its pass is provisional.**
- Z4 is unchanged (-1.2, t -1.3).

## Seat levels (Z5, described only)
At 1 week on X2, every level's median change relative to its show is within half a point of zero:
- lower +0.4%, middle +0.2%, upper +0.3%;
- floor/GA 0.0%, often the only section of a GA show.

On K2 the samples are small (upper: 12 artists).

**Conclusion:** the level a seat sits on doesn't predict which sections outperform. Its price against comparable sections does.

## What this means
- **The mechanism:** asks lead and sale prices follow. When the cheapest ask rises and listings shrink, buyers pay more the next week. When sales run well above the cheapest ask, they come back down. Consistent with 006 Part A, where ask changes passed about halfway into sale prices.
- **For the forward test:** P18 should be scored there, as it can't be confirmed again on this data.
- **For Stage 5:** the passing signals are R1, R5, P19 and Z3. Combined, can they clear the 7.5% to 8% hurdle?

## Caveats
- **Thin confirmation half:** about 27 Mondays and 52 to 85 artists at 1 week. R1 sits exactly on the 30-artist minimum.
- **Mostly early and middle life:** the pull covers shows dated after 2026-11-30, so the data shows their early and middle life, rarely the last weeks.
- **Implementation detail not in the plan:** the Driscoll-Kraay lag for the 28-day horizon (absent from 004) was set to 4, one per overlapping week, as 14 days uses 2.
