# REPORT: 004-hypothesis-tests (Stage 3)

**The full write-up is `papers/WP-2-tests/paper.md`, with the memo to the PI on top.** This report only records the gate.

## The answer
On X+K (244 artists, 1,952 events), 17 of 55 pre-registered tests are significant after Benjamini-Hochberg at q = 0.10. By the pre-registered rule:
- **passes:**
  - S19, the cheapest-to-median gap (forecast);
  - S14, GA vs reserved (level; mostly a floor and pit premium);
  - dS03, follower change (driver);
  - dS02, Spotify change (driver; fails K and the one-per-artist check);
- **passes, in development only (prior-run signals, confirmation only in time):** S02 (Spotify growth, forecast), S18 (last week's move, forecast), dS06 (listing change, driver);
- **passes at 2 weeks only:** S20 (sales volume; fragile untrimmed);
- **can't tell:** S15 (front rows; 27 artists);
- **rejected:**
  - forecast: S03, S04_1w, S04_4w, S05, S06 (significant at 1 day but below the 0.25-point bar), S07, S09, S10, S13_us and S23;
  - driver: dS04;
  - data-found, on K: S26.

## Gate G3 (supervised, Loick signs): pending
| Check | Result |
|---|---|
| Plan committed before results | Pass: `PLAN.md` (commit `01f6168`) |
| Sample: pre-specified on X+K, data-found on K; add-ons excluded; no row after cutoff C | Pass: asserted in `hypothesis_tests.py` |
| Leakage and inference tests | Pass: 13 of 13 (`tests/`) |
| Deterministic rerun | Pass: byte-identical `tests_facts.json` and `test_table.csv` |
| Every test counted, including failures | Pass: E-247 to E-483 in `research/TRIALS.md`; the superseded first run stays counted |
| Departures from the plan logged | Pass: D-037 (family of 55 after the S15 coverage fix; S14 non-floor robustness added after seeing results) |
| Referee report | To come: `papers/WP-2-tests/referee-v0.1.md` |
| Loick's sign-off on the passing list | Pending (Q-010) |

## Decisions requiring review
D-037. At G3, one at a time:
1. the passing list;
2. dS02 (recommend dropping it);
3. the reading of S14;
4. the materiality bar for seat premia (1 point by default).

## Next step
After G3: Stage 4 (feature engineering) on the signals Loick passes only.
