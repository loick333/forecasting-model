# Response to referee report v0.1 (WP-2)

The changes are in WP-2 v0.2, `hypothesis_tests.py`, `src/inference.py`, `tests/` and D-038 (revision plan and drop rule, committed in `aee6720` before the revised results) and D-039. Headline estimates and verdicts are unchanged; the new checks are robustness, outside the BH family.

## Major comments
1. **dS06 cheapest-ask reading backwards.** Accepted. The sentence is removed. Section 7 now says the cheapest ask is the price most exposed to a mechanical channel, so the check can't separate supply from mechanics. The optional post-hoc checks weren't run; the remedy stays AQ's listing-level changes (D-034 item 4).
2. **S14 mechanism.** Accepted. The paper now says the data can't separate location from the registered mechanism. Floor GA against reserved floor seats was run (question 3): −2.5 log points (t −0.5), on 13 artists, so "can't tell". It is reported next to the non-floor check, with its uncertainty.
3. **Pass count.** Accepted. The memo and section 10 give the mechanical list first (seven pass, plus S20 at 2 weeks), then the recommendations separately.
4. **Break-even models.** Accepted. Table 5 reports all 55. The S02 sentence is withdrawn. The text now names S07, S13_us and S20, and S23 against its expected sign, and says the probability depends on dispersion as well as the mean.
5. **df assumption.** Accepted. Each family test now also reports a BH-adjusted p with df = (weeks holding 90% of rows) − 1 (Table 6). S18 (0.137 at 1 and 2 weeks), dS03 (0.151) and dS02 at 2 weeks (0.113) are flagged knife-edge. S19, S02, S20 and dS06 survive. A wild cluster bootstrap was not run; the knife-edge flag is the chosen disclosure.
6. **Buying advice on the median ask.** Accepted, and it mattered. Against the cheapest ask, S19 has the opposite sign (+1.22 at 1 week, t 2.6), S18 has no effect at 1 or 2 weeks, S02 keeps its sign (+0.54, +1.12) and so does S20 at 2 weeks (+1.50). The v0.1 buying bullets are replaced, and the memo marks the correction. Which price the business should forecast is now Q-011.
7. **Backfill and month control.** Accepted.
   - The backfill shares are given at every horizon: 83%, 90% and 100%.
   - Origin-date fixed effects leave every passing signal essentially unchanged (Table 8).
   - Live-only estimates exist at 1 day, on two weeks of data, so they're labelled "thin". S19 has the same size live (−0.50 vs −0.51).
8. **S19 and the shared price.** Accepted.
   - **Common rows:** −2.00, and −1.61 a day earlier.
   - **With S18 as a control:** −1.26.
   - **Target from t + 1:** −1.36.
   - **Reading:** the paper now says part of the headline is shared short-lived noise, around a robust core of about −1.3 to −1.6 points (t −6.5 or beyond).

## Factual errors
All corrected:
- 43.4 log points is now given as a 54% ratio;
- break-even shares are on all rows (3.5%, 10.7%, 14.8%);
- the pass count;
- the memo heading;
- the log-points sentence;
- Table 4 units;
- backfill shares at every horizon;
- the TRIALS wording (BH-adjusted p differ with a family of 56; the outputs were overwritten). The current run is renumbered E-482 to E-802.

## Minor comments
1. **Break-even shares:** fixed.
2. **Log points:** fixed.
3. **Prior-run labels:** the rule is stated (D-038 item 4). dS02, dS03 and dS04 now carry the label. K is no longer called "unseen" for prior-run signals.
4. **dS02:**
   - the X-only estimate is now shown (+0.55, t 3.2, vs K +0.04), which supports the sentence;
   - the untrimmed result is mentioned;
   - the drop rule is stated and applied to every passing signal (Table 6). Only dS02 triggers it.
5. **TRIALS:** separate IDs, the overwrite stated, and the BH wording corrected.
6. **Tests and DK lags:**
   - a Driscoll-Kraay reference test against linearmodels is added;
   - DK with 5 lags at 1 day is reported, and changes nothing;
   - Appendix B is corrected.
7. **Break-even level:** the primer gives 7.3% (immediate) and 7.5% (one week), and a limitation notes that 7.5% is used throughout.
8. **False alarms:** reworded to "on average, at most about 1.7".
9. **Discussion item 4:** rewritten to address both patterns, without reading a mechanism into the difference.
10. **Abstract:** "20 pre-registered tests of 15 signals".
11. **S20 window:** with sales in (t − 8, t − 1], +0.94 (t 2.6) at 2 weeks.
12. **Event dates:** 69 priced events in the sample had a rescheduled or postponed status; stated as a limitation.
13. **"Can't tell" labels:** added for S14 and S15 on K (Table 4).
14. **Header:** `-W ignore` added, and the run time is about 4 minutes.

## Questions
1. **Time of day of the daily median:** unknown (Q-007, WP-1). The same caveat applies to backfilled and live rows.
2. **Backfilled vs live medians:** not known whether backfilled medians are reconstructed. S19 has the same size on live rows (−0.50 vs −0.51), but on two weeks only. Added to Q-007's follow-up for the owner.
3. **Reserved floor seats:** yes (1,139 sales in floor sections without a GA label). See major 2.
4. **dS06 vs dS02:** fixed by the stated rule (minor 3).
5. **Drop rule:** committed in D-038 before the revised results and applied to all passing signals.
6. **Stage 2 hash:** `explore_facts.json` SHA-256 `1d953ccbd739f52b842807e009cdad38782d2d19a2214b960248f4a4910b7a7d`, identical to the copy saved before the code moves (Appendix B).
