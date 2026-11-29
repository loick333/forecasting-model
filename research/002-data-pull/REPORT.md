# REPORT: 002-data-pull (Stage 1)

**The full write-up is `papers/WP-1-data/paper.md` (v0.3, revised after referee reports v0.1 and v0.2), starting with the memo to the PI.** This report only records the gate.

## The answer
The snapshot of 2026-11-29 is complete, consistent and free of personal data. The daily Vivid price splices two sources that measure the median differently (D-027). The panel is wide (2,028 priced events, 256 artists) but short: about three months of dense history. Both horizons are estimable on the literal rule but effectively thin. The X/K split is drawn (draws 1 and 2) and committed.

## Gate G1 (unattended): passed
| Check | Result |
|---|---|
| Every table pulled with a manifest (rows checked against the server, SHA-256 recorded) | Pass: 25 tables, `docs/snapshots/2026-11-29.md` |
| SQL committed, explicit columns, `SELECT` only | Pass: `sql/` (notes redacted on the server) |
| Every register signal marked available, partial or unavailable | Pass: 7 / 13 / 4, plus 3 proposed (`research/SIGNAL_REGISTER.md`) |
| Split committed before any analysis code | Pass: draw 1 in commit `02bddfc`, draw 2 in commit `02a25d7`, both before any Stage 2 code |
| Snapshot re-verified against its manifest | Pass: `scripts/verify_snapshot.py`, 25 of 25 files |

## Decisions requiring review
- D-026 (handling rules, cutoff C, tables not pulled).
- D-027 (the two-source panel, feasibility readings, corrections). Review required.
- D-028 (same-source feasibility; the 1-month forecast track is exploratory only). Review required.

## Limits and doubts
- The two price sources measure the median differently. Results must be reported by source.
- The new tables are four days old.

## Next steps
G0 sign-off, then Stage 2 on X (`research/003-signal-identification`).
