"""007: build the analysis frames exactly as PLAN.md specifies (commits 258afd4, 71fe919). Data to 2026-11-29 only.

Show frame: one row per show x origin Monday x horizon (7, 14, 28): target y and signals R1-R6, P18, P19, P02.
Section frame: one row per show x section x origin x horizon: y_rel and signals Z1-Z4, level Z5.
Writes data/derived/007/{show_frame,section_frame}.parquet and research/007-sales-target/outputs/frame_facts.json."""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src import dataiq  # noqa: E402
from src.signals import _daily, _growth  # noqa: E402
from src.targets import DTS_BUCKETS, DTS_LABELS  # noqa: E402

RAW = Path("data/raw/2026-11-29")
DER = Path("data/derived/007"); DER.mkdir(parents=True, exist_ok=True)
OUT = Path("research/007-sales-target/outputs"); OUT.mkdir(parents=True, exist_ok=True)
SPLIT = Path("research/007-sales-target/sample_split_v2.csv")
HS = (1, 7, 14, 28)  # 1 day: daily origins (amendment 2); 7, 14, 28: Mondays
FIRST_ORIGIN, LAST_END = pd.Timestamp("2025-10-06"), pd.Timestamp("2026-11-12")
CELL = ["event_id", "section", "exchange"]
DAY = pd.Timedelta(days=1)


def norm(x) -> str:
    return re.sub(r"[^a-z0-9]", "", str(x).lower().replace("&", "and"))


def level(zone) -> str:
    """Z5: seat level from the zone label (written before any result)."""
    z = re.sub(r"[^A-Z0-9]", "", str(zone).upper())
    if z in ("FLOOR", "FLR", "PIT", "GENERALADMISSION", "GENADM", "UDGA", "PCGA", "LAWN") or z.startswith("GA"):
        return "floor/GA"
    if z in ("000S", "100S", "ORCHESTRA", "ORCH", "LOWER", "MAIN"):
        return "lower"
    if z in ("200S", "LOGE", "MEZZ", "MEZZANINE", "CLUB", "BOX", "BOXES"):
        return "middle"
    if z in ("300S", "400S", "500S", "600S", "BAL", "BALC", "BALCONY", "UPPER", "TERR", "TERRACE"):
        return "upper"
    return "other"


def change(B: pd.DataFrame, E: pd.DataFrame, by: list, minn: int) -> pd.Series:
    """Same-cells log price change from B to E, weighted nB nE / (nB + nE); groups with at least minn matched sales each side."""
    gb = B.groupby(CELL, observed=True)["lp"].agg(mb="mean", nb="size")
    ge = E.groupby(CELL, observed=True)["lp"].agg(me="mean", ne="size")
    j = gb.join(ge, how="inner").reset_index()
    if j.empty:
        idx = pd.MultiIndex.from_arrays([[] for _ in by], names=by) if len(by) > 1 else pd.Index([], name=by[0])
        return pd.Series(dtype=float, name="chg", index=idx)
    j["w"] = j["nb"] * j["ne"] / (j["nb"] + j["ne"])
    j["wd"] = j["w"] * (j["me"] - j["mb"])
    g = j.groupby(by, observed=True).agg(wd=("wd", "sum"), w=("w", "sum"), nb=("nb", "sum"), ne=("ne", "sum"))
    g = g[(g["nb"] >= minn) & (g["ne"] >= minn)]
    return (g["wd"] / g["w"]).rename("chg")


def comps(Pt: pd.DataFrame) -> pd.Series:
    """Median premium of the same venue and section label among shows by other artists (at least 3)."""
    out = pd.Series(np.nan, index=Pt.index)
    for _, g in Pt.groupby(["venue", "section"], observed=True):
        if g["event_id"].nunique() < 4:
            continue
        u, p = g["unit"].to_numpy(), g["P"].to_numpy()
        for i, idx in enumerate(g.index):
            o = p[u != u[i]]
            if len(o) >= 3:
                out[idx] = np.median(o)
    return out


def show_signals(K: pd.DataFrame, H: pd.DataFrame, t: pd.Timestamp) -> pd.DataFrame:
    """R1-R6, P18, P19 at origin t for every show with a knowable sale in [t - 7, t). K: sales inserted before t."""
    win = lambda df, a, b: df[(df["d"] >= t + a * DAY) & (df["d"] < t + b * DAY)]
    Bk = win(K, -7, 0)
    r1 = change(win(K, -21, -14), Bk, ["event_id"], 5).rename("R1")
    tix7 = Bk.groupby("event_id")["q"].sum()
    tix14 = win(K, -14, -7).groupby("event_id")["q"].sum()
    g7 = Bk.groupby("event_id")["price_per_ticket"]
    n7 = g7.size()
    q10 = g7.quantile(0.1).where(n7 >= 5)
    med = g7.median().where(n7 >= 5)
    idx = tix7.index
    h1 = H.reindex(pd.MultiIndex.from_product([idx, [t - DAY]])).droplevel(1)
    h8 = H.reindex(pd.MultiIndex.from_product([idx, [t - 8 * DAY]])).droplevel(1)
    S = pd.DataFrame({"R2": np.log1p(tix7)}, index=idx)
    S["R6"] = S["R2"] - np.log1p(tix14.reindex(idx).fillna(0))
    S["R3"] = np.log1p(h1["sg_qty"]) - np.log1p(tix7)
    S["R4"] = np.log(q10) - np.log(h1["sg_get_in"])
    S["R5"] = np.log1p(h1["sg_qty"]) - np.log1p(h8["sg_qty"])
    S["P18"] = np.log(h1["sg_get_in"]) - np.log(h8["sg_get_in"])
    S["P19"] = np.log(med) - np.log(h1["sg_get_in"])
    return S.join(r1)


def load():
    e = dataiq.events().set_index("id")
    split = pd.read_csv(SPLIT).set_index("unit")["sample"]
    s = dataiq.sales()
    s = s[s["price_per_ticket"] > 0].copy()
    s["unit"] = s["event_id"].map(e["primary_performer"]).map(norm)
    s["sample"] = s["unit"].map(split)
    s = s[s["sample"].notna()]  # drops the three forward-test artists
    s["lp"] = np.log(s["price_per_ticket"])
    s["q"] = s["total_qty"]
    s["d"] = s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    s["ins"] = s["inserted_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None)
    s["section"] = s["section"].astype(str).str.strip().str.upper()
    s["venue"] = (e["venue"].map(norm) + "|" + e["city"].map(norm)).reindex(s["event_id"]).values
    h = dataiq.history()[["event_id", "date", "sg_get_in", "sg_qty"]]
    h = h.assign(sg_get_in=h["sg_get_in"].where(h["sg_get_in"] > 0)).set_index(["event_id", "date"])
    return e, s, h


def main() -> None:
    e, s, H = load()
    zone_lvl = s.groupby(["event_id", "section"])["zone"].agg(lambda z: z.mode().iat[0]).map(level)
    shows, secs = [], []
    for t in pd.date_range(FIRST_ORIGIN, LAST_END - DAY, freq="D"):
        hs_t = [hz for hz in HS if hz == 1 or t.dayofweek == 0]
        K = s[s["ins"] < t]
        win = lambda df, a, b: df[(df["d"] >= t + a * DAY) & (df["d"] < t + b * DAY)]
        Bk = win(K, -7, 0)
        if Bk.empty:
            continue
        # show-level signals at t
        S = show_signals(K, H, t)
        r1 = S["R1"].dropna()
        # section-level inputs at t
        K14, Kold = win(K, -14, 0), K[K["d"] < t - 14 * DAY]
        old_tot = Kold.groupby("event_id")["q"].sum()
        sh_new = (K14.groupby(["event_id", "section"])["q"].sum() / K14.groupby("event_id")["q"].sum()).rename("new")
        sh_old = (Kold.groupby(["event_id", "section"])["q"].sum() / old_tot).rename("old")
        r1s = change(win(K, -21, -14), Bk, ["event_id", "section"], 3).rename("R1s")
        K28 = win(K, -28, 0)
        Pt = K28.groupby(["event_id", "section"]).agg(lp=("lp", "mean"), venue=("venue", "first"), unit=("unit", "first"))
        Pt["P"] = Pt["lp"] - Pt.index.get_level_values(0).map(K28.groupby("event_id")["lp"].mean())
        Pt = Pt.reset_index()
        for hz in hs_t:
            if t + hz * DAY > LAST_END:
                continue
            E = win(s, 0, 1) if hz == 1 else win(s, hz - 7, hz)
            y = change(Bk, E, ["event_id"], 3 if hz == 1 else 5).rename("y")
            if y.empty:
                continue
            shows.append(y.to_frame().join(S).assign(day=t, h=hz).reset_index())
            ys = change(Bk, E, ["event_id", "section"], 3).rename("y_sec").reset_index()
            ys = ys[ys["event_id"].isin(y.index)]
            ys["y_rel"] = ys["y_sec"] - ys["event_id"].map(y)
            ys = ys.merge(sh_new.reset_index(), on=["event_id", "section"], how="left").merge(sh_old.reset_index(), on=["event_id", "section"], how="left")
            ok_old = ys["event_id"].map(old_tot).fillna(0) >= 20
            ys["Z1"] = np.where(ok_old, ys["new"].fillna(0) - ys["old"].fillna(0), np.nan)
            ys = ys.merge(r1s.reset_index(), on=["event_id", "section"], how="left")
            ys["Z2"] = ys["R1s"] - ys["event_id"].map(r1)
            need = Pt[Pt["event_id"].isin(set(ys["event_id"]))]
            need = Pt[Pt.set_index(["venue", "section"]).index.isin(need.set_index(["venue", "section"]).index)].copy()
            need["comp"] = comps(need)
            ys = ys.merge(need[["event_id", "section", "P", "comp"]], on=["event_id", "section"], how="left")
            ys["Z3"] = ys["P"] - ys["comp"]
            ys["Z4"] = ys["P"]
            secs.append(ys.drop(columns=["new", "old"]).assign(day=t, h=hz))
        print(t.date(), "shows", sum(len(x) for x in shows[-3:]), flush=True)
    M, Z = pd.concat(shows, ignore_index=True), pd.concat(secs, ignore_index=True)

    split = pd.read_csv(SPLIT).set_index("unit")["sample"]
    for D in (M, Z):
        D["unit"] = D["event_id"].map(e["primary_performer"]).map(norm)
        D["sample"] = D["unit"].map(split)
        D["performer_id"] = D["unit"].astype("category").cat.codes
        D["local_date"] = pd.to_datetime(D["event_id"].map(e["local_date"]))
        D["dts"] = (D["local_date"] - D["day"]).dt.days
        D["bucket"] = pd.cut(D["dts"], DTS_BUCKETS, labels=DTS_LABELS).astype(str)
        D["month"] = D["day"].dt.month.astype(str)
        D["week"] = D["day"].dt.to_period("W-SUN").astype(str)
        D["tier"] = "na"
    # same artist codes in both frames
    codes = {u: i for i, u in enumerate(sorted(set(M["unit"]) | set(Z["unit"])))}
    M["performer_id"], Z["performer_id"] = M["unit"].map(codes), Z["unit"].map(codes)
    M = M[M["dts"] >= M["h"]].copy()
    Z = Z[Z["dts"] >= Z["h"]].copy()
    Z["Z5"] = pd.MultiIndex.from_frame(Z[["event_id", "section"]]).map(zone_lvl)
    Z["event_id_show"] = Z["event_id"]
    Z["event_id"] = Z["event_id_show"] + "|" + Z["section"]  # the unit of a section row

    # P02: Spotify listener growth (X2 only by plan; computed where data exist)
    pf = pd.read_parquet(RAW / "performers.parquet")
    pid = pf.assign(n=pf["name"].map(norm)).drop_duplicates("n").set_index("n")["id"]
    O = pd.DataFrame({"performer_id": M["unit"].map(pid), "day": M["day"]}, index=M.index)
    aud = _daily(RAW, ["spotify_monthly_listeners"])
    have = O["performer_id"].notna()
    M["P02"] = np.nan
    M.loc[have, "P02"] = _growth(aud, O[have], "spotify_monthly_listeners", 7, 28).values
    M = M.replace([np.inf, -np.inf], np.nan)
    Z = Z.replace([np.inf, -np.inf], np.nan)
    for D in (M, Z):
        D["y_adj"] = D["y" if "y" in D else "y_rel"] - D.groupby(["h", "bucket"])["y" if "y" in D else "y_rel"].transform("mean")
    M.to_parquet(DER / "show_frame.parquet")
    Z.to_parquet(DER / "section_frame.parquet")

    sig = ["R1", "R2", "R3", "R4", "R5", "R6", "P18", "P19", "P02"]
    F = {"show_frame": {f"h{hz}": {smp: {"rows": int(len(g)), "shows": int(g["event_id"].nunique()), "artists": int(g["unit"].nunique()),
                                         "origins": int(g["day"].nunique()), "origins_with_100_shows": int((g.groupby("day").size() >= 100).sum()),
                                         "y_median_pct": round(100 * float(np.expm1(g["y"].median())), 2), "y_sd": round(float(g["y"].std()), 3),
                                         "signal_coverage": {c: int(g[c].notna().sum()) for c in sig}}
                                   for smp, g in M[M["h"] == hz].groupby("sample")} for hz in HS},
         "section_frame": {f"h{hz}": {smp: {"rows": int(len(g)), "shows": int(g["event_id_show"].nunique()), "artists": int(g["unit"].nunique()),
                                            "origins": int(g["day"].nunique()), "y_rel_sd": round(float(g["y_rel"].std()), 3),
                                            "signal_coverage": {c: int(g[c].notna().sum()) for c in ["Z1", "Z2", "Z3", "Z4"]},
                                            "levels": g["Z5"].value_counts().to_dict()}
                                      for smp, g in Z[Z["h"] == hz].groupby("sample")} for hz in HS}}
    (OUT / "frame_facts.json").write_text(json.dumps(F, indent=1, default=str))
    print(json.dumps(F, indent=1, default=str))


if __name__ == "__main__":
    main()
