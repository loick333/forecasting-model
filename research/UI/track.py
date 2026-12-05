"""TRACK screen: did the morning runs work, and how did the suggestions turn out?

Reads every run folder under a root (each holds the research contract: run.json, shows.csv,
outcomes.csv, paper_trades.csv). Realized outcomes are shown (D-065, Loick: hit rates shown
now). Writes one self-contained HTML page under data/ (git-ignored).

    python research/UI/track.py <runs_root> <out.html>
"""
import json
import sys
from pathlib import Path

import pandas as pd

HURDLE_PCT = 7.5
MIN_N = 30  # below this, a hit rate is shown but labelled "too few to judge"
ORDER = ["buy_candidate", "watch", "neutral", "avoid"]


def group_stats(g: pd.DataFrame) -> dict:
    r = g[g.realizable == 1]
    n = len(r)
    return {
        "suggested": len(g), "realized": n,
        "rose": (r.realized_change_pct > 0).mean() if n else None,
        "beat_hurdle": (r.realized_change_pct > HURDLE_PCT).mean() if n else None,
        "direction_hit": ((r.realized_change_pct > 0) == (r.pred_change_pct > 0)).mean() if n else None,
        "median_pred": r.pred_change_pct.median() if n else None,
        "median_realized": r.realized_change_pct.median() if n else None,
        "provisional": int((r.status != "final").sum()),
    }


def one_run(d: Path) -> dict:
    run = json.loads((d / "run.json").read_text())
    shows = pd.read_csv(d / "shows.csv", usecols=["dataiq_event_id", "artist", "event_date", "days_to_show",
                                                  "horizon", "pred_change_pct", "p_beat_hurdle",
                                                  "outside_training_range", "suggestion", "link_status"])
    out = {"run": run, "health": health(run, shows), "hits": {}, "buys": [], "paper": []}
    if (d / "outcomes.csv").exists():
        o = pd.read_csv(d / "outcomes.csv", usecols=["dataiq_event_id", "horizon", "realized_change_pct",
                                                     "realizable", "n_sales_after", "status"])
        m = shows.merge(o, on=["dataiq_event_id", "horizon"], how="inner")
        for h, gh in m.groupby("horizon"):
            gh = gh[gh.suggestion != "no_view"]
            rows = {s: group_stats(gh[gh.suggestion == s]) for s in ORDER if (gh.suggestion == s).any()}
            if h == "1d":
                rows = {"info_only": group_stats(gh)}
            else:
                rows["all scored"] = group_stats(gh)
            sc = gh[gh.realizable == 1]
            ic = sc.pred_change_pct.corr(sc.realized_change_pct, method="spearman") if len(sc) > 2 else None
            out["hits"][h] = {"rows": rows, "ic": ic}
        b = m[(m.horizon == "1w") & (m.suggestion == "buy_candidate")]
        out["buys"] = json.loads(b.to_json(orient="records"))
    if (d / "paper_trades.csv").exists():
        out["paper"] = json.loads(pd.read_csv(d / "paper_trades.csv").to_json(orient="records"))
    return out


def health(run: dict, shows: pd.DataFrame) -> dict:
    w = shows[shows.horizon == "1w"]
    return {"shows": len(w), "scored": int((w.suggestion != "no_view").sum()),
            "suggestions": w.suggestion.value_counts().to_dict(),
            "link_conflict": int((w.link_status == "conflict").sum()),
            "warnings": run.get("warnings", [])}


def main() -> None:
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    runs = [one_run(d) for d in sorted(root.iterdir(), reverse=True) if (d / "run.json").exists()]
    if not runs:
        sys.exit(f"No run folders under {root}")
    out.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps({"runs": runs, "hurdle": HURDLE_PCT, "min_n": MIN_N}, default=str).replace("</", "<\\/")
    out.write_text(PAGE.replace("__DATA__", data), encoding="utf-8")
    print(f"Wrote {out} ({len(runs)} runs)")


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>TRACK: how the suggestions turned out</title>
<style>
:root{--bg:#000;--panel:#0b0b0b;--line:#222;--text:#e6e6e6;--mute:#8a8a8a;--amber:#ffb000;--green:#3fbf6f;--red:#ff5c5c}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:13px/1.45 Consolas,"SFMono-Regular",Menlo,monospace}
header{display:flex;gap:16px;align-items:center;padding:8px 12px;border-bottom:1px solid var(--line);flex-wrap:wrap}
.tag{background:var(--amber);color:#000;font-weight:700;padding:1px 6px}
.mute{color:var(--mute)}
select{background:#000;color:var(--text);border:1px solid var(--line);font:inherit;padding:2px 6px}
.status{border:1px solid var(--amber);color:var(--amber);padding:2px 8px}
.banner{background:#3a2a00;color:var(--amber);padding:6px 12px;border-bottom:1px solid var(--amber)}
h2{color:var(--amber);font-size:12px;font-weight:400;text-transform:uppercase;letter-spacing:.05em;margin:0;padding:10px 12px 4px}
p.sub{margin:0 12px 6px;color:var(--mute);font-size:12px}
table{border-collapse:collapse;width:100%;margin-bottom:6px}
th{color:var(--amber);text-align:right;font-weight:400;padding:4px 8px;border-bottom:1px solid var(--line);white-space:nowrap;cursor:help}
td{text-align:right;padding:4px 8px;border-bottom:1px solid #141414;white-space:nowrap;font-variant-numeric:tabular-nums}
th.l,td.l{text-align:left}
.pos{color:var(--green)}.neg{color:var(--red)}.warn{color:var(--amber)}
.ok{color:var(--green)}
.notes{padding:10px 12px;color:var(--mute);font-size:12px;border-top:1px solid var(--line)}
.notes p{margin:4px 0}
</style></head><body>
<header><span class="tag">TRACK</span><span>How the suggestions turned out</span>
<label class="mute">Run <select id="pick"></select></label>
<span class="status">SHADOW: nothing is bought or sold</span><span class="mute" id="meta"></span></header>
<div class="banner" id="banner" hidden></div>
<div id="main"></div>
<div class="notes">
<p><b>Rose</b>: the share of shows whose same-seats sale price went up over the window. <b>Beat 7.5%</b>: rose by more than the cost of a round trip (6.8% seller fee plus financing). <b>Direction right</b>: the model's sign (up or down) matched what happened.</p>
<p><b>Rank match (IC)</b>: rank correlation between predicted and realized change across shows, from -1 to +1; 0 means the ranking is no better than chance.</p>
<p><b>Realizable</b>: only shows with at least 5 matched sales before and after (3 at 1 day) get a realized change; the rest are counted as suggested but not scored. <b>Provisional</b>: about 10% of sales are recorded late, so results can move for 21 days, then they are final.</p>
<p><b>Honest test</b>: a forward test only while frozen-v1, rule-v1 and paper-v2 are unchanged. Any change after seeing these numbers is logged and restarts the clock.</p>
</div>
<script>
const D = __DATA__;
const pc = v => v == null ? "" : Math.round(v * 100) + "%";
const pp = v => v == null ? "" : (v > 0 ? "+" : "") + Number(v).toFixed(1) + "%";
const sg = v => v == null ? "" : (v > 0 ? "+" : v < 0 ? "-" : "") + "$" + Math.abs(v).toFixed(2);
const cls = v => v > 0 ? "pos" : v < 0 ? "neg" : "";
const NAMES = {buy_candidate: "Buy candidate", watch: "Watch (top fifth, label)", neutral: "Neutral", avoid: "Avoid (bottom fifth, label)", info_only: "All scored (informational)", "all scored": "All scored"};
const th = cols => "<tr>" + cols.map(([h, t, a]) => `<th class="${a || ""}" title="${t}">${h}</th>`).join("") + "</tr>";

const pick = document.getElementById("pick");
pick.innerHTML = D.runs.map((r, i) => `<option value="${i}">${r.run.run_date}</option>`).join("");
pick.onchange = () => render(+pick.value);

function render(i) {
  const x = D.runs[i], R = x.run, H = x.health;
  document.getElementById("meta").textContent = `data to ${String(R.data_cutoff_utc).slice(0, 10)} · ${R.model_version.split(" ")[0]} · ${R.rule_version.split(" ")[0]}`;
  const ban = document.getElementById("banner");
  ban.hidden = R.run_date > "2026-11-29";
  ban.textContent = "IN-SAMPLE, LAYOUT ONLY: this run date is inside the frozen model's fitting window (development data to 2026-11-29). Its hit rates flatter the model. Use it to check the screen, never as evidence.";

  let h = `<h2>Health of the ${R.run_date} run</h2><table>${th([["Check","","l"],["Result","","l"]])}`;
  const s = H.suggestions;
  h += [["Run finished", `<span class="ok">yes</span> · status: ${R.status}`],
        ["Data up to", String(R.data_cutoff_utc)],
        ["Shows scored (1 week)", `${H.scored.toLocaleString()} of ${H.shows.toLocaleString()} <span class="mute">(the rest: too few sales last week, or under 15 days out)</span>`],
        ["Suggestions (1 week)", ["buy_candidate","watch","neutral","avoid","no_view"].map(k => `${NAMES[k] ? NAMES[k].split(" (")[0] : "No view"} ${s[k] || 0}`).join(" · ")],
        ["Link conflicts", `<span class="${H.link_conflict ? "warn" : ""}">${H.link_conflict}</span> <span class="mute">(DataIQ and company ids disagree: no view)</span>`],
        ["Warnings", H.warnings.length ? H.warnings.map(w => `<div class="warn">${w}</div>`).join("") : "none"]]
    .map(([a, b]) => `<tr><td class="l">${a}</td><td class="l">${b}</td></tr>`).join("") + "</table>";

  for (const hz of ["1w", "1d"]) {
    const t = x.hits[hz];
    h += `<h2>${hz === "1w" ? "Hit rates, 1 week (forward test, frozen-v1 / rule-v1)" : "Hit rates, 1 day (informational: the 1-day model is marginal)"}</h2>`;
    if (!t) { h += `<p class="sub">No ${hz} outcomes yet: the window has not closed in the data.</p>`; continue; }
    h += `<p class="sub">Rank match (IC) across all scored shows: <b class="${cls(t.ic)}">${t.ic == null ? "n/a" : t.ic.toFixed(2)}</b></p><table>` + th([
      ["Suggestion","","l"],["Suggested","Shows given this suggestion"],["Realized","Shows with enough sales before and after to measure"],
      ["Rose","Share whose sale price went up"],["Beat 7.5%","Share that rose more than the round-trip cost"],["Direction right","Share where the predicted sign matched"],
      ["Median predicted",""],["Median realized",""],["Provisional","Realized rows that can still move (late sales)"],["",""]]);
    for (const [k, v] of Object.entries(t.rows)) {
      const few = v.realized < D.min_n;
      h += `<tr><td class="l">${NAMES[k] || k}</td><td>${v.suggested}</td><td>${v.realized}</td><td>${pc(v.rose)}</td><td>${pc(v.beat_hurdle)}</td><td>${pc(v.direction_hit)}</td>
        <td class="${cls(v.median_pred)}">${pp(v.median_pred)}</td><td class="${cls(v.median_realized)}">${pp(v.median_realized)}</td><td>${v.provisional}</td>
        <td class="l warn">${few ? "too few to judge" : ""}</td></tr>`;
    }
    h += "</table>";
  }

  h += `<h2>Buy candidates on ${R.run_date}: predicted against realized (1 week)</h2><p class="sub">A rise in sale prices, not a profit: buying at the ask removed the edge in the research test (E-1203).</p><table>` +
    th([["Show","","l"],["Date",""],["Days out",""],["Predicted",""],["Chance > 7.5%","Model B"],["Realized",""],["Sales after","All sales of the show in the window"],["Status",""],["","! = unusual inputs"]]);
  h += x.buys.length ? x.buys.map(b => `<tr><td class="l">${b.artist}</td><td>${String(b.event_date).slice(0,10)}</td><td>${b.days_to_show}</td>
      <td class="${cls(b.pred_change_pct)}">${pp(b.pred_change_pct)}</td><td>${pc(b.p_beat_hurdle)}</td>
      <td class="${cls(b.realized_change_pct)}">${b.realizable ? pp(b.realized_change_pct) : '<span class="mute">not measurable</span>'}</td>
      <td>${b.n_sales_after}</td><td>${b.status}</td><td class="warn">${b.outside_training_range ? "!" : ""}</td></tr>`).join("")
    : `<tr><td class="l mute" colspan="9">none</td></tr>`;
  h += "</table>";

  h += `<h2>Paper ledger entries on ${R.run_date}</h2><table>` + th([["Action","","l"],["Show","","l"],["Show date",""],["Cost (sale)",""],["Cost (ask)",""],["Held","days"],["Realized (sale)","After fee and financing, $1,000 line"],["Realized (ask)",""],["Reason","","l"]]);
  h += x.paper.length ? x.paper.map(p => `<tr><td class="l">${p.action}</td><td class="l">${p.artist}</td><td>${String(p.event_date).slice(0,10)}</td>
      <td>$${(+p.unit_cost).toFixed(2)}</td><td>${p.unit_cost_ask == null ? "" : "$" + (+p.unit_cost_ask).toFixed(2)}</td><td>${p.days_held == null ? "" : p.days_held}</td>
      <td class="${cls(p.realized_pnl_sale_basis)}">${sg(p.realized_pnl_sale_basis)}</td><td class="${cls(p.realized_pnl_ask_basis)}">${sg(p.realized_pnl_ask_basis)}</td>
      <td class="l mute">${p.reason || ""}</td></tr>`).join("") : `<tr><td class="l mute" colspan="9">none</td></tr>`;
  document.getElementById("main").innerHTML = h + "</table>";
}
render(0);
</script></body></html>
"""

if __name__ == "__main__":
    main()
