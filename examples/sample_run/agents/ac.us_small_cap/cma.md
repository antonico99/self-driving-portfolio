# US Small Cap — investment case

**Expected return (3y, nominal):** 7.91%  
**Volatility:** 22.13%  
**Confidence:** 0.50

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 11.00% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 9.54% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 8.05% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 8.00% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 5.00% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 7.50% | 0.45 | Consensus / survey forecast. |
| auto_blend | 8.11% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 26%, regime_adjusted 22%, implied_erp 22%, bl_equilibrium 12%, historical_erp 9%, survey 9%.  
Method dispersion 6.0% (wide). Late-cycle: tilt to valuation and regime-adjusted methods.  
Final vs auto-blend: -0.20%

## Signals
{
 "momentum_12_1": 0.5583239233180137,
 "trend_vs_10m_ma": 0.19448292465043182,
 "five_year_return_z": 1.3024096631354654,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": -1
}

## Scenarios
Bear 5.00% / Base 7.91% / Bull 11.00%

## Key considerations
- Compare against large cap and against corporate debt (refinancing risk)
- Higher floating-rate debt share makes small caps rate-sensitive
