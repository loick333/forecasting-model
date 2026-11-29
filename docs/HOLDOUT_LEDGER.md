# Holdout ledger

Every holdout window is registered here **before** it is used. A window that has been looked at is burned and can never again be called out of sample (constitution 4.3).

| ID | Window (forecast origins) | Status | Opened on | Opened by / for | Notes |
|---|---|---|---|---|---|
| HO-000 | 1 week: origins from 2026-08-31; 1 month: origins from 2026-08-10; both up to the 2026-11-22 snapshot | **Burned** | 2026-11-22 | Company agent, brief v6 run | Used for the prior run's headline results (`docs/context/prior-run-2026-11-22/03_models/RESULTS_FULL_HISTORY.md`). |
| HO-001 | Forecast origins after 2026-11-29 (cutoff C, snapshot 2026-11-29; D-026) | Locked | | | The clean holdout going forward. Opening it needs Loick's go-ahead. Development uses origins up to and including 2026-11-29. |
