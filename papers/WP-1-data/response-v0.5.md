# Response to referee report v0.5 (WP-1, Part B)

The changes are in WP-1 v0.6, `explore.py` and D-036.

## Major comments
1. **S18 misread.** Accepted. Within-artist ICs are now computed for every signal, and the paper reads show-level signals within artist and artist-level signals at artist level. S18 within artist: −0.139 (t −4.3) at 1 week, and −0.114 (t −3.1) measured a day earlier. Memo 2 now ranks S18 next to S19 and marks the correction.
2. **S19 robustness overstated.** Accepted. The memo and B5 now say that, measured a day earlier, S19 holds within artist at every horizon (t −2.9, −2.5, −3.0) but vanishes at 1 day when all shows are pooled, and weakens at 1 week. B5 notes that the day-earlier check is only partial protection, given the share of no-change days.
3. **Effect size not robust.** Accepted. A winsorized effect (1st and 99th percentiles of the z-score and the change) is reported, and D-036 logs that G3 uses it, only where its sign agrees with the IC. With winsorizing, S06 goes from 0.47 to 0.25 and S26 from 0.74 to 0.22. Remaining sign disagreements are listed in B5.

## Factual errors
All corrected:
- 60 to 90 days: 3.9% to 6.3%, peaking at 76 days;
- 45 days +1.5%, with the flat stretch from 43 days;
- the mean reversion sentence;
- the S19 day-earlier sentence;
- Appendix A now lists D-033 to D-036.

## Minor comments
- **S04:** it enters Stage 3 with both registered measures, both in the BH family (D-036 item 3), which removes the post-hoc choice.
- **S18 and S19 variants:** robustness only, outside the family.
- **S14 and S15:** their Stage 3 tests are stated in the register.
- **Seat medians:** explained ("0 partly by construction"). Event-bootstrap 95% intervals are added: front rows +3.9% to +13.8%.
- **Day-29 share:** now excludes events whose reference is that day (12% to 35%).
- **Sample check:** it now compares artists against the split file, so it can fail.
- **dS06 vs cheapest ask:** now uses the lifecycle-adjusted change (−0.13, −0.17, −0.19).
- **Primer:** now defines points, a typical difference, driver, within artist and NW. The "0.05 is meaningful" rule of thumb is attributed to Quant Enthusiasts (2026), a secondary source.
- **B8:** now covers the in-sample lifecycle means and the backfilled and archived rows. "A few dozen artists" is replaced by the construction rules.
- **S02 at 2 weeks:** the memo now says it's smaller at artist level (0.077 vs 0.109).
- **Figure label overlaps:** cosmetic, left as is.
- **Signal-window tests:** still open, disclosed in B8.
