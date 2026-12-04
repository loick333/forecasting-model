"""Panel regression tools for hypothesis tests (RESEARCH_PROGRAMME.md, Stage 3 and section 5).

OLS with dummy controls and optional absorbed fixed effects, three standard errors
(one-way cluster, two-way cluster, Driscoll-Kraay), winsorizing and Benjamini-Hochberg.
The headline SE is the largest of the three (programme, section 5).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def winsorize(s: pd.Series, lo: float = 0.01, hi: float = 0.99) -> pd.Series:
    a, b = s.quantile(lo), s.quantile(hi)
    return s.clip(a, b)


def bh(p) -> np.ndarray:
    """Benjamini-Hochberg adjusted p-values (step-up, monotone)."""
    p = np.asarray(p, dtype=float)
    if np.isnan(p).any():
        raise ValueError("bh: missing p-values would silently corrupt every adjusted value")
    n = len(p)
    order = np.argsort(p)
    adj = p[order] * n / np.arange(1, n + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    out = np.empty(n)
    out[order] = np.minimum(adj, 1.0)
    return out


def _codes(g) -> np.ndarray:
    return pd.factorize(np.asarray(g))[0]


def _meat(S: np.ndarray, groups) -> np.ndarray:
    """Sum of outer products of the scores summed within each group."""
    g = _codes(groups)
    G = np.zeros((g.max() + 1, S.shape[1]))
    np.add.at(G, g, S)
    return G.T @ G, g.max() + 1


def vcov_cluster(X, e, XtXi, groups):
    n, k = X.shape
    M, G = _meat(X * e[:, None], groups)
    c = G / (G - 1) * (n - 1) / (n - k)
    return c * XtXi @ M @ XtXi, G


def vcov_twoway(X, e, XtXi, g1, g2):
    V1, G1 = vcov_cluster(X, e, XtXi, g1)
    V2, G2 = vcov_cluster(X, e, XtXi, g2)
    c1, c2 = _codes(g1), _codes(g2)
    V12, _ = vcov_cluster(X, e, XtXi, c1 * (c2.max() + 1) + c2)
    V = V1 + V2 - V12
    d = np.diag(V)
    if (d <= 0).any():  # non-PSD fallback (Cameron, Gelbach and Miller 2011): the larger one-way matrix
        V = V1 if np.trace(V1) >= np.trace(V2) else V2
    return V, min(G1, G2)


def vcov_dk(X, e, XtXi, time, lags: int):
    """Driscoll-Kraay: scores summed by time period, then a Bartlett-weighted HAC over periods."""
    t = pd.Series(time).reset_index(drop=True)
    periods = np.sort(t.unique())
    idx = pd.Index(periods).get_indexer(t)
    H = np.zeros((len(periods), X.shape[1]))
    np.add.at(H, idx, X * e[:, None])
    T = len(periods)
    S = H.T @ H
    for l in range(1, lags + 1):
        w = 1 - l / (lags + 1)
        Gl = H[l:].T @ H[:-l]
        S += w * (Gl + Gl.T)
    return T / (T - 1) * XtXi @ S @ XtXi, T


def _design(df: pd.DataFrame, x: list[str], controls: list[str], absorb: str | None):
    D = [df[x].astype(float)]
    for c in controls:
        D.append(pd.get_dummies(df[c].astype(str), prefix=c, drop_first=True, dtype=float))
    X = pd.concat(D, axis=1)
    if absorb is None and not X[x].std(ddof=0).eq(0).any():  # x may itself be a constant (a mean test)
        X.insert(0, "const", 1.0)
    X = X.loc[:, X.std(ddof=0).gt(0) | X.columns.isin(["const", *x])]  # drop empty dummies
    return X


def fit(df: pd.DataFrame, y: str, x: list[str], controls: list[str], artist: str, week: str | None, date: str | None,
        dk_lags: int = 0, absorb: str | None = None, weights: str | None = None, extra_cluster: str | None = None) -> dict:
    """Regress y on x plus control dummies; return the first x coefficient with its SEs.

    absorb: a column whose groups get fixed effects (within transformation).
    weights: WLS weights (e.g. 1 / events per artist and origin, so each artist counts once).
    extra_cluster: an extra one-way cluster (e.g. event), included in the headline maximum.
    """
    d = df.dropna(subset=[y, *x]).reset_index(drop=True)
    X = _design(d, x, controls, absorb)
    Y = d[y].astype(float)
    if absorb is not None:
        grp = d[absorb]
        X = X - X.groupby(grp).transform("mean")
        Y = Y - Y.groupby(grp).transform("mean")
        X = X.loc[:, X.abs().sum().gt(1e-12)]
    Xv, Yv = X.values, Y.values
    if weights is not None:
        w = np.sqrt(d[weights].values)
        Xv, Yv = Xv * w[:, None], Yv * w
    XtXi = np.linalg.pinv(Xv.T @ Xv)
    b = XtXi @ Xv.T @ Yv
    e = Yv - Xv @ b
    j = list(X.columns).index(x[0])
    Va, Ga = vcov_cluster(Xv, e, XtXi, d[artist])
    ses = {"artist": float(np.sqrt(Va[j, j]))}
    G, Td = Ga, None
    if week is not None:
        Vw, Gw = vcov_twoway(Xv, e, XtXi, d[artist], d[week])
        Vd, Td = vcov_dk(Xv, e, XtXi, d[date], dk_lags)
        ses.update(twoway=float(np.sqrt(Vw[j, j])), dk=float(np.sqrt(Vd[j, j])))
        G = min(Ga, Gw)
    if extra_cluster is not None:
        Ve, Ge = vcov_cluster(Xv, e, XtXi, d[extra_cluster])
        ses[extra_cluster] = float(np.sqrt(Ve[j, j]))
        G = min(G, Ge)
    head = max(ses, key=ses.get)
    se = ses[head]
    tval = b[j] / se
    df_t = max(G - 1, 1)
    return {"beta": float(b[j]), "se": se, "se_used": head, "t": float(tval),
            "p": float(2 * stats.t.sf(abs(tval), df_t)), "df": int(df_t),
            "se_all": {k: round(v, 6) for k, v in ses.items()}, "n": int(len(d)),
            "artists": int(Ga), "weeks": int(d[week].nunique()) if week else None, "dates": Td}
