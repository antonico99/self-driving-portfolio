# Intermediate Treasuries — investment case

**Expected return (3y, nominal):** 4.71%  
**Volatility:** 5.93%  
**Confidence:** 0.78

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 4.71% | 0.75 | Starting yield less expected losses plus duration effect. |
| historical | 4.13% | 0.35 | Realized annualized return over full history. |
| regime_adjusted | 6.10% | 0.45 | Historical excess return conditioned on regime (duration benefits late-cycle). |
| bl_equilibrium | 3.43% | 0.45 | Market-implied return from cap weights. |
| auto_blend | 4.63% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: yield_based 50%, regime_adjusted 20%, bl_equilibrium 15%, historical 15%.  
The macro regime is late-cycle, so the judge tilts toward the valuation method (yield_based) and the regime-adjusted method, per rule 2. Yield_based gets the largest weight (0.5) because the starting yield of 4.1% and 7.3 duration are the most direct, observable inputs for a fixed-income asset. Regime_adjusted gets 0.2 rather than more because its 6.1% estimate depends on a duration-benefit assumption and a 0.8 multiplier, and the stagflation_risk flag (True) argues against assuming a full late-cycle duration tailwind. Its excess term is also a judgment, not a measured input. BL equilibrium (0.15) anchors the estimate to market-implied returns, and historical (0.15) reflects the realized 4.1% return over 30 years. Signals are mixed and do not set the CMA: negative 12-1 momentum and negative trend (both -1) argue for a lower estimate, while the mean-reversion signal (+1, 5-year z of -2.06) argues for a higher one. The blend sits near the middle of the method range, which balances these, and the 0.5 weight on yield_based keeps the result tied to current yields. Expected default loss is zero for Treasuries, so no default adjustment applies. The Treasury hedge role in a non-inflationary shock is not a return input and is noted for the memo only.  
Final vs auto-blend: +0.08%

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
Bear 3.43% / Base 4.71% / Bull 6.10%

## Key considerations
- Primary recession hedge in a non-inflationary shock
