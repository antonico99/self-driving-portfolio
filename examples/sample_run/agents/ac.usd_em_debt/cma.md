# USD Emerging Market Debt — investment case

**Expected return (3y, nominal):** 5.83%  
**Volatility:** 10.17%  
**Confidence:** 0.84

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 5.18% | 0.75 | Starting yield less expected losses plus duration effect. |
| historical | 6.25% | 0.35 | Realized annualized return over full history. |
| regime_adjusted | 7.14% | 0.45 | Historical excess return conditioned on regime (duration benefits late-cycle). |
| bl_equilibrium | 5.28% | 0.45 | Market-implied return from cap weights. |
| auto_blend | 5.83% | | confidence-weighted |

## Judge
Choice: auto_blend; weights: yield_based 38%, regime_adjusted 22%, bl_equilibrium 22%, historical 18%.  
Dispersion across methods is 1.96 pp (0.0518 to 0.0714), which is tight (<3 pp), so the judge accepts the auto-blend. The confidence-weighted weights reproduce the auto-blend of 0.0583. The late-cycle regime argues for a tilt toward valuation (yield-based) and regime-adjusted methods, and the weights carry that tilt: yield-based and regime-adjusted together account for 60% of the blend, with the historical and BL methods at 40%. Stagflation risk is flagged, which argues against leaning too heavily on the regime-adjusted estimate. The yield-based method is a sound anchor for a sovereign-credit asset with a 6.5% starting yield and 1.2% expected default loss. Momentum and trend are positive, and mean reversion is not firing (z = -0.59, inside the |z| > 1 threshold), so signals neither confirm nor contradict the blend. The CAPE rule does not apply to debt. The commodity-exporter and sovereign-credit considerations add downside tail risk that the blend does not fully capture, which should be reflected in the scenario analysis rather than in the point estimate.  
Final vs auto-blend: +0.00%

## Signals
{
 "momentum_12_1": 0.12382228648667382,
 "trend_vs_10m_ma": 0.08323430266920062,
 "five_year_return_z": -0.593443331315336,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 5.18% / Base 5.83% / Bull 7.14%

## Key considerations
- Sovereign credit; commodity exporters
