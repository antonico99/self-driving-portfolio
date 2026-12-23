# REITs — investment case

**Expected return (3y, nominal):** 6.99%  
**Volatility:** 21.43%  
**Confidence:** 0.50

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 10.50% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 9.14% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 7.64% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 5.72% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 4.55% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 7.00% | 0.45 | Consensus / survey forecast. |
| auto_blend | 7.29% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 26%, regime_adjusted 22%, implied_erp 22%, bl_equilibrium 12%, historical_erp 9%, survey 9%.  
Method dispersion 6.0% (moderate). Late-cycle: tilt to valuation and regime-adjusted methods.  
Final vs auto-blend: -0.30%

## Signals
{
 "momentum_12_1": 0.32600156271583014,
 "trend_vs_10m_ma": 0.163049371483301,
 "five_year_return_z": 0.3313057039980681,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 4.55% / Base 6.99% / Bull 10.50%

## Key considerations
- Rate-sensitive equity; office vs. data-centre dispersion
