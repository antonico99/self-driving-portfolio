# International Corporates — investment case

**Expected return (3y, nominal):** 4.15%  
**Volatility:** 7.97%  
**Confidence:** 0.86

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 3.50% | 0.75 | Starting yield less expected losses plus duration effect. |
| historical | 3.80% | 0.35 | Realized annualized return over full history. |
| regime_adjusted | 5.14% | 0.45 | Historical excess return conditioned on regime (duration benefits late-cycle). |
| bl_equilibrium | 4.52% | 0.45 | Market-implied return from cap weights. |
| auto_blend | 4.15% | | confidence-weighted |

## Judge
Choice: auto_blend; weights: yield_based 38%, regime_adjusted 22%, bl_equilibrium 22%, historical 18%.  
Dispersion across the four methods is about 1.6 pp (range 3.5% to 5.1%), which is tight under rule 1, so the auto-blend is accepted. The weights are the confidence-weighted shares (0.75, 0.35, 0.45, 0.45, normalised), and they reproduce the auto-blend of 4.15%. The late-cycle regime tilt would favour valuation and regime-adjusted methods. That tilt is largely offset here: the yield-based method carries the highest confidence and is the most grounded estimate (yield 3.8%, default loss 0.2%, duration 6), while the regime-adjusted estimate (5.1%) looks optimistic given stagflation risk. Signals are mildly positive (12-1 momentum +7.5%, trend slightly above the 10-month MA, mean-reversion not firing), which confirms rather than hedges the blend. Risks to flag for the committee: currency exposure is unhedged in the proxy, so dollar weakness is a return tailwind but dollar strength is a headwind, and the yield-based method assumes spreads hold. Spread widening in a stagflationary downturn could push realised returns toward the yield-based figure or below it. Auto-blend is within the method range, so no clamp is expected.  
Final vs auto-blend: +0.00%

## Signals
{
 "momentum_12_1": 0.07492818771525811,
 "trend_vs_10m_ma": 0.0018284932241305896,
 "five_year_return_z": -0.1090004155492309,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 3.50% / Base 4.15% / Bull 5.14%

## Key considerations
- Currency plus credit-spread duration
