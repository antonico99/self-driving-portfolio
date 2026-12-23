# US Growth — investment case

**Expected return (3y, nominal):** 5.42%  
**Volatility:** 18.39%  
**Confidence:** 0.20

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 12.50% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 10.74% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 7.32% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 2.76% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 3.23% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 6.00% | 0.45 | Consensus / survey forecast. |
| auto_blend | 6.83% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 33%, implied_erp 28%, regime_adjusted 17%, bl_equilibrium 9%, survey 7%, historical_erp 5%.  
Method dispersion 9.7% (wide). Late-cycle: tilt to valuation and regime-adjusted methods. CAPE 31 > 30: 60% weight to valuation methods, historical ERP capped at 5%.  
Final vs auto-blend: -1.41%

## Signals
{
 "momentum_12_1": 0.3242821143576826,
 "trend_vs_10m_ma": 0.1512431517950945,
 "five_year_return_z": -0.35569623554634827,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 2.76% / Base 5.42% / Bull 12.50%

## Key considerations
- Long-duration equity; most exposed to valuation compression
