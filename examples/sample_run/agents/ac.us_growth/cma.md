# US Growth — investment case

**Expected return (3y, nominal):** 6.32%  
**Volatility:** 18.39%  
**Confidence:** 0.20

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 12.50% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 10.74% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 7.32% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 2.76% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 3.23% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 6.00% | 0.45 | Consensus / survey forecast. |
| auto_blend | 6.83% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 30%, regime_adjusted 25%, implied_erp 15%, bl_equilibrium 15%, survey 10%, historical_erp 5%.  
Dispersion is wide, so the auto-blend is not accepted as-is. CAPE is 31.0, above 30, so about 60% of weight goes to valuation methods (inverse Gordon 30%, implied ERP 15%, BL equilibrium 15%). Historical ERP is capped at 5% weight because its 12.5% estimate rests on an 8.8% historical premium that the CAPE > 30 rule says to limit. The late_cycle regime with stagflation_risk=True tilts toward regime-adjusted (25%), and survey (10%) anchors the blend to consensus. Signals are mixed: 12-1 momentum (+32%) and trend vs 10-month MA (+15%) are positive, which supports the upside against valuation headwinds, while the 5-year return z-score of -0.36 does not fire a mean-reversion signal. Momentum and trend confirm the blend but do not set it. The inverse Gordon estimate is depressed by the 7 pp valuation-compression term, consistent with the asset's long-duration exposure to multiple compression. Weights sum to 1.0 and the resulting estimate should fall inside the method range.  
Final vs auto-blend: -0.51%

## Signals
{
 "momentum_12_1": 0.3242821143576826,
 "trend_vs_10m_ma": 0.1512431517950945,
 "five_year_return_z": -0.35569623554634827,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 2.76% / Base 6.32% / Bull 12.50%

## Key considerations
- Long-duration equity; most exposed to valuation compression
