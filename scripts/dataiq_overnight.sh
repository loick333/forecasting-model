#!/usr/bin/env bash
# Overnight DataIQ run (D-053): waits for the first pass, then artists (adds The Eagles), catalogue, link, history.
# Stops at the first phase that stops (cap, 401/402/403/429, or error).
cd "$(dirname "$0")/.." || exit 1
PY=.venv/Scripts/python.exe
D=data/raw/dataiq-2026-12-05
until grep -q "done\|STOPPED" $D/artists.out; do sleep 5; done
grep -q STOPPED $D/artists.out && { echo "first pass stopped"; exit 2; }
for phase in artists catalogue; do
  echo "== $phase $(date -u +%FT%TZ)"; $PY -u scripts/dataiq_pull.py $phase || { echo "phase $phase stopped"; exit 2; }
done
echo "== link $(date -u +%FT%TZ)"; $PY -u scripts/dataiq_link.py || { echo "link failed"; exit 3; }
echo "== history $(date -u +%FT%TZ)"; $PY -u scripts/dataiq_pull.py history
echo "== finished $(date -u +%FT%TZ) calls: $(wc -l < $D/calls.jsonl)"
