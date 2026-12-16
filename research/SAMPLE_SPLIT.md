# Sample split (append-only; existing assignments never change)

- **Script:** `research/002-data-pull/split.py`. **Snapshot:** `docs/snapshots/2026-11-29.md`. **Cutoff C:** 2026-11-29. Everything after it in time is holdout HO-001.
- **Draw 1** (2026-11-29, seed `20261129`, commit `02bddfc`): the 205 performers priced in `ticker_series_daily`.
- **Draw 2** (2026-11-29, seed `20261130`, D-027): performers priced only in `ticker_snapshots`, missed by draw 1. Drawn before any Stage 2 code existed.
- **Unit:** the headliner among performers with a priced event in the Vivid panel (`src/panel.py`). **Strata:** modal venue tier x country. Tiers: small < 5,000; medium 5,000 to 20,000; large > 20,000; unknown = no capacity.
- **Use:** X for Stage 2 exploration. K to confirm data-found signals. X + K for pre-specified hypotheses. Full list: `research/002-data-pull/sample_split.csv`.
- **Performers first priced after C** belong to the holdout period. Any later draw uses a new seed and is logged.

## Performers per draw and stratum

|                     |   K |   X |   All |
|:--------------------|----:|----:|------:|
| (1, 'large / CA')   |   0 |   1 |     1 |
| (1, 'large / US')   |   4 |   4 |     8 |
| (1, 'medium / CA')  |   2 |   2 |     4 |
| (1, 'medium / US')  |  35 |  35 |    70 |
| (1, 'small / CA')   |   2 |   3 |     5 |
| (1, 'small / US')   |   9 |   9 |    18 |
| (1, 'unknown / CA') |   1 |   1 |     2 |
| (1, 'unknown / US') |  48 |  49 |    97 |
| (2, 'large / CA')   |   0 |   1 |     1 |
| (2, 'medium / CA')  |   2 |   2 |     4 |
| (2, 'medium / US')  |   4 |   5 |     9 |
| (2, 'small / CA')   |   1 |   2 |     3 |
| (2, 'small / US')   |   3 |   4 |     7 |
| (2, 'unknown / CA') |   1 |   1 |     2 |
| (2, 'unknown / US') |  12 |  13 |    25 |
| ('All', '')         | 124 | 132 |   256 |

## Priced events per stratum

| stratum      |   K |    X |   All |
|:-------------|----:|-----:|------:|
| large / CA   |   6 |   22 |    28 |
| large / US   |  25 |   28 |    53 |
| medium / CA  |  24 |   36 |    60 |
| medium / US  | 203 |  357 |   560 |
| small / CA   |  16 |   13 |    29 |
| small / US   |  95 |   89 |   184 |
| unknown / CA |  22 |   28 |    50 |
| unknown / US | 492 |  572 |  1064 |
| All          | 883 | 1145 |  2028 |

## Draw 3 (2026-12-05, seed `20261206`, D-057): DataIQ headliners for study 007
- **Script:** `research/007-sales-target/split_v2.py`. **File:** `research/007-sales-target/sample_split_v2.csv`. Drawn before any 007 test.
- **Unit:** the DataIQ headliner (`primary_performer`, normalized), with at least one sale by 2026-11-29.
- **Excluded:** the Eagles, P!NK, Ella Langley (forward test, D-054).
- **Already studied** (draws 1 and 2, or headliner of a DataIQ show linked to a panel show): 212 artists, 413,816 sales, all in **X2**.
- **Fresh:** 2,732 artists, split 50/50 within strata (country of most sales: US, CA, other; times the sales tercile): **K2** 1,365 artists (117,137 sales), **X2** 1,367 (128,023 sales).
