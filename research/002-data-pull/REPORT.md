# REPORT: 002-data-pull (Stage 1)

**The full write-up is `papers/WP-1-data/paper.md` (v0.1), starting with the memo to the PI.** This report only records the gate.

## The answer
The snapshot of 2026-11-29 is complete, consistent and free of personal data. It is wide (1,499 priced events, 205 artists) but short: about three months of dense history. Both horizons are therefore "thin". The X/K split is drawn and committed.

## Gate G1 (unattended): passed
| Check | Result |
|---|---|
| Every table pulled with a manifest (rows checked against the server, SHA-256 recorded) | Pass: 25 tables, `docs/snapshots/2026-11-29.md` |
| SQL committed, explicit columns, `SELECT` only | Pass: `sql/` (notes redacted on the server) |
| Every register signal marked available, partial or unavailable | Pass: 7 / 12 / 5, plus 3 proposed (`research/SIGNAL_REGISTER.md`) |
| Split committed before any analysis code | Pass: commit `02bddfc`; a rerun gives an identical split |

## Decisions requiring review
D-026 (handling rules, cutoff C, tables not pulled).

## Limits and doubts
- The stickiness result contradicts prior-run D-006.
- The new tables are four days old.

## Next steps
G0 sign-off, then Stage 2 on X (`research/003-signal-identification`).
