---
name: research-stage
description: Run one stage of the forecasting research programme (RESEARCH_PROGRAMME.md, stages 0 to 7) end to end, from branch and pre-registered plan to code, outputs, paper, referee and pull request. Use when the user asks to start, continue or rerun a research stage.
---

# Running a research stage

Read first, and only these: `RESEARCH_PROGRAMME.md` (the stage and its gate), `docs/STATUS.md`, the last 5 entries of `DECISIONS.md`, and `research/SIGNAL_REGISTER.md`.

## Order (never reorder)
1. **Branch:** `research/<NNN>-<slug>`, based on the latest stage branch, or on `main` if that's merged.
2. **Plan:** write `research/<NNN>-<slug>/PLAN.md` from `docs/templates/PLAN.md` and commit it alone, **before any result**. List every specification. Anything added later becomes a logged decision.
3. **Shared code first**, in `src/`, and reused, never copied:
   - `src/panel.py` `vivid_daily(raw)`: the price panel, two sources, `origin` tag;
   - `src/targets.py` `event_frame(raw)` and `targets(panel, horizons)`: same-source log changes;
   - `src/signals.py` `signal_frame(raw, panel, ev, origins, lag=7)` and `driver_changes(raw, T, ev)`: registered signals, point-in-time.

   Add tests in `tests/`, and run `.venv\Scripts\python -m pytest -q tests` before running the stage.
4. **The stage script** (`research/<NNN>-<slug>/<name>.py <date>`):
   - it filters its sample first (X, K or X+K, per `RESEARCH_PROGRAMME.md` section 3) and asserts it;
   - it writes every reported number to `outputs/<date>/<name>_facts.json`;
   - it's deterministic: a rerun must give an identical file.
5. **Trials:** append every test or statistic to `research/TRIALS.md`, including the failures.
6. **Write-up:** `REPORT.md` (the gate checklist), and the paper in `papers/` (see the pi-memo skill). Numbers come only from the facts JSON.
7. **Referee:** see the referee-review skill. Revise until "accept" or "minor revision with all points fixed".
8. **Decisions:** log each one in `DECISIONS.md` (append-only, next D-number), then update `docs/STATUS.md` and `QUESTIONS_FOR_LOICK.md`.
9. **Before committing:** run the dash check and the data guard (below), then commit, push and open a PR. Never merge it.

## Fixed rules that cause most mistakes
- **Horizons** are 1 day and 1 week, with 2 weeks secondary (D-029). Never 1 month.
- **Never compute a price change across a source switch** (D-027). The target is the Vivid median ask before fees.
- **Point in time:** audience and attention signals are lagged 7 days, and STALE is 10 days.
- **Samples:** pre-specified signals are tested on X+K; data-found ones (including S25 to S27) on K only, at |t| ≥ 3. Prior-run signals (S02, S06, S18) can only be confirmed on time-based data.
- **Materiality:** at least 0.25 points per one-standard-deviation move (D-031).
- **The 1-day horizon** serves mainly the driver track (many zero changes).

## Commands
- Dash check: `Get-ChildItem -Recurse -File -Include *.md,*.py | ? { $_.FullName -notmatch '\\docs\\context\\|\\data\\|\\.venv\\' } | Select-String "[\u2014\u2013]"`. It must find nothing.
- Data guard: before committing, `git diff --cached --name-only` must not list `.env` or anything under `data/`.
- Background runs: scripts over about 2 minutes go with `run_in_background`. Wait for the notification; don't poll.

## To save tokens
- Print summaries (JSON keys, `head`), never whole frames.
- Use Grep with a pattern plus `-A` or `-B` to read a file section, instead of the whole file.
- Reuse `src/`. Don't re-derive panel or signal logic inside stage scripts.
