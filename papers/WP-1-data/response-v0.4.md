# Response to referee report v0.4 (WP-1, Part B)

Every point was checked against the data before it was accepted. The changes are in WP-1 v0.5, `explore.py`, `src/targets.py`, the tests and D-034 and D-035. Specifications added after the plan are logged in D-034.

## Major comments
1. **Lifecycle plateau.** Accepted.
   - The explanation is rewritten: between 43 and 19 days (outside day 30), 12% to 37% of events sit exactly at the reference price, with rises and falls balanced around them (D-035).
   - The reference is now the day nearest 30 (day 30 for 401 of 424 events).
   - Event counts per day are shown in B2 and on Figure 1 (171 on show day, 70 at 90 days).
2. **Seat quality.** Accepted.
   - A within-section, same-day comparison was added. Front rows (1 to 5) average +8.5% (110 sales), rows 6 to 10 +4.0%, rows 11 and beyond about 0.
   - We use a stricter grouping than yours (same section **and** same day, at least 3 sales), so the sample is smaller (758 sales). Both point to a material premium, and the memo now says so.
3. **Ask-to-trade.** Accepted. It is now read as mainly selection, the "overstates by a third" wording is replaced (the median ask is about 1.5 times the typical sale), and the cheapest-ask claim is removed.
4. **dS06 remedy.** Accepted. The cheapest-ask test is run, and it's as strong (−0.17 to −0.18), confirming your point. The remedy is now a listing-level split of AQ changes into new, removed and repriced (D-034 item 4).
5. **Artist dependence.** Accepted. Every statistic is now also reported at artist level, plus a Newey-West t at 2 weeks. S02 at 1 week is IC 0.088, artist t 1.88, and the memo no longer calls it clear. S18, S04 and S05 lose their sign at artist level, and the memo says so.
6. **Chance count.** Accepted. The expectation now uses a t-distribution on each statistic's weeks, with the tracks reported separately: forecast 12 of 48 against 3.4, driver 7 of 15 against 1.0.
7. **G2.** Accepted. The single base measures for S04 (4-week), S03 (at least 2 of 4 platforms), S12, S13, S14, S15 and S24 are fixed in D-034 item 8. A "Stage 3 list" with to-test or not-estimable status for each signal is added to the register. Decay now uses S04 4-week. S01 is covered by B2; S12, S24, S11, S21, S25 and S27 are listed as not estimable yet.
8. **Materiality.** Accepted. The effect in points per one-standard-deviation move is now reported:
   - S02: 0.015 at 1 day (below the bar), 0.53 at 1 week, 0.96 at 2 weeks;
   - S19 at 1 week: −1.58.

   The memo no longer cites 1 day for S02.
9. **Factual errors.** All corrected:
   - the 424 / 171 / 70 counts;
   - the day-30 reference;
   - "about 1.5 times" in place of "overstates by a third";
   - the cheapest-ask claim removed;
   - tier range 1.18 points;
   - S26 range;
   - K handling stated exactly;
   - 5 to 19 weeks;
   - the primer's break-even (7.3% immediate, about 7.5% at a week);
   - the dash characters in the skill file replaced with escapes.
10. **Limitations.** B8 is added, and Part A carries a dated note saying its 1-month and "Stage 2 next" mentions are historical.

## Minor comments
1. **Shared origin price.** One-day-earlier variants are added for S18 and S19. S19 keeps most of its pattern; S18's does not at artist level.
2. **Timing, S23 and S20.** Intraday timing, S23's event list and S20's Nov 6 break are stated in B8.
3. A leaky-fixture test is added. Full signal-window tests remain open (B8).
4. **Trials:** the ledger counts 72 rows (52 with raw ICs) plus 12 decay statistics. The superseded first run is noted (D-034 item 11).
5. **Wording and samples:**
   - the volatility wording is now "spread of daily moves" and the bucket is "1 to 3";
   - the B6 sample is described (priced sales, marketplace mix, days to show from availability);
   - B4 counts priced sales only;
   - the primer flags listings vs tickets (Q-007);
   - jargon is defined in the primer.
6. **Figures:**
   - Figure 1 shows n at key days;
   - Figure 2 has a corrected title;
   - Figure 3 shows event-level and artist-level t with a proper minus sign, and the paper notes that signals sit on different rows.
7. **Appendices:** updated with D-029 to D-035, the trials and all commands.
8. **Expected signs** are shown in B5.
9. **Redundancy:** PC1's Spotify followers and YouTube subscribers correlation (0.69) is flagged for checking before S03 is used, and Wikipedia is excluded from the audience PCA.

## Answers to the questions
1. **Series time of day and day zone:** unknown. Asked of the owner (Q-007); the effect is stated in B8.
2. **The first run:** only the S21 correlations changed. No other statistic was seen and then changed.
3. **S04 base measure:** 4-week.
4. **Day 29 vs 30:** not intended. Now fixed: the nearest to 30, preferring 30.
5. **Listings vs tickets:** unknown, asked of the owner (Q-007). It matters for the composition argument, as you say.
