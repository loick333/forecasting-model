# Buy and sell suggestions: architecture (draft v0.2, 2026-12-05)

**Problem statement (Loick):** what user interface should be built to use the research team's models to easily suggest which tickets to buy and which tickets in our inventory to sell, using only the data available?

**Readers:** Loick; the research session (owns DataIQ pulls, the models and the rule); the agent that runs the company terminal (`app.bas-canada.ca`). **Decisions:** D-060, D-062 (D-061 on the research branch).

**v0.2 changes** (after the research session's reply, which carries the Stage 6 results in `research/008-walk-forward/REPORT.md` on `research/007-sales-target`):
- suggestions come only from the models that passed out of sample;
- the rule is the one that was tested;
- sections are history, not a forecast;
- contract fields added (baseline price, exact contributions, model status);
- linking measured;
- governance blockers listed.

**v0.3 (same day): the contract as built supersedes section 5.** The research session built it at `research/007-sales-target` 03ae9d0:
- **Code:** `src/rules.py` (rule-v1, 7 tests), `src/frozen.py` + `models/frozen_v1.json`, `src/links.py`, `scripts/score_daily.py`.
- **Dry run:** `data/derived/ui-dryrun/2026-11-29/` (git-ignored; main checkout).

Differences adopted by the UI:
- 1d rows carry `suggestion = info_only`.
- `suggestion` takes five values: `buy_candidate`, `watch`, `neutral`, `avoid` and `no_view`. `watch` and `avoid` are the top and bottom fifth of the day's scoreable 1w rows, labels only.
- `contrib_*` are log points x100.
- The price column is `pred_sale_price`.
- `inputs_missing` means fewer than 5 sales last week. Those rows, and shows under 15 days out, are `no_view`: only 1,266 of 6,105 shows are scoreable on 29 Nov.
- `outside_training_range` flags extreme inputs. All 9 buy candidates on 29 Nov have it, and the UI must show it ("unusual inputs: treat the size with caution").
- `ask_get_in_sg` is shown for information. `entry_check` is not computed yet. `b2b_get_in` is not filled yet.
- `sections.csv` is history only: `sales_28d`, `median_sale_28d`, `premium_vs_show_pct`, `premium_vs_comparables_pct`.
- There's no `holdings.csv` until Loick approves reading the inventory.
- The exit threshold stays 0. Financing alone would justify 0.23% a week.

## 1. The idea in one paragraph
The models and the rule run in **one place only**: the research repository. Each morning, after the DataIQ pull, a scoring job applies the frozen models and the tested rule, and writes a small set of **prediction files with a fixed format (the contract)**. Every screen, our prototype first and the terminal later, only **reads** those files and displays them. No screen re-computes a model or re-implements the rule.

## 2. What the models can support (Stage 6, walk-forward May to Nov 2026)
| Model | Out of sample | Use in the UI |
|---|---|---|
| A2-1w: show formula, 1 week (inputs R5_R, P19_R) | **Passed**: beats no change, lifecycle and autoregressive benchmarks; SPA p 0.005 | Suggestions |
| B-1w: chance of a rise above the hurdle, 1 week | **Passed** | Suggestions |
| A2-1d: show formula, 1 day | Beats benchmarks by rule, SPA p 0.24 | Shown as "informational", never a suggestion |
| Z3: section against its show | **Failed** | None. Sections are shown as history only |
| Gradient-boosted trees | Added nothing | None |

Holdout HO-001 (origins after 2026-11-29) is still locked, so every model's status is "walk-forward passed, holdout pending" at best.

## 3. The flow
```
DataIQ API ----(morning pull: research runner only, 1 call per 3.1 s, lock file)----> data/raw/dataiq-daily/<date>/
Company database (read-only) ----(inventory lines, B2B section prices = the mark)------+
                                                                                        |
                                                                                        v
                     daily scoring job (research repo): frozen models (JSON, versioned, never refitted
                     at scoring) + rules (src/rules.py, versioned, tested) + point-in-time features
                     (yesterday's complete daily row; today's row is a partial reading)
                                                                                        |
                                                                                        v
             predictions/<date>/run.json, shows.csv, sections.csv      data/.../holdings.csv
             (committed before outcomes = forward-test record)         (owner's book: never committed)
                                        |                                          |
                                        +-------------------+----------------------+
                                                            v
                                 UI prototype (this repo, now) -> terminal functions (later, owner's approval)
```

## 4. Who owns what
| Piece | Owner |
|---|---|
| Morning DataIQ pull (one runner, D-056), models, rule, scoring job, contract files | Research session |
| Inventory and mark | Company database, read-only. Mark: B2B get-in in the section (`b2b_price_ticks`), as the terminal defines it |
| UI prototype | UI session (`ui/app`), reads the contract only |
| Terminal functions | The terminal's agent, with the owner's approval |

## 5. The contract (v0.2)
**`run.json`**:
- the run: `run_date`, `data_cutoff_utc` (newest sale used), `feed` (`dataiq` or `ticker`), `dataiq_pull_id`;
- the models: `model_version`, `rule_version`, `git_commit`, `fit_window` (development rows to 2026-11-29), `holdout_id` (HO-001);
- costs: `seller_fee_pct` (6.8, the terminal's `fee_rates` setting), `hurdle_1w` (log 1.075, see section 6);
- `status` (`shadow`), row counts, warnings.

**`shows.csv`** (one row per live show and horizon):
- **Keys:** `run_date`, `dataiq_event_id`, `company_event_id`, `link_status` (`ok`, `link_conflict`, `unlinked`), `artist`, `event_name`, `venue`, `event_date`, `days_to_show`, `horizon` (`1w`; `1d` rows only with `model_status = marginal`).
- **What is predicted:** `pred_change` is the log change in the average sale price of the same seats (section x marketplace), the next 7 days against the past 7 days. It is not a change against today's ask.
  - `ref_sale_price_7d`: the past-week weighted sale price, the baseline;
  - `pred_sale_price_1w` = `ref_sale_price_7d` x exp(`pred_change`);
  - `p_beat_hurdle`: model B.
- **Reasons (they sum exactly to `pred_change`):** `contrib_lifecycle` (days-to-show bucket), `contrib_R5`, `contrib_P19`, missing-flag terms. Plus the inputs `R5_R`, `P19_R`, `inputs_missing`, and `reason_text`, one plain sentence.
- **Prices:** `b2b_get_in` (what we would pay now), `entry_check`: `pred_sale_price_1w > b2b_get_in x (1 + costs)`, **labelled untested** until the research's ask-entry test (the walk-forward bought at sale prices).
- **Labels:** `model_status` (`walk-forward passed, holdout pending` for 1w; `marginal` for 1d) and `suggestion` (`buy_candidate`, `hold_signal`, `no_view`).

**`sections.csv`** (descriptive only, labelled "history, not a forecast"): `Z3` raw (section premium against comparables), recent sale count, median sale.

**`holdings.csv`** (under `data/`, never committed): one row per inventory line with `inventory_id`, keys, `quantity`, `unit_cost`, `mark`, `unrealized_after_fee`, the **show** prediction (no section term), `days_to_show`, `next_check_date`, `suggestion` (`sell_now`, `hold`, `no_view`) and `reason_text`.

## 6. The rule (v0.2 = the tested rule; Loick may change thresholds)
- **Buy candidate:** the predicted 1-week change is above log(1.075), **or** B is above 0.5. The extra entry check against the B2B ask is shown, labelled untested.
- **Hold or sell (exit rule, a candidate from Stage 6 amendment 1):** check every 7 days after the first week. Hold while the predicted next-week change is above 0, sell when it falls below 0, and always sell at the last check at least 7 days before the show. In the walk-forward, the median position made +8.7% after costs, against +3.0% for a fixed one-week hold. It's still a candidate: 27 of 77 holdings couldn't be measured at exit, and 31 were cut short by the end of the data.
- **No view:** both inputs missing (e.g. on-sale week, when the model only returns the lifecycle mean), or a link conflict.
- **Labels, not rules:** "bottom fifth of the morning" can be shown as context; it was never tested as a rule.
- **Costs:** the seller fee is 6.8% of the sale price (constitution 11; the terminal's `fee_rates`). The 7.5% hurdle at 1 week is that fee plus a week's financing (constitution 11: 7.3% immediate, 7.5% at 1 week). Q-014 (Loick's "6.5% plus 1%" on AQ) is still open.
- Nothing in this flow buys. Suggestions never feed snipes or the buy queue (ACO).

## 7. Linking (measured by the research session on snapshot 2026-12-05; not yet in code)
- Company `events.id` is internal, not the Ticketmaster id.
- **Path 1:** DataIQ `tm_id` -> `id_mapping` (event, ticketmaster) -> company `events.id`. 6,345 DataIQ events link, none of them to more than one company event.
- **Path 2:** DataIQ `b2b_id` -> `aq_tracked.aq_event_id` -> `aq_tracked.event_id`. 1,992 events link (90% of AQ-tracked events).
- **Both paths:** on 496 events they agree 88% of the time. The link is accepted when the paths agree or only one exists; otherwise `link_conflict` and no view.
- **Vivid:** there's no path yet (`vs_id` doesn't match the ticker ids).
- **Inventory to events:** not verified (presumably company event plus section; `section_inventory_match` maps Indy events to Ticker events).

## 8. Delivering the contract to the terminal (later)
1. **Git (recommended to start):** read access to this repo's `predictions/` folder (shows and sections only).
2. **A table in the company database** written by a dedicated role: needs the owner's approval.
3. **A shared folder.**

## 9. Decisions for Loick (governance, not for the agents)
1. **Daily DataIQ pull:** a standing approval and a daily call cap. The research session will first measure the calls a full morning refresh needs. Q-012 (terms, item 6) is still open.
2. **TRACK and the holdout:** realized outcomes after 2026-11-29 are HO-001. A screen showing hit rates or P&L on them would score the holdout early. Proposal: TRACK shows the suggestions and hides realized outcomes until G6.
3. **The three forward-test artists** (Eagles, P!NK, Ella Langley): score them for paper only, or not at all (D-059).
4. **Inventory:** let the scoring job read `indy_inventories` with an explicit column list (the owner's book; not yet in any snapshot).
5. **Q-014:** the fee basis.

### Answers (Loick, 2026-12-05)
- **Q-012, item 6:** DataIQ's terms allow business use.
- **Decision 1:** the middle option. TRACK shows each day's suggestions (committed before outcomes) and **health checks**: did the morning run happen, rows scored, link and data warnings. Realized outcomes, hit rates and P&L stay hidden until G6.
- **Decision 4:** yes. The scoring job may read `indy_inventories`, **read-only**, with an explicit column list (no payment or buyer fields), stored under `data/` only, never on GitHub.
- **Still open:** decision 2 (standing daily DataIQ pull, proposed cap 1,200 calls a day, paper only), decision 3 (the three forward-test artists), decision 5 (Q-014).

## 11. The paper book (Loick, 2026-12-05)
Loick asked for a **separate fake inventory** that books the theoretical trades the rule would make, which the screens read exactly like the real inventory.
- **Who:** the research session. Booking applies the rule, and the rule lives only in the research repo.
- **Booking (defaults, to log):**
  - every 1w `buy_candidate` opens one paper line on its run date;
  - fixed notional of $1,000 per line, all lines equal;
  - entry price `ref_sale_price_7d` (the basis that was tested), with `ask_get_in_sg` and, when filled, `b2b_get_in` recorded beside it;
  - exits by `rules.exit_` (rule-v1): weekly checks, hold while the prediction is above 0, forced sale at the last check at least 7 days before the show;
  - no line is opened on a show already held in the paper book;
  - the three forward-test artists are excluded until decision 3.
- **Files:**
  - `predictions/<date>/paper_trades.csv`: an **append-only ledger** of every open and close, with the model and rule version. **Committed to git before outcomes**, so it doubles as the forward-test record. It holds no owner data.
  - `predictions/<date>/paper_holdings.csv`: the open paper lines, in the **same columns as `holdings.csv`**, so one screen serves both. The screen shows a "Real book / Paper book" switch.
- **The holdout (default, pending Loick's confirmation):** paper lines are valued after 2026-11-29, so their P&L is a holdout outcome. Under decision 1, the paper book's P&L, mark and realized results stay hidden until G6. The ledger, open lines, days held and current suggestion are shown.

**Paper book as built** (research D-063, `src/paper.py`, dry run 29 Nov: 9 opens, 9 open lines):
- **Ledger:** `paper_trades.csv`. **Open lines:** `paper_holdings.csv` (same columns as `holdings.csv`, plus `book = paper`). `paper_state.csv` is internal, not for screens.
- **Two changes from my defaults:** a held show with no prediction at a weekly check is sold, and every line records both entry bases: `unit_cost` (past-week sale level, tested) and `unit_cost_ask` (SeatGeek cheapest ask).
- **Lines are show level:** `section = "ALL (show level)"`.
- **After 29 Nov:** mark and P&L are blank, with `mark_status = "hidden until G6 (holdout)"`.
  > **Update (2026-12-05, Loick): don't hide the paper P&L.** The paper book shows its mark, unrealized and realized P&L. Loick chose this knowing it counts as looking at HO-001 (origins after 2026-11-29). From then on, the paper book is an honest **forward test only while the frozen model (frozen-v1) and the rule (rule-v1) don't change**. Any change made after seeing its P&L must be logged, and it restarts the forward-test clock for the changed version. The research session records the holdout status in `docs/HOLDOUT_LEDGER.md`.

## 12. What the screens may claim (research 008 amendment 2, E-1203 and E-1204)
- **Buying at the ask loses at the median.** Buying at the show's cheapest SeatGeek ask and selling at the cheap-seat sale level a week later: -5.8% median with a one-week hold, -0.5% with the exit rule. The +3.6% and +8.7% assumed buying at the sale price.
- **At the ask, with a one-week hold, the formula picks worse than random shows.** Research's reading (untested): P19 flags shows whose ask sits high above recent sales, which is exactly when paying the ask hurts.
- **So, on IDEAS:**
  - never show +3.6%, +8.7% or "beats 7.5%" as expected profit;
  - word it "predicted rise in sale prices (tested); profit after paying the ask not supported yet";
  - show `unit_cost_ask` next to `pred_sale_price`, and flag rows where the ask is above the predicted sale price.
- **Where the formula is strongest now: holdings already owned** (when to sell), where the entry price no longer matters. **The build order changes:** HOLD first (on the paper book now, the real book once inventory is pulled), then TRACK, then IDEAS with the wording above.
- The section-level ask test can only run forward, through the paper book and the holdout.

## 10. Order (research session's estimate)
0. Now: `src/rules.py` (tested rule) and frozen model files for A2-1w and B-1w (about half a day). Then a **dry-run contract** from the development data (dated 2026-11-29, status shadow), so the screens can be built against real columns.
1. The daily scoring job (1 to 2 days), blocked on decision 1.
2. The linking module (half a day).
3. The Ticker backup: a new pre-registered study (several days), lowest priority.
