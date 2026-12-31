# Holdout ledger

Every holdout window is registered here **before** it is used. A window that has been looked at is burned and can never again be called out of sample (constitution 4.3).

| ID | Window (forecast origins) | Status | Opened on | Opened by / for | Notes |
|---|---|---|---|---|---|
| HO-000 | 1 week: origins from 2026-08-31; 1 month: origins from 2026-08-10; both up to the 2026-11-22 snapshot | **Burned** | 2026-11-22 | Company agent, brief v6 run | Used for the prior run's headline results (`docs/context/prior-run-2026-11-22/03_models/RESULTS_FULL_HISTORY.md`). |
| HO-001 | Forecast origins after 2026-11-29 (cutoff C, snapshot 2026-11-29; D-026) | Locked | | | The clean holdout going forward. Opening it needs Loick's go-ahead. Development uses origins up to and including 2026-11-29. |
| HO-001 (update 2026-12-05) | Same window | **Watched** (paper-book P&L shown live, D-064) | 2026-12-05 | Loick, relayed by the UI session, to confirm directly | Loick chose to show the paper book's marks and P&L, knowing that this looks at HO-001. The window can still judge **frozen-v1, rule-v1 and paper-v2 exactly as frozen on 2026-12-05**: nothing is refitted on it. Any change to a model, a rule or the paper book made after seeing its P&L is logged here and restarts the forward-test clock from the change date. The G6 verdict on HO-001 stays as registered. |
| HO-001 (update 2026-12-21) | Origins 2026-11-30 to 2026-12-13 | **Watched: early read** (009, E-1210 to E-1215) | 2026-12-21 | Loick (asked for early results) | Descriptive only. frozen-v1, rule-v1 and paper-v2 unchanged; no G6 verdict drawn. Any change made after this read is logged here and restarts the forward-test clock. |
| HO-001 (update 2026-12-21, 010) | Origins 2026-12-07 and 2026-12-14, marked at 2026-12-21 | **Watched: paper portfolio read** (010, E-1216 to E-1218) | 2026-12-21 | Loick (asked where the portfolio would be) | Descriptive only. frozen-v1, rule-v1 and paper-v2 unchanged; no G6 verdict drawn. |
| HO-001 (update 2026-12-30, 011) | Entry days 2026-11-27 to 2026-12-19, sales to 2026-12-26 | **Watched: section filter read** (011, E-1219 to E-1222) | 2026-12-30 | Loick (asked to test filter + forecast on longer holds) | Descriptive only. frozen-v1, rule-v1 and paper-v2 unchanged; no G6 verdict drawn. |
