"""Tests for src/features.py: same-source history features, same-date transforms, embargo."""
import numpy as np
import pandas as pd

from src.features import embargo_mask, neutralize, normalize, panel_features


def toy_panel():
    d = pd.date_range("2026-10-01", periods=40, freq="D")
    rows = [{"event_id": 1, "day": x, "median": 100 * np.exp(0.01 * i), "floor": 50.0, "origin": "series" if i < 30 else "snapshot"} for i, x in enumerate(d)]
    return pd.DataFrame(rows)


def test_returns_are_same_source_and_exact():
    f = panel_features(toy_panel()).set_index("day")
    assert np.isclose(f.loc["2026-10-20", "S18_r1"], 0.01)
    assert np.isclose(f.loc["2026-10-20", "S18_r14"], 0.14)
    assert np.isnan(f.loc["2026-10-31", "S18_r1"])  # first snapshot day: the day before is series
    assert np.isnan(f.loc["2026-11-05", "S18_r14"])  # 14 days back crosses the source switch


def test_level_needs_14_days_and_uses_only_the_past():
    f = panel_features(toy_panel()).set_index("day")
    assert np.isnan(f.loc["2026-10-13", "S18_lvl"])  # 13 values only
    # day 27 (i=27): mean of log m over days 0..27 = log100 + 0.01*13.5; lvl = 0.01*(27-13.5)
    assert np.isclose(f.loc["2026-10-28", "S18_lvl"], 0.01 * 13.5)


def test_history_features_ignore_the_future():
    P = toy_panel()
    full = panel_features(P).set_index("day")
    cut = panel_features(P[P["day"] <= "2026-10-20"]).set_index("day")
    cols = ["S18_r1", "S18_r14", "S18_lvl", "S19_ma7"]
    pd.testing.assert_frame_equal(full.loc[:"2026-10-20", cols], cut[cols])


def _cross_section(seed=0):
    r = np.random.default_rng(seed)
    n = 300
    return pd.DataFrame({"day": pd.to_datetime("2026-11-01") + pd.to_timedelta(r.integers(0, 3, n), "D"),
                         "bucket": r.choice(["0-3", "4-7", "8-14"], n), "tier": r.choice(["small", "large"], n), "x": r.normal(size=n)})


def test_neutralize_is_orthogonal_within_each_date_and_date_local():
    d = _cross_section()
    res = neutralize(d, "x")
    for _, g in d.assign(res=res).groupby("day"):
        assert abs(g["res"].mean()) < 1e-10
        for _, gb in g.groupby("tier"):
            assert abs(gb["res"].mean()) < 0.5  # dummies absorb tier means up to the bucket mix
    # a leaky fixture: changing a later date's data must not change earlier residuals
    d2 = d.copy()
    d2.loc[d2["day"] == d2["day"].max(), "x"] += 100
    first = d["day"] == d["day"].min()
    assert np.allclose(neutralize(d2, "x")[first], res[first])


def test_normalize_gives_unit_scale_cells():
    d = _cross_section(1)
    z = normalize(d, "x", min_n=10)
    g = d.assign(z=z).groupby(["bucket", "day"])["z"]
    assert np.allclose(g.mean(), 0, atol=1e-10) and np.allclose(g.std(ddof=0), 1)


def test_embargo_mask():
    rows = pd.DataFrame({"day_t": pd.to_datetime(["2026-11-01", "2026-11-08", "2026-11-15"])})
    assert embargo_mask(rows, "2026-11-08").tolist() == [True, True, False]
