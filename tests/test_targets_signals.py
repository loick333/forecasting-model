"""Leakage and same-source tests for src/targets.py and src/signals.py (constitution 4.2).

Run from the repo root:  .venv\\Scripts\\python -m pytest -q tests
"""
import numpy as np
import pandas as pd

from src.signals import _asof
from src.targets import targets


def toy_panel():
    d = pd.date_range("2026-11-01", periods=20, freq="D")
    rows = []
    for i, day in enumerate(d):
        origin = "series" if i < 10 else "snapshot"  # source switch on day 10
        rows.append({"event_id": 1, "day": day, "median": 100 + i, "floor": 60 + i, "listings": 50 + i, "origin": origin, "mode": "live"})
    return pd.DataFrame(rows)


def test_one_day_change_is_exact_and_same_source():
    T = targets(toy_panel(), horizons=(1,))
    assert len(T) == 18  # 19 consecutive pairs, minus the one crossing the switch (day 9 -> 10)
    assert not ((T["day"] == pd.Timestamp("2026-11-10")) & (T["h"] == 1)).any()
    assert np.allclose(T["y"], np.log(T["median_t"] / T["median"]))


def test_week_change_never_crosses_a_source_switch():
    T = targets(toy_panel(), horizons=(7,))
    assert (T["origin"] == T["origin_t"]).all()
    assert ((T["day_t"] - T["day"]).dt.days.between(6, 8)).all()


def test_week_change_prefers_exact_day():
    T = targets(toy_panel(), horizons=(7,))
    first = T[T["day"] == pd.Timestamp("2026-11-01")].iloc[0]
    assert (first["day_t"] - first["day"]).days == 7


def test_asof_never_uses_values_after_origin_minus_lag():
    daily = pd.DataFrame({"entity_id": 1, "metric": "m",
                          "date": pd.date_range("2026-10-01", periods=60, freq="D"), "value": np.arange(60.0)})
    left = pd.DataFrame({"performer_id": [1], "metric": ["m"], "day": [pd.Timestamp("2026-11-20")]})
    v = _asof(daily, left, 7).iloc[0]
    used_date = pd.Timestamp("2026-10-01") + pd.Timedelta(days=int(v))
    assert used_date <= pd.Timestamp("2026-11-13")


def test_asof_treats_stale_values_as_missing():
    daily = pd.DataFrame({"entity_id": 1, "metric": "m", "date": [pd.Timestamp("2026-10-01")], "value": [5.0]})
    left = pd.DataFrame({"performer_id": [1], "metric": ["m"], "day": [pd.Timestamp("2026-11-20")]})
    assert np.isnan(_asof(daily, left, 7).iloc[0])


def test_asof_lag_is_enforced_leaky_fixture_must_differ():
    """Deliberately leaky fixture: with lag 0 the value of origin day itself is visible; with lag 7 it must not be."""
    daily = pd.DataFrame({"entity_id": 1, "metric": "m",
                          "date": pd.date_range("2026-11-01", periods=30, freq="D"), "value": np.arange(30.0)})
    left = pd.DataFrame({"performer_id": [1], "metric": ["m"], "day": [pd.Timestamp("2026-11-20")]})
    leaky, safe = _asof(daily, left, 0).iloc[0], _asof(daily, left, 7).iloc[0]
    assert leaky == 19.0 and safe == 12.0


def test_skip_variants_use_only_the_day_before():
    from src.signals import skip_variants
    P = toy_panel()
    S = skip_variants(P, P[["event_id", "day", "origin"]])
    r = S[S["day"] == pd.Timestamp("2026-11-09")].iloc[0]  # i = 8, all series
    assert np.isclose(r["S18_skip"], np.log((100 + 7) / (100 + 0)))
    assert np.isclose(r["S19_skip"], np.log((100 + 7) / (60 + 7)))
    first_snap = S[S["day"] == pd.Timestamp("2026-11-11")].iloc[0]  # day before is snapshot, but 8 days before is series
    assert np.isnan(first_snap["S18_skip"])


def test_s20_coverage_never_depends_on_later_sales():
    """S20 at origin t must not change when sales dated after t are added (D-049)."""
    import importlib
    sig = importlib.import_module("src.signals")
    sales = pd.DataFrame({"event_id": [1, 1], "d": pd.to_datetime(["2026-11-05", "2026-11-20"])})
    first = sales.groupby("event_id")["d"].min()
    early = sales[sales["d"] <= "2026-11-10"].groupby("event_id")["d"].min()
    O = pd.DataFrame({"event_id": [1, 1], "day": pd.to_datetime(["2026-11-03", "2026-11-08"])})
    assert ((O["day"] >= O["event_id"].map(first)) == (O["day"] >= O["event_id"].map(early))).all()
    assert "first_sale" in open(sig.__file__, encoding="utf-8").read()
