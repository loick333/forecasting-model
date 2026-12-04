## Appendix E. Decisions and trials

**Decisions.** Every choice that departs from the plan, changes a method or needed the principal investigator is logged in `DECISIONS.md` (append-only; corrections are new entries).

| Decision | Date | Subject |
|---|---|---|
| D-018 | 2026-11-28 | Setup |
| D-019 | 2026-11-28 | Setup / context |
| D-020 | 2026-11-28 | Setup / holdout |
| D-021 | 2026-11-28 | Constitution v1.1 |
| D-022 | 2026-11-29 | Research programme v1.0 (constitution v1.3) |
| D-023 | 2026-11-29 | Data access (constitution v1.4) |
| D-024 | 2026-11-29 | Data access via Cloudflare (constitution v1.5) |
| D-025 | 2026-11-29 | Data preview before the sample split (exception, at Loick's request) |
| D-026 | 2026-11-29 | 002-data-pull / Stage 1 handling rules |
| D-027 | 2026-11-29 | 002-data-pull / corrections after referee report v0.1 (supersedes D-026 items 5, 6 and 8) |
| D-028 | 2026-11-29 | 002-data-pull / corrections after referee report v0.2 (refines D-027) |
| D-029 | 2026-11-29 | Horizons (Loick; constitution v1.6) |
| D-030 | 2026-11-29 | Price target confirmed (Loick) |
| D-031 | 2026-11-29 | G0 part a: materiality threshold (Loick) |
| D-032 | 2026-11-29 | Gate G0 passed (Loick) |
| D-033 | 2026-11-30 | 003-signal-identification / Stage 2 choices |
| D-034 | 2026-12-01 | 003-signal-identification / revisions after referee report v0.4 (refines D-033) |
| D-035 | 2026-12-01 | Correction to D-034 item 5 |
| D-036 | 2026-12-01 | 003-signal-identification / revisions after referee report v0.5 |
| D-037 | 2026-12-04 | 004-hypothesis-tests / Stage 3 choices and departures |
| D-038 | 2026-12-04 | 004-hypothesis-tests / revision plan after referee report v0.1 (committed before the revised results) |
| D-039 | 2026-12-04 | Autoregressive terms and the daily ranking (Loick) |
| D-040 | 2026-12-04 | 004-hypothesis-tests / after referee report v0.2 (departures from D-038, logged before running) |
| D-041 | 2026-12-04 | Gate G3, decision 1 of 4: the passing list (Loick), and a segmentation addendum |
| D-042 | 2026-12-04 | Gate G3, decision 2 of 4: dS02 dropped (Loick) |
| D-043 | 2026-12-04 | Gate G3, decision 3 of 4: S14 carried, mechanism open (Loick) |
| D-044 | 2026-12-04 | Gate G3, decision 4 of 4: seat-premium bar, and G3 passed (Loick) |
| D-045 | 2026-12-04 | Segmentation results, and DataIQ assessed |
| D-046 | 2026-12-04 | DataIQ sample pull (Loick's request) |
| D-047 | 2026-12-04 | 005-features / Stage 4 choices (before any result; Loick asked to proceed without decisions from him) |
| D-048 | 2026-12-04 | 005-features / the combine rule fired |
| D-049 | 2026-12-04 | Look-ahead found by the G4 truncation test: S20 coverage and artist-size cutoffs (fix before rerunning) |
| D-050 | 2026-12-04 | S20 rejected at G3 after the look-ahead fix (Loick) |
| D-051 | 2026-12-04 | 005-features / revisions after referee report v0.1 (WP-3 Part A) |

**Trials.** Every statistic computed, including failures and superseded runs, is counted in `research/TRIALS.md` (the basis for multiple-testing corrections):

| Trials | Date | Item | Stage | What |
|---|---|---|---|---|
| E-001 to E-063 | 2026-11-30 | 003-signal-identification | 2 | 16 forecast signals, 4 driver signals, venue tier |
| E-064 to E-078 | 2026-11-30 | 003-signal-identification | 2 | S02, S03, S04_1w decay |
| E-079 to E-162 | 2026-12-01 | 003-signal-identification | 2 | Revision after referee v0.4 (D-034): artist-level ICs, effect sizes, Newey-West t at h = 14, S18/S19 one-day-earlier variants, dS06 vs cheapest ask, S04 4-week decay |
| E-163 to E-246 | 2026-12-01 | 003-signal-identification | 2 | Revision after referee v0.5 (D-036): within-artist ICs, winsorized effect sizes, dS06 vs adjusted cheapest ask, seat bootstrap intervals |
| E-247 to E-481 (first run) | 2026-12-04 | 004-hypothesis-tests | 3 | Same headline specifications as the current run |
| E-482 to E-810 | 2026-12-04 | 004-hypothesis-tests | 3 | 14 forecast signals, 4 driver changes, S14, S15 (pre-specified, X+K); S26 (data-found, K) |
| E-811 to E-942 | 2026-12-04 | 004-hypothesis-tests | 3 (addendum after G3) | S19, S02, S18, S20, dS06, dS03 at their passing horizons |
| (re-estimates) | 2026-12-04 | 002 to 004 | 2, 3 | S20, S20_prev; artist-size groups |
| E-943 to E-1038 | 2026-12-04 | 005-features | 4 | 32 features (27 from passing signals, 5 S20 features kept for the record) (B, N, R, smoothed, lag, autoregressive, shifted, interactions, combined index) of S19, S02, S18, S20, dS06, dS03 |
| E-943 to E-1038 (first run) | 2026-12-04 | 005-features | 4 | Same diagnostics, before the D-049 fix |
