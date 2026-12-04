# Response to referee report v0.2 (WP-2)

The changes are in WP-2 v0.3 and D-040, which was committed in `717885e` before the new checks ran.

## Remaining problems
1. **Shared-price checks for the cheapest-ask reading of S19.** Accepted; both run (trials E-803 to E-810).
   - **S19 measured a day earlier, on common rows**, against the cheapest-ask change: +0.97 (t 2.1) at 1 week, vs +1.16 (t 2.4) for S19 on the same rows.
   - **The cheapest-ask change measured from t + 1:** +1.07 (t 3.1) at 1 week, +1.76 (t 2.2) at 2 weeks.

   The result shrinks by about 15 to 20% and keeps its sign. The paper now says so, calls it weaker than the median result (t 2 to 3 vs 6 to 7), and notes it is an unadjusted robustness result. The memo's correction and the team summary carry the hedge.
2. **S14.** Accepted. The wording is now "passes the registered test; mechanism unresolved" (memo, section 10, register, REPORT). The reading is put to Loick as a question (Q-010 item 3), not adopted.

## Minor comments
- **Unlogged additions:** S18 with the target from t + 1 is logged in D-040 item 2. The intermediate run's reuse of E-482 to E-802 is recorded in D-040 item 3 and in TRIALS. The D-040 checks are appended after every earlier test, so the earlier IDs keep their meaning.
- **"Live only" is "last 11 days":** reworded everywhere. Limitation 2 now says collection mode is confounded with time, and suggests a dummy for changes crossing 2026-11-18 at Stage 7.
- **S18 "first day" reading:** corrected. Most of the drop from t + 1 is the shared day-t price; the 1-day effect is only −0.11.
- **S02 on the cheapest ask at 1 week:** hedged in the memo ("borderline, t 2.0").
- **Team summary wording:** now "on average ... tends to get dearer", with "weaker than the median result".
- **Commit order vs run order:** acknowledged in D-040 item 3.

## Factual errors
- **S18 on the cheapest ask at 1 day:** added (+0.14, t 4.4, it raises it).
- **Live collection:** now "11 days of origins, 2026-11-18 to 2026-11-28".
- **Knife-edge df:** now "min(weeks holding 90% of rows, artists) − 1", in section 5 and D-040 item 5.
