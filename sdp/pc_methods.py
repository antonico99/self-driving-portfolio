"""Portfolio-construction method library (Exhibit 3). Pure, deterministic Python.

Every method has signature  f(I: Inputs, p: dict) -> weights (np.ndarray, long-only, sums to 1).
`p` holds method parameters that agents may revise after peer review (e.g. max_weight, shrink_mu).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.optimize import linprog, minimize
from scipy.spatial.distance import squareform

from .analytics import normalize


@dataclass
class Inputs:
    assets: list[str]
    mu: np.ndarray            # annual expected returns (AC agents)
    cov: np.ndarray           # annual covariance (covariance agent)
    hist: np.ndarray          # T x N monthly returns
    rf: float
    mkt: np.ndarray           # market-cap weights
    bench: np.ndarray         # IPS benchmark weights
    cap: float                # IPS max weight
    params: dict              # method_params.yaml['pc']
    regime: str

    @property
    def n(self):
        return len(self.assets)

    def scenarios(self) -> np.ndarray:
        """Historical shapes re-centred on forward-looking CMAs (monthly)."""
        H = self.hist - self.hist.mean(0)
        return H + self.mu / 12


def _mu(I: Inputs, p: dict) -> np.ndarray:
    s = p.get("shrink_mu", 0.0)
    return (1 - s) * I.mu + s * I.mu.mean()


def _opt(obj, I: Inputs, p: dict, cons=(), x0=None, jac=None) -> np.ndarray:
    cap = min(p.get("max_weight", I.cap), I.cap)
    x0 = np.full(I.n, 1 / I.n) if x0 is None else x0
    c = [{"type": "eq", "fun": lambda w: w.sum() - 1}] + list(cons)
    r = minimize(obj, x0, jac=jac, method="SLSQP", bounds=[(0, cap)] * I.n, constraints=c,
                 options={"maxiter": 500, "ftol": 1e-10})
    return normalize(r.x)


def risky_only(fn):
    """Risk-structured methods allocate across risky assets; cash is the residual of vol targeting only."""
    def wrapped(I: Inputs, p: dict, *a, **k):
        keep = [i for i, x in enumerate(I.assets) if x != "cash"]
        J = Inputs([I.assets[i] for i in keep], I.mu[keep], I.cov[np.ix_(keep, keep)], I.hist[:, keep], I.rf,
                   I.mkt[keep], I.bench[keep], I.cap, I.params, I.regime)
        w = np.zeros(I.n)
        w[keep] = fn(J, p, *a, **k)
        return w
    wrapped.__name__ = fn.__name__
    wrapped.__doc__ = fn.__doc__
    return wrapped


def sharpe(w, I, mu=None):
    mu = I.mu if mu is None else mu
    v = np.sqrt(w @ I.cov @ w)
    return (w @ mu - I.rf) / v if v > 0 else 0.0


# ------------------------------------------------------------------ A. heuristic
def equal_weight(I, p):
    return np.full(I.n, 1 / I.n)


def market_cap(I, p):
    return normalize(I.mkt)


@risky_only
def inverse_vol(I, p):
    return normalize(1 / np.sqrt(np.diag(I.cov)))


@risky_only
def inverse_variance(I, p):
    return normalize(1 / np.diag(I.cov))


def vol_targeting(I, p):
    """Moreira–Muir style: the risky market portfolio scaled down to the target vol; residual in cash.

    The sleeve was once inverse-vol. That stayed below the target, was never scaled, and so repeated `inverse_vol` exactly.
    """
    risky = [i for i, a in enumerate(I.assets) if a != "cash"]
    w = np.zeros(I.n)
    w[risky] = normalize(I.mkt[risky])
    tgt = p.get("vol_target", I.params["vol_target"])
    scale = min(1.0, tgt / np.sqrt(w @ I.cov @ w))
    w *= scale
    w[I.assets.index("cash")] += 1 - w.sum()
    return w


# ---------------------------------------------------------- B. return-optimized
def max_sharpe(I, p):
    mu = _mu(I, p)
    return _opt(lambda w: -sharpe(w, I, mu), I, p)


def black_litterman(I, p):
    delta = p.get("risk_aversion", I.params["risk_aversion"])
    tau = p.get("tau", 0.05)
    pi = delta * I.cov @ normalize(I.mkt) + I.rf
    conf = p.get("view_confidence", 0.5)
    omega = np.diag(np.diag(tau * I.cov)) * (1 - conf) / conf
    A = np.linalg.inv(tau * I.cov)
    B = np.linalg.inv(omega)
    post = np.linalg.solve(A + B, A @ pi + B @ _mu(I, p))
    return _opt(lambda w: -(w @ post - 0.5 * delta * w @ I.cov @ w), I, p)


def robust_mv(I, p):
    mu = _mu(I, p)
    k = p.get("kappa", I.params["robust_kappa"])
    lam = p.get("risk_aversion", I.params["risk_aversion"])
    Om = np.diag(np.diag(I.cov)) / 12  # estimation-error covariance of the mean (~1y of data)
    return _opt(lambda w: -(w @ mu - k * np.sqrt(w @ Om @ w + 1e-12) - 0.5 * lam * w @ I.cov @ w), I, p)


def resampled_frontier(I, p):
    rng = np.random.default_rng(p.get("seed", 11))
    draws = p.get("draws", I.params["resample_draws"]) // 4
    L = np.linalg.cholesky(I.cov / 12)
    ws = []
    for _ in range(draws):
        sim = rng.standard_normal((60, I.n)) @ L.T + _mu(I, p) / 12
        m, c = sim.mean(0) * 12, np.cov(sim.T) * 12 + 1e-8 * np.eye(I.n)
        J = Inputs(I.assets, m, c, I.hist, I.rf, I.mkt, I.bench, I.cap, I.params, I.regime)
        ws.append(_opt(lambda w: -sharpe(w, J, m), J, p))
    return normalize(np.mean(ws, 0))


def mean_downside(I, p):
    S = I.scenarios()
    mu = _mu(I, p)
    mar = I.rf / 12

    def obj(w):
        r = S @ w
        dd = np.sqrt(np.mean(np.minimum(r - mar, 0) ** 2) * 12)
        return -(w @ mu - I.rf) / (dd + 1e-9)
    return _opt(obj, I, p)


# ------------------------------------------------------------ C. risk-structured
@risky_only
def gmv(I, p):
    return _opt(lambda w: w @ I.cov @ w, I, p, jac=lambda w: 2 * I.cov @ w)


@risky_only
def risk_parity(I, p):
    b = np.full(I.n, 1 / I.n)
    x = inverse_vol(I, p)
    for _ in range(2000):  # Spinu-style fixed point on y = Σx, x_i = b_i / y_i scaled
        y = I.cov @ x
        x_new = np.sqrt(b * x / np.maximum(y, 1e-16))
        x_new /= x_new.sum()
        if np.abs(x_new - x).max() < 1e-12:
            break
        x = x_new
    w = normalize(x)
    cap = min(p.get("max_weight", I.cap), I.cap)
    return w if w.max() <= cap else _opt(lambda w: np.var(w * (I.cov @ w)) * 1e6, I, p, x0=w)


@risky_only
def hrp(I, p):
    sd = np.sqrt(np.diag(I.cov))
    C = I.cov / np.outer(sd, sd)
    D = np.sqrt(np.clip((1 - C) / 2, 0, None))
    np.fill_diagonal(D, 0)
    order = list(leaves_list(linkage(squareform(D, checks=False), "single")))
    w = np.ones(I.n)
    clusters = [order]
    while clusters:
        nxt = []
        for c in clusters:
            if len(c) < 2:
                continue
            h = len(c) // 2
            a, b = c[:h], c[h:]

            def cvar(ix):
                sub = I.cov[np.ix_(ix, ix)]
                iv = 1 / np.diag(sub)
                iv /= iv.sum()
                return iv @ sub @ iv
            va, vb = cvar(a), cvar(b)
            alpha = 1 - va / (va + vb)
            w[a] *= alpha
            w[b] *= 1 - alpha
            nxt += [a, b]
        clusters = nxt
    return normalize(w)


@risky_only
def max_diversification(I, p):
    sd = np.sqrt(np.diag(I.cov))
    return _opt(lambda w: -(w @ sd) / np.sqrt(w @ I.cov @ w), I, p)


@risky_only
def min_correlation(I, p):
    """Varadi et al. (2012) Minimum Correlation Algorithm (MCA)."""
    sd = np.sqrt(np.diag(I.cov))
    C = I.cov / np.outer(sd, sd)
    off = C[~np.eye(I.n, dtype=bool)]
    adj = 1 - (C - off.mean()) / (off.std() + 1e-12)
    adj = np.clip(adj, 0, None)
    np.fill_diagonal(adj, 0)
    avg = adj.mean(1)
    rank = avg.argsort().argsort() + 1
    rw = rank / rank.sum()
    w = adj @ rw
    return normalize(normalize(w) / sd)


# ------------------------------------------------------------- D. non-traditional
@risky_only
def cvar_min(I, p):
    """Rockafellar–Uryasev LP: min  z + 1/((1-a)T) Σ u_t   s.t. u_t >= -r_t'w - z, u >= 0."""
    S = I.scenarios()
    T, n = S.shape
    a = p.get("alpha", I.params["cvar_alpha"])
    cap = min(p.get("max_weight", I.cap), I.cap)
    c = np.r_[np.zeros(n), 1.0, np.full(T, 1 / ((1 - a) * T))]
    A = np.hstack([-S, -np.ones((T, 1)), -np.eye(T)])
    res = linprog(c, A_ub=A, b_ub=np.zeros(T), A_eq=np.r_[np.ones(n), 0, np.zeros(T)][None, :], b_eq=[1],
                  bounds=[(0, cap)] * n + [(None, None)] + [(0, None)] * T, method="highs")
    return normalize(res.x[:n]) if res.success else gmv(I, p)


def max_dd_constrained(I, p):
    S = I.scenarios()
    lim = p.get("max_dd_limit", I.params["max_dd_limit"])
    mu = _mu(I, p)

    def mdd(w):
        nav = np.cumprod(1 + S @ w)
        return (nav / np.maximum.accumulate(nav) - 1).min()
    w0 = gmv(I, p)
    return _opt(lambda w: -(w @ mu), I, p, cons=[{"type": "ineq", "fun": lambda w: mdd(w) - lim}], x0=w0)


@risky_only
def tail_risk_parity(I, p):
    """Equal expected-shortfall contributions (Boudt, Carl & Peterson 2013), historical ES."""
    S = I.scenarios()
    w = inverse_vol(I, p)
    for _ in range(300):
        r = S @ w
        q = np.quantile(r, 0.05)
        tail = r <= q
        contrib = -w * S[tail].mean(0)
        contrib = np.clip(contrib, 1e-8, None)
        share = contrib / contrib.sum()
        w_new = normalize(w * (1 / I.n / share) ** 0.3)
        if np.abs(w_new - w).max() < 1e-8:
            break
        w = w_new
    cap = min(p.get("max_weight", I.cap), I.cap)
    return w if w.max() <= cap else _opt(lambda x: np.sum((x - w) ** 2), I, p, x0=normalize(np.minimum(w, cap)))


def tpa_two_factor(I, p):
    """Total Portfolio Approach (Ang, Brandt & Denison 2014): any asset may be used, but the total
    portfolio must match the reference portfolio's equity and bond factor exposures and risk."""
    S = I.hist
    eq = S[:, I.assets.index("us_large_cap")] - S[:, I.assets.index("cash")]
    bd = S[:, I.assets.index("intermediate_treasuries")] - S[:, I.assets.index("cash")]
    X = np.c_[np.ones(len(eq)), eq, bd]
    B = np.linalg.lstsq(X, S - S[:, [I.assets.index("cash")]], rcond=None)[0][1:].T  # N x 2
    ref = B.T @ I.bench
    tol = p.get("exposure_tolerance", 0.10)
    vref = np.sqrt(I.bench @ I.cov @ I.bench)
    mu = _mu(I, p)
    cons = [{"type": "ineq", "fun": lambda w, k=k: tol - abs(B[:, k] @ w - ref[k] * p.get("risk_scale", 0.85))} for k in range(2)]
    cons.append({"type": "ineq", "fun": lambda w: vref - np.sqrt(w @ I.cov @ w)})
    return _opt(lambda w: -(w @ mu), I, p, cons=cons, x0=normalize(I.bench + 0.01))


# --------------------------------------------------------------------- E. agentic
def adversarial_diversifier(I, p, centroid: np.ndarray):
    floor = p.get("sharpe_floor", I.params["adversarial_sharpe_floor"])
    s_max = sharpe(max_sharpe(I, {}), I)
    best, val = None, -np.inf
    rng = np.random.default_rng(p.get("seed", 3))
    starts = [np.eye(I.n)[i] * 0.6 + 0.4 / I.n for i in range(I.n)] + [rng.dirichlet(np.ones(I.n)) for _ in range(6)]
    for x0 in starts:
        w = _opt(lambda w: -((w - centroid) @ I.cov @ (w - centroid)), I, p, x0=x0,
                 cons=[{"type": "ineq", "fun": lambda w: sharpe(w, I) - floor * s_max}])
        v = (w - centroid) @ I.cov @ (w - centroid)
        if sharpe(w, I) >= floor * s_max - 1e-4 and v > val:
            best, val = w, v
    return best if best is not None else max_sharpe(I, {})


# Researcher library: methods NOT in the fixed registry that the PC researcher may propose.
def max_entropy(I, p):
    """Bera & Park (2008): maximise Shannon entropy of weights subject to a Sharpe floor."""
    floor = p.get("sharpe_floor", I.params["researcher_min_sharpe_floor"])
    s_max = sharpe(max_sharpe(I, {}), I)
    return _opt(lambda w: np.sum(w * np.log(w + 1e-12)), I, p,
                cons=[{"type": "ineq", "fun": lambda w: sharpe(w, I) - floor * s_max}])


def fractional_kelly(I, p):
    """MacLean, Thorp & Ziemba (2010): growth-optimal portfolio scaled by a Kelly fraction (rest in cash)."""
    f = p.get("kelly_fraction", 0.25)
    w = _opt(lambda w: -(w @ I.mu - 0.5 * w @ I.cov @ w), I, {**p, "max_weight": 1.0})
    w = f * w
    w[I.assets.index("cash")] += 1 - w.sum()
    return w


@risky_only
def min_tail_dependence(I, p):
    """Minimise average lower-tail co-exceedance (empirical, 10% quantile)."""
    S = I.hist
    q = np.quantile(S, 0.10, axis=0)
    E = (S <= q).astype(float)
    TD = (E.T @ E) / E.sum(0)
    return _opt(lambda w: w @ TD @ w, I, p)


@risky_only
def diversified_risk_parity(I, p):
    """Meucci (2009) / Lohre et al. (2014): maximise effective number of uncorrelated bets."""
    vals, vecs = np.linalg.eigh(I.cov)

    def neg_enb(w):
        q = (vecs.T @ w) ** 2 * vals
        q = q / q.sum()
        return np.sum(q * np.log(q + 1e-12))
    return _opt(neg_enb, I, p, x0=risk_parity(I, p))


FIXED: dict[str, tuple[str, str, str, Callable]] = {
    # id: (category, name, reference, fn)
    "equal_weight": ("A", "Equal Weight", "DeMiguel, Garlappi & Uppal (2009)", equal_weight),
    "market_cap": ("A", "Market-Cap Weight", "Sharpe (1964)", market_cap),
    "inverse_vol": ("A", "Inverse Volatility", "Kirby & Ostdiek (2012)", inverse_vol),
    "inverse_variance": ("A", "Inverse Variance", "Kirby & Ostdiek (2012)", inverse_variance),
    "vol_targeting": ("A", "Volatility Targeting", "Moreira & Muir (2017)", vol_targeting),
    "max_sharpe": ("B", "Maximum Sharpe Ratio", "Markowitz (1952)", max_sharpe),
    "black_litterman": ("B", "Black-Litterman", "Black & Litterman (1992)", black_litterman),
    "robust_mv": ("B", "Robust Mean-Variance", "Goldfarb & Iyengar (2003)", robust_mv),
    "resampled_frontier": ("B", "Resampled Efficient Frontier", "Michaud (1998)", resampled_frontier),
    "mean_downside": ("B", "Mean-Downside Risk (Sortino)", "Sortino & van der Meer (1991)", mean_downside),
    "gmv": ("C", "Global Minimum Variance", "Clarke, de Silva & Thorley (2006)", gmv),
    "risk_parity": ("C", "Risk Parity", "Maillard, Roncalli & Teïletche (2010)", risk_parity),
    "hrp": ("C", "Hierarchical Risk Parity", "López de Prado (2016)", hrp),
    "max_diversification": ("C", "Maximum Diversification", "Choueifaty & Coignard (2008)", max_diversification),
    "min_correlation": ("C", "Minimum Correlation", "Varadi et al. (2012)", min_correlation),
    "cvar_min": ("D", "CVaR Minimization", "Rockafellar & Uryasev (2000)", cvar_min),
    "max_dd_constrained": ("D", "Max Drawdown Constrained", "Chekhlov, Uryasev & Zabarankin (2005)", max_dd_constrained),
    "tail_risk_parity": ("D", "Tail Risk Parity", "Boudt, Carl & Peterson (2013)", tail_risk_parity),
    "tpa_two_factor": ("D", "Total Portfolio Approach", "Ang, Brandt & Denison (2014)", tpa_two_factor),
}

RESEARCH_LIBRARY: dict[str, tuple[str, str, Callable, str]] = {
    "max_entropy": ("Maximum Entropy", "Bera & Park (2008)", max_entropy,
                    "Maximise Shannon entropy of weights subject to a minimum Sharpe ratio floor."),
    "diversified_risk_parity": ("Diversified Risk Parity", "Meucci (2009); Lohre, Opfer & Ország (2014)", diversified_risk_parity,
                                "Equalise risk across principal (uncorrelated) bets rather than assets."),
    "min_tail_dependence": ("Minimum Tail Dependence", "Lower-tail co-exceedance minimisation", min_tail_dependence,
                            "Minimise joint crash probability across holdings."),
    "fractional_kelly": ("Fractional Kelly", "MacLean, Thorp & Ziemba (2010)", fractional_kelly,
                         "Growth-optimal portfolio scaled by a Kelly fraction, residual in cash."),
}

CATEGORY_NAMES = {"A": "Heuristic", "B": "Return-Optimized", "C": "Risk-Structured", "D": "Non-Traditional", "E": "Agentic"}
