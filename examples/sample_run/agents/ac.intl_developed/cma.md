# International Developed — investment case

**Expected return (3y, nominal):** 7.87%  
**Volatility:** 18.94%  
**Confidence:** 0.61

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 8.00% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 7.14% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 7.64% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 10.55% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 5.88% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 7.00% | 0.45 | Consensus / survey forecast. |
| auto_blend | 7.80% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 26%, regime_adjusted 22%, implied_erp 22%, bl_equilibrium 12%, historical_erp 9%, survey 9%.  
Method dispersion 4.7% (moderate). Late-cycle: tilt to valuation and regime-adjusted methods.  
Final vs auto-blend: +0.07%

## Signals
{
 "momentum_12_1": 0.31974402408351366,
 "trend_vs_10m_ma": 0.14833227738440113,
 "five_year_return_z": 0.06674607421861352,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 5.88% / Base 7.87% / Bull 10.55%

## Key considerations
- Currency translation: weaker USD is a tailwind for USD investors
