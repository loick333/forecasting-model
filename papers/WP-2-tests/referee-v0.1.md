# Referee report: WP-2 (Stage 3 hypothesis tests), version 0.1

**Referee:** fresh referee subagent (did not write or edit the work) · **Date:** 2026-12-04 · **Gate:** G3

## Recommendation
**Major revision.** The numbers are solid. I reran `hypothesis_tests.py 2026-11-29` and both outputs came back byte-identical (SHA-256 `f4f354ef...fdec9` for `test_table.csv`, `34217014...0b12` for `tests_facts.json`). The 13 unit tests pass. Every coefficient, t-ratio and adjusted p in Tables 1 to 5 matches `test_table.csv`. The code also matches `PLAN.md`: the plan was committed before results and is unchanged since, the BH family really has 55 tests, the largest of three SEs is used, the t reference has G-1 df, and the verdict rules are the planned ones. The problems are in what the numbers are said to mean, and these are what Loick will act on at G3:
1. The dS06 cheapest-ask reading reverses the unit's own D-034 item 4.
2. The S14 mechanism claim goes beyond what an uninformative robustness check can show.
3. The memo and conclusion miscount the passing signals.
4. The break-even probability models are used selectively and read as if they measured only the mean.
5. Two of the passes (S18 and dS03) depend on treating about 50 thinly populated weeks as 50 independent time clusters.
6. The buying advice rests on the median ask, not on a price anyone pays.
7. The backfill share at 1 and 2 weeks is not disclosed.

All of this can be fixed with text and a few labelled post-hoc statistics. None of it needs new data or touches the holdout.

## Summary of the work
WP-2 tests the Stage 3 list on X+K: 244 artists, 1,952 events, and 91,849 / 11,836 / 9,303 price changes at 1 day, 1 week and 2 weeks. Each test is one panel regression of the winsorized Vivid median-ask log change on a standardized signal, with days-to-show, tier and month controls. The headline SE is the largest of the artist-cluster, two-way and Driscoll-Kraay SEs, and BH at q = 0.10 is applied over 55 tests. Seventeen tests are significant. By the pre-registered rule, the following pass:
- S19 (median-to-cheapest gap);
- S14 (GA premium), dS03 and dS02;
- S02, S18 and dS06, flagged as prior-run;
- S20, at 2 weeks only.

The paper presents S19 as the one robust forecast signal. It recommends dropping dS02, and reads S14 as a floor and pit location premium rather than the registered liquidity mechanism.

## Checklist (pass / fail / not applicable, each with evidence)
| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | No look-ahead: point-in-time and embargo tests pass and cover the features used | **Pass** (with notes) | `assert P["day"].max() <= CUTOFF` and `T["day_t"] <= CUTOFF`. The last origins are 2026-11-28 (h1), 2026-11-23 (h7, target 11-29 through the minus-1-day rule) and 2026-11-16 (h14). Audience and attention signals use `_asof` with a 7-day lag and STALE = 10, and the leakage fixture test passes. Price changes are same-source only (`origin_t == origin`). Same-source checks cover S06 and S18. `skip_variants` matches the old `explore.py` code line for line. Known overlaps are disclosed in section 9 item 6 (S20/S26 day-t sales, S23 later announcements). One more is not disclosed: days to show uses the snapshot's event date (minor 12). |
| 2 | Same-rows scoring for every comparison | **Fail (minor)** | The prose compares estimates fitted on different rows, each re-standardized on its own rows. S19 against S19_skip: 90,917 vs 86,225 rows at 1 day, 8,987 vs 9,007 at 2 weeks. dS06 on the median against the cheapest ask: 91,848 vs 90,221 at 1 day. Referee v0.4 minor 1 asked for the skip variants on common rows (major 8). |
| 3 | Right sample: pre-specified hypotheses on X+K, data-found on K, prior-run signals only on time-based data; holdout untouched unless G6 | **Pass** (with a comment) | S26 runs on K only (`DATA_FOUND`, sample "K"). Every other test runs on X+K, and the code asserts that every performer is in the split. S02, S18 and dS06 carry "confirmation only in time". The prior-run labels are applied inconsistently to driver versions (minor 3). |
| 4 | Every trial logged in `research/TRIALS.md`; multiple-testing adjustment uses the full count | **Pass** (with a comment) | 237 rows (E-247 to E-483) plus the superseded first run (235 rows). BH runs over the 55 `prespecified` + `ok` rows, and I recounted 17 at q = 0.10 and 18 at p < 0.05. The two runs share the same trial IDs, and the claim that the first run had "identical statistics" can't hold for the BH-adjusted p (minor 5). |
| 5 | Standard errors suit the dependence (clustered, two-way or Driscoll-Kraay; the most conservative is the headline) | **Pass**, but see major 5 | `fit` takes `max(ses)`, and I confirmed the split as 18 artist / 19 two-way / 18 DK. One-way and two-way are tested against statsmodels; DK has no reference test (minor 6). The df ignores how few weeks hold the data (major 5). |
| 6 | Claims match the numbers: every sentence in the summary and abstract is supported by a table | **Fail** | Factual errors: "Five signals pass", "43% above", and the break-even shares. Unsupported readings: dS06 on the cheapest ask, the S14 mechanism, and the S02 "tail". See majors 1 to 4, minor 1 and the error list at the end. |
| 7 | Every coefficient has a correct plain-English reading, with its base and units | **Partial** | The S19, S18, S02, dS06 and dS03 readings are correct, with base and units. S14 is wrong in the memo: +43.4 log points is about +54%, not "43% above". Table 4 also labels log points as "%". |
| 8 | Track labelled (driver vs forecast); no driver result presented as tradable | **Pass** (with a comment) | The driver table is titled "not tradable", and dS06 is "not tradable" in the memo. The buying advice in the team summary comes from forecast-track median-ask results that haven't faced the economic test (major 6). |
| 9 | Materiality reported next to significance | **Pass** | The bar is stated, and verdicts apply it (S06 at 1 day: -0.20, not material). LPM coefficients appear only in prose for four signals (major 4). |
| 10 | The rerun command reproduces the reported numbers (the referee ran it) | **Pass** | Byte-identical `tests_facts.json` and `test_table.csv` (hashes above). `pytest -q tests`: 13 passed. The run took about 3 to 4 minutes, with the panel built in 67 s. |
| 11 | Asks vs trades and the price basis stated | **Partial** | The price basis is stated: Vivid median ask before fees, same source. The trading advice treats a fall in the median ask as a better entry price (major 6). |
| 12 | Limitations are honest and complete | **Partial** | Missing: 90% (1 week) and 100% (2 weeks) of rows are backfilled; the effective number of time clusters and its effect on the marginal passes; the LPM's sensitivity to variance; and event dates taken from the snapshot (majors 4, 5 and 7, minor 12). |

## Major comments

**1. The cheapest-ask check is read the wrong way round (section 7, dS06; memo item 4; claim b).**
The paper says that if dS06 "were only the median being mechanically pulled by the listing mix, there would be no particular reason for the cheapest ask to move as much. So this is weak evidence against a purely mechanical reading". The reverse is true. The cheapest ask is an extreme order statistic of the same listing set, so it is the most mechanically exposed price:
- a new listing priced under the current cheapest one lowers it;
- the cheapest tickets sell first, so the cheapest ask rises when the count falls.

A t of -21.7 at 1 day (-1.23 points) against -8.2 on the median is what a mechanical channel predicts. The unit has already logged this: D-034 item 4 says "the cheapest ask doesn't isolate the mechanical part", after referee v0.4 major 4. The paper cites "(WP-1, D-034 item 4)" for the opposite conclusion. The effect sizes also aren't comparable. The cheapest-ask change is more volatile (4.6% of its 1-day changes clear the break-even level, against 3.5% for the median), and it is fitted on different rows.
*Fix:* delete the sentence and restate D-034 item 4: the check confirms the pattern but can't separate composition from economics. If the authors want evidence now, there are two labelled post-hoc options on existing data:
- (a) dS06 interacted with 1 ÷ listings at t (a composition effect should be largest when there are few listings);
- (b) dS06 against the change in the event-day median completed-sale price, which no order statistic of the ask book drives.

The definitive test is still the AQ listing split (new, removed, repriced).

**2. S14: the data can't tell location apart from the registered mechanism (section 7, memo item 5, conclusion; claim c).**
That 74.7% of GA sales are in floor or pit sections shows the two mechanisms are confounded, not which one is at work. A floor GA ticket is both interchangeable (the registered mechanism) and close to the stage. The test that should separate them can't:
- the non-floor GA premium is +10.5 log points with t 0.7 (SE about 14 points, so the 95% interval runs from about -19 to +40);
- it rests on 23 artists, under the coverage rule;
- non-floor GA is often lawn or balcony standing, which is a location *disadvantage*, so a small premium there is expected under the location reading too.

So "this is mostly a premium for being close to the stage" and "the mechanism isn't the one we wrote down" aren't shown. D-037 item 3 also states that conclusion as the reason for adding the check, which is circular.
*Fixes:*
- Say the headline premium is dominated by floor and pit GA, and that these data can't separate location from the registered mechanism.
- If the data allow, compare floor GA with **reserved floor** seats in the same event-day. That is the comparison that holds location fixed.
- Correct the memo's "about 43% above" to about 54% (or "43 log points").
- Relabel Table 4's "Premium" column as log points.
- Label the K-only +58.9 (19 artists) "can't tell" in the text, as the non-floor figure is.

**3. The pass count is misstated (memo heading, conclusion).**
Under the paper's own rule (D-037 item 6: verdicts are mechanical, robustness doesn't change them), `tests_facts.json` gives **seven passes**: S19, S18, S02, dS06, dS03, dS02 and S14, plus S20 at 2 weeks only. Two statements disagree with this:
- the conclusion says "Five signals pass the pre-registered bar, plus one at 2 weeks only", then lists dS02 and S14 separately as passing "with a warning";
- the memo heading says "one signal is solid, four more pass with caveats".

`REPORT.md` gets this right. Loick signs off a list, so the paper must give the mechanical list first and the referee-style judgements (drop dS02, how to read S14) separately as recommendations.
*Fix:* the conclusion should say "Seven signals pass the pre-registered bar (S20 at 2 weeks only); I recommend Loick not carry dS02, and read S14 with care". Align the memo heading with it.

**4. The break-even probability models are used selectively and misread (section 6 "Break-even", memo item 3; claim e).**
- **S02.** The paper concludes "Spotify growth shifts the average, not the tail that pays" from a 1-week LPM of -0.64 points (p 0.13). The full set is mixed:
  - 1 day: -0.52 (p 0.002);
  - 1 week: -0.64 (p 0.13);
  - 2 weeks: +1.13 (p 0.35).

  Also, P(change > log 1.075) rises with the *variance* of the change as well as its mean. A signal tied to calmer prices can lower that probability while raising the mean, so a negative LPM isn't evidence about "the tail that pays" as such.
- **Strong LPM results the paper doesn't mention:**
  - S07: -1.6 / -4.5 / -5.8 points at 1 day / 1 week / 2 weeks, p < 0.001, in every variant including K;
  - S20: +1.8 / +3.2 / +4.3, p ≤ 0.0003;
  - S13_us: -2.0 (p 0.0003) at 1 day and -4.5 (p 0.027) at 1 week;
  - S23: +1.7 (p < 0.001) at 1 week, against the expected sign.

  These signals are called plain failures. That is right under the rule, but they may carry information about the break-even hurdle, which is the problem statement's own materiality yardstick.

*Fixes:*
- Add a table of the LPM coefficients (with p) for all 55 family tests, marked descriptive and outside the family.
- Explain that the LPM mixes mean and variance.
- Reword S02 as "no evidence that it raises the chance of clearing break-even at 1 day or 1 week".

**5. Two passes depend on how many time clusters there really are (method section 5, limitations item 4; claim d).**
The df rule takes G as the nominal week count, giving df of 44 to 55. But about 90% of the rows sit in roughly the 13 weeks from September to November (the paper says so). Where the time-clustered SE is the binding one (S18 at 1 and 2 weeks uses the two-way SE), the effective number of clusters is far below 48, and both the SE and the t reference are too lenient. I redid the BH arithmetic on the *published* t-ratios, with nothing re-estimated:

| Reference df | S18 at 1 week | S18 at 2 weeks | dS03 at 1 week |
|---|---|---|---|
| As in the paper | 0.088 | 0.088 | 0.083 |
| Capped at 19 | 0.110 | 0.110 | 0.109 |
| Capped at 12 | 0.134 | 0.134 | 0.134 |

These three fail BH under either cap. S19, S02 at 1 week, dS06, dS02, S20 at 2 weeks and S14 survive both caps (for example, S02 at 1 week becomes 0.035 at df 12).
*Fixes:*
- Report this sensitivity, or a wild cluster bootstrap by week (Cameron, Gelbach and Miller 2008, *REStat* 90(3)).
- Flag S18 and dS03 as knife-edge in the memo before G3. S18 is also the prior-run signal whose only confirmation is in time, so this matters for what Stage 4 builds.

**6. The buying advice isn't supported by the target (team summary "For buying and selling"; checklist 8 and 11).**
"Avoid buying into shows where the typical ask is stretched far above the cheapest ticket" follows from S19 predicting a fall in the **median ask**. A buyer pays near the cheapest ask, and sales clear at about 0.66 × the median. If a wide gap closes because the median comes down to the cheapest ask, the price a buyer pays may not fall at all. The constitution (4.1, "Economic test") says any "what to buy" claim must survive the owner's real costs.
*Fixes:*
- Either run S19 (and S18) against the cheapest-ask change, which the script already computes as `y_floor`, as a labelled post-hoc robustness;
- or remove the two buying bullets and say that tradability is a Stage 5/6 question.

**7. The time profile and collection mode are under-disclosed, and the month control is a weak guard for audience signals (sections 3 and 9; claim f).**
The paper reports 83% backfill for 1-day rows only. `tests_facts.json` shows more:
- 1 week: 10,648 of 11,836 rows backfilled (90%);
- 2 weeks: 9,303 of 9,303 (100%).

So **every 2-week result, including S20's only pass, is on backfilled data alone**. With about three dense months, month dummies don't absorb common shocks within a month. Show-level signals are protected by the artist × origin effects of the fair check, which S19 and S18 survive. The artist-level signals S02, dS02 and dS03 get only a weighting, with no date effects. So a market-wide drift that lines up with audience growth across artists isn't ruled out.
*Fixes:*
- Disclose the 90% and 100% in section 3, the abstract and limitations item 2.
- Add origin-date fixed effects as a labelled post-hoc robustness for S02 and dS03.
- At 1 day (15,425 live rows), split S19, S18 and S02 by collection mode. This is cheap and speaks directly to whether the headline signal is an artefact of backfill reconstruction. If the authors keep it for Stage 7, say why it is safe to wait.

The prior-run labels on S02, S18 and dS06 ("confirmation only in time") are correct and consistently carried through.

**8. S19: the one-day-earlier check rules out one-day noise, not shared transients (section 7, memo item 1; claim a).**
"Sharing the day-t median with the target isn't what drives it" is too strong as written. Lagging the signal one day shrinks the effect:
- by 43% at 1 day (-0.51 to -0.29);
- by 19% at 1 week (-2.06 to -1.67);
- by 10% at 2 weeks (-3.45 to -3.10).

Measuring a day earlier removes noise that lasts one day. It doesn't remove a transient in the median that lasts several days, which both log(median ÷ cheapest) at t-1 and the target's base still share. S18's reversal shows such transients exist, and S18 and S19 both load on the median's deviation. The skip variants are also fitted on different rows from the headline (checklist 2). S19 remains the strongest result: K-only -2.02 (t -6.8), within artist -2.56 (t -8.2), untrimmed -2.47 (t -4.4).
*Fixes, before calling it "not driven by" the shared price:*
- the headline and skip on common rows;
- S19 with S18 as a control;
- the target measured from t+1.

Also label the discussion's mechanism (listings far above the cheapest one are cut or withdrawn) as a conjecture. Reversion of a transient median deviation fits the same pattern, and it matters for Stage 4, which will want S18 and S19 together.

## Minor comments
1. **Break-even shares (section 6).** "3.9% of 1-day changes, 12.3% of 1-week changes and 18.2% of 2-week changes" are the shares on S02's rows (57,959 / 6,913 / 4,492). On all rows (S09 test, 91,849 / 11,836 / 9,303) they are 3.5%, 10.7% and 14.8%.
2. **Log points (section 6).** "Log points × 100, a close approximation to percent at this size" isn't true at 43 log points, which is 54%. Drop "at this size" or confine the sentence to S15.
3. **Prior-run labels.**
   - dS06 inherits "prior-run" from S06, but dS02 doesn't inherit it from S02. The register also lists S03, S04, S10 and S13 as "prior-run" (and the hypotheses table shows it), while `PRIOR_RUN` omits them. Programme section 3 names only three; state the rule. For dS03, whose base series S03 the prior run tested (no effect), say why K counts as a replication.
   - The memo calls K "the unseen half" for S02 and S18, which the prior run did see.
4. **dS02.**
   - "The headline seems to come from a few artists with many shows in X" isn't shown. Add the X-only estimate or a leave-one-artist-out range, or drop the sentence.
   - Mention that dS02 survives untrimmed (+0.32, t 2.4).
   - State the drop criterion and apply it evenly. S02 at 2 weeks on K (t 1.0) and dS03 on K (t 1.7) also weaken, though their point estimates hold, unlike dS02's (+0.04, -0.06).
5. **TRIALS.**
   - The first run and the current run both use E-247 onward. Give the first run its own IDs, or suffixes. The ledger then holds 472 Stage 3 trials, not 237.
   - "Identical statistics, except S15's status" can't hold for the BH-adjusted p: with S15 in a family of 56, every adjusted p changes, and S15 (p 0.0007) would very likely have been an 18th discovery.
   - The first run's outputs were overwritten; say so.
6. **Tests and DK lags.**
   - Driscoll-Kraay has no reference test. `linearmodels` `PanelOLS(...).fit(cov_type="kernel")` is in the approved library list.
   - At h = 1, one lag over daily dates is short for shocks that persist through a week. Show 5 lags as a sensitivity (the two-way-by-week SE partly covers this).
   - Appendix B's "SE checks against statsmodels" covers the one-way and two-way SEs only.
7. **Break-even level.** The LPM uses log(1.075) at every horizon. The standing facts (constitution 11) give 7.3% for an immediate sale and 7.5% at 1 week. The primer's "after the 6.8% seller fee, a resale must rise about 7.5%" mixes the two: the fee alone gives 7.3%.
8. **False alarms.** "At most about 2 of those 17 should be false alarms": BH bounds the *expected* share, so write "on average, at most about 1.7".
9. **Discussion item 4 is internally inconsistent.** For followers, the same-window change matters and the lagged level doesn't (dS03 passes, S03 fails), read as "priced in without much delay". For Spotify it is the reverse: lagged S02 predicts, and same-window dS02 isn't robust. Address both patterns.
10. **Abstract.** "20 pre-registered signals" is 20 tested measures: 15 registered signals, S04's two measures and the driver versions. Say "20 pre-registered tests of 15 signals".
11. **S20 at 2 weeks.** It uses sales dated on day t (section 9 item 6). A window of (t-8, t-1] is a one-line robustness for the only horizon where S20 passes.
12. **Event dates.** `event_frame` uses the snapshot's `event_date`. For a rescheduled show, days to show at earlier origins uses a date that wasn't known then. Count how many priced events changed date, or state it as a limitation (status history exists only from 2026-11-12).
13. **"Can't tell" labels.** S15 on K (+5.7, 13 artists) and S14 on K (+58.9, 19 artists) are quoted without the label that the coverage rule assigns them in `test_table.csv`.
14. **Header.** "Rerun: ... (about 3 minutes)": add `-W ignore` as in the task instructions, or note the warnings. My run took about 3 to 4 minutes.

## Questions for the authors
1. Is the Vivid daily median for day t taken at a fixed time of day, and is it the same in backfilled and live rows? This bears on the same-day overlaps and on major 8.
2. Do backfilled medians and cheapest asks come from the same listing set as live ones, or are they reconstructed? If they are reconstructed, S19 (a ratio of two order statistics) is the signal most exposed to the difference.
3. Do the sales data have reserved sections on the floor, so that GA and reserved can be compared at the same location (major 2)?
4. Why is dS06 a prior-run signal and dS02 not (minor 3)?
5. Will the authors commit, before G3, to the rule by which a robustness failure leads to a "drop" recommendation, so that dS02, dS03 and S02 at 2 weeks are judged alike?
6. Plan step 2's check ("`explore.py` rerun gives a byte-identical `explore_facts.json`") is asserted in D-037 item 4. I didn't rerun `explore.py`, to keep my run read-only. Can the hash be recorded in D-037?

## References
All twelve references exist and the bibliographic details match as far as I can verify:
- Benjamini and Hochberg 1995, *JRSS B* 57(1);
- Cameron, Gelbach and Miller 2011, *JBES* 29(2);
- Courty 2003, *JEP* 17(2);
- Driscoll and Kraay 1998, *REStat* 80(4);
- Grossman and Miller 1988, *JF* 43(3);
- Harvey, Liu and Zhu 2016, *RFS* 29(1);
- Jegadeesh 1990, *JF* 45(3);
- Lehmann 1990, *QJE* 105(1);
- Leslie and Sorensen 2014, *REStud* 81(1);
- Petersen 2009, *RFS* 22(1);
- Rosen 1974, *JPE* 82(1);
- Sweeting 2012, *JPE* 120(6).

The text characterizes them fairly. I couldn't check page ranges against the journals in this session, so they are from memory, not verified.

## Factual errors (sentence, wrong value, correct value)
| Location | Sentence | Wrong | Correct |
|---|---|---|---|
| Memo item 5 | "GA tickets sell about 43% above the day's typical sale" | 43% | about 54% (43.4 log points, exp(0.434) = 1.54) |
| Section 6, Break-even | "Only 3.9% of 1-day changes, 12.3% of 1-week changes and 18.2% of 2-week changes clear the 7.5% break-even" | 3.9%, 12.3%, 18.2% (S02's rows) | 3.5%, 10.7%, 14.8% (all rows) |
| Section 10 | "Five signals pass the pre-registered bar, plus one at 2 weeks only" | five | seven (S19, S18, S02, dS06, dS03, dS02, S14), plus S20 at 2 weeks only |
| Memo heading | "One signal is solid, four more pass with caveats" | four more | six more pass the rule (S18, S02, dS06, dS03, dS02, S14), plus S20 at 2 weeks |
| Section 6, note to Table 4 | "log points × 100, a close approximation to percent at this size" | close at 43 log points | 43.4 log points = 54%, not close |
| Table 4 header | "Premium" shown as "+43.4%", "+7.2%" | percent | log points (+54% and +7.4% as ratios) |
| Section 3 / limitations item 2 (omission) | "About 83% of the 1-day rows come from backfilled ... collection" | 1-day share only | also 90% at 1 week and 100% at 2 weeks |
| TRIALS.md / Appendix A | "Superseded: identical statistics, except that S15 wrongly kept 'ok' status" | identical | BH-adjusted p necessarily differ (family of 56); S15 would be an 18th discovery |
