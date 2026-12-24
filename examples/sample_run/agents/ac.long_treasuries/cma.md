# Long-Term Treasuries — investment case

**Expected return (3y, nominal):** 5.57%  
**Volatility:** 12.86%  
**Confidence:** 0.62

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 6.08% | 0.75 | Starting yield less expected losses plus duration effect. |
| historical | 4.93% | 0.35 | Realized annualized return over full history. |
| regime_adjusted | 7.66% | 0.45 | Historical excess return conditioned on regime (duration benefits late-cycle). |
| bl_equilibrium | 3.12% | 0.45 | Market-implied return from cap weights. |
| auto_blend | 5.57% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: yield_based 40%, regime_adjusted 20%, historical 20%, bl_equilibrium 20%.  
Dispersion is moderate, so the auto-blend is not automatically accepted. The late-cycle regime calls for a tilt toward valuation methods, so yield-based gets the largest weight (40%), anchored on the 4.7% starting yield and 16.5 duration. Regime-adjusted is held at 20% rather than more because its 7.66% rests on a historical excess return that the stagflation flag directly undermines, since the hedge fails in inflationary shocks. Historical (20%) keeps the long-run realized premium in view. BL equilibrium (20%) is the market-implied anchor and tempers the upside from yield-based. Signals are mixed: momentum (12-1) and trend are negative, which argues for caution, while the 5-year z-score of -1.54 gives a mean-reversion buy signal. The signals confirm caution on the upside but do not override the valuation anchor. The valuation inputs are a yield-based estimate and the yield-based method assumes a -25 bp yield change, so its estimate is sensitive to the rate path. The resulting blend is close to the 5.57% auto-blend. Final number is computed by code and clamped to the method range.  
Final vs auto-blend: +0.01%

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
Bear 3.12% / Base 5.57% / Bull 7.66%

## Key considerations
- Term-premium and fiscal supply risk; hedge fails in inflationary shocks
