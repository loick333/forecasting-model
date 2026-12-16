# Context for a new Claude session (2026-12-05)

You are joining a pre-registered research programme on **resale concert ticket prices**, run by Loick for a friend's ticket-resale business ("the owner"). Read this file first, then `docs/STATUS.md`, `CONSTITUTION.md` and `research/007-sales-target/REPORT.md`.

## Working with Loick
- **He is new to ticket resale.** Define every market term in plain words with a tiny example the first time you use it ("ask", "IC", "scoreable", "on-sale rush"...). Never say "forecast" when there is no model.
- **One decision at a time.** Ask one question, with a recommendation.
- **No em dashes or en dashes** in anything you write. Use commas, colons, parentheses or full stops.
- **Messages meant for the owner** are written in French, in one register (never mixed with English).
- **Dictated messages:** "$" may mean euros, and odd words are speech-to-text slips. Don't flag them.
- **Say "I was wrong" plainly** when a number you gave changes. He prefers that to a silent fix.

## The repository
- **Repo:** private GitHub `loick333/forecasting-model`; local copy `C:\Users\loick\Projects\forecasting-model`.
- **Python:** `.venv/Scripts/python.exe` (system Python lacks pyarrow; `requests` is not installed, so use urllib).
- **Stacked branches and PRs** (Loick merges, never you):
  1. #4 `research/005-features`
  2. #5 `research/006-data-v2`
  3. #6 `research/007-sales-target` (current work)
- **Governance files (append-only):**
  - `DECISIONS.md` (D-001 to D-059);
  - `research/TRIALS.md` (every test gets a trial ID; last E-1168);
  - `QUESTIONS_FOR_LOICK.md`;
  - `research/SAMPLE_SPLIT.md`;
  - `docs/HOLDOUT_LEDGER.md`.

## The programme in one paragraph
Stages 0 to 4 (framing, data, exploration, hypothesis tests, features) were done on the **Vivid Seats median ask** (sellers' asking prices). On 2026-12-05 the target changed (D-057) to the **actual sale price of the same seats** (show x section x marketplace), from Automatiq's DataIQ sales table.
- **Horizons:** 1 day and 1 week only (D-058).
- **Confirmed on fresh artists** (K2):
  - shrinking listings mean rising prices (R5);
  - sales running above the cheapest ask fall back (P19);
  - a section priced above its comparables at the same venue falls back relative to its show (Z3).
- **The strongest effect failed by rule:** a rising cheapest ask is followed by rising sale prices (P18). We had registered the opposite sign; it is being checked in the forward test.
- **Stage 5 (in-sample models):** done; signs 100% stable. The models rank shows well but don't clear the 7.5% cost on the median trade. **Gate G5 awaits Loick's sign-off**, then Stage 6 (walk-forward, then the locked holdout).

## Hard rules (stop conditions)
1. **Holdout HO-001:** every origin after **2026-11-29** is locked. Nothing after that date is used to estimate or score a model. Only Loick opens it (gate G6).
2. **The three forward-test artists** (the Eagles, P!NK, Ella Langley) are excluded from estimation. Their data after the cutoff may be **viewed only** (D-059). Predictions were committed before outcomes: `docs/forward-test/2026-12-05-three-artists.md`.
3. **Pre-register before running:** any new test or model is written into a `PLAN.md` and committed before its result is computed. Changes are numbered amendments.
4. **DataIQ API** (`https://api.dataiq.automatiq.com`, key `DATAIQ_API_KEY` in `.env`):
   - read-only, at least 3.1 seconds between calls, honest client name, every call logged;
   - stop on 401, 402, 403 or 429; never the PUT "dump" endpoints;
   - **only with Loick's approval and a call cap**;
   - **one runner at a time** (D-056: two copies once ran together and broke the rate rule).
   - **A refresh pull for the three artists may be running from the other session** (`data/raw/dataiq-refresh-2026-12-05/`, lock file `pull.lock`). Don't start any DataIQ call yourself.
5. **Company systems:** the owner's Streamlit dashboard ("Bas Canada app"), PostgreSQL and repo sit behind Cloudflare Access.
   - Never touch them, except the read-only Stage 1 snapshot pull.
   - Only Loick logs in to Cloudflare.
   - Building anything into the dashboard needs the owner's approval.
6. **Secrets and data:**
   - never print, paste or commit `.env` or keys;
   - never commit anything under `data/`;
   - no personal data;
   - no paid calls or purchases without approval.
7. **The Obsidian vault** (`C:\Users\loick\OneDrive\Documents\Obsidian Vault`) is separate. Never edit its `raw/` folder, and don't put it in git.
8. **Never merge PRs.** Don't edit the main research report unless Loick asks.

## Data on this computer (never committed)
| Folder | What |
|---|---|
| `data/raw/2026-11-29/` | Read-only snapshot of the company database. Vivid price series and snapshots, Vivid/StubHub sales, section snapshots, AQ (Automatiq) listings with face value, events, venues, performers, Spotify/Wikipedia signals |
| `data/raw/dataiq-2026-12-05/` | The capped DataIQ bulk pull (3,000 calls). Events after 2026-11-30, daily cheapest ask and listed quantity (SeatGeek, TicketNetwork, "td"), and 689,825 sales with section and zone by the cutoff |
| `data/raw/dataiq-refresh-2026-12-05/` | Refresh for the three artists (D-059), view-only after the cutoff |
| `data/derived/007/` | Frames, signal universe, features for study 007 |

**Loaders:**
- `src/dataiq.py`: `events()`, `history()`, `sales()`. It applies the cutoff by default (`cutoff=None` only for viewing).
- `src/panel.py`: `vivid_daily()`.

## Where things are
- **Current study:** `research/007-sales-target/`
  - `PLAN.md` (the plan and amendments 1 and 2);
  - `REPORT.md` (results);
  - scripts: `build.py`, `tests.py`, `tests_h1.py`, `features.py`, `models.py`, `three_artists_sections.py`, `onsale_baserate.py`, `view_export.py`;
  - `outputs/`.
- **Earlier stages:** `research/002` to `006`. Programme definition: `RESEARCH_PROGRAMME.md`. Morning decision list: `docs/handoff/2026-12-06-morning-decisions.md`.
- **Interactive page** (Claude artifact, private to Loick): "Sphere and Ella sales by section", https://claude.ai/artifact/QwV5QmquVDMSzdhV7VemNe. Its data files are uploaded copies; the page is written through the artifact's store.

## Key facts and vocabulary
- **Ask:** a seller's asking price. **Sale:** what a buyer actually paid. Asks pass through to sale prices only about halfway.
- **Fees:** Loick says about 6.5% plus 1% interest on Automatiq, so a position must gain about **7.5%** to break even.
- **AQ:**
  - Automatiq's wholesale exchange; "DataIQ" is Automatiq's data API.
  - AQ asks are about 24% above Vivid's cheapest.
  - Actual AQ trades are about 3.5% below retail trades.
- **X2 / K2:**
  - draw 3 of the sample split (seed 20261206);
  - X2: explore (fresh artists plus the 212 already studied); K2: confirm once (1,365 fresh artists).
- **IC:** each origin date, the rank correlation between a signal and the later price change across shows, averaged over dates.
- **The three artists:**
  - **Eagles and P!NK:** residencies at the Sphere, Las Vegas. Seating levels 100s (lowest ring, partly under the overhang), 200s and 300s (best screen view, priciest), 400s (top), Floor/GA.
  - **Ella Langley:** a 35-date arena tour, March to August 2027, on sale 4 December 2026.
- **On-sale rush:** the day with the most resale tickets sold in a show's first four weeks of resale. Earlier sales are mostly speculative listings.

## Open questions for Loick or the owner
- **G5 sign-off;** then Stage 6.
- **Q-012 for the owner:** DataIQ price, limits, terms, whether sharing inside the team is allowed.
- **Q-014 fee basis.** Is the 1% interest per holding or per year?
- **Reading the owner's own purchase costs** (Indy, read-only).
- **Paper trading:** recommended as a standalone simulator in this repo first; integrating it into the dashboard needs the owner's approval.
