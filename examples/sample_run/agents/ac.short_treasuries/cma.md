# Short-Term Treasuries — investment case

**Expected return (3y, nominal):** 3.79%  
**Volatility:** 1.93%  
**Confidence:** 0.87

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 3.96% | 0.75 | Starting yield less expected losses plus duration effect. |
| historical | 2.82% | 0.35 | Realized annualized return over full history. |
| regime_adjusted | 4.42% | 0.45 | Historical excess return conditioned on regime (duration benefits late-cycle). |
| bl_equilibrium | 3.63% | 0.45 | Market-implied return from cap weights. |
| auto_blend | 3.79% | | confidence-weighted |

## Judge
Choice: auto_blend; weights: yield_based 38%, regime_adjusted 22%, bl_equilibrium 22%, historical 18%.  
Method dispersion 1.6% (tight). Methods broadly agree: accept auto-blend.  
Final vs auto-blend: +0.00%

## Signals
{
 "momentum_12_1": 0.0008465673651871786,
 "trend_vs_10m_ma": 0.00451432972820065,
 "five_year_return_z": -2.0769705286217315,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 1
}

## Scenarios
Bear 2.82% / Base 3.79% / Bull 4.42%

## Key considerations
- Near-cash; tracks expected policy-rate path
