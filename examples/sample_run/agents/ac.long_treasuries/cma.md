# Long-Term Treasuries — investment case

**Expected return (3y, nominal):** 5.98%  
**Volatility:** 12.86%  
**Confidence:** 0.62

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 6.08% | 0.75 | Starting yield less expected losses plus duration effect. |
| historical | 4.93% | 0.35 | Realized annualized return over full history. |
| regime_adjusted | 7.66% | 0.45 | Historical excess return conditioned on regime (duration benefits late-cycle). |
| bl_equilibrium | 3.12% | 0.45 | Market-implied return from cap weights. |
| auto_blend | 5.57% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: yield_based 47%, regime_adjusted 28%, bl_equilibrium 14%, historical 11%.  
Method dispersion 4.5% (moderate). Late-cycle: tilt to valuation and regime-adjusted methods.  
Final vs auto-blend: +0.41%

## Signals
{
 "momentum_12_1": -0.10896281654592532,
 "trend_vs_10m_ma": -0.037389885921171095,
 "five_year_return_z": -1.5420639885821525,
 "momentum_signal": -1,
 "trend_signal": -1,
 "mean_reversion_signal": 1
}

## Scenarios
Bear 3.12% / Base 5.98% / Bull 7.66%

## Key considerations
- Term-premium and fiscal supply risk; hedge fails in inflationary shocks
