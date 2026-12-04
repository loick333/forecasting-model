# PLAN: 004-hypothesis-tests

**Stage:** 3 (hypothesis testing) · **Lead:** Claude Code (main session) · **Branch:** `research/004-hypothesis-tests` (based on `research/003-signal-identification`, PR #2 open) · **Committed before results:** this file's first commit

## Question
Which of the registered signals really move with, or ahead of, resale price changes, once we control for the show's lifecycle, the venue and the month, allow for shows of the same artist moving together, and correct for testing many signals at once?

## Hypotheses tested
From the register's Stage 3 list (G2; D-033, D-034, D-036). Base measures as locked there.

| Group | Signals | Track | Sample |
|---|---|---|---|
| Pre-specified, forecast | S02, S03, S04_1w, S04_4w, S05, S06, S07, S09, S10, S13_us, S18, S19, S20, S23 | forecast | X+K |
| Pre-specified, driver | dS02, dS03, dS04, dS06 (the signal's change over the same window as the price change) | driver (not tradable) | X+K |
| Pre-specified, seat level | S14 (GA vs reserved), S15 (front rows 1 to 5 within section) | level (completed sales, near the show) | X+K |
| Data-found | S26 | forecast | K only |
| Not estimable yet | S11, S12, S21, S24, S25, S27 | none | reported as "not yet estimable" |
| Parked | S08, S16, S17, S22 | none | |
| Control, not tested | S01 (days-to-show buckets) | | |

**Prior-run signals** (S02, S06 and dS06, S18): K can't confirm them (the prior run saw every artist). Their best possible G3 verdict is "passes in development, confirmation only in time (HO-001 or the forward test)".

## Target, horizons, sample, data
- **Snapshot:** 2026-11-29 (cutoff C). Every origin and every target day is on or before C. HO-001 is not touched.
- **Sample:** X+K (256 artists, 2,028 priced events), priced add-on events excluded (D-028). S26: K only. The script asserts the sample against `research/002-data-pull/sample_split.csv`.
- **Target:** log change of the Vivid median ask before fees, same source only (D-027, D-030), from `src/targets.py`. Horizons 1 day and 1 week (headline) and 2 weeks (secondary) (D-029). Origins: every day for h = 1, Mondays for h = 7 and 14. Only rows with days to show ≥ h.
- **Signals:** `src/signals.py` (`signal_frame`, `driver_changes`), point-in-time, audience and attention lagged 7 days, STALE = 10 days.

## The test (one per signal × horizon × track)
**Headline regression:**

y(e,t,h) = a(days-to-show bucket) + b(venue tier) + c(calendar month of t) + β · z(e,t) + error

- y is the price change, winsorized at its 1st and 99th percentiles (per horizon, over the test's rows).
- z is the signal, winsorized the same way, then standardized to mean 0 and standard deviation 1 over the test's rows. So **β × 100 is the effect in points per one-standard-deviation move**, the unit of the materiality bar (D-031, D-036).
- Dummy signals (S10, S13_us) enter unstandardized: β × 100 is the gap in points between the two groups. S09 drops the tier control and enters as tier dummies with "large" as the base; the tested coefficient is "small" (expected +).
- Days-to-show buckets: `DTS_LABELS` in `src/targets.py`.

**Standard errors**, three of them, and the **largest is the headline** (programme, section 5):
1. clustered by artist;
2. two-way clustered by artist and origin week (Cameron, Gelbach and Miller 2011);
3. Driscoll-Kraay over origin dates, Bartlett weights, 1 lag at h = 1 and 7, 2 lags at h = 14 (overlapping Monday origins).

p-values are two-sided, from a t distribution with G − 1 degrees of freedom, G being the smaller cluster count.

**Seat tests (level track, completed sales):**
- **S15:** for sales with a numeric row, in an event-day with at least 5 sales and a section-day with at least 3: y = log(price) − log(median price of the same event, day and section). Test: the mean of y for rows 1 to 5 against zero. SE clustered by event (D-036) and by artist; the larger is the headline.
- **S14:** in event-days with both GA and reserved sales: y = log(price) − log(event-day median price), regressed on a GA dummy with event-day fixed effects. SE as for S15.
- Both use the seat parsing of Stage 2, moved to `src/seats.py` (no logic change).

## Multiple testing and verdicts
- **Pre-specified family:** the 42 forecast, 12 driver and 2 seat tests (56 in all), Benjamini-Hochberg at q = 0.10 on the headline p-values. The 2-week tests are in the family even though the horizon is secondary, which is the conservative choice.
- **Data-found (S26):** |t| ≥ 3.0 on K with the headline SE, expected sign.
- **Materiality** (D-031, D-036): |β| ≥ 0.25 points per SD (for dummies, a gap of 0.25 points), **or** a change of at least 1 point in the probability of clearing break-even (a linear probability model of 1{raw change > log(1.075)} on the same right-hand side). For the seat premia, which are price levels rather than changes, D-031 has no bar. The default here is **1 point (1%)**, mirroring D-031's 1-point figure, and the 7.3% break-even is shown for context. Loick can change it at G3.

## What counts as yes / no / can't tell
For each signal and track:
- **Passes G3:** at h = 1 or h = 7, BH-adjusted p ≤ 0.10, the expected sign (for "?" signals, the sign found is documented), and material. Passing at 2 weeks only reads "passes at 2 weeks only (secondary horizon)".
- **Prior-run signals** that meet the bar read "passes in development; confirmation only in time".
- **Rejected at G3:** meets none of the above. A significant effect with the wrong sign is "rejected: sign flipped", unless a documented reason explains it.
- **Can't tell:** fewer than 30 artists or fewer than 4 origin weeks with data. Not counted in the family.
- **Data-found S26:** passes only at |t| ≥ 3 on K, the expected sign, and material.

## Robustness (reported, not in the family, every one counted as a trial)
1. **K only:** the headline test on K alone. X was explored in Stage 2, so K is the cleaner replication for the pre-specified signals.
2. **Raw:** no winsorizing.
3. **Fair check by level** (D-036): show-level signals with artist × origin fixed effects (within artist); artist-level signals (S02 to S05 and their driver changes) weighted so that each artist counts once per origin.
4. **One day earlier:** S18_skip and S19_skip (D-036 item 4).
5. **Mechanical check for dS06:** the same driver test against the change in the cheapest ask.
6. **Break-even probability:** the linear probability model above, for every test.

## Steps
```
1. src/inference.py: OLS with fixed effects, cluster / two-way / Driscoll-Kraay SEs, winsorize, BH -> verify: unit tests (one-way cluster SE matches statsmodels; BH on a known example; two-way equals the sum formula) | unattended
2. src/seats.py: Stage 2 seat parsing moved out of explore.py -> verify: explore.py rerun gives a byte-identical explore_facts.json | unattended
3. research/004-hypothesis-tests/hypothesis_tests.py 2026-11-29 -> verify: sample asserted; deterministic rerun; every number in tests_facts.json | unattended
4. TRIALS.md, REPORT.md (G3 checklist), WP-2 v0.1 with a memo to the PI -> verify: referee report | supervised
5. G3 list to Loick for sign-off | supervised (Loick)
```

## Assumptions
- **Month control:** the calendar month of the origin. With about 3 months of dense data it also absorbs part of the market's drift; if it were the wrong control, the robustness with artist × origin effects would show it.
- **Winsorized headline:** chosen because Stage 2 showed effect sizes driven by a few extreme changes (D-036). If the raw regression disagrees in sign, the test is reported as fragile.
- **Clusters:** about 256 artists but only about 15 to 19 origin weeks; with few weeks, two-way and Driscoll-Kraay SEs can be noisy. Taking the largest SE is the safeguard.
- **Seat sales** sit near the show (median about 15 days out), so S14 and S15 speak only to that window.
