# Referee report: Research report (papers/report/report.md), version 1.0 draft

**Referee:** independent referee agent (did not write or edit the report, its sources or its build scripts) · **Date:** 2026-12-05 · **Gate:** publication of the consolidated report (D-052); no stage gate

## Recommendation

**Minor revision.** The consolidation is faithful where it copies: every table pulled by placeholder matches its working paper byte for byte (the rebuild leaves `report.md` unchanged), and nearly every number in the fresh prose matches `qc_facts.json`, `explore_facts.json`, `tests_facts.json`, `segmentation_facts.json` and `features_facts.json`. The structure meets the PI's request (D-052). The problems are in the prose written fresh for this document. The front abstract, the team summary, Section 3.E and Section 5 drop several caveats that the refereed papers carried. One sentence in the Section 3 abstract is factually wrong ("no signal reverses within subgroups"). Some cross-references still point at the old working-paper numbering. Table 3.9 does not render. None of this changes a result, and all of it can be fixed in the sources in an hour.

## Summary of the work

The report merges WP-1 v0.6, WP-2 v0.5 and WP-3 Part A v0.2 into one document organised by stage. It opens with an abstract and a team summary, then gives Stages 0 to 4 one section each, with a section abstract and lettered subsections, followed by a conclusion and appendices (glossary, pictures of the data tables, table inventory, signal register, decisions and trials, review history, reproducibility). The substantive claims are unchanged from the working papers. The cheapest-to-median gap (S19) is the one robust forecast signal. Spotify growth (S02), short-term reversal (S18) and same-week listing growth (dS06) pass provisionally. Most attention, calendar and venue signals fail. Stage 4 produces 8 default features after the truncation test caught a look-ahead in S20, which was then rejected. New material: a descriptive data-sources section (1.A), a Stage 3 effects figure and 13 table pictures.

## Checklist (pass / fail / not applicable, each with evidence)

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | No look-ahead: point-in-time and embargo tests pass and cover the features used | pass (as reported) | 4.C matches WP-3 A4 and `features_facts.json` (38,297 / 70,791 / 85,242 rows; fetch lags 19 and 31 days; 735 of 942). The "observation dates only" qualification (D-051) is carried into 1.E, 1.K and 4.F. No new estimate in this document |
| 2 | Same-rows scoring for every comparison | n/a | No new comparison; Stage 5 onward |
| 3 | Right sample | pass | 0.D and 3.A state X+K for pre-registered signals, K for data-found S26, time-only confirmation for prior-run signals; holdout untouched |
| 4 | Every trial logged; multiple-testing adjustment uses the full count | pass | Appendix E trials table matches `research/TRIALS.md` row for row; BH over 55 tests; 16 significant (recounted from Tables 3.1 to 3.4: 9 forecast + 6 driver + S14) |
| 5 | Standard errors suit the dependence | pass | 3.A: largest of artist, two-way and Driscoll-Kraay. One simplification: the knife-edge df is stated as "weeks holding 90% of rows"; WP-2 uses min(weeks, artists) − 1 (minor 11) |
| 6 | Claims match the numbers | **fail (partly)** | Section 3 abstract "no signal reverses within subgroups" contradicts Table 3.9 (major 2). Front abstract, team summary and Section 5 drop the weak-evidence caveats on the cheapest-ask half of S19 and on S18 (major 1) |
| 7 | Every coefficient has a correct plain-English reading, with base and units | pass | 3.B "In plain English" matches WP-2; "points" defined in How to read and glossary |
| 8 | Track labelled; no driver result presented as tradable | pass | dS06 and dS03 always labelled drivers; team summary point 4 says "comes too late to act on" |
| 9 | Materiality reported next to significance | pass | 0.E, 3.A; Tables 3.1 to 3.5 carry effect sizes |
| 10 | The rerun command reproduces the reported numbers | pass | Ran `.venv\Scripts\python scripts\build_report.py`: 1,427 lines, `git status`/`git diff` empty. All 17 image links resolve. The build's dash guard passes; no U+2013/U+2014 in `papers/report/`. Stage scripts not rerun (each was rerun byte-identically by its own referee); report numbers checked against the facts files instead |
| 11 | Asks vs trades and the price basis stated | pass | 0.B, 1.C "Price basis", 2.D, 3.G item 3 |
| 12 | Limitations honest and complete | pass, with gaps | 1.K, 2.H, 3.G, 4.F carry the papers' limits. The gaps are in the summaries (major 1) |

**Faithfulness checks run (all agree unless listed in the comments):** front abstract and team summary (2,028 shows, 256 artists, 90.48% of rows from September 2026, −11.5%, 0.67, +8.5%, 55 tests, 16 significant, −2.06 / +1.22, 6.8% / 7.3% / 7.5%); Section 1 against `qc_facts.json` (snapshot time, 3,170,433 rows, which also equals the sum of Appendix C; 83,328 / 15,475; 529; 18 to 335 and 1,393 to 1,459; 3,081, 55%, 0.04 / 0.19; whole-dollar 80% / 55%; 16%; zero-change table; 1,179 of 96,739; 3.5%; spans 5 / 59 / 73 / 399; 87 days; 334; 137 of 163 vs 0 of 198; feasibility table; section and AQ counts; sales fields and timing; signal coverage; tiers 1,114 / 620 / 213 / 81; 583 of 819; 330; duplicates; split 104+28 / 101+23 and 1,145 / 883); 1.A against `docs/context/Data Platform and Endpoints.md` (10 sources, 300,000 Ticker units per 30 days, 60-day series window, Soundcharts 10,000 a month and 3 or 7 days per artist, Trends 0 to 100 and paused 2026-11-18, pre-show archive about 2 days out, no currency conversion); Section 2 against `explore_facts.json` (1,138 shows, 7 add-ons, 50,435 / 6,494 / 5,002 pairs, 401 of 424, tier day-0 values, 12% to 35%, 1,582 / 224, 0.666 / 1.408, 0.64 to 0.68, 12 of 48 vs 3.4, S07-S20 −0.59, corrected S20 ICs); Section 3 against WP-2 v0.5 and its facts (244 / 1,952, 74.7% floor or pit, 83 / 90 / 100%, 69 shows, genre counts summing to 244, 113 without listeners, 2 of 24 heterogeneity p below 0.05); Section 4 against `features_facts.json` (32 = 27 + 5, default set, ρ 0.842, VIF table, 7.29, 4,376 of 11,836, 128 of 223, diagnostics table); Appendix F verdicts against the seven referee reports; Python 3.10.6 in `.venv`.

**Table pictures (Appendix B).** Viewed all 13. No personal data, no free-text notes, no seller or listing identifiers, no URLs, and no own-listing flag appear. I also checked that the five `aq_listings` rows shown for event 9877 all have `my_listing = False`. The ids in `id_mapping` (Ticketmaster, Ticker, Soundcharts, Wikipedia) are public catalogue ids, not seller or listing ids. Cosmetic issues are in minor 12.

## Major comments

1. **The fresh summaries drop caveats that the refereed papers kept.** That runs against the corrections the report is meant to carry.
   - **Cheapest-ask half of S19.** The front abstract ("The robust result: ... while the cheapest ask rises by about 1"), the Section 3 abstract and team-summary point 1 present the cheapest-ask rise as part of the robust result. Team summary adds "Point 1 holds in every check we ran". Section 5 tells a buyer to read it as "the entry price tends to rise". WP-2 v0.5 (memo and 7) is explicit that this half is weaker: t of 2 to 3 against 6 to 7 on the median side, an unadjusted robustness result outside the BH family, and 2-week p of 0.079 on common rows measured a day earlier (Table 3.8). WP-2's team summary also flagged it: "(This finding is weaker than the median result.)". The S19 median effect also loses significance in the live-only check (p 0.165, thin), even though its size is unchanged. **Fix:** keep "robust" for the median side. Say the cheapest-ask rise is "weaker, outside the corrected family (t 2 to 3)" wherever it is stated, and change "holds in every check we ran" to "the median result holds in every check; the cheapest-ask result is weaker".
   - **S18 (reversal).** The front abstract lists "recent price rises partly reverse" with no flag. Team-summary point 3 says "Shows whose price just jumped tend to give some of it back", which reads as an exploitable pattern. WP-2 and Section 3.C say it is knife-edge (adjusted p 0.146), absent on the cheapest ask at 1 and 2 weeks, insignificant at 1 week once the target starts at t+1 (−0.37, t −1.4), and best read as a composition effect in the median, "more than ... a reversal a buyer could use". WP-2's own team summary said "borderline". **Fix:** add "borderline, and probably a quirk of the median rather than a tradable reversal" to both places.
   - **Seats (team-summary point 5).** "front rows and floor standing sell for more than the rest of their show". (a) The 8.5% front-row premium is relative to the same section on the same day, not the rest of the show; against the event-day across sections it is +3.4% (2.F). (b) S15 was "can't tell" at G3 (27 artists, under 30). (c) GA's mechanism was left open by the PI (D-043), and floor GA against reserved floor seats is −2.5 (can't tell). **Fix:** "GA tickets (mostly floor standing) sell well above reserved seats at the same show; front rows sell above the rest of their section, but on too few artists to pass the formal test."
   - **Mechanism stated as fact (3.E item 1, Section 5 item 3).** "As the show nears, those are cut or withdrawn ... This is the clearest mechanism in the data" and "The clearest mechanism is how sellers adjust an over-stretched ask distribution". WP-2 section 8 called this "the likely mechanism". Nothing in the data observes listings being cut or withdrawn; that needs the AQ listing-change history, still days old. A mean-reverting transient at either end of the distribution would produce the same "closes from both ends" pattern, and 3.C already says part of the headline is shared short-lived noise. **Fix:** "The likely reading is ... (not yet observed at listing level; testable with AQ listing changes)", and "the clearest pattern", not "mechanism", in Section 5.

2. **Factual error in the Section 3 abstract.** "Segmentation: by genre and by artist size, no Simpson's paradox: no signal reverses within subgroups." Table 3.9 shows several opposite-sign subgroup estimates. S18 is +0.12 and +0.17 in Country. S02 is −0.05 in Other at 7 days. dS03 is −0.24 in Other and −0.03 for small artists. The rejected S20 is −3.01 in Country and −1.33 for medium artists. WP-2's Simpson flag is defined as "the genre-effects estimate reverses the pooled sign, or groups holding most rows have the opposite sign", and WP-2 says "dS03 ... negative in 'Other'". **Fix:** "no Simpson's paradox: adding genre effects leaves every estimate's sign and size essentially unchanged, and no flag is raised; a few small groups show insignificant opposite-sign estimates."

3. **Leftovers from the working papers that a new reader can't resolve.**
   - **Table in 1.I.** The "Evidence" column cites "Section 4.1", "Section 4.4" and "Section 4.2". Those are WP-1 Part A section numbers; in this report Section 4 is Features. They should read 1.D, 1.F and 1.E. The table comes in by placeholder, so either fix it at the source or retype it in `02_section1.md`.
   - **Appendix D (copied register).** It cites "brief 3.4", "brief 9.5.1", "Model A0", "prior-run D-012" and "rev. D-027". None is explained in the report.
   - **Undefined references.**
     - "constitution 11" (1.C) and "constitution, section 4" (0.D) refer to a document the report never introduces.
     - Q-numbers (Q-003, Q-004, Q-007 to Q-009, Q-011, Q-012) are used throughout, but How to read never says they are open questions in `QUESTIONS_FOR_LOICK.md`.
     - "D-007" in 1.G is the earlier run's decision log, but How to read says D-numbers refer to `DECISIONS.md`, which starts at D-018.
   - **Old WP naming.** Appendix E lists D-051 as "(WP-3 Part A)".
   - **Fix:** correct the three section references. Add one line to How to read: "Q-numbers are open questions to the PI; D-numbers below D-018 and 'the brief' refer to the earlier run's documents in `docs/context/`; 'the constitution' is the unit's rulebook, `CONSTITUTION.md`." Gloss or drop "Model A0".

4. **Table 3.9 does not render.** Its header row has 15 cells and its delimiter row 14 (`report.md` line 896). GitHub-flavoured Markdown then shows it as raw text. The defect is inherited from WP-2 Table 9. **Fix:** add one `---|` to the delimiter in WP-2 (or in the source), and add a header/delimiter column-count assert to `build_report.py` next to the dash guard.

## Minor comments

1. **First-sale date for Vivid Seats is inconsistent.** It is 2026-10-08 in 1.A and the Figure B7 picture title, but 2026-10-09 in the 1.C table, Appendix C and Appendix D. Both are right in different clocks: the first Vivid sale is at 2026-10-09 01:24 UTC, which is 2026-10-08 21:24 Toronto (checked in the snapshot). Appendix B says its timestamps are UTC. Pick one clock and say which.
2. **"a single fetch on 2026-11-17 (the backfill) produced most of the history"** (1.A), and "backfilled on 2026-11-17" (Section 1 abstract). In the snapshot, 62.8% of Vivid series rows dated before 2026-11-17 carry a 2026-11-17 `fetched_at`. The rest were fetched or re-fetched between 11-18 and 11-29. "Most" is true, but "single fetch" conflicts with 1.E and 4.C ("on or after 2026-11-17") and with the rewrite caveat. Use "fetched on or after 2026-11-17, mostly that day".
3. **1.A says "Five of them feed this research".** The fifth heading groups three services (Wikimedia, Wikidata, DataForSEO), so it is five groups covering six or seven services. Also, the platform document does not list how AQ marketplace listings are collected (its Automatiq endpoints are the owner's own orders). A sentence on the AQ listings route would help, or a "(collection route: to confirm)".
4. **1.F AQ changes.** "257,068 of them: 162,914 price changes, 68 quantity changes, 48,581 removals, 45,366 new listings and 184 returns" sums to 257,113. WP-1's wording is right: 162,937 "changed" rows (162,914 with a price change, 68 with a quantity change), plus removed, new and back.
5. **3.C cheapest-ask range.** "about +1.0 to +1.1 after the same shared-price checks". The three D-040 checks give +1.16, +0.97 and +1.07 at one week, so "+1.0 to +1.2", or name the two checks as WP-2 does.
6. **2.E fragile-effects list.** "(S06, S26, S20)" drops "S18 measured a day earlier", which WP-1 included (IC −0.062 against effect +0.04 in the table above it).
7. **"the biggest single effect is about 2% a week"** (team summary, Section 5). dS06 is −2.8 at one week but is a driver. Say "the largest forecasting effect".
8. **Team-summary point 6 lists "follower counts" among ideas that didn't hold.** The same-week follower change (dS03) passed G3 as a provisional driver. Say "follower growth as a forecast".
9. **Section 5 item 1.** The provisional passes listed leave out dS03 (follower growth, driver, knife-edge).
10. **3.E item 5.** The "big rises less often" findings for US shows and S07 rest on unadjusted break-even models that 3.B itself calls descriptive. Say "(descriptive, unadjusted)".
11. **3.A definitions simplified.**
    - Knife-edge df: WP-2 uses min(weeks holding 90% of rows, artists) − 1.
    - Drop rule: "within artist" should be "the fair check (within artist for show-level signals, one weight per artist for artist-level ones)". That is the check that fired for dS02, and 3.C says so.
12. **Appendix B pictures.**
    - Integer columns print as floats: `performer_id` 1,621.00, `event_id` 9,877.00 in B8, `rank` 116.00, `quantity` 2.00, `listings` 600.00 and `tickets` 1,949.00. Format integers as integers.
    - B1 (`events`) does not include the anchor show 9877, although the appendix intro says the rows follow it. B11 shows other events.
    - D-052 says "pictures of each data table", but 12 of 25 pulled tables are pictured. Some used in the text have no picture: `event_performers`, `aq_listing_daily`, `section_sales_daily`, `ticker_tracked`. Either add them or say the selection is the main tables.
13. **Figure 4 caption.** It says "each pre-registered signal", but the figure also plots the four drivers. Say the intervals are unadjusted 95% intervals.
14. **Table 3.9 labels.** "S19, 1 days" and "dS06, 1 days" should read "1 day" (inherited).
15. **Access and owner details in a document meant for the team.**
    - 1.B names the database role (`research_loick_ro`) and the tunnel; the role name is an access identifier and isn't needed by a reader.
    - The front matter gives the GitHub handle in the repository path.
    - 1.F reports the share of AQ listings that are the owner's own (0.03%), which is the owner's commercial information.

    None is personal data in the sense of the house rule, but I'd drop the role name and the owner's share.
16. **Retyped tables.** `build_report.py` says tables are "never retyped", but 0.C, 1.H, 2.B's surroundings, and Appendices C, E, F and G are typed in the sources. I checked 1.H, C (the rows sum to 3,170,433), E (against `TRIALS.md` and `DECISIONS.md`) and F (against the referee reports), and all are correct. Soften the docstring, or say in Appendix G which tables are retyped.
17. **1.B wording.** "Grants are column by column, so the owner's private tables and columns are not readable" sits next to the statement that three owner-related flags were pulled. Say "most of the owner's private ...".
18. **0.B median ask.** The definition drops WP-1's open point that it is unknown whether Ticker's median counts each listing once or each ticket once (Q-007). That matters for the composition-effect reading used throughout.
19. **1.E "a median of 19 days after the date it describes".** This median is over all daily-series rows (all marketplaces), not only the backfilled ones. It is 31 days for the Vivid rows used.

## Questions for the authors

1. Should the cheapest-ask target be added to the pre-registered family for Stage 6? Section 5 already gives buyers advice based on it.
2. Is the report meant to be shared beyond the PI? If so, settle minor 15 before it goes out.
