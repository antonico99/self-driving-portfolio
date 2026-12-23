# Gold — investment case

**Expected return (3y, nominal):** 6.24%  
**Volatility:** 17.28%  
**Confidence:** 0.56

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| real_yield_model | 4.14% | 0.50 | Inflation plus premium, penalized by real yields. |
| historical | 5.95% | 0.40 | Realized annualized return. |
| regime_adjusted | 9.46% | 0.45 | Defensive premium in late-cycle/recession. |
| bl_equilibrium | 4.53% | 0.40 | Market-implied return. |
| auto_blend | 6.01% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: real_yield_model 37%, regime_adjusted 33%, historical 15%, bl_equilibrium 15%.  
Method dispersion 5.3% (moderate). Late-cycle: tilt to valuation and regime-adjusted methods.  
Final vs auto-blend: +0.23%

## Signals
{
 "momentum_12_1": 0.20723769357635113,
 "trend_vs_10m_ma": 0.035827860647567045,
 "five_year_return_z": -0.23931977113595868,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 4.14% / Base 6.24% / Bull 9.46%

## Key considerations
- No cash flow; geopolitical and central-bank demand
