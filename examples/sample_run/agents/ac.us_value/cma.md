# US Value — investment case

**Expected return (3y, nominal):** 8.02%  
**Volatility:** 17.06%  
**Confidence:** 0.52

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 11.00% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 9.54% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 7.25% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 8.76% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 5.26% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 7.00% | 0.45 | Consensus / survey forecast. |
| auto_blend | 8.09% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 26%, regime_adjusted 22%, implied_erp 22%, bl_equilibrium 12%, historical_erp 9%, survey 9%.  
Method dispersion 5.7% (moderate). Late-cycle: tilt to valuation and regime-adjusted methods.  
Final vs auto-blend: -0.06%

## Signals
{
 "momentum_12_1": 0.33637510910046453,
 "trend_vs_10m_ma": 0.12896912652050352,
 "five_year_return_z": 0.7511999827481594,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 5.26% / Base 8.02% / Bull 11.00%

## Key considerations
- Financials and energy heavy; benefits from steeper curves
