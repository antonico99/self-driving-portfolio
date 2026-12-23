# High-Yield Corporates — investment case

**Expected return (3y, nominal):** 5.68%  
**Volatility:** 9.80%  
**Confidence:** 0.80

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 4.74% | 0.75 | Starting yield less expected losses plus duration effect. |
| historical | 6.28% | 0.35 | Realized annualized return over full history. |
| regime_adjusted | 7.14% | 0.45 | Historical excess return conditioned on regime (duration benefits late-cycle). |
| bl_equilibrium | 5.33% | 0.45 | Market-implied return from cap weights. |
| auto_blend | 5.68% | | confidence-weighted |

## Judge
Choice: auto_blend; weights: yield_based 38%, regime_adjusted 22%, bl_equilibrium 22%, historical 18%.  
Method dispersion 2.4% (tight). Methods broadly agree: accept auto-blend.  
Final vs auto-blend: +0.00%

## Signals
{
 "momentum_12_1": 0.11682264346421367,
 "trend_vs_10m_ma": 0.053931535793914964,
 "five_year_return_z": 1.3719255513762527,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": -1
}

## Scenarios
Bear 4.74% / Base 5.68% / Bull 7.14%

## Key considerations
- Spread compression vs. late-cycle default risk; energy sector concentration
