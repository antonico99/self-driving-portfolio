# Investment-Grade Corporates — investment case

**Expected return (3y, nominal):** 4.90%  
**Volatility:** 6.50%  
**Confidence:** 0.86

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 4.66% | 0.75 | Starting yield less expected losses plus duration effect. |
| historical | 4.93% | 0.35 | Realized annualized return over full history. |
| regime_adjusted | 5.94% | 0.45 | Historical excess return conditioned on regime (duration benefits late-cycle). |
| bl_equilibrium | 4.22% | 0.45 | Market-implied return from cap weights. |
| auto_blend | 4.90% | | confidence-weighted |

## Judge
Choice: auto_blend; weights: yield_based 38%, regime_adjusted 22%, bl_equilibrium 22%, historical 18%.  
Method dispersion 1.7% (tight). Methods broadly agree: accept auto-blend.  
Final vs auto-blend: +0.00%

## Signals
{
 "momentum_12_1": 0.02460219168327038,
 "trend_vs_10m_ma": 0.04231688284853563,
 "five_year_return_z": -0.43087993529848867,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 4.22% / Base 4.90% / Bull 5.94%

## Key considerations
- Credit-spread duration; BBB concentration
