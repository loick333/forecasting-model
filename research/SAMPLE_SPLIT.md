# Sample split (written once; never redraw)

- **Drawn:** 2026-11-29, by `research/002-data-pull/split.py`, seed `20261129`.
- **Snapshot:** `docs/snapshots/2026-11-29.md`. **Cutoff C:** 2026-11-29. Everything after it in time is holdout HO-001.
- **Unit:** the headliner (`events.performer_id`) among performers with at least one priced event (Vivid series). Priced events with no performer are split by event.
- **Strata:** the performer's modal venue tier x country over its priced events. Tiers: small < 5,000; medium 5,000 to 20,000; large > 20,000; unknown = no capacity.
- **Use:** X for Stage 2 exploration. K to confirm data-found signals. X + K for pre-specified hypotheses. Full list: `research/002-data-pull/sample_split.csv`.
- **New performers** that appear after C belong to the holdout period only. If a split is ever needed for them, it is drawn with a new seed and logged.

## Performers per stratum

| stratum      |   K |   X |   All |
|:-------------|----:|----:|------:|
| large / CA   |   0 |   1 |     1 |
| large / US   |   4 |   4 |     8 |
| medium / CA  |   2 |   2 |     4 |
| medium / US  |  35 |  35 |    70 |
| small / CA   |   2 |   3 |     5 |
| small / US   |   9 |   9 |    18 |
| unknown / CA |   1 |   1 |     2 |
| unknown / US |  48 |  49 |    97 |
| All          | 101 | 104 |   205 |

## Priced events per stratum (by the sample of their unit)

| stratum      |   K |   X |   All |
|:-------------|----:|----:|------:|
| large / CA   |   4 |  19 |    23 |
| large / US   |  22 |  24 |    46 |
| medium / CA  |  12 |  23 |    35 |
| medium / US  | 177 | 316 |   493 |
| small / CA   |   8 |   4 |    12 |
| small / US   |  70 |  61 |   131 |
| unknown / CA |  14 |  13 |    27 |
| unknown / US | 355 | 377 |   732 |
| All          | 662 | 837 |  1499 |

Events without a performer: 0 (split by event).
