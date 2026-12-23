# Intermediate Treasuries — investment case

**Expected return (3y, nominal):** 4.63%  
**Volatility:** 5.93%  
**Confidence:** 0.78

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 4.71% | 0.75 | Starting yield less expected losses plus duration effect. |
| historical | 4.13% | 0.35 | Realized annualized return over full history. |
| regime_adjusted | 6.10% | 0.45 | Historical excess return conditioned on regime (duration benefits late-cycle). |
| bl_equilibrium | 3.43% | 0.45 | Market-implied return from cap weights. |
| auto_blend | 4.63% | | confidence-weighted |

## Judge
Choice: auto_blend; weights: yield_based 38%, regime_adjusted 22%, bl_equilibrium 22%, historical 18%.  
Method dispersion 2.7% (tight). Methods broadly agree: accept auto-blend.  
Final vs auto-blend: +0.00%

## Signals
{
 "momentum_12_1": -0.042525562532755856,
 "trend_vs_10m_ma": -0.00922983102739705,
 "five_year_return_z": -2.0591497853776186,
 "momentum_signal": -1,
 "trend_signal": -1,
 "mean_reversion_signal": 1
}

## Scenarios
Bear 3.43% / Base 4.63% / Bull 6.10%

## Key considerations
- Primary recession hedge in a non-inflationary shock
