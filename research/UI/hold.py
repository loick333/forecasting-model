"""HOLD screen: what we hold, and whether the rule says sell or hold.

Reads the research contract only (ARCHITECTURE.md section 5 and v0.3 to v0.6):
    run.json, shows.csv, paper_holdings.csv, and holdings.csv when it exists (real book).
Writes one self-contained HTML page. The page embeds book data, so write it under data/
(git-ignored), never into the repo.

    python research/UI/hold.py <contract_dir> <out.html>
"""
import json
import sys
from pathlib import Path

import pandas as pd

SHOW_COLS = ["dataiq_event_id", "venue", "days_to_show", "contrib_lifecycle", "contrib_R5",
             "contrib_P19", "R5_R", "P19_R", "inputs_missing", "outside_training_range",
             "p_beat_hurdle", "ref_sale_price_7d", "ref_sale_q10_7d", "ask_get_in_sg",
             "model_status", "reason_text"]


def load(contract: Path) -> dict:
    run = json.loads((contract / "run.json").read_text())
    shows = pd.read_csv(contract / "shows.csv", usecols=SHOW_COLS + ["horizon"])
    shows = shows[shows.horizon == "1w"].drop(columns="horizon").rename(columns={"reason_text": "model_reason"})
    books = {}
    for name, file in (("paper", "paper_holdings.csv"), ("real", "holdings.csv")):
        if (contract / file).exists():
            h = pd.read_csv(contract / file)
            extra = shows.drop(columns=[c for c in shows if c in h.columns and c != "dataiq_event_id"])
            h = h.merge(extra, on="dataiq_event_id", how="left")
            books[name] = json.loads(h.to_json(orient="records"))
    return {"run": run, "books": books}


def main() -> None:
    contract, out = Path(sys.argv[1]), Path(sys.argv[2])
    data = load(contract)
    if "paper" not in data["books"]:
        sys.exit(f"No paper_holdings.csv in {contract}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(PAGE.replace("__DATA__", json.dumps(data).replace("</", "<\\/")), encoding="utf-8")
    print(f"Wrote {out} ({', '.join(f'{k}: {len(v)} lines' for k, v in data['books'].items())})")


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>HOLD: sell or hold what we own</title>
<style>
:root{--bg:#000;--panel:#0b0b0b;--line:#222;--text:#e6e6e6;--mute:#8a8a8a;--amber:#ffb000;--green:#3fbf6f;--red:#ff5c5c;--blue:#5aa9ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:13px/1.45 Consolas,"SFMono-Regular",Menlo,monospace}
header{display:flex;gap:16px;align-items:center;padding:8px 12px;border-bottom:1px solid var(--line);flex-wrap:wrap}
.tag{background:var(--amber);color:#000;font-weight:700;padding:1px 6px}
.mute{color:var(--mute)}
.switch button{background:none;border:1px solid var(--line);color:var(--text);font:inherit;padding:3px 10px;cursor:pointer}
.switch button.on{border-color:var(--amber);color:var(--amber)}
.switch button:disabled{color:#555;cursor:not-allowed}
.status{border:1px solid var(--amber);color:var(--amber);padding:2px 8px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));border-bottom:1px solid var(--line)}
.tile{padding:8px 12px;border-right:1px solid var(--line)}
.tile b{display:block;font-size:20px;font-variant-numeric:tabular-nums}
.tile small{color:var(--mute);display:block}
.tile .k{color:var(--mute);text-transform:uppercase;font-size:11px;letter-spacing:.04em}
table{border-collapse:collapse;width:100%}
th{color:var(--amber);text-align:right;font-weight:400;padding:4px 6px;border-bottom:1px solid var(--line);white-space:nowrap;cursor:help;position:sticky;top:0;background:var(--bg)}
td{text-align:right;padding:4px 6px;border-bottom:1px solid #141414;white-space:nowrap;font-variant-numeric:tabular-nums}
th.l,td.l{text-align:left}
tr.row{cursor:pointer}tr.row:hover td{background:#111}
.pos{color:var(--green)}.neg{color:var(--red)}
.sug{font-weight:700;padding:0 6px;border:1px solid}
.sug.sell_now{color:var(--red)}.sug.hold{color:var(--green)}.sug.no_view{color:var(--mute)}
.flag{color:var(--amber)}
tr.detail td{background:var(--panel);text-align:left;white-space:normal;padding:10px 16px}
.why{display:grid;grid-template-columns:200px 1fr 70px;gap:4px 10px;align-items:center;max-width:720px;margin:6px 0}
.bar{height:10px;position:relative;background:#151515}.bar i{position:absolute;top:0;bottom:0}
.banner{background:#3a2a00;color:var(--amber);padding:6px 12px;border-bottom:1px solid var(--amber)}
.notes{padding:10px 12px;color:var(--mute);font-size:12px;border-top:1px solid var(--line)}
.notes p{margin:4px 0}
</style></head><body>
<header>
  <span class="tag">HOLD</span><span>What we own: sell or hold</span>
  <span class="switch"><button id="b-paper">Paper book</button><button id="b-real">Real book</button></span>
  <span class="status" id="status"></span>
  <span class="mute" id="meta"></span>
</header>
<div class="banner" id="banner" hidden></div>
<section class="tiles" id="tiles"></section>
<table><thead><tr id="head"></tr></thead><tbody id="body"></tbody></table>
<div class="notes" id="notes"></div>
<script>
const D = __DATA__;
const R = D.run;
const money = v => v == null || isNaN(v) ? "" : (v < 0 ? "-" : "") + "$" + Math.abs(v).toLocaleString("en-US", {minimumFractionDigits: 2, maximumFractionDigits: 2});
const signed = v => v == null || isNaN(v) ? "" : (v > 0 ? "+" : v < 0 ? "-" : "") + "$" + Math.abs(v).toLocaleString("en-US", {minimumFractionDigits: 2, maximumFractionDigits: 2});
const pct = v => v == null || isNaN(v) ? "" : (v > 0 ? "+" : "") + v.toFixed(1) + "%";
const cls = v => v > 0 ? "pos" : v < 0 ? "neg" : "";
const day = s => (s || "").slice(0, 10);
const addDays = (s, n) => { if (n == null || isNaN(n)) return ""; const d = new Date(s + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const SUG = {sell_now: "SELL NOW", hold: "HOLD", no_view: "NO VIEW"};
const NOTIONAL = (R.paper && R.paper.notional_per_line) || 1000;

const COLS_PAPER = [
  ["#", "Row number. Click a row for the reasons.", "l"],
  ["Event", "The show. Paper lines are show level: every section together. Click for the venue and the reasons.", "l"],
  ["Suggestion", "From the tested exit rule (rule-v1): checks every 7 days; hold while the prediction is above 0; always sell at the last check at least 7 days before the show."],
  ["Pred. 1w", "Predicted change in the show's sale price over the next 7 days (model A2-1w). A forecast of sale prices, not of our profit."],
  ["Next check", "Date of the next weekly check, when the rule can say sell."],
  ["Show (days out)", "Date of the show, and days from the run date to it."],
  ["Held", "Days since the paper line was opened."],
  ["Cost (sale)", "Entry at the show's past-week sale level, the price the model was tested on."],
  ["Mark", "What the line is worth today on the sale basis: the show's past-week sale level."],
  ["Unreal. (sale)", "If sold at the mark today: after the 6.8% seller fee and 1% a month financing, minus cost. On day one it is only the fee to sell now."],
  ["Cost (ask)", "Entry at the show's cheapest SeatGeek ask: what buying would really have cost. Show-level cheapest ask, not the same seats."],
  ["Mark (cheap)", "Ask-basis mark: the past week's 10th-percentile sale, where a cheap ticket resells."],
  ["Unreal. (ask)", "If bought at the ask and sold at the cheap-seat level today, after fee and financing. Research (E-1203): paying the ask removed the buy edge."],
  ["", "Flags. ! = unusual inputs: outside the range the model was fitted on, so treat the size with caution."],
];
const COLS_REAL = [
  ["#", "Row number. Click a row for the reasons.", "l"],
  ["Event", "The show. The prediction is at show level; the line is one section and row.", "l"],
  ["Section · row", "Where the tickets are.", "l"],
  COLS_PAPER[2], COLS_PAPER[3], COLS_PAPER[4], COLS_PAPER[5],
  ["Held", "Days since purchase."],
  ["Qty", "Tickets on the line."],
  ["Cost each", "What we paid per ticket."],
  ["Mark", "What a ticket is worth today: the section's past-week sale level when it has at least 3 sales, else the show's. Blank when there are no recent sales. Not the terminal's B2B get-in mark."],
  ["Unreal. after fee", "If sold at the mark today: after the 6.8% seller fee and 1% a month financing, minus cost. Blank without a mark."],
  ["Our list price", "The owner's own asking price on the line, for reference."],
  COLS_PAPER[COLS_PAPER.length - 1],
];

let book = "paper";
const RANK = {sell_now: 0, hold: 1, no_view: 2};
function render() {
  const real = book === "real", COLS = real ? COLS_REAL : COLS_PAPER;
  const big = v => v == null ? 1e12 : v;
  const rows = (D.books[book] || []).slice().sort((a, b) => (RANK[a.suggestion] ?? 3) - (RANK[b.suggestion] ?? 3) || big(a.unrealized_after_fee) - big(b.unrealized_after_fee));
  document.getElementById("b-paper").classList.toggle("on", !real);
  document.getElementById("b-real").classList.toggle("on", real);
  document.getElementById("status").textContent = "SHADOW: suggestions only, nothing is bought or sold";
  document.getElementById("meta").textContent = `Run ${R.run_date} · data to ${day(R.data_cutoff_utc)} · ${R.model_version.split(" ")[0]} · ${R.rule_version.split(" ")[0]}${real ? "" : " · " + ((R.paper && R.paper.version) || "")}`;
  const ins = R.run_date <= "2026-11-29", ban = document.getElementById("banner");
  ban.hidden = !ins;
  ban.textContent = "IN-SAMPLE, LAYOUT ONLY: this run date is inside the frozen model's fitting window (development data to 2026-11-29). Its numbers flatter the model. Use it to check the screen, never as evidence.";

  const n = rows.length, cnt = k => rows.filter(r => r.suggestion === k).length;
  const sum = k => rows.reduce((s, r) => s + (r[k] || 0), 0);
  const nextCheck = rows.map(r => addDays(R.run_date, r.next_check_in_days)).filter(Boolean).sort()[0] || "none";
  const t = real ? [
    ["Lines", n, `${sum("quantity")} tickets, ${money(sum("total_cost"))} at cost`],
    ["Unrealized after fee", signed(sum("unrealized_after_fee")), `on the ${rows.filter(r => r.mark != null).length} of ${n} lines with a mark (recent sales)`, cls(sum("unrealized_after_fee"))],
    ["Sell now", cnt("sell_now"), "the rule says sell at today's check", cnt("sell_now") ? "neg" : ""],
    ["Hold", cnt("hold"), "prediction above 0, or first week"],
    ["No view", cnt("no_view"), "under 15 days out, too few sales, or not linked"],
    ["Next check", nextCheck, "weekly checks only"],
  ] : [
    ["Lines", n, `${money(n * NOTIONAL)} at cost, ${money(NOTIONAL)} each`],
    ["Unrealized, sale basis", signed(sum("unrealized_after_fee")), rows.every(r => r.days_held === 0) ? "day one: after the 6.8% fee to sell now" : "after fee and financing, at the past-week sale level", cls(sum("unrealized_after_fee"))],
    ["Unrealized, ask basis", signed(sum("unrealized_after_fee_ask_basis")), "if bought at the cheapest ask and sold at the cheap-seat level", cls(sum("unrealized_after_fee_ask_basis"))],
    ["Sell now", cnt("sell_now"), "the rule says sell at today's check", cnt("sell_now") ? "neg" : ""],
    ["Hold", cnt("hold"), cnt("no_view") ? `${cnt("no_view")} with no view` : "prediction above 0, or first week"],
    ["Next check", nextCheck, "weekly checks only"],
  ];
  document.getElementById("tiles").innerHTML = t.map(([k, v, s, c]) => `<div class="tile"><span class="k">${k}</span><b class="${c || ""}">${v}</b><small>${s}</small></div>`).join("");
  document.getElementById("head").innerHTML = COLS.map(([h, tip, a]) => `<th class="${a || ""}" title="${tip}">${h}</th>`).join("");

  const body = document.getElementById("body");
  body.innerHTML = rows.map((r, i) => {
    const common = `<td><span class="sug ${r.suggestion}">${SUG[r.suggestion] || r.suggestion}</span></td>
      <td class="${cls(r.pred_change_pct)}">${pct(r.pred_change_pct)}</td>
      <td>${addDays(R.run_date, r.next_check_in_days)}</td>
      <td>${day(r.event_date)} <span class="mute">(${r.days_to_show != null ? r.days_to_show : ""})</span></td><td>${r.days_held}</td>`;
    const flag = `<td class="flag" title="${r.outside_training_range ? "Unusual inputs: treat the size with caution" : ""}">${r.outside_training_range ? "!" : ""}</td>`;
    const cells = real
      ? `<td class="l">${i + 1}</td><td class="l">${r.artist}</td><td class="l">${r.section || ""}${r.row ? " · " + r.row : ""}</td>${common}
         <td>${r.quantity}</td><td>${money(r.unit_cost)}</td><td>${money(r.mark)}</td><td class="${cls(r.unrealized_after_fee)}">${signed(r.unrealized_after_fee)}</td><td>${money(r.list_price)}</td>${flag}`
      : `<td class="l">${i + 1}</td><td class="l">${r.artist}</td>${common}
         <td>${money(r.unit_cost)}</td><td>${money(r.mark)}</td><td class="${cls(r.unrealized_after_fee)}">${signed(r.unrealized_after_fee)}</td>
         <td>${money(r.unit_cost_ask)}</td><td>${money(r.mark_ask_basis)}</td><td class="${cls(r.unrealized_after_fee_ask_basis)}">${signed(r.unrealized_after_fee_ask_basis)}</td>${flag}`;
    return `<tr class="row" data-i="${i}">${cells}</tr><tr class="detail" id="d${i}" hidden><td colspan="${COLS.length}">${detail(r)}</td></tr>`;
  }).join("");
  body.querySelectorAll("tr.row").forEach(tr => tr.onclick = () => { const d = document.getElementById("d" + tr.dataset.i); d.hidden = !d.hidden; });

  document.getElementById("notes").innerHTML = [
    `<b>How to read this.</b> The model forecasts the change in what tickets <i>sell</i> for, at show level. It passed the walk-forward test; the holdout after 29 Nov is being watched (D-064). The suggestion comes from the exit rule, which was tested on paper and is still a candidate. When the model predicts a fall, competing sellers tend to cut their prices (research E-1208).`,
    real ? `<b>Real book.</b> Lines bought before the run date. Marked at the section's past-week sale level when it has at least 3 sales, else the show's; lines without recent sales have no mark and no P&L. This is not the terminal's B2B get-in mark, so the P&L differs from INV.`
         : `<b>Two bases.</b> Sale basis: bought and valued at the show's past-week sale level, as tested. Ask basis: bought at the cheapest ask and valued at the cheap-seat sale level. When the two disagree, the ask basis is closer to what buying really costs.`,
    `<b>Honest test.</b> This is a forward test only while frozen-v1, rule-v1 and paper-v2 are unchanged. Any change made after seeing this P&L is logged and restarts the clock.`,
    `<b>Fees.</b> Seller fee ${R.seller_fee_pct}% of the sale price; financing 1% a month on cost.`,
  ].map(p => `<p>${p}</p>`).join("");
}

function detail(r) {
  const parts = [["Time to the show (lifecycle)", r.contrib_lifecycle], ["Listings change last week (R5)", r.contrib_R5], ["Sales vs cheapest ask (P19)", r.contrib_P19]];
  const max = Math.max(1, ...parts.map(p => Math.abs(p[1] || 0)));
  const bars = parts.map(([k, v]) => {
    v = v || 0; const w = Math.abs(v) / max * 50;
    return `<span>${k}</span><span class="bar"><i style="left:${v < 0 ? 50 - w : 50}%;width:${w}%;background:${v < 0 ? "var(--red)" : "var(--green)"}"></i></span><span class="${cls(v)}">${v > 0 ? "+" : ""}${v.toFixed(1)}</span>`;
  }).join("");
  const total = parts.reduce((s, p) => s + (p[1] || 0), 0);
  const head = `<div><b>${r.event_name || r.artist}</b><span class="mute">${r.venue ? " · " + r.venue : ""} · ${day(r.event_date)} · ${r.opened_on ? "opened " + r.opened_on : "bought " + day(r.purchase_date)} · ${r.section || ""}</span></div>
    <div><b>Rule:</b> ${r.reason_text || ""}</div>`;
  if (r.pred_change_pct == null) return head + `<div class="mute">No prediction today for this show (not scoreable or not linked). Mark: ${r.mark_basis || r.mark_status || "none"}</div>`;
  return head + `<div><b>Model:</b> ${r.model_reason || "no prediction today"} <span class="mute">(${r.model_status || ""})</span></div>
    <div class="why">${bars}<span><b>Prediction</b></span><span class="mute">parts add up to the prediction, in log points x100</span><span class="${cls(total)}">${total > 0 ? "+" : ""}${total.toFixed(1)} = ${pct(r.pred_change_pct)}</span></div>
    <div class="mute">Chance of a rise above the 7.5% hurdle (model B): ${r.p_beat_hurdle != null ? Math.round(r.p_beat_hurdle * 100) + "%" : "n/a"} · past-week sale level ${money(r.ref_sale_price_7d)} · cheap-seat level ${money(r.ref_sale_q10_7d)} · cheapest ask ${money(r.ask_get_in_sg)} · mark: ${r.mark_status || r.mark_basis || ""}${r.outside_training_range ? " · <span class='flag'>unusual inputs: treat the size with caution</span>" : ""}</div>`;
}

document.getElementById("b-paper").onclick = () => { book = "paper"; render(); };
const real = document.getElementById("b-real");
if (D.books.real) real.onclick = () => { book = "real"; render(); };
else { real.disabled = true; real.title = "Waiting for the inventory pull (D-063): read-only, explicit columns, local only."; }
render();
</script></body></html>
"""

if __name__ == "__main__":
    main()
