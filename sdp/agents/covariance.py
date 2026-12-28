"""Step 3 — Covariance agent: shrunk historical correlation + EWMA blend, rescaled to the
AC agents' forward-looking volatilities and the macro regime."""
from __future__ import annotations

import numpy as np

from ..agent import Agent


def ledoit_wolf(X: np.ndarray) -> tuple[np.ndarray, float]:
    """Ledoit–Wolf (2004) shrinkage toward scaled identity."""
    X = X - X.mean(0)
    n, p = X.shape
    S = X.T @ X / n
    mu = np.trace(S) / p
    F = mu * np.eye(p)
    d2 = np.linalg.norm(S - F, "fro") ** 2
    b2 = sum(np.linalg.norm(np.outer(x, x) - S, "fro") ** 2 for x in X) / n ** 2
    delta = float(np.clip(min(b2, d2) / d2 if d2 > 0 else 1, 0, 1))
    return delta * F + (1 - delta) * S, delta


def nearest_psd(C: np.ndarray) -> np.ndarray:
    vals, vecs = np.linalg.eigh((C + C.T) / 2)
    return vecs @ np.diag(np.clip(vals, 1e-10, None)) @ vecs.T


class CovarianceAgent(Agent):
    agent_id = "covariance"
    description_file = "covariance.md"
    skills = ("covariance-estimation",)
    contract = "covariance.schema.json"

    def run(self, cmas: dict, macro: dict) -> dict:
        P = self.ctx.params["covariance"]
        R = self.ctx.data.returns.dropna()
        assets = list(R.columns)
        X = R.values
        S_lw, delta = ledoit_wolf(X)
        hl = P["ewma_halflife_months"]
        wts = 0.5 ** (np.arange(len(X))[::-1] / hl)
        wts /= wts.sum()
        Xc = X - (wts @ X)
        S_ew = (Xc * wts[:, None]).T @ Xc
        S = (1 - P["ewma_blend"]) * S_lw + P["ewma_blend"] * S_ew
        sd = np.sqrt(np.diag(S))
        C = S / np.outer(sd, sd)
        np.fill_diagonal(C, 1.0)
        # forward vols from AC agents (already regime-scaled); correlations rise in stress regimes
        vols = np.array([cmas[a]["volatility"] for a in assets])
        if macro["regime"] in ("recession",):
            C = 0.85 * C + 0.15 * np.sign(C) * np.abs(C) ** 0.5
        cov = nearest_psd(np.outer(vols, vols) * C)
        corr = cov / np.outer(np.sqrt(np.diag(cov)), np.sqrt(np.diag(cov)))
        out = {"assets": assets, "covariance": cov, "correlation": corr, "volatility": np.sqrt(np.diag(cov)),
               "method": {"ledoit_wolf_shrinkage": delta, "ewma_halflife_months": hl, "ewma_blend": P["ewma_blend"],
                          "vol_source": "AC agent forward volatilities (regime-scaled)", "regime": macro["regime"]},
               "condition_number": float(np.linalg.cond(cov)),
               # The covariance figure is large just because cash barely moves. This one shows how alike the assets are.
               "correlation_condition_number": float(np.linalg.cond(corr))}
        md = (f"# Covariance estimate\n\nLedoit–Wolf shrinkage δ={delta:.3f}; EWMA half-life {hl}m blended at "
              f"{P['ewma_blend']:.0%}; diagonals rescaled to AC-agent forward vols; regime {macro['regime']}.\n"
              f"Condition number {out['condition_number']:.1f} (covariance), "
              f"{out['correlation_condition_number']:.1f} (correlation).\n")
        return self.emit(out, md, name="covariance")
