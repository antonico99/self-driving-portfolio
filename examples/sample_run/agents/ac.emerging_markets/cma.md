# Emerging Markets — investment case

**Expected return (3y, nominal):** 10.04%  
**Volatility:** 25.13%  
**Confidence:** 0.35

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 9.50% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 8.34% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 8.58% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 15.44% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 7.69% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 8.00% | 0.45 | Consensus / survey forecast. |
| auto_blend | 9.81% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 24%, regime_adjusted 20%, implied_erp 20%, bl_equilibrium 16%, historical_erp 12%, survey 8%.  
Method dispersion 7.8% (wide). Late-cycle: tilt to valuation and regime-adjusted methods. CAPE 13 is cheap: tilt toward historical and BL.  
Final vs auto-blend: +0.23%

## Signals
{
 "momentum_12_1": 0.6345906403718169,
 "trend_vs_10m_ma": 0.18703315132792286,
 "five_year_return_z": 0.8100024148877353,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 7.69% / Base 10.04% / Bull 15.44%

## Key considerations
- China weight and geopolitics; commodity linkage
