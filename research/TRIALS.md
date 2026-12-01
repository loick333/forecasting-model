# Trials ledger

Every specification, feature variant and hypothesis test run under the programme, **including the ones that failed** (`RESEARCH_PROGRAMME.md`, section 5). The count of trials is what multiple-testing corrections and the deflated performance of the economic test are based on. Append only.

| Trial | Date | Item | Stage | Signal / model | Specification | Sample (X / K / X+K / HO) | Track | Result (stat, p) | Kept? |
|---|---|---|---|---|---|---|---|---|---|
| E-001 to E-063 | 2026-11-30 | 003-signal-identification | 2 | 16 forecast signals, 4 driver signals, venue tier | Weekly rank correlation (IC) with the lifecycle-adjusted change, and the quintile spread, at h = 1, 7 and 14 days. Full list: `research/003-signal-identification/outputs/2026-11-29/exploration_ledger.csv` | X | forecast and driver | see the ledger | exploration only |
| E-064 to E-078 | 2026-11-30 | 003-signal-identification | 2 | S02, S03, S04_1w decay | IC at signal lags 0, 1, 7, 14 and 28 days, h = 7 | X | forecast | `explore_facts.json` key `decay_h7` | exploration only |
| E-079 to E-162 | 2026-12-01 | 003-signal-identification | 2 | Revision after referee v0.4 (D-034): artist-level ICs, effect sizes, Newey-West t at h = 14, S18/S19 one-day-earlier variants, dS06 vs cheapest ask, S04 4-week decay | 72 ledger rows (52 also with a raw-change IC) plus 12 decay statistics. Supersedes E-001 to E-078 as the reported set; the earlier statistics stay counted as trials | X | forecast and driver | `exploration_ledger.csv`, `explore_facts.json` | exploration only |
| E-163 to E-246 | 2026-12-01 | 003-signal-identification | 2 | Revision after referee v0.5 (D-036): within-artist ICs, winsorized effect sizes, dS06 vs adjusted cheapest ask, seat bootstrap intervals | Same 72 ledger rows plus 12 decay statistics, recomputed with the added fields. Earlier sets stay counted | X | forecast and driver | `exploration_ledger.csv`, `explore_facts.json` | exploration only |
