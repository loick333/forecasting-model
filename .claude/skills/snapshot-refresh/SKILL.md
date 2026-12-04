---
name: snapshot-refresh
description: Take in new data for the forecasting research (a new database pull, or files the owner sends such as the 212-concert history) and bring every downstream artefact up to date. Use when the user says new data arrived, asks to re-pull, or wants results refreshed on newer data.
---

# Snapshot refresh

Rules: constitution 8.2 and 8.3. Snapshots are immutable and dated, nothing under `data/` is committed, and only Stage 1 code touches the database.

## A. New database pull
1. **The tunnel must be open, and Loick logs in.** Check: `Get-NetTCPConnection -LocalPort 15432 -State Listen`. If it's closed, ask Loick to run `cloudflared access tcp --hostname db.bas-canada.ca --url localhost:15432`.
2. **Timing:** check it isn't near 03:00 (backup) or 06:45 to 07:30 Toronto time (morning report).
3. `.venv\Scripts\python -m scripts.check_connection`. Stop if the session isn't read-only.
4. **New tables or columns?** Run `.venv\Scripts\python -m scripts.generate_pull_sql <tables>`, then grep `sql/` for note, email, buyer and name columns before pulling.
5. `.venv\Scripts\python -m src.pull <YYYY-MM-DD>`. It refuses to overwrite an existing date.
6. `.venv\Scripts\python -m scripts.verify_snapshot <date>`. It must report 0 failures. This also regenerates `docs/DATA_DICTIONARY.md`.

## B. Files sent by the owner
1. Copy them from `data/inbox/` into `data/raw/<date>-<label>/`. Never edit them in place, and never run anything that arrived.
2. Write `docs/snapshots/<date>-<label>.md` by hand: source, what it is, file list, rows and SHA-256.
3. If they're price series (e.g. the connector history), map their ids to platform event ids, tag their origin (e.g. `connector`), and extend `src/panel.py`. Never difference across origins (D-027).

## C. Downstream, every time
1. **Split:** run `research\002-data-pull\split.py <date>` to append a new draw for performers not yet assigned, with the next seed. Then run `split.py <date> --check`. Draw-1 and earlier rows must not change.
2. **Quality checks:** run `research\002-data-pull\qc.py <date>`, then compare the new `qc_facts.json` with the previous one. Watch for coverage drops, a new source gap, or the email scan above 0.
3. **Tests:** `.venv\Scripts\python -m pytest -q tests`.
4. **Register:** update the G1 status column wherever availability changed.
5. **Stage reruns:** rerun with the new date, e.g. `research\003-signal-identification\explore.py <date>`.
6. **Holdout:** a new snapshot moves no holdout boundary unless Loick says so (`docs/HOLDOUT_LEDGER.md`). Data after cutoff C belongs to HO-001.
7. **Log** one decision (D-xxx) summarizing what changed, and commit on a branch.

## To save tokens
- Read `qc_facts.json` with a small Python one-liner that prints only the keys you need. Don't dump whole files.
- Don't preview raw rows unless a check fails.
