"""Market-data layer.

Three sources, in priority order:
  1. data/returns.csv   — your own monthly total returns (Date index, one column per asset slug)
  2. --source yfinance  — downloads the ETF proxies listed in config/universe.yaml (needs `pip install yfinance`)
  3. synthetic          — a reproducible, roughly calibrated 1996–2026 factor-model history with
                          dot-com, GFC, COVID and 2022 rate-shock episodes. For development only.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class MarketData:
    returns: pd.DataFrame          # monthly simple total returns, columns = asset slugs
    rf_annual: float
    source: str

    def window(self, end: str | None = None) -> "MarketData":
        if end is None:
            return self
        return MarketData(self.returns.loc[:end], self.rf_annual, self.source)


# ------------------------------------------------------------------ synthetic
# (annual mean, annual vol, loadings on factors E,U,S,V,R,C,I,G,D)
_FACTORS = ["E", "U", "S", "V", "R", "C", "I", "G", "D"]
_SPEC = {
    "us_large_cap":            (0.100, 0.155, [0.92, 0.25, 0.0, 0.0, -0.05, 0.10, 0.05, 0.0, 0.05]),
    "us_small_cap":            (0.095, 0.200, [0.82, 0.20, 0.45, 0.10, -0.05, 0.20, 0.05, 0.0, 0.0]),
    "us_value":                (0.095, 0.155, [0.88, 0.20, 0.10, 0.35, 0.00, 0.15, 0.10, 0.0, 0.0]),
    "us_growth":               (0.110, 0.170, [0.88, 0.25, 0.0, -0.35, -0.05, 0.05, 0.0, 0.0, 0.05]),
    "intl_developed":          (0.065, 0.165, [0.88, -0.30, 0.0, 0.10, 0.0, 0.10, 0.10, 0.0, -0.25]),
    "emerging_markets":        (0.080, 0.220, [0.78, -0.30, 0.10, 0.0, -0.05, 0.20, 0.25, 0.05, -0.35]),
    "short_treasuries":        (0.028, 0.018, [-0.15, 0.0, 0.0, 0.0, 0.80, -0.05, -0.10, 0.0, 0.0]),
    "intermediate_treasuries": (0.042, 0.055, [-0.20, 0.0, 0.0, 0.0, 0.95, -0.10, -0.15, 0.05, 0.0]),
    "long_treasuries":         (0.055, 0.120, [-0.20, 0.0, 0.0, 0.0, 0.93, -0.10, -0.20, 0.05, 0.0]),
    "ig_corporates":           (0.050, 0.065, [0.20, 0.0, 0.0, 0.0, 0.75, 0.45, -0.10, 0.0, 0.0]),
    "hy_corporates":           (0.065, 0.090, [0.60, 0.0, 0.10, 0.0, 0.10, 0.65, 0.05, 0.0, 0.0]),
    "intl_sovereigns":         (0.035, 0.080, [0.05, 0.0, 0.0, 0.0, 0.60, 0.0, 0.0, 0.10, -0.65]),
    "intl_corporates":         (0.040, 0.075, [0.20, 0.0, 0.0, 0.0, 0.50, 0.35, 0.0, 0.05, -0.60]),
    "usd_em_debt":             (0.065, 0.095, [0.50, 0.0, 0.0, 0.0, 0.45, 0.55, 0.10, 0.0, -0.20]),
    "reits":                   (0.090, 0.200, [0.72, 0.15, 0.25, 0.10, 0.25, 0.30, 0.10, 0.0, 0.0]),
    "gold":                    (0.070, 0.155, [0.05, 0.0, 0.0, 0.0, 0.25, 0.0, 0.35, 0.80, -0.35]),
    "commodities":             (0.030, 0.200, [0.35, 0.0, 0.0, 0.10, -0.10, 0.10, 0.85, 0.10, -0.25]),
    "cash":                    (0.022, 0.006, [0.0, 0.0, 0.0, 0.0, 0.10, 0.0, 0.0, 0.0, 0.0]),
}
# episodes: (start, end, monthly factor mean shifts in factor-vol units)
_EPISODES = [
    ("2000-09", "2002-09", {"E": -0.45, "V": 0.35, "R": 0.30}),
    ("2007-11", "2009-02", {"E": -0.80, "C": -0.70, "R": 0.45, "D": 0.20}),
    ("2009-03", "2010-03", {"E": 0.60, "C": 0.70}),
    ("2020-02", "2020-03", {"E": -2.20, "C": -2.00, "R": 1.00}),
    ("2020-04", "2020-08", {"E": 0.90, "C": 0.80}),
    ("2022-01", "2022-10", {"E": -0.45, "R": -1.00, "I": 0.50, "D": 0.40, "V": 0.40}),
]


def synthetic(start="1996-01", end="2026-02", seed=7, rf=0.037) -> MarketData:
    rng = np.random.default_rng(seed)
    idx = pd.period_range(start, end, freq="M").to_timestamp("M")
    T, K = len(idx), len(_FACTORS)
    df_t = 5.0
    f = rng.standard_t(df_t, size=(T, K)) / np.sqrt(df_t / (df_t - 2))
    for s, e, shifts in _EPISODES:
        m = (idx >= pd.Timestamp(s)) & (idx <= pd.Timestamp(e) + pd.offsets.MonthEnd(0))
        for k, v in shifts.items():
            f[m, _FACTORS.index(k)] += v
    out = {}
    for a, (mu, vol, load) in _SPEC.items():
        b = np.array(load, float)
        sys_var = float(b @ b)
        idio = max(1.0 - sys_var, 0.05)
        scale = 1.0 / np.sqrt(sys_var + idio)
        eps = rng.standard_t(df_t, T) / np.sqrt(df_t / (df_t - 2))
        z = (f @ b + np.sqrt(idio) * eps) * scale
        z = z - z.mean()          # mean enforced exactly below
        out[a] = (mu / 12) + z * vol / np.sqrt(12)
    return MarketData(pd.DataFrame(out, index=idx), rf, "synthetic")


# ----------------------------------------------------------------- real data
def from_csv(path: str | Path, rf=0.037) -> MarketData:
    df = pd.read_csv(path, index_col=0, parse_dates=True).sort_index()
    return MarketData(df.dropna(how="all"), rf, f"csv:{path}")


def from_yfinance(universe: dict, rf=0.037, start="1996-01-01") -> MarketData:  # pragma: no cover - network
    import yfinance as yf  # optional dependency
    tickers = {v["ticker"]: k for k, v in universe["assets"].items()}
    px = yf.download(list(tickers), start=start, auto_adjust=True, progress=False)["Close"]
    rets = px.resample("ME").last().pct_change().rename(columns=tickers)
    return MarketData(rets.dropna(how="all"), rf, "yfinance")


def load(source: str, universe: dict, root: Path, seed: int = 7) -> MarketData:
    rf = universe.get("risk_free_rate", 0.037)
    csv = root / "data" / "returns.csv"
    if source == "csv" or (source == "auto" and csv.exists()):
        md = from_csv(csv, rf)
    elif source == "yfinance":
        md = from_yfinance(universe, rf)
    else:
        md = synthetic(seed=seed, rf=rf)
    missing = [a for a in universe["assets"] if a not in md.returns.columns]
    if missing:
        raise ValueError(f"returns data missing assets: {missing}")
    md.returns = md.returns[list(universe["assets"])]
    return md


def fetch_fred_snapshot() -> dict:  # pragma: no cover - network
    """Refresh numeric macro indicators from FRED's public CSV endpoint (no key)."""
    import io
    import requests
    series = {"cpi": "CPIAUCSL", "core": "CPILFESL", "unrate": "UNRATE", "payems": "PAYEMS",
              "ff": "FEDFUNDS", "t10y2y": "T10Y2Y", "hy": "BAMLH0A0HYM2", "gdp": "GDPC1", "nfci": "NFCI"}
    got = {}
    for k, sid in series.items():
        r = requests.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", timeout=30)
        r.raise_for_status()
        s = pd.read_csv(io.StringIO(r.text), index_col=0, parse_dates=True).iloc[:, 0]
        got[k] = pd.to_numeric(s, errors="coerce").dropna()
    ind = {
        "cpi_yoy": float(got["cpi"].pct_change(12).iloc[-1]),
        "core_cpi_yoy": float(got["core"].pct_change(12).iloc[-1]),
        "unemployment_rate": float(got["unrate"].iloc[-1] / 100),
        "unemployment_rate_12m_low": float(got["unrate"].iloc[-12:].min() / 100),
        "nonfarm_payrolls_chg_k": float(got["payems"].diff().iloc[-1]),
        "policy_rate": float(got["ff"].iloc[-1] / 100),
        "policy_rate_6m_ago": float(got["ff"].iloc[-7] / 100),
        "yield_curve_10y2y": float(got["t10y2y"].iloc[-1] / 100),
        "hy_spread": float(got["hy"].iloc[-1] / 100),
        "hy_spread_6m_ago": float(got["hy"].iloc[-130] / 100),
        "real_gdp_growth_yoy": float(got["gdp"].pct_change(4).iloc[-1]),
        "real_gdp_growth_prev": float(got["gdp"].pct_change(4).iloc[-2]),
        "financial_conditions_index": float(got["nfci"].iloc[-1]),
    }
    return ind
