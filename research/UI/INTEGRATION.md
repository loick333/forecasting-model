# Adding buy and sell suggestions to the terminal: brief for the terminal's agent

**From:** Loick's research repository (`github.com/loick333/forecasting-model`, branch `ui/app`). **For:** the agent that maintains the company terminal (`app.bas-canada.ca`, "RBC Terminal"), and the owner who approves the change. **Version:** 1.3, 2026-12-06 (first live run published: run date 2026-12-04).

## 1. What Loick wants, in one paragraph
Loick's research team built statistical models of resale ticket prices. Every morning they score every live show and produce **suggestions**: which tickets we hold should be sold, and which shows look like buys. The ask is to add **three new functions to the terminal**, in its existing style (command bar, numbered rows, linked panels, header tooltips):

| Command | Panel | One line |
|---|---|---|
| `HOLD` | Sell or hold | For every line in our inventory: sell now, hold, or no view, with the reason |
| `IDEAS` | Buy ideas | Live shows the model expects to rise, with an honest warning about paying the ask |
| `TRACK` | Track record | Did each morning's run work, and how did past suggestions turn out |

Working standalone versions of `HOLD` and `TRACK` already exist (section 7). They show exactly what to display and how to word it.

## 2. Ground rules (please keep all of them)
1. **The terminal only displays.** The models and the buy and sell rule run in the research repository. The terminal must **not** re-compute predictions or re-implement the rule. It reads the daily files (section 3) and shows them. If a number looks wrong, report it, don't patch it.
2. **Nothing is bought or sold automatically.** Suggestions never feed snipes, snipe prices, the buy queue (ACO), listings or prices. A user acts on a suggestion by hand, through the terminal's existing functions.
3. **Shadow labels stay visible.** Every panel shows the run's `status` from `run.json` (currently `shadow`: suggestions only, being tested on paper). Each row shows `model_status`.
4. **Honest wording on buys.** Never show an expected **profit** on a buy idea. The model forecasts a rise in **sale prices**. A research test found that buying at the cheapest **ask** removed the edge (research E-1203). Use: "predicted rise in sale prices (tested); profit after paying the ask not supported yet".
5. **Flags are shown, not hidden:** `outside_training_range = 1` shows "unusual inputs: treat the size with caution". `suggestion = no_view` is shown as "no view", not dropped.

## 3. Where the data comes from
- **Each morning** the research job pulls the market data, scores every live show and writes a dated folder. It runs outside the terminal's busy window (not 06:45 to 07:30 Toronto time). `run.json` is written **last**, so a folder without `run.json` is incomplete: skip it.
- **Location:** branch **`predictions`** of the GitHub repository. It's an orphan branch holding only a `README.md` and the dated folders, **at the root of the branch** (e.g. `2026-12-04/`), none of the research history. The first live folder is `2026-12-04/` (commit 5c66844).
  - Each run adds a folder `<YYYY-MM-DD>/`: `run.json`, `shows.csv`, `sections.csv`, `section_values.csv`, `paper_trades.csv`, `paper_holdings.csv`, `outcomes.csv`. No owner data.
  - The commit message carries `run_date`, `model_version`, `rule_version` and the research commit (also in `run.json.git_commit`).
  - The **inventory suggestions** (`holdings.csv`) contain the owner's book and are **not** on GitHub. See section 6, open item 1.
- **Folders can change after their first commit:** outcomes and `run.json` of earlier dates are re-published as late sales arrive (provisional to final). Re-read recent folders on each pull; don't cache them forever.
- **Timing:** for now a run happens when Loick starts it (it needs a fresh company snapshot), not on a fixed schedule. Use the newest folder with a `run.json` and show its `run_date` prominently.
- **Times in `run.json`:** `data_cutoff_utc` is the newest *recording* time used; `newest_sale_time_utc` is the newest sale time.
- **Reading it:** clone the `predictions` branch read-only and `git pull` it, then load the newest dated folder with a `run.json`. Never write to the repository.

## 4. The files (the contract)
**Units:** prices in DataIQ's currency as reported (mostly USD). Whether they include buyer fees isn't documented by DataIQ. `*_pct` columns are percent. `contrib_*` are log points x100, and they add up exactly to the prediction.

**`run.json`** (one per run): `run_date`, `data_cutoff_utc`, `status`, `model_version`, `rule_version`, `git_commit`, `seller_fee_pct` (6.8), `hurdle_1w_pct` (7.5), `holdout`, `warnings`, row counts, and a `paper` block. Show the versions and the status in each panel's header.

**`shows.csv`** (one row per live show and horizon; use `horizon = "1w"` for everything; `1d` rows are informational only):

| Column | Meaning |
|---|---|
| `dataiq_event_id`, `company_event_id`, `ticketmaster_id`, `link_status` | Keys. `company_event_id` is the terminal's `events.id`. `link_status` other than `agree`, `tm_only` or `aq_only` means no view |
| `artist`, `event_name`, `venue`, `event_date`, `days_to_show` | The show |
| `pred_change_pct` | Predicted change in what tickets **sell** for (same seats), next 7 days against the past 7 days |
| `p_beat_hurdle` | Chance of a rise above 7.5% (the round-trip cost) |
| `ref_sale_price_7d`, `ref_sale_q10_7d`, `pred_sale_price` | Past-week average sale, past-week cheap-seat (10th percentile) sale, predicted sale price |
| `ask_get_in_sg` | Show-level cheapest ask on SeatGeek (not the same seats; information only) |
| `contrib_lifecycle`, `contrib_R5`, `contrib_P19` | The reasons: time to the show, change in listings last week, sales against the cheapest ask |
| `outside_training_range`, `inputs_missing`, `model_status` | Flags and status |
| `suggestion` | `buy_candidate`, `watch` (top fifth, a label), `neutral`, `avoid` (bottom fifth, a label), `no_view`; `info_only` on 1d rows |
| `reason_text` | One plain sentence, ready to display |

**`sections.csv`**: history only, **not a forecast** (the section model failed its test). Columns: `sales_28d`, `median_sale_28d`, `premium_vs_show_pct`, `premium_vs_comparables_pct`. Label it "history, not a forecast" if shown.

**`section_values.csv`** (added with the daily run; the buy signal for `IDEAS`):
- **Columns:** `dataiq_event_id`, `section`, `ask_aq_b2b` (the section's cheapest B2B ask, from the last snapshot before the run), `section_sale_level_7d` (geometric mean of the past week's sales, at least 3), `fair_value_after_fee`, `cheap_for_section` (the ask is below fair value after the 6.8% fee and a week's financing), `label` ("first-look test only").
- **Coverage:** only about 16% of B2B section labels match a DataIQ section with recent sales, so most sections are blank. Show blank as "no section data", not as "not cheap".

**`holdings.csv`** (one row per inventory line; **not on GitHub**):
- **Keys:** `inventory_id` (Indy inventory id), `dataiq_event_id`, `link_status`, `section`, `row`.
- **The line:** `quantity`, `unit_cost`, `total_cost`, `list_price`, `purchase_date`, `days_held`, `days_to_show`.
- **Value:** `mark` and `mark_basis` (the section's past-week sale level when there are at least 3 sales, else the show's), `value_sell_now`, `unrealized_after_fee`.
- **The suggestion:** `pred_change_pct`, `value_hold_1w`, `suggestion` (`sell_now`, `hold`, `no_view`), `next_check_in_days`, `reason_text`.

**`paper_trades.csv` and `paper_holdings.csv`**: a fake inventory that books the trades the rule would make, $1,000 per line, valued two ways (bought at the past-week sale level, or at the cheapest ask). Same layout as the real book plus `book = "paper"`. It's the live test of the rule.

**`outcomes.csv`**: written once a show's 7-day window has passed. `realized_change_pct` (same definition as the prediction), `realizable` (enough sales to measure), `status` (`provisional` for 21 days because some sales arrive late, then `final`).

**Linking to the terminal's ids:** `company_event_id` = `events.id`. Inventory `pos_event_id` = the B2B (Automatiq) event id = DataIQ `b2b_id`. That's how the research links 94 of 96 active lines.

## 5. The three functions

### `HOLD`: sell or hold (build first: the models are strongest here)
- **Switch:** "Real book" (`holdings.csv`) and "Paper book" (`paper_holdings.csv`).
- **Summary strip:** lines; unrealized after fee; count of sell now, hold and no view; date of the next weekly check. On a line's first day, unrealized is only the 6.8% fee to sell now: label it "after the 6.8% fee to sell now".
- **Rows, in this order:**
  - `#`, event, section and row;
  - **suggestion** (SELL NOW red, HOLD green, NO VIEW grey), predicted 1-week change, next check date;
  - show date (days out), days held;
  - cost, mark, unrealized.
  - Sort: sell now first.
- **Row detail** (Enter or click): `reason_text`; the three contributions as bars that add up to the prediction; chance above 7.5%; past-week and cheap-seat sale levels; mark basis.
- **Why a predicted fall means sell** (research amendment 4, E-1208 and E-1209): following the same B2B listings for a week, sellers cut prices by 4.4% where the model predicted a fall, against 0.8% where it predicted a rise. A predicted fall means competing sellers are cutting.
- **The rule, for the help page:** checks every 7 days; hold while the predicted next-week change is above 0; sell when it falls below 0; always sell at the last check at least 7 days before the show.
- **Links:** sets artist and event; a row number opens `EVT` on that show, like `INV`.

### `IDEAS`: buy ideas
- **The most useful buy signal is section value, not the forecast** (research amendment 3, E-1205 to E-1207):
  - **The rule:** buy a section's cheapest B2B ask only when it sits below that section's past-week sale price, with room for the 6.8% fee and a week's financing.
  - **Result:** median +2.0%, mean +5.2% (188 trades, 71 shows, one week of entries, provisional). Buying the cheapest ask blindly lost a median 7.3%.
  - **The forecast on top** adds almost nothing.
  - **How to show it:** a "cheap for its section (first-look test only)" column, from `section_values.csv` (`cheap_for_section`, with the ask and the fair value beside it). Until that file exists, leave the column out.
- **Rows:** `shows.csv`, `horizon = "1w"`, `suggestion` in (`buy_candidate`, `watch`). Sort by `p_beat_hurdle`.
- **Columns:** show, date, days out, predicted change in sale price, chance above 7.5%, past-week sale level, predicted sale price, **cheapest ask beside it**, flag when the ask is above the predicted sale price, unusual-inputs flag, the reason.
- **Fixed banner:** "Predicted rise in sale prices (tested). Profit after paying the ask is not supported yet."
- **Links:** sets artist and event; a row number opens `EVT`, then the user checks `SECT` and `LIST` for real buyable prices.

### `TRACK`: track record
- **Health of each run:** finished, data up to, shows scored of all shows, suggestion counts, link conflicts, warnings.
- **Hit rates at 1 week by suggestion:** suggested, realizable, rose, beat 7.5%, direction right, median predicted and realized, how many are still provisional. Mark groups under 30 rows "too few to judge".
- **The rank match** between predicted and realized change (IC).
- **Each day's buy candidates** against what happened, and the paper ledger.
- **Banner:** runs dated on or before 2026-11-29 are inside the model's fitting window, so show "in-sample, layout only".

## 6. Open items (Loick decides; please don't settle them in code)
1. **How `holdings.csv` reaches the terminal,** since it holds the owner's book and stays off GitHub. Options:
   - (a) the research job writes it to a table in the company database, which needs a role that can write;
   - (b) the terminal reads it from a shared folder;
   - (c) the research commits a reduced file with no prices (`inventory_id`, `suggestion`, `pred_change_pct`, `next_check_in_days`, `days_held`, `mark_basis`, `reason_text`), and the terminal joins it to its own inventory for cost and mark. The research session has no technical objection.
  - **With (c), two notes:**
    - The terminal's P&L will differ from the research's if it values at its own B2B get-in. That's fine if the label says which mark is shown. The suggestion itself doesn't depend on the mark: rule-v1 uses days held, days to show and the predicted change only.
    - **Privacy, for the owner:** even without prices, the file shows how many lines the owner holds, when they were bought, and the model's view on each. That's harmless in a private repo, but it's his call.
2. **Section-level buy prices:** the first-look test is done (research amendment 3). `section_values.csv` arrives with the daily run. Until then, `entry_check` reads "not computed".

## 7. Reference implementations (same files, standalone pages)
On branch `ui/app`, in `research/UI/`:
- `hold.py`: builds the `HOLD` page. Copy its column order, tooltips, labels and summary strip.
- `track.py`: builds the `TRACK` page.
- `ARCHITECTURE.md`: the design and its history (why each rule and label exists).

Run them against a run folder:
```
python research/UI/hold.py <run folder> out/hold.html
python research/UI/track.py <folder of run folders> out/track.html
```
Sample folders are not on GitHub. Loick can share one privately if the terminal's agent needs to see real rows before the first live run.

## 8. Questions
Ask Loick. The research session (models, data, files) and the UI session (screens, this brief) answer through him.
