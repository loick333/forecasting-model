"""Daily live run (D-067): score, paper book, real holdings, outcomes, then publish the public files.
Usage: python -m scripts.daily_run <run_date YYYY-MM-DD> [--no-publish]
- Private outputs (paper state, holdings.csv: the owner's book) stay in data/derived/live/<date>/ (git-ignored).
- Public outputs go to the orphan branch `predictions` (worktree ../forecasting-model-predictions), folder <date>/:
  run.json, shows.csv, sections.csv, paper_trades.csv, paper_holdings.csv, outcomes.csv. run.json is copied last.
Morning sequence (D-067; not between 06:45 and 07:30 Toronto time, nor near 03:00):
  1. python -m scripts.daily_ids <date>
  2. DATAIQ_OUT=data/raw/dataiq-daily/<date> DATAIQ_CAP=1200 DATAIQ_IDS=data/derived/live/daily_ids_<date>.json
     python scripts/dataiq_pull.py daily          (one runner; stops at the cap)
  3. company snapshot, tunnel open and Loick logged in: python -m src.pull <date>, then scripts.verify_snapshot <date>
  4. python -m scripts.daily_run <date>
The run date is the day whose 00:00 Toronto is the cutoff for inputs: a morning run on day D scores run date D."""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "data/derived/live"
PRED = ROOT.parent / "forecasting-model-predictions"
PUBLIC = ["shows.csv", "sections.csv", "paper_trades.csv", "paper_holdings.csv", "outcomes.csv", "run.json"]


def latest_snapshot() -> Path:
    snaps = [p for p in (ROOT / "data/raw").iterdir() if p.is_dir() and p.name[:4].isdigit() and (p / "indy_inventories.parquet").exists()]
    return sorted(snaps)[-1]


def run(*args):
    print(">", " ".join(map(str, args)), flush=True)
    subprocess.run([sys.executable, "-m", *map(str, args)], check=True, cwd=ROOT)


def main(day: str, publish: bool) -> None:
    out = LIVE / day
    prev = sorted(p for p in LIVE.glob("*") if p.name < day and (p / "paper_state.csv").exists()) if LIVE.exists() else []
    snap = latest_snapshot()
    args = ["scripts.score_daily", day, out, "--live", "--snap", snap.relative_to(ROOT)]
    if prev:
        args += ["--prev", prev[-1]]
    run(*args)
    run("scripts.holdings", out, snap.relative_to(ROOT))
    from src import live
    pulls = [str(p) for p in live.pulls()]
    for d in sorted(LIVE.glob("*")):
        if (d / "run.json").exists():
            run("scripts.outcomes", d, *pulls)
    if publish:
        for d in sorted(LIVE.glob("*")):
            if not (d / "run.json").exists():
                continue
            tgt = PRED / d.name
            tgt.mkdir(parents=True, exist_ok=True)
            for f in PUBLIC:  # run.json last
                if (d / f).exists():
                    shutil.copy2(d / f, tgt / f)
        g = lambda *a: subprocess.run(["git", *a], cwd=PRED, check=True)
        g("add", "-A")
        if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=PRED).returncode:
            g("commit", "-q", "-m", f"predictions {day} (frozen-v1, rule-v1, paper-v2; shadow)")
            g("push", "-q", "origin", "predictions")
    print("done", out)


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    main(sys.argv[1], "--no-publish" not in sys.argv)
