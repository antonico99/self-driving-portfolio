# Investment-Grade Corporates — investment case

**Expected return (3y, nominal):** 4.90%  
**Volatility:** 6.50%  
**Confidence:** 0.86

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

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
Method spread is about 1.7 pp (range 4.2% to 5.9%), which is tight under the judge rules, so the auto-blend is accepted. The weights replicate the confidence-weighted blend (about 4.90%). The late-cycle regime would argue for a tilt toward yield_based and regime_adjusted, but the tight dispersion does not justify overriding the blend. The yield_based method (5.0% starting yield less 0.2% default loss and a small duration price effect) is the most defensible anchor, and the regime_adjusted estimate of 5.9% rests on a modest sample. Stagflation_risk=True is a headwind for the inflation-sensitive (−) credit component and, combined with the 8.3 duration, adds rate-sensitivity risk. The BBB concentration and credit-spread duration are not captured by any method, so they bias the estimate toward downside risk rather than upside. Momentum (+1) and trend (+1) confirm mild positive carry; mean reversion is neutral (z = −0.43, below the |z| > 1 threshold). Net: accept the auto-blend of about 4.9% with a downside-skewed risk note.  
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
