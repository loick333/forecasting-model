"""Checks for src/inference.py against statsmodels and known results."""
import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.inference import bh, fit, winsorize


def toy(n=2000, seed=0):
    r = np.random.default_rng(seed)
    a = r.integers(0, 60, n)
    w = r.integers(0, 12, n)
    x = r.normal(size=n) + 0.3 * r.normal(size=60)[a]
    y = 0.2 * x + r.normal(size=60)[a] + 0.5 * r.normal(size=12)[w] + r.normal(size=n)
    return pd.DataFrame({"y": y, "x": x, "a": a, "w": w, "c": r.integers(0, 3, n)})


def test_one_way_cluster_matches_statsmodels():
    d = toy()
    res = fit(d, "y", ["x"], ["c"], artist="a", week=None, date=None)
    X = sm.add_constant(pd.concat([d[["x"]], pd.get_dummies(d["c"].astype(str), prefix="c", drop_first=True, dtype=float)], axis=1))
    ref = sm.OLS(d["y"], X).fit(cov_type="cluster", cov_kwds={"groups": d["a"]})
    assert np.isclose(res["beta"], ref.params["x"])
    assert np.isclose(res["se_all"]["artist"], ref.bse["x"], rtol=1e-4)


def test_two_way_matches_statsmodels():
    d = toy(seed=1)
    res = fit(d, "y", ["x"], [], artist="a", week="w", date="w", dk_lags=0)
    ref = sm.OLS(d["y"], sm.add_constant(d[["x"]])).fit(cov_type="cluster", cov_kwds={"groups": np.column_stack([d["a"], d["w"]])})
    assert np.isclose(res["se_all"]["twoway"], ref.bse["x"], rtol=0.05)  # small-sample factors differ slightly


def test_headline_is_largest_se():
    res = fit(toy(seed=2), "y", ["x"], ["c"], artist="a", week="w", date="w", dk_lags=1)
    assert np.isclose(res["se"], max(res["se_all"].values()))


def test_absorbed_effects_equal_dummies():
    d = toy(seed=3)
    r1 = fit(d, "y", ["x"], ["a"], artist="a", week=None, date=None)
    r2 = fit(d, "y", ["x"], [], artist="a", week=None, date=None, absorb="a")
    assert np.isclose(r1["beta"], r2["beta"])


def test_bh_known_example():
    p = [0.01, 0.04, 0.03, 0.005]
    assert np.allclose(bh(p), [0.02, 0.04, 0.04, 0.02])


def test_winsorize_clips_tails():
    s = pd.Series(np.arange(101, dtype=float))
    w = winsorize(s)
    assert w.min() == 1 and w.max() == 99


def test_driscoll_kraay_matches_linearmodels():
    from linearmodels.panel import PanelOLS
    d = toy(seed=4)
    d = d.groupby(["a", "w"], as_index=False).first()  # one row per entity and period, as PanelOLS needs
    res = fit(d, "y", ["x"], [], artist="a", week="w", date="w", dk_lags=2)
    p = d.set_index(["a", "w"])
    ref = PanelOLS(p["y"], p[["x"]].assign(const=1.0)).fit(cov_type="kernel", kernel="bartlett", bandwidth=2)
    T = d["w"].nunique()
    assert np.isclose(res["se_all"]["dk"], ref.std_errors["x"] * np.sqrt(T / (T - 1)), rtol=0.05)


def test_bh_refuses_missing_values():
    import pytest
    with pytest.raises(ValueError):
        bh([0.01, float("nan")])
