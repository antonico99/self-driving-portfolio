# International Sovereign Bonds — investment case

**Expected return (3y, nominal):** 4.06%  
**Volatility:** 8.72%  
**Confidence:** 0.83

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 3.62% | 0.75 | Starting yield less expected losses plus duration effect. |
| historical | 3.23% | 0.35 | Realized annualized return over full history. |
| regime_adjusted | 5.26% | 0.45 | Historical excess return conditioned on regime (duration benefits late-cycle). |
| bl_equilibrium | 4.21% | 0.45 | Market-implied return from cap weights. |
| auto_blend | 4.06% | | confidence-weighted |

## Judge
Choice: auto_blend; weights: yield_based 38%, regime_adjusted 22%, bl_equilibrium 22%, historical 18%.  
Dispersion across the four methods is 2.0 pp (0.0323 to 0.0526), which is tight under the judge rule, so the confidence-weighted auto-blend is accepted. The weights above are the normalized confidence weights (0.75, 0.35, 0.45, 0.45 over a sum of 2.00), and they reproduce the auto-blend of about 4.06%. Regime context is late-cycle with stagflation risk flagged. Late-cycle favours the valuation-anchored yield-based method, which is weighted highest. The regime-adjusted estimate (5.26%) is the most optimistic and rests on a historical excess conditioned on a duration benefit, so it is kept at a moderate weight rather than dominating. Stagflation risk argues against over-weighting the regime-adjusted result, and the blend stays close to the starting yield. Signals are mixed: momentum is positive, trend is negative, and mean reversion fires long (z = -1.95, a stretched 5-year return), which is consistent with a modest rather than aggressive expected return and does not override the blend. The main unmodelled risk is unhedged currency exposure: the dollar sensitivity is negative, and none of the four methods prices FX translation, so the estimate is a local-currency-style return and may overstate or understate USD outcomes. This should be flagged to the committee. No clamping is needed, since the blend lies inside the method range.  
Final vs auto-blend: +0.00%

## Signals
{
 "momentum_12_1": 0.026315516809885642,
 "trend_vs_10m_ma": -0.028096217496933695,
 "five_year_return_z": -1.9461836735294429,
 "momentum_signal": 1,
 "trend_signal": -1,
 "mean_reversion_signal": 1
}

## Scenarios
Bear 3.23% / Base 4.06% / Bull 5.26%

## Key considerations
- Unhedged currency exposure
