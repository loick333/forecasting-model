# Buy and sell suggestions: architecture (draft v0.1, 2026-12-05)

**Problem statement (Loick):** what user interface should be built to use the research team's models to easily suggest which tickets to buy and which tickets in our inventory to sell, using only the data available?

**Readers:** Loick; the research session (owns DataIQ pulls and the models); the agent that runs the company terminal (`app.bas-canada.ca`). **Decisions:** D-060, D-061.

## 1. The idea in one paragraph
The models run in **one place only**: this repository. Each morning, after the DataIQ pull, a scoring job applies the frozen Stage 5 models and the buy/sell rule, and writes a small set of **prediction files with a fixed format (the contract)**. Every screen, our prototype first and the terminal later, only **reads** those files and displays them. No screen re-computes a model or re-implements the rule. So the research can change a model without touching the website, and the website can change its look without touching the research.

## 2. The flow
```
DataIQ API ----(morning pull: research runner only, 1 call per 3.1 s, lock file)----> data/raw/dataiq-daily/<date>/
Company database (read-only) ----(inventory lines, B2B section prices = the mark)------+
                                                                                        |
                                                                                        v
                            daily scoring job (research repo)
                            frozen model vN  +  rule vN  +  point-in-time feature build
                                                                                        |
                                                                                        v
                            THE CONTRACT: predictions/<date>/run.json, shows.csv, sections.csv
                                          + holdings.csv (inventory lines, never on GitHub)
                                                   |                                  |
                          committed to git before outcomes                    read by the screens
                          (the forward test = the TRACK record)                       |
                                                                       +--------------+---------------+
                                                                       v                              v
                                                       UI prototype (this repo, now)     terminal functions (later,
                                                                                         owner's approval): HOLD, IDEAS, TRACK
```

## 3. Who owns what
| Piece | Owner | Notes |
|---|---|---|
| Morning DataIQ pull | Research session | One runner at a time (D-056). Uses yesterday's complete daily row; today's row is a partial reading |
| Feature build, models, rule | Research session | Frozen, versioned, unit-tested. The rule lives in code (e.g. `src/rules.py`), not in any screen |
| Scoring job and the contract files | Research session | Writes `run.json` last, so a reader never sees half a run |
| Inventory and mark | Company database, read-only | Inventory: `indy_inventories`. Mark: B2B get-in in the section (`b2b_price_ticks`), as the terminal defines it |
| UI prototype | UI session (`ui/app`) | Reads the contract only |
| Terminal functions | The terminal's agent, with the owner's approval | Same contract, same labels |

## 4. The contract (v0, to agree with the research session)
**`run.json`**: `run_date`, `data_cutoff_utc` (newest sale used), `dataiq_pull_id`, `model_version`, `rule_version`, `git_commit`, `status` (`shadow` until Stage 6 passes), row counts, warnings (e.g. shows missing data).

**`shows.csv`** (one row per live show and horizon):
- keys: `run_date`, `dataiq_event_id`, `company_event_id`, `ticketmaster_id`, `artist`, `event_name`, `venue`, `event_date`, `days_to_show`, `horizon` (`1d` or `1w`);
- prediction: `pred_change_pct` (expected change in the sale price, same seats), `p_beat_hurdle` (chance of a rise above 7.5%);
- reasons: each input and its contribution in points (e.g. `R5_R`, `contrib_R5`, `P19_R`, `contrib_P19`, missing flags), and `reason_text`, one plain sentence;
- prices: `b2b_get_in` (what we would pay now), `breakeven_sell` (the sale price needed to cover fees and interest);
- `suggestion`: `buy_candidate`, `watch`, `avoid` or `no_view`.

**`sections.csv`** (one row per show, section and horizon): `pred_rel_change_pct` (section against its show, model Z3), `Z3`, `contrib_Z3`, `reason_text`.

**`holdings.csv`** (one row per inventory line; contains the owner's book, so **never committed** and delivered only to the screens): `inventory_id`, event and section keys, `quantity`, `unit_cost`, `mark`, `unrealized_after_fee`, `pred_change_pct` (show plus section), `value_hold_1w`, `value_sell_now`, `suggestion` (`sell_now`, `hold`, `no_view`), `reason_text`.

## 5. The rule (v0: defaults for Loick to set; every suggestion is labelled "shadow")
- **Sell now:** the expected 1-week change for the line (show plus section) is below a threshold, by default the bottom fifth of the morning's shows (about -4% in sample), and selling now at the mark after the 6.8% fee beats holding at the expected price.
- **Buy candidate:** the chance of a rise above 7.5% is at least 50%, or the expected rise is above 7.5%. In sample this was rare (9 cases at 1 week), so most mornings will show none; the next tier is shown as `watch`.
- **Avoid:** bottom fifth; never a buy.
- **No view:** inputs missing (thin sales), or the event cannot be linked.
- Nothing in this flow buys. Suggestions never feed snipes or the buy queue (ACO).

## 6. Delivering the contract to the terminal (later; options)
1. **Git (recommended to start):** the terminal's agent gets read access to this GitHub repo and reads `predictions/<date>/` (shows and sections only). Simple, versioned, and the commit history is the forward-test record.
2. **A table in the company database,** written by a dedicated write role for the research job. Cleanest for the terminal, but needs the owner's approval and a role that can write.
3. **A shared folder.** Simplest, least traceable.

`holdings.csv` does not go to GitHub in any option: the terminal already has the inventory, so it can join `shows.csv` and `sections.csv` to its own lines with the same rule, **or** read `holdings.csv` from option 2 or 3.

## 7. Backup feed
If DataIQ access or its terms fall through (Q-012), the research refits the same models on Vivid and StubHub inputs from the company database (Ticker). The contract does not change; `run.json` names the feed.

## 8. Open questions
1. DataIQ terms: is a private ranking for the business allowed (Q-012, item 6)?
2. The rule's thresholds (section 5), for Loick.
3. Linking: DataIQ events to company events to inventory lines (DataIQ carries Ticketmaster and Vivid IDs; not yet verified).
4. The mark for sell suggestions: the terminal's B2B get-in, or the sale-price rule of Q-015?
5. Delivery option (section 6), with the owner.
