# Response to referee report v1.0 (the consolidated report)

The changes are in `papers/report/src/*.md` and `scripts/build_report.py`; the report is rebuilt from them.

## Major comments
1. **Caveats dropped from the new summaries.** Accepted. The front abstract, the team summary, Section 3's abstract, 3.C, 3.E and Section 5 now carry: the cheapest-ask half of S19 is weaker (t 2 to 3, outside the 55-test family, p 0.079 at 2 weeks on the day-earlier check) and the median result is too thin to tell in the 11-day live check; S18 is knife-edge, absent from the cheapest ask and not significant from t + 1 (−0.37, t −1.4); the 8.5% front-row premium is within the section (about 3% across sections), with S15 "can't tell" and the GA mechanism open; and the "cut or withdrawn" mechanism is "likely", not observed.
2. **Section 3 abstract:** corrected. The claim is now "no Simpson's paradox is flagged: adding genre effects changes no estimate's sign", and it says that some subgroups do show opposite-sign estimates.
3. **Leftover references.** Fixed:
   - the stale "Section 4.x" references inside the copied table (the build script now rewrites them to 1.D, 1.E and 1.F);
   - the register's terms (brief, Model A0, prior-run decisions) are explained under Appendix D;
   - "How to read" now explains the constitution, the brief, Q-numbers, and that D-001 to D-017 belong to the earlier run;
   - D-051's label is corrected.
4. **Table 3.9** did not render (header 15 cells, separator 14). Fixed in WP-2's source table, and `build_report.py` now fails if any copied table has rows with different cell counts.

## Factual errors
All corrected: the Section 3 abstract; the AQ change counts (162,937 repricings or other changes, of which 162,914 price changes and 68 quantity changes, plus the removals, new listings and returns); "+0.97 to +1.16"; "services in five groups"; "a bulk fetch", with the 63% fetched on 2026-11-17 verified; and the Vivid first-sale date (2026-10-09 UTC, 2026-10-08 in Toronto).

## Minor comments
- Table pictures: ids and counts no longer print as floats; the events picture now includes show 9877; **every non-empty table (24 of 24, plus the panel) is now pictured** (Appendix B, B1 to B25).
- The database role name and the owner's own-listing share were removed.
- "Biggest single effect" is now "largest forecasting effect", with the larger same-week driver noted.
- Section 5 now includes dS03; Section 2.E's fragile-effects list includes S18 measured a day earlier; Figure 4's caption says its intervals are unadjusted.

## Also changed, from the principal investigator's questions
- The two price products are stated to be Ticker products, not AQ's (Section 1.A).
- "Sample design" is renamed "how the data is split", with the reason for a split (0.D, 1.J).
- Embargo, busy week and embargo-testable are explained with a worked example, and the 100-forecast and 4-week thresholds are labelled judgment calls (Section 1.E, glossary).
