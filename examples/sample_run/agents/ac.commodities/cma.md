# Commodities — investment case

**Expected return (3y, nominal):** 4.60%  
**Volatility:** 22.60%  
**Confidence:** 0.54

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| carry_model | 4.45% | 0.55 | Collateral + roll + partial inflation beta. |
| historical | 0.89% | 0.35 | Realized annualized return. |
| regime_adjusted | 4.74% | 0.45 | Supply-shock / stagflation adjustment. |
| bl_equilibrium | 6.37% | 0.40 | Market-implied return. |
| auto_blend | 4.25% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: regime_adjusted 40%, carry_model 30%, bl_equilibrium 20%, historical 10%.  
Dispersion is moderate, so the auto-blend is not automatically accepted. The late-cycle regime calls for tilting toward regime-adjusted and valuation-based methods, and the stagflation flag is true, which favours the supply-shock-aware regime-adjusted method as the largest weight. The carry model (collateral plus roll plus partial inflation beta) is the main forward-looking valuation anchor, so it gets the second-largest weight. Roll yield is currently negative (contango drag), which the carry model already captures. The BL equilibrium is a market-implied cross-check and gets a moderate weight. Historical realized return (about 0.9% annualized over 30 years, with a -69% max drawdown and a contango-depressed sample) is a weak forward predictor and is held at a low weight only as a floor-style check. Signals: 12-1 momentum and trend are positive, which supports the upside of the regime-adjusted and carry estimates. The 5-year return z-score is +2.5, which fires a mean-reversion sell signal and argues against leaning toward the high BL estimate. Net effect is a blend with a modest upward tilt from the carry and BL methods, held down by the historical drag and the mean-reversion warning. Vol is high (about 20%+), so this asset is a diversifier and not a return driver within the IPS 8–12% volatility band. The judge does not set the final number. Code computes it from these weights and clamps it to the method range.  
Final vs auto-blend: +0.34%

## Signals
{
 "momentum_12_1": 0.5863545903452967,
 "trend_vs_10m_ma": 0.06757669348153117,
 "five_year_return_z": 2.538330703826821,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": -1
}

## Scenarios
Bear 0.89% / Base 4.60% / Bull 6.37%

## Key considerations
- Oil supply shock exposure; contango drag
