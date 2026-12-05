# Referee report: WP-2 (Stage 3 hypothesis tests), version 0.2

**Referee:** fresh referee subagent (did not write or edit the work; also wrote `referee-v0.1.md`) · **Date:** 2026-12-04 · **Gate:** G3

## Recommendation
**Minor revision.** The revision is thorough and honest.
- **Reproducibility:** I reran `hypothesis_tests.py 2026-11-29` and both outputs came back byte-identical (SHA-256 `c76766ed...ba70d` for `test_table.csv`, `569113fb...699b` for `tests_facts.json`). `pytest -q tests` passes 15 of 15, including the new Driscoll-Kraay test against `linearmodels`.
- **Numbers:** every number in the memo, the abstract and Tables 1 to 8 that I checked matches the outputs, and I checked all of them.
- **Order of commits:** D-038 was committed in `aee6720` (15:48) before the revised outputs in `2d534de` (16:12), and its text hasn't changed since.
- **The new checks:** the knife-edge flags and the drop rule are coded as D-038 commits to them, with two harmless readings of "passing horizon" (minor 1).
- **The v0.1 points:** all eight majors and all fourteen minors are resolved or properly answered (table below).

One new problem needs fixing before the memo goes to Loick, because it drives the buyer advice and is cited as evidence in D-039. The paper's new headline twist, "a wide gap predicts the cheapest ask goes **up**", hasn't been put through the shared-price checks that the paper itself ran on the median (major 1). The S14 recommendation also asks Loick to adopt a reading that section 7 says is open (major 2). Both are small fixes: two more regressions of a kind the script already runs, and some wording.

## Summary of the work
The headline tests, the 55-test family and the mechanical verdicts are unchanged: seven pass (S19, S18, S02, dS06, dS03, dS02, S14), and S20 passes at 2 weeks only. The revision adds the robustness checks committed in D-038, and on them:
- S19 keeps a core of about -1.3 to -1.6 points per SD at 1 week on the median once the shared day-t price is removed, and its sign flips on the cheapest ask (+1.22);
- S18 and dS03 are knife-edge under a stricter df;
- dS02 triggers the pre-committed drop rule;
- S14's mechanism can't be separated from location.

The memo now gives the mechanical list first and the recommendations separately.

## Status of the v0.1 comments
| v0.1 item | Status | Evidence |
|---|---|---|
| Major 1, dS06 cheapest-ask reading | Resolved | The sentence is removed; section 7 now restates D-034 item 4 correctly. The optional discriminating checks weren't run, which is acceptable. |
| Major 2, S14 mechanism | Resolved in section 7; **not in the memo and conclusion** (see new major 2) | Floor GA vs reserved floor: -2.5 (t -0.50), 13 artists, 23 events, 318 sales, "can't tell". |
| Major 3, pass count | Resolved | The memo, section 6, section 10 and `REPORT.md` give the mechanical seven plus S20. |
| Major 4, break-even models | Resolved | Table 5 matches `test_table.csv` cell by cell. The S02 sentence is withdrawn, and the mean-plus-dispersion caveat is stated. |
| Major 5, effective time clusters | Resolved (by disclosure) | Table 6 matches `d038_flags`. A wild bootstrap wasn't run. The flag changes the df but not the SE, which is acceptable as disclosure for G3. |
| Major 6, buying advice | Resolved for the median; **reopened for the cheapest ask** (new major 1) | |
| Major 7, backfill and month control | Resolved | Shares are given at every horizon (83%, 90%, 100%). Origin-date effects change nothing material (Table 8). Live-only is labelled thin. See minor 3 on what "live only" measures. |
| Major 8, S19 shared price | Resolved | Common rows -2.00 vs -1.61; with S18 as a control -1.26; target from t+1 -1.36, all with t of 6.5 or more. The "robust core" wording is fair. |
| Minors 1 to 14 | Resolved | Break-even shares 3.5/10.7/14.8 (`break_even_share_all_rows`); ratios; prior-run rule (verdicts now label dS02, dS03); X-only for dS02 (+0.55, t 3.2); new trial IDs; DK test and 5 lags; 7.3%/7.5%; "on average at most 1.7"; discussion item 4; abstract; S20 window (+0.94, t 2.6); 69 rescheduled or postponed events (facts key matches); "can't tell" labels; header. |
| Question 6, Stage 2 hash | Verified | The working `explore_facts.json` hashes to `1d953ccb...a7d` as stated, and git shows it unchanged since `b81e191`, before the code moves. |

## Checklist (pass / fail / not applicable, each with evidence)
| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | No look-ahead: point-in-time and embargo tests pass and cover the features used | **Pass** | The cutoff asserts are unchanged. `y_next` and `S20_prev` are same-source, and both lie inside the window. S20 with the window shifted a day back holds (+0.94, t 2.6). Event-date look-ahead is disclosed (69 events). |
| 2 | Same-rows scoring for every comparison | **Pass** | S19 vs S19_skip on common rows (85,531 / 11,173 / 8,709). |
| 3 | Right sample: pre-specified on X+K, data-found on K, prior-run only on time-based data; holdout untouched unless G6 | **Pass** | `PRIOR_RUN` now follows D-038 item 4, and the verdicts label dS02, dS03 and dS06. K is no longer called "unseen" for prior-run signals. |
| 4 | Every trial logged in `research/TRIALS.md`; multiple-testing adjustment uses the full count | **Pass** (with a note) | E-482 to E-802 (321 rows). The first run is E-247 to E-481. One unplanned variant and one reused ID range remain (minor 2). |
| 5 | Standard errors suit the dependence (clustered, two-way or Driscoll-Kraay; the most conservative is the headline) | **Pass** | DK matches `linearmodels` (kernel, Bartlett, bandwidth 2, within 5%). Knife-edge df is reported, and BH refuses missing p-values. |
| 6 | Claims match the numbers: every sentence in the summary and abstract is supported by a table | **Partial** | Every number matches. The cheapest-ask claim for S19 is stated more firmly than its checks allow (major 1). The S14 recommendation contradicts section 7 (major 2). |
| 7 | Every coefficient has a correct plain-English reading, with its base and units | **Pass** | Ratios are given for the premia (54%, 7.4%), and points per SD for the rest. |
| 8 | Track labelled (driver vs forecast); no driver result presented as tradable | **Pass** | |
| 9 | Materiality reported next to significance | **Pass** | Table 5 covers all 55 tests. |
| 10 | The rerun command reproduces the reported numbers (the referee ran it) | **Pass** | Byte-identical (hashes above). The run took about 4 minutes. |
| 11 | Asks vs trades and the price basis stated | **Pass** (with major 1) | The median vs cheapest-ask distinction is now explicit, and Q-011 is opened. |
| 12 | Limitations are honest and complete | **Partial** | It is not said that collection mode is the same thing as calendar time (minor 3). |

## Major comments

**1. The cheapest-ask reading of S19 hasn't faced the shared-price checks (memo bottom line and "Correction", team summary, abstract, sections 7 and 8; D-039 "Evidence").**
S19 = log(median_t) - log(cheapest_t), and the new target is log(cheapest_t+h) - log(cheapest_t). The two now share the day-t cheapest ask, with the same sign. A cheapest ask that is low for a short time (one underpriced or stale listing that sells or vanishes within a day) raises S19 and is then followed by a rise in the cheapest ask, with no change in how the gap behaves. This is the same channel the paper found and removed on the median side. There it made up a fifth to over a third of the 1-week effect (-2.00 against -1.61 measured a day earlier; -1.36 with the target starting at t+1; -1.26 with S18 as a control). The cheapest ask is an extreme order statistic, so it is noisier than the median and more exposed to this channel, not less.

The cheapest-ask result is also much weaker than the median result:
- t 2.6 at 1 week and 2.2 at 2 weeks;
- p 0.021 and 0.049 under the paper's own stricter df (`p_w90` for E-673 and E-773);
- one of the many unadjusted robustness trials, outside any family;
- the 1-day result (+0.29, t 4.4) is the horizon most exposed to the shared-price channel.

The paper nonetheless puts it in the abstract ("the gap closes from both ends"), in the memo as a "Correction", and in the team summary as buyer advice ("waiting for a lower entry price is unlikely to pay"). D-039 cites it as evidence.
*Fix:* run the two checks the script already has for the median, on `y_floor`:
- (a) S19_skip (measured a day earlier) against the cheapest-ask change, on common rows;
- (b) the cheapest-ask change measured from t+1.

Both are one-line additions to the loop over `PASSERS` (`ycol="y_floor"` with `S19_skip`; a `y_floor_next` built like `y_next`). Log them as trials and as a departure from D-038, which didn't list them. Until they are in:
- state the cheapest-ask result as "before the shared-price checks";
- soften the buyer bullet to a hypothesis;
- tell Loick that D-039's evidence line depends on it.

If the result survives (a) and (b), the reading stands. If it doesn't, the "Correction" needs re-correcting before G3.

**2. The S14 recommendation goes further than the evidence (memo table and decision 3, section 10 item 6, `REPORT.md`, register).**
Section 7 concludes correctly that "which mechanism drives it is open". The memo and conclusion recommend "Pass as a location premium, not as 'GA trades easily'", and ask Loick to decide on "reading GA as a location premium". The evidence that would favour location over liquidity is the floor GA vs reserved floor comparison, -2.5 (t -0.5) on 13 artists. On its own coverage rule that is "can't tell" (it is also -7.2, t -3.2, on 7 artists in K). Two further problems:
- relabelling a registered hypothesis with a different mechanism after seeing the data is a departure, and it isn't logged;
- a location premium is S15's hypothesis (H12, H13), not S14's (H11).

*Fix:*
- Recommend "S14 passes the registered test; the mechanism is unresolved (location and liquidity can't be separated)".
- Phrase G3 decision 3 as a question, not a reading to adopt.
- If the unit wants a location reading of the GA premium, register it under the data-found standard (D-027).

## Minor comments
1. **Drop rule and knife-edge, as coded vs D-038.** Both match D-038 in substance, with two readings worth one sentence in D-038 or section 5. Neither changes any outcome.
   - The rule is evaluated at every horizon where the headline test passes on its own, including 2 weeks. D-038 says "the passing horizon", and the verdicts only use 1 day and 1 week.
   - A missing robustness estimate counts as a failure (conservative).
   - S14 isn't evaluated (the level track is skipped), and its X-only check wasn't run, although D-038 says "every passing signal". Say so. Its K-only estimate (+58.9) wouldn't trigger the rule.
   - The knife-edge df is min(weeks holding 90%, artists) - 1, not weeks - 1 as written. That is equivalent here.
2. **Trials.**
   - S18 with the target from t+1 (E-693, E-793) isn't among the checks listed in D-038 item 2, which lists it only for S19, and TRIALS doesn't mention it. It is informative and reported, but log it as an addition.
   - TRIALS again records an intermediate run that reused this run's IDs (E-482 to E-802). Give it its own range or say how many trials it adds. The fair count is either 321 more or none (identical statistics), but say which.
3. **"Live only" is a time window, not a collection-mode check.** In the panel, every backfill row is dated 2025-10-27 to 2026-11-17 and every live row 2026-11-18 to 2026-11-29. So the live-only estimate is the last 11 days, and section 9's "full split by collection mode is a Stage 7 check" will stay confounded with calendar time unless later snapshots backfill past 2026-11-18. Say so.
   - Related: origins dated before 2026-11-18 whose targets fall on or after it compare a backfilled price with a live one. Examples are the 1-day origin of 2026-11-17, the 1-week origin of 2026-11-16, and the 2-week origins of 2026-11-09 and 2026-11-16. The "100% backfilled" share for 2-week rows counts the origin's mode only. A dummy for these crossing rows, or their mean change, would show whether there is a measurement break at the switch.
4. **S18, "much of the reversal comes in the first day" (section 7).** Removing day t from the target removes the shared day-t median, not just the first day's move. The 1-day S18 effect is only -0.11, while the gap between -0.66 and -0.37 implies about -0.3 for the first day. So the drop is better read as the shared-price component, which fits the paper's own composition reading in section 8 item 2. Also state that S18 *raises* the cheapest ask at 1 day (+0.14, t 4.4): "no effect on the cheapest ask" holds at 1 and 2 weeks only.
5. **S02 on the cheapest ask at 1 week** is +0.54 (t 2.0, p 0.055; 0.075 under the stricter df). The memo's "pushes both the median and the cheapest ask up" is fair at 2 weeks (+1.12, t 3.0). At 1 week, say "about as much, less precisely".
6. **"More likely to get dearer" (team summary).** The estimate is a mean shift in the cheapest ask, not a probability. Reword it (and see major 1).
7. **Commit order vs run order.** Git shows D-038 committed before the revised *outputs*. It can't show that the intermediate run in minor 2 came after `aee6720`. One line in TRIALS with the run time would close this.
8. **"Two weeks of data" for live rows** is 11 days of origins (2026-11-18 to 2026-11-28) across two calendar weeks. Say "11 days".

## Questions for the authors
1. At the backfill-to-live switch on 2026-11-18, does the median (or the cheapest ask) jump for the same events? This bears on minor 3 and on every target that crosses the date.
2. Can the cheapest ask at day t be a stale listing that can't actually be bought? If so, the buyer reading in major 1 needs the AQ listing data, not just more regressions.
3. Will D-039's "Evidence" line be revised if major 1's checks change the cheapest-ask result?

## Factual errors (sentence, wrong value, correct value)
None found among the numbers: every figure in the memo, abstract, sections 3 to 9 and Tables 1 to 8 matches `tests_facts.json` or `test_table.csv`. These statements are inaccurate as worded:

| Location | Sentence | Wrong | Correct |
|---|---|---|---|
| Section 7, S18 | "No effect on the cheapest ask at 1 or 2 weeks" | read as no effect at all | true at 1 and 2 weeks; at 1 day S18 raises the cheapest ask, +0.14 (t 4.4) |
| Section 3, Table 8, limitations 2 | "two weeks of data" (live collection) | two weeks | 11 days of origins, 2026-11-18 to 2026-11-28 |
| Section 5 / D-038 | knife-edge df "(number of origin weeks holding 90% of the test's rows) - 1" | weeks90 - 1 | min(weeks90, artists) - 1 as coded (same values here) |
