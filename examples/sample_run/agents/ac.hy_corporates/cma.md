# High-Yield Corporates — investment case

**Expected return (3y, nominal):** 5.68%  
**Volatility:** 9.80%  
**Confidence:** 0.80

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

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
Dispersion across the four methods is tight, so rule 1 directs acceptance of the auto-blend. The confidence-weighted weights reproduce the auto-blend and are shown explicitly for transparency. Late-cycle logic (regime rule 2) is already reflected: yield-based carries the largest weight (0.375) as the valuation method, and regime-adjusted receives a meaningful share. Historical (6.28%) is not overweighted, since its 1996–2026 sample includes a benign spread-compression period and the current environment shows spread compression against late-cycle default risk. Stagflation risk (flag = True) argues against leaning on historical premia. Signals are mixed: momentum (+) and trend (+) confirm, while the 5-year return z-score of 1.37 fires a mean-reversion sell, which hedges against upside tilts. Energy sector concentration is a downside risk not captured by any method, so no upward adjustment is made. The default-loss assumption of 2% may be light for a late-cycle regime; this is flagged for committee review but not adjusted in the judge weights. Fixed income has no CAPE, so the equity valuation rule does not apply. Code computes the final number from these weights and clamps it to the method range.  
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
