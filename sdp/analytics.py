"""Deterministic portfolio analytics shared by PC, CRO and CIO agents (the 'scripts')."""
from __future__ import annotations

import numpy as np
import pandas as pd


def normalize(w: np.ndarray) -> np.ndarray:
    w = np.clip(np.asarray(w, float), 0, None)
    s = w.sum()
    return w / s if s > 0 else np.full_like(w, 1 / len(w))


def port_vol(w, cov) -> float:
    return float(np.sqrt(max(w @ cov @ w, 0)))


def tracking_error(w, b, cov) -> float:
    d = np.asarray(w) - np.asarray(b)
    return float(np.sqrt(max(d @ cov @ d, 0)))


def risk_contributions(w, cov) -> np.ndarray:
    v = w @ cov @ w
    return (w * (cov @ w)) / v if v > 0 else np.zeros_like(w)


def effective_number_of_bets(w, cov) -> float:
    """Meucci (2009): entropy of risk contributions of principal portfolios."""
    vals, vecs = np.linalg.eigh(cov)
    vals = np.clip(vals, 1e-12, None)
    wp = vecs.T @ w
    p = wp ** 2 * vals
    p = p / p.sum() if p.sum() > 0 else p
    p = p[p > 1e-12]
    return float(np.exp(-(p * np.log(p)).sum()))


def effective_n_weights(w) -> float:
    w = np.asarray(w)
    return float(1 / np.sum(w ** 2)) if np.sum(w ** 2) > 0 else 0.0


def backtest(w, returns: pd.DataFrame, rf: float) -> dict:
    """Static weights, monthly rebalanced. In-sample by construction — see paper §4/§5.1."""
    r = returns.fillna(0.0).values @ np.asarray(w)
    nav = np.cumprod(1 + r)
    peak = np.maximum.accumulate(nav)
    dd = nav / peak - 1
    ann_ret = float(nav[-1] ** (12 / len(r)) - 1)
    ann_vol = float(r.std(ddof=1) * np.sqrt(12))
    rf_m = (1 + rf) ** (1 / 12) - 1
    sharpe = float((r.mean() - rf_m) / r.std(ddof=1) * np.sqrt(12)) if r.std() > 0 else 0.0
    q = np.quantile(r, 0.05)
    return {"ann_return": ann_ret, "ann_vol": ann_vol, "sharpe": sharpe,
            "max_drawdown": float(dd.min()), "var95_monthly": float(-q),
            "cvar95_monthly": float(-r[r <= q].mean())}


def benchmark_vector(ips: dict, assets: list[str]) -> np.ndarray:
    b = np.zeros(len(assets))
    for k, v in ips["benchmark"]["weights"].items():
        b[assets.index(k)] = v
    return b


def ips_check(w, mu, cov, returns, ips, assets, rf) -> dict:
    """Hard constraints must hold; soft targets are flagged, never silently overridden."""
    w = np.asarray(w)
    b = benchmark_vector(ips, assets)
    te = tracking_error(w, b, cov)
    vol = port_vol(w, cov)
    er = float(w @ mu)
    bt = backtest(w, returns, rf)
    infl = ips["objective"]["expected_inflation"]
    lo, hi = ips["objective"]["real_return_target"]
    vlo, vhi = ips["objective"]["volatility_band"]
    hard = {
        "universe": True,  # optimizers only see universe assets
        "long_only": bool((w >= -1e-9).all()),
        "max_weight_per_asset": bool(w.max() <= ips["max_weight_per_asset"] + 1e-6),
        "tracking_error_limit": bool(te <= ips["tracking_error_limit"] + 1e-6),
        "fully_invested": bool(abs(w.sum() - 1) < 1e-6),
    }
    soft = {
        "real_return_target": {"ok": er - infl >= lo - 1e-9, "value": er - infl, "target": [lo, hi]},
        "volatility_band": {"ok": vlo - 1e-9 <= vol <= vhi + 1e-9, "value": vol, "target": [vlo, vhi]},
        "max_drawdown_limit": {"ok": bt["max_drawdown"] >= ips["objective"]["max_drawdown_limit"],
                               "value": bt["max_drawdown"], "target": ips["objective"]["max_drawdown_limit"]},
    }
    n_soft_ok = sum(v["ok"] for v in soft.values())
    return {"hard_ok": all(hard.values()), "hard": hard, "soft": soft,
            "compliance_score": (1.0 if all(hard.values()) else 0.0) * (0.55 + 0.15 * n_soft_ok),
            "tracking_error": te, "ex_ante_vol": vol, "expected_return": er}


def repair_to_ips(w, cov, ips, assets) -> tuple[np.ndarray, list[str]]:
    """Enforce HARD constraints with the minimal change, and record what was done.
    TE is linear in the blend toward the benchmark, so the blend is exact."""
    notes: list[str] = []
    w = normalize(w)
    cap = ips["max_weight_per_asset"]
    b = benchmark_vector(ips, assets)
    lim = ips["tracking_error_limit"]
    for _ in range(20):
        if w.max() > cap + 1e-9:
            for _ in range(50):
                if w.max() <= cap + 1e-9:
                    break
                excess = np.clip(w - cap, 0, None).sum()
                w = np.minimum(w, cap)
                room = (w < cap) * (cap - w)
                w = w + excess * room / room.sum()
            if "capped single-asset weight at IPS maximum" not in notes:
                notes.append("capped single-asset weight at IPS maximum")
        te = tracking_error(w, b, cov)
        if te <= lim + 1e-9:
            break
        a = lim / te * 0.995
        w = a * w + (1 - a) * b
        notes.append(f"blended {1 - a:.1%} toward 60/40 benchmark to meet TE limit ({te:.2%} -> <= {lim:.0%})")
    return normalize(w), notes
