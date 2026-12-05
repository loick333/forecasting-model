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

---

# Amendment 2: 1 day and 1 week, Stages 4 and 5 (2026-12-05)
Loick holds positions for a day or a week, so only those horizons go forward (D-058). The 14- and 28-day results above stay as a record.

## The 1-day test (K2, E-1145 to E-1168)
- **The target:** what buyers pay on day t against the past week, same seats, at least 3 matched sales each side.
- **The data:** 2,319 show-days from 106 fresh artists.
- **Two signals pass:**
  - **P19:** sales running above the cheapest ask fall back the next day, -1.8 points per SD (t -2.5, adjusted p 0.07).
  - **Z3:** a section priced above its comparables falls back relative to its show, -1.0 point per SD (t -2.4, adjusted p 0.09).
- **P18 fails again by rule:** a rising cheapest ask, followed by rising sale prices the next day (+3.1 points per SD, t 4.8). Again the opposite of the registered direction.
- **The rest:** R1 to R6 are not significant after adjustment.

## Stage 4 (G4 passes, automated)
| Horizon | Features | Missing (filled with 0, plus a flag) |
|---|---|---|
| 1 day | P19_R | 15% |
| 1 week | R1_R, R5_R, P19_R | 57%, 29%, 11% |
| Both (section) | Z3, raw | 65% |

- **Form:** each show-level feature is neutralized within the day against every show known that day (7,769 shows, 275,419 show-days), then divided by its standard deviation up to that day (D-058).
- **G4 checks:**
  - **Point in time:** rebuilding everything from data cut at 15 Oct and 10 Nov gives identical signals and features on 169,525 and 270,802 rows.
  - **Embargo:** passes.
  - **VIF:** at most 1.9.

## Stage 5: in-sample models (development data, both halves)
| Model | Kept | Effect per SD | t | R-squared (lifecycle only) | Sign stable in windows |
|---|---|---|---|---|---|
| Show, 1 day | P19 | -1.8 points | -5.5 | 2.7% (0.2%) | 100% expanding, 100% rolling |
| Show, 1 week | R5, P19 (R1 dropped by BIC) | -2.3, -1.5 points | -6.6, -4.0 | 8.3% (0.4%) | 100%, 100% |
| Section vs show, 1 day | Z3 | 10% above comparables: -1.6 points | -4.9 | 0.7% | 100%, 100% |
| Section vs show, 1 week | Z3 | 10% above comparables: -1.3 points | -5.6 | 0.9% | 100%, 100% |

**Model B (logit), chance of beating the 7.5% hurdle, per SD:**
- 1 week: R5 -7.4 points, P19 -4.3 points.
- 1 day: P19 -3.2 points.

**Gate G5 (supervised, Loick):**
- every kept sign is the same in 100% of windows;
- at most 12 inputs (bucket dummies plus at most 3 features and their flags).
- **Diagnostics:**
  - Residuals are heteroskedastic (errors are clustered by artist, so inference allows for it).
  - Residuals at 1 day are correlated within a show (0.38) because consecutive days share most of the before-week. The artist clusters cover this.
  - At 1 week, the cross-sectional mean of y doesn't reject a unit root (p 0.12, only 39 origins). At 1 day it does (p < 0.001).

## Can it pay? (in sample, optimistic)
| | 1 day | 1 week |
|---|---|---|
| Mean IC of the fitted value | 0.16 (positive in 15 of 15 weeks) | 0.33 (18 of 18) |
| Top fifth of shows by the model: mean change | +2.6% | +4.0% |
| Bottom fifth | -3.8% | -6.8% |
| Share beating the 7.5% hurdle: top fifth / all shows | 25% / 21% | 30% / 20% |
| Median top-fifth trade after 7.5% | -6.3% | -4.7% |
| Shows where the model itself expects more than 7.5% | 5 (3 beat the hurdle) | 9 (4 beat it) |

**Reading:** the model ranks shows well and is stable. But the typical move is a few percent, so after 7.5% the median trade still loses. The models are best read as **what not to hold**: the bottom fifth falls 4% to 7%.

Two things could change the economics; both are later questions:
- **Buying cheaper.** These are sale-to-sale changes, while we buy at an ask.
- **Trading only the rare large predictions.** Too few in sample to judge.

The honest test is Stage 6 (walk-forward, then HO-001).
