# Forecasting model: resale concert ticket prices

Private research for Recherche Bas-Canada (the "owner"), led by Loick (principal investigator). **This README is the handover: read it first.** For the plain-language account of everything that was researched, tested and found, read **[`HANDOVER_REPORT.md`](HANDOVER_REPORT.md)**.

Last updated 2026-12-12.

---

## 1. Where things stand

- **The model:** `frozen-v1`, a two-input linear formula that predicts the 1-week change in the **sale price of the same seats** (show x section x marketplace). Inputs: `R5` (SeatGeek listing change) and `P19` (median sale last week vs cheapest SeatGeek ask), both neutralized within date and days-to-show bucket and expanding-standardized. Plus `Model B` (logit, P(rise > 7.5%)). Numbers: `models/frozen_v1.json`; code: `src/frozen.py`.
- **Evidence:** beats "no change", lifecycle and autoregressive benchmarks on a monthly walk-forward (May to Nov 2026), passes Hansen's SPA (p 0.005). Edge concentrated Jul to Sep; ties Oct; loses Nov. ML challenger (gradient-boosted trees) adds nothing.
- **The catch:** **buying at the ask removes the edge** (median -5.8% at one week; E-1203). The formula is a sell/hold/avoid tool, not a stand-alone buy signal. The most promising buy idea is the **section fair-value filter** (first look: median +2.0% on 188 trades, 2 entry days only; E-1205), not yet in the daily job.
- **Rule:** `rule-v1` in `src/rules.py` (entry labels; exit = hold while predicted change > 0, checked every 7 days, sell at least 7 days before the show). **Paper book:** `paper-v2` in `src/paper.py`.
- **Live pipeline:** built. One live run published (run date 2026-12-04: 6,155 shows, 15 buy candidates, 15 paper positions). **No run since.** The first paper week closed on 2026-12-11 and is unscored. A company snapshot `data/raw/2026-12-06` exists; the rest of that day's run was not done.
- **Holdout `HO-001`** (origins after 2026-11-29): locked for fitting, "watched" for P&L (D-064). The G6 verdict waits for 4 to 8 weeks of data and Loick's go-ahead.

---

## 2. Ground rules (non-negotiable)

These come from `CONSTITUTION.md` and Loick's decisions. Breaking one is a serious incident.

1. **Read-only toward company systems.** Only the Stage 1 pull code (`src/pull.py`, `src/db.py`) connects, as the read-only user, in a read-only transaction. Never write to the company database or terminal.
2. **Only Loick logs in** to the Cloudflare Access tunnel. Agents never handle the login.
3. **Secrets:** `.env` is never committed and keys are never printed or logged.
4. **Data:** nothing under `data/` is ever committed. The owner's inventory (`indy_inventories`, `holdings.csv`) never goes to GitHub. No personal data (buyers, payments, emails).
5. **DataIQ:** calls only within an approved cap. Standing daily approval (D-067): **at most 1,200 calls a day, one runner** (the script takes a lock), at least 3.1 s between calls, an honest client name, stop on 401/402/403/429 or a run of 5xx errors, **not between 06:45 and 07:30 Toronto time nor near 03:00**. Anything beyond that needs Loick. No paid calls without approval.
6. **Pre-register before running.** Every new test is written in the study's `PLAN.md` and committed **before** any result. Every test run, including failures, goes in `research/TRIALS.md`. Every decision goes in `DECISIONS.md`. Rows are never deleted.
7. **Do not touch the holdout.** Never refit or retune `frozen-v1`, `rule-v1` or `paper-v2` on data after 2026-11-29. A change after seeing live P&L is logged in `docs/HOLDOUT_LEDGER.md` and restarts the forward-test clock.
8. **The Eagles, P!NK and Ella Langley** are excluded from estimation and scoring (forward test, D-054, D-059).
9. **Never merge pull requests.** Loick merges. Commit and push only when asked; branch off, never commit to `main` directly.
10. **Writing:** plain words first (define each term with a tiny example), no em or en dashes, one decision at a time when asking Loick. Messages to the owner in French.

---

## 3. Branches: `main` is behind

| Branch | Holds | State |
|---|---|---|
| `main` | Stages 0 to 4 (PRs #1 to #4) | **Stale.** PRs #5 and #6 were stacked and merged into their base branches, not into `main`. |
| `research/006-data-v2` | + DataIQ pull, ask vs sale check, new signals | merged into 005 branch (PR #5) |
| `research/007-sales-target` | + sale-price target, Stage 5 models, Stage 6 walk-forward (008), live pipeline | merged into 006 branch (PR #6), plus later commits |
| **`handover`** | **Everything above, plus this README and `HANDOVER_REPORT.md`** | Open PR into `main`. Once merged, `main` is the full record. |
| `predictions` | Orphan branch: daily public outputs, one folder per run date (`<YYYY-MM-DD>/`) | Worktree `../forecasting-model-predictions` |
| `ui/app` | The terminal screens (`HOLD`, `IDEAS`, `TRACK`) and the brief for the terminal's developer (`research/UI/INTEGRATION.md`) | Waiting for the owner's approval |

---

## 4. Repository map

```
CONSTITUTION.md          rules for every research agent (start here after this README)
RESEARCH_PROGRAMME.md    the problem statement, stage gates G0 to G7, sample design
DECISIONS.md             decision log (D-018 onward); QUESTIONS_FOR_LOICK.md: open questions
HANDOVER_REPORT.md       plain-language account of all the work
research/
  SIGNAL_REGISTER.md     every signal and its status;  TRIALS.md: every test run;  SAMPLE_SPLIT.md
  002-data-pull/         Stage 1: snapshot, QC, artist split
  003-signal-identification/  Stage 2: exploration
  004-hypothesis-tests/  Stage 3: 55 pre-registered tests (ask target)
  005-features/          Stage 4: 32 features, default set of 8, look-ahead test
  006-data-v2/           DataIQ data; ask vs sale (D-055); signals N1 to N3
  007-sales-target/      sale-price target (D-057); signals R1-R6, P18, P19, Z1-Z5; Stage 5 models
  008-walk-forward/      Stage 6 Part A + amendments 1 to 4 (every day, exit, ask entry, section value, repricing)
papers/report/report.md  the academic report (Stages 0 to 4; built by scripts/build_report.py)
src/                     library: pull/db (company snapshot), dataiq, panel, signals, features, targets,
                         frozen (the model), rules, paper, links (DataIQ to company ids), live (pull loader)
scripts/                 daily_ids, dataiq_pull, score_daily, holdings, outcomes, daily_run, verify_snapshot, build_report
models/frozen_v1.json    the frozen coefficients
tests/                   pytest suite
docs/                    STATUS, HOLDOUT_LEDGER, DATA_DICTIONARY, snapshots/ (manifests), handoff/, context/ (prior run, brief)
data/                    LOCAL ONLY, git-ignored (see section 5)
```

Note: `docs/STATUS.md` was last updated on 2026-12-04 and stops at G4. This README and `HANDOVER_REPORT.md` supersede it.

---

## 5. Setting up on a new machine

**What you need from Loick:**
1. Access to this repository.
2. A `.env` file (template: `.env.example`): `BAS_DB_HOST`, `BAS_DB_PORT`, `BAS_DB_NAME`, `BAS_DB_USER`, `BAS_DB_PASSWORD` (read-only database user) and `DATAIQ_API_KEY`.
3. **The data.** `data/` is not in git. It lives on Loick's machine (development snapshots `data/raw/2026-11-29`, `2026-12-05`, `2026-12-05-pm`, `2026-12-06`; DataIQ pulls `data/raw/dataiq-2026-12-05` (3,000 calls, the basis of the model), `dataiq-2026-12-05-sections`, `dataiq-refresh-2026-12-05`; derived frames `data/derived/`; live runs `data/derived/live/`). Either Loick hands over a copy (DataIQ terms allow business use inside the business, D-063; the inventory files are private), or the successor re-pulls. Re-pulling the development DataIQ data costs about 3,000 calls and needs Loick's approval.
4. For any database pull: **Loick opens the tunnel and logs in**: `cloudflared access tcp --hostname db.bas-canada.ca --url localhost:15432`.

**Install:**
```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt      # Windows; .venv/bin/python on Mac/Linux
.venv/Scripts/python -m pytest -q                            # the test suite should pass
.venv/Scripts/python -m scripts.check_connection             # only with the tunnel open: expects "Session read-only: on"
```
For publishing: `git worktree add ../forecasting-model-predictions predictions`.

---

## 6. The daily run (step by step)

The run date D is the day whose 00:00 Toronto time is the input cutoff. Run in the morning, **outside 06:45 to 07:30 Toronto time**.

```
python -m scripts.daily_ids D                       # priority list of DataIQ event ids (paper book, owner book, candidates, busiest)
DATAIQ_OUT=data/raw/dataiq-daily/D DATAIQ_CAP=1200 DATAIQ_IDS=data/derived/live/daily_ids_D.json \
  python scripts/dataiq_pull.py daily               # one runner; stops at the cap
python -m src.pull D                                # company snapshot: tunnel open, Loick logged in
python -m scripts.verify_snapshot D                 # must report 0 failures
python -m scripts.daily_run D                       # score, paper book, holdings, outcomes, publish
```
- `src.pull` refuses to overwrite a non-empty folder. If a run was interrupted, check the folder against its manifest in `docs/snapshots/` before reusing or replacing it.
- `daily_run` writes private files to `data/derived/live/D/` (including `holdings.csv`, the owner's book) and copies only the public files (`shows.csv`, `sections.csv`, `paper_trades.csv`, `paper_holdings.csv`, `outcomes.csv`, then `run.json` last) to the `predictions` branch, commits and pushes. Use `--no-publish` for a dry run.
- Outcomes are rewritten for every earlier live run as late sales arrive: "provisional" for 21 days, then "final".
- **To catch up now:** the last live run is 2026-12-04. Run today's date; the paper book picks up from the newest earlier live folder, so the 4 December positions get their first weekly check.

---

## 7. Reproducing the research

Each study folder has a `PLAN.md` (committed before results), a `REPORT.md` and scripts whose outputs land in `outputs/` (committed JSON and CSV facts) or `data/derived/` (local). Key entry points:
- Stage 5 model fit: `python -m src.frozen` (writes `models/frozen_v1.json` from the 007 frames).
- Walk-forward: `research/008-walk-forward/walk_forward.py`; amendments: `everyday_exit.py`, `exit_robustness.py`, `ask_entry.py`, `section_fair_value.py`, `repricing.py`.
- The academic report: `python scripts/build_report.py` (from `papers/report/src/`).
- Handover figure: `python docs/handover/make_figures.py`.

---

## 8. Open items

| Item | Status | Owner |
|---|---|---|
| Restart the daily run; score the first paper week | Not done since 2026-12-04 | Successor + Loick (tunnel) |
| `section_values.csv` (section fair value) in the daily job; repeat the E-1205 test weekly | Not built; the terminal brief expects it | Successor |
| Score the three-artist forward test (`docs/forward-test/2026-12-05-three-artists.md`) | Needs a DataIQ pull for those artists | Successor |
| Q-014 fees and financing basis; Q-012 DataIQ price and limits; Q-013 AQ collection | Open | Loick, owner |
| G6: open HO-001 | When 4 to 8 weeks of data exist | Loick |
| Terminal screens (`ui/app`) | Waiting for owner approval | Loick, owner |
| Report Sections 5 and 6 (Stages 5, 6) in `papers/report/` | Not written; results only in study reports | Successor |
| `research/002-data-pull/split.py` has no seed for a draw 3: 24 new performers unassigned (D-061) | Open | Successor, if a study needs them |
| Future studies: spec selling, sister shows, P18 and N3 on new data, portfolio VaR | Not planned | Loick chooses |

---

## 9. How work is done here (for agents)

- **Stages and gates:** 0 framing, 1 data, 2 exploration, 3 hypothesis tests, 4 features, 5 in-sample models, 6 out-of-sample, 7 robustness and forward test. Each gate (G0 to G7) is signed by Loick or passed by an automated check (`RESEARCH_PROGRAMME.md`).
- **A new study:** new folder `research/0NN-name/`, `PLAN.md` committed first, trials appended to `TRIALS.md`, decisions to `DECISIONS.md`, results to `REPORT.md`; a fresh referee agent reviews at the gate.
- **Fair test:** exploration on X, confirmation on K (artists split at random), Benjamini-Hochberg across a family, artist-clustered or Driscoll-Kraay errors, point in time by construction (`src/features.py`, truncation test), embargo on training rows.
- **Reading data:** sales count only from their insertion time (DataIQ records 10% of sales more than 18 days late).
- **Decisions relayed by another session** are logged as relayed until Loick confirms them directly.
