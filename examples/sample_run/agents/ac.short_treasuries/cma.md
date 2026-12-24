# Short-Term Treasuries — investment case

**Expected return (3y, nominal):** 3.79%  
**Volatility:** 1.93%  
**Confidence:** 0.87

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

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
Dispersion is tight, so the judge rules call for accepting the auto-blend. The weights mirror the confidence-weighted blend. The yield-based method carries the most weight because it is the most direct valuation anchor for a near-cash asset: the 3.8% starting yield, 1.9 duration and zero expected default loss make it the primary driver. Regime-adjusted and BL are weighted in the middle, consistent with a late-cycle regime (confidence 0.72) that favors valuation and regime-aware methods. Historical is weighted lowest, since it reflects a full-sample average that includes very different policy-rate environments. Signals are mixed in direction: momentum and trend are positive, while the 5-year return z-score of -2.08 flags a mean-reversion signal that argues for a modest hedge against an overly optimistic blend. The stagflation flag is set, but for short Treasuries it mainly raises the risk that the policy-rate path stays higher for longer, which the yield-based method already reflects through the -25 bp expected yield change. The final number is computed in code and clamped to the method range.  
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
