# Referee report: WP-1 (Part B, Memo 2 and the primer), version 0.5

**Referee:** independent referee subagent (Claude Code), did not write or edit the work · **Date:** 2026-12-01 · **Gate:** G2

## Recommendation
**Minor revision.** The authors took round 1 seriously, and almost everything is resolved.

**What reproduces.**
- **Rerun.** `explore.py 2026-11-29` reran byte-identical: `explore_facts.json` (SHA-256 `7c1f285c...b8a52`) and all six CSVs match the commit, and `git diff` is empty.
- **Tests.** `pytest`: 6 passed.
- **Numbers.** Every number I checked in Memo 2, the primer and Part B matches the facts file or the CSVs.
- **New statistics.** I re-implemented them independently. My artist-level IC, Newey-West t, effect per SD and cheapest-ask driver all agree to the reported digits.

**What remains** is one conclusion that the new artist-level check can't support, plus two overstatements:
1. **Mean reversion (S18).** The memo says it "didn't hold up" and is "mostly noise in individual shows". But averaging an event-level signal across an artist's shows throws away the variation that S18 measures. Within each artist on each date, the reversal is stronger, and it survives the one-day-earlier variant.
2. **S19.** The claim that it "holds" when measured a day earlier, and "can't be an artefact", is stronger than the numbers.
3. **Effect per SD.** It is computed exactly as specified, but it is an unwinsorized OLS slope. Its sign disagrees with the IC for several signals, and it feeds the G3 materiality bar.

Each fix is wording plus one or two statistics.

## Summary of the work
v0.5 makes the following changes:
- **Lifecycle:** the reference is now the day nearest 30, and the plateau is explained by a mass of unchanged prices.
- **Asks vs sales:** the ask-to-sale gap is read as selection.
- **Seat quality:** a within-section, same-day premium is added (front rows +8.5%, 110 sales).
- **New statistics:** each IC is also reported at artist level, along with an effect in points per one-standard-deviation move, a Newey-West t at 2 weeks, one-day-earlier variants of S18 and S19, and a chance baseline by track.
- **Gate G2:** base measures are fixed (D-034) and a Stage 3 list is added to the register.

The memo now ranks S19 (median-to-cheapest gap) as the most robust signal and S02 as promising but not clear. It reports that mean reversion, Wikipedia and Google searches don't hold at artist level. The dS06 driver is kept as "possibly mechanical", with a listing-level remedy.

## Checklist (pass / fail / not applicable, each with evidence)
| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | No look-ahead: point-in-time and embargo tests pass and cover the features used | **Partial (disclosed)** | 6 tests pass, including a leaky fixture for `_asof`. The signal windows in `signal_frame` (S06/S18 source check, S20/S26/S11 windows, S21 date) are still untested, and B8 says so. Intraday overlap and S23's event list are disclosed in B8. No new look-ahead: the S18/S19 one-day-earlier variants use rows dated t - 1 and t - 8 from the same source. |
| 2 | Same-rows scoring for every comparison | **Pass (disclosed)** | B5 says that Figure 3 ranks signals estimated on different rows. |
| 3 | Right sample | **Pass** | No K row enters a statistic. B1 and D-034 item 10 now describe K handling correctly. The new assert on the targets still can't fail, because P is filtered to X before the targets are built (minor 6). |
| 4 | Every trial logged; full count used | **Pass** | TRIALS E-079 to E-162 = 72 ledger rows + 12 decay statistics. The superseded first run is noted (D-034 item 11). |
| 5 | Standard errors suit the dependence | **Partial** | Newey-West at h = 14 is correct: my lag-1 Bartlett computation gives S02 3.07, S19 -3.17, S05 3.65 and dS06 -6.02, as reported. The artist-level IC matches my independent computation (S02, 1 week: 0.088, t 1.88). But for event-level signals, artist means are the wrong check (major 1). |
| 6 | Claims match the numbers | **Partial** | All numbers match. The S18 and S19 statements in the memo don't follow from them (major 1, 2). Two small memo errors (factual list below). |
| 7 | Plain-English readings with base and units | **Partial** | Effects are now given in points per SD. For several signals the effect's sign contradicts the IC (major 3). |
| 8 | Track labelled | **Pass** | dS06 is "driver, possibly mechanical". dS03 is labelled as a driver. |
| 9 | Materiality reported next to significance | **Pass, fragile** | Effect per SD is in B5. Its robustness is major 3. |
| 10 | The rerun reproduces the reported numbers | **Pass** | Byte-identical rerun on 2026-12-01; `git diff` empty; pytest 6 of 6. |
| 11 | Asks vs trades and price basis stated | **Pass** | B4 reads the gap as selection. Both sides are before fees. |
| 12 | Limitations honest and complete | **Pass, minor gaps** | B8 is added. It omits the in-sample lifecycle means and the backfilled lifecycle rows (minor 9). |

## Resolution of the v0.4 comments
| v0.4 item | Status | Note |
|---|---|---|
| Major 1, lifecycle plateau | Resolved | The 12% to 37% shares match `lifecycle.csv`. The median is exactly zero from 43 to 12 days except on days 17, 18 and 21, as D-035 says. The reference is day 30 for 401 events. |
| Major 2, seat quality | Resolved | The within-section, same-day means match the facts file. The response's reason for its stricter grouping holds. See minor 4. |
| Major 3, ask-to-trade | Resolved | |
| Major 4, dS06 remedy | Resolved | The listing-level split replaces the cheapest-ask test. See minor 7. |
| Major 5, artist dependence | **Partly** | Correct for the artist-level signals (S02 to S05). Misapplied to the event-level signals (major 1). |
| Major 6, chance count | Resolved | 12 of 48 against 3.4 and 7 of 15 against 1.0 recompute exactly. |
| Major 7, G2 | Resolved, one note | The base measures are fixed. S04's 4-week measure was chosen after the X results were seen, and no reason is logged (minor 1). |
| Major 8, materiality | Resolved, fragile | See major 3. |
| Major 9, factual errors | Resolved | Every item corrected. |
| Major 10, limitations | Resolved | |
| Minor 1 to 16, 19 | Resolved or disclosed | The signal-window tests are still open but disclosed (B8). |
| Minor 17, in-sample lifecycle means | Not addressed | Minor 9 below. |
| Minor 18, PLAN wording and raw ICs | Not addressed | The raw ICs sit in the ledger only. Acceptable. |

## Major comments

**1. "Mean reversion didn't hold up" is a misreading of the artist-level check (memo item 6, B5 "Reading the table", REPORT.md).**
S18 is an event-level signal: each show has its own past price move. The artist-level IC first averages S18 and the next price change across an artist's shows. That keeps only the between-artist variation (does an artist whose shows rose on average see them fall on average?) and discards the within-artist variation (does a show that rose relative to the artist's other shows fall back?). Losing significance after that averaging doesn't show the pattern is "noise in individual shows". It shows the pattern isn't an artist-wide one. The check that respects the dependence without discarding the signal is the IC computed within artist: demean the signal and the change within each artist on each date, for artists with at least two shows. I computed it on the same rows:

| | 1 week | 2 weeks |
|---|---|---|
| S18 within artist | -0.139 (t -4.29, 16 weeks) | -0.108 (t -2.95) |
| S18, one day earlier, within artist | -0.114 (t -3.33) | -0.110 (t -2.50) |
| S19 within artist | -0.072 (t -2.64) | -0.133 (t -3.24) |
| S19, one day earlier, within artist | -0.064 (t -2.49) | -0.115 (t -2.96) |

The event-level one-day-earlier S18 is also t -2.35 at 1 week, a stronger result than S19's one-day-earlier -1.72. So on the paper's own robustness criteria, S18 and S19 stand on roughly the same footing. The memo ranks one as "most robust" and the other as "didn't hold up".

*Fix:*
- report within-artist ICs for the event-level signals (S06, S07, S18, S19, S20, S26), and keep artist-mean ICs for the artist-level ones (S02 to S05);
- rewrite memo item 6 and the B5 reading for S18: the reversal holds across a single artist's shows, but there is no artist-wide reversal;
- correct D-034 item 1 ("the more conservative reading") to say that this holds for artist-level signals only.

**2. S19's robustness is overstated (memo item 1, B5 "S19 is the most robust", REPORT.md).**
The memo says S19 "holds when each artist counts once, and when the gap is measured a day earlier (so it can't be an artefact of sharing the same day's price)". In the facts file:
- at **1 day**, the one-day-earlier IC is -0.004 (t -0.3), so the 1-day result disappears entirely when the shared price is removed;
- at **1 week**, the one-day-earlier event-level t is -1.72;
- at **2 weeks**, the artist-level t is -1.83.

Each robustness check passes at some horizons and not others. The variant also removes only noise that lasts a single day. In the series, 27% to 39% of days show no change, so the day-(t-1) and day-t medians share most of their measurement error, and the variant can't rule out an artefact. The negative sign is consistent everywhere, and the within-artist results (major 1) support S19. But "can't be an artefact" is too strong. *Fix:* say that S19 keeps its sign under every check, that its 1-day result is mostly the shared price, and that the variant reduces the shared-price channel without removing it.

**3. The effect per SD is computed correctly but isn't robust, and it feeds the materiality bar.**
`ic_stats` takes the mean over days of the OLS slope of the adjusted change on the within-date z-score, times 100. My `np.polyfit` re-implementation reproduces every value I checked (S19 -1.58, S02 0.526, S06 0.466, S26 0.744, S03 -0.473, S18 one day earlier 0.079; at 2 weeks, S19 -2.522 and S02 0.959). But it is an unwinsorized slope on heavy-tailed log changes, and several rows contradict their own IC:

| Signal, 1 week | IC | Effect per SD |
|---|---|---|
| S06 | -0.000 | +0.47 |
| S26 | -0.036 | +0.74 |
| S18, one day earlier | -0.062 | +0.08 |
| S03 | +0.005 | -0.47 |
| S20 | +0.003 | -0.62 |

Clipping z at plus or minus 3 and the change at its 1st and 99th percentiles moves S26 from 0.74 to 0.26 and S06 from 0.47 to 0.25. It leaves S19 (-1.40) and S02 (0.50) nearly unchanged. A newcomer reading B5 sees "material" effects of the wrong sign for S06 and S26. *Fix:*
- report a winsorized (or rank-based) effect;
- say in B5 that the effect is a mean-based slope, while the IC is rank-based;
- say which effect G3's materiality test will use, and log it.

## Factual errors (sentence, wrong value, correct value)
- Memo item 3 table: "60 to 90 | about 4% higher". Wrong: about 4%. Correct: 3.9% to 6.3% (`lifecycle.csv`; +3.9% at 90 days, +4.3% at 60, peaking at +6.3% at 76 days). v0.4's "about 4% to 6%" was right.
- Memo item 3 table: "45 to 14 | about flat". Correct: +1.5% at 45 days. The flat stretch starts at 43 days, as B2 says.
- Memo item 6: "Mean reversion ... disappears when each artist counts once. It's mostly noise in individual shows." Correct: within artist, IC -0.139 (t -4.3) at 1 week, and -0.114 (t -3.3) measured a day earlier (major 1).
- Memo item 1: "it holds ... when the gap is measured a day earlier (so it can't be an artefact ...)". Correct: the one-day-earlier t is -0.3 at 1 day and -1.7 at 1 week (event level), and -2.8 at 2 weeks (major 2).
- Paper Appendix A, and the response ("updated with D-029 to D-035"): the list stops at D-034. D-035 is missing.

## Minor comments
1. **S04 base measure.** It was set to 4-week growth (D-034 item 8) after both variants had been seen on X. The choice matters little (event-level 1-week t 1.8 against 1.7), but D-034 should give the reason and say that the choice came after the results.
2. **Stage 3 list.** S18 and S19 are listed "with the one-day-earlier variant". State that the base measure alone enters the Benjamini-Hochberg family and that the variant is a robustness check, so G2's single-measure rule holds.
3. **S15 and S14 in Stage 3.** Both are listed as "to-test". S15 is a within-event price-level premium, not a predictor of the event's median change. Say what hypothesis test Stage 3 runs for them (presumably the hedonic Model A0 on sales).
4. **Seat table.** "Its medians are 0, because many same-section sales share one price": in a group of 3 sales, the median sale is itself one of the observations, so at least a third of the rows are exactly 0 by construction. The +8.5% is a mean of log differences (about +8.9%). It rests on 110 sales with no interval; add an event-level bootstrap interval (constitution 9).
5. **Lifecycle shares.** The 37% maximum (day 29) and 31.5% (day 31) include the 11 and 12 events whose reference is that day, which are zero by construction. Without them the shares are about 35% and 29%. The `share_at_reference_days_19_to_43` key in the facts file includes day 30 (max 1.0), so the paper's 37% comes from the CSV, not that key.
6. **The new assert** (`set(T["event_id"]) <= X`) can't fail, because P is filtered to X first. B1's "the code asserts" is true but vacuous. Either assert on the unfiltered read, or drop the claim.
7. **dS06 against the cheapest ask** uses the raw change in the cheapest ask, while dS06 against the median uses the lifecycle-adjusted change. Say so, or adjust both.
8. **Plain language for a newcomer:**
   - "points" (as in "the 0.25-point bar", "1.6 points") and "a typical difference" (meaning one standard deviation) are not in the primer;
   - "driver" vs "forecast" is used in memo item 7 without a primer entry;
   - the primer's "even 0.05 to 0.10 counts as meaningful in finance" needs a source (e.g. Grinold and Kahn, *Active Portfolio Management*) or should be dropped;
   - "NW" in the B5 table is not spelled out.
9. **B8** omits two limits:
   - the lifecycle adjustment uses full-period X means (Stage 3 and 5 must re-estimate it inside each training window);
   - every lifecycle row between 19 and 43 days is backfill.
10. **B8** says "a few dozen artists per cross-section", which is not in the facts file. Add the median artist count per cross-section to `explore_facts.json`, or drop the phrase.
11. **Figure 1.** The n=182 and n=171 labels overlap the curve. Figure 3 prints "t −0.0". Both are cosmetic.
12. **S02 at artist level.** The memo says "the lean is the same size" at artist level. That holds at 1 week (0.088 against 0.090), but at 2 weeks it is 0.077 against 0.109.

## Questions for the authors
1. Will Stage 3 use within-artist (or artist-clustered) estimates for the event-level signals, and artist-level ones for the artist-level signals? That choice decides how S18 and S19 are judged.
2. Which effect (mean slope, winsorized slope or quintile spread) will the G3 materiality test use?
3. Why the 4-week measure for S04 (prior-run D-012, decay, or the X results)?
