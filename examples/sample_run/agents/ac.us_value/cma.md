# US Value — investment case

**Expected return (3y, nominal):** 8.13%  
**Volatility:** 17.06%  
**Confidence:** 0.52

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 11.00% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 9.54% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 7.25% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 8.76% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 5.26% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 7.00% | 0.45 | Consensus / survey forecast. |
| auto_blend | 8.09% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 35%, regime_adjusted 25%, bl_equilibrium 20%, survey 10%, implied_erp 10%, historical_erp 0%.  
Regime is late_cycle with stagflation_risk=True, so the judge tilts toward valuation methods and regime-adjusted estimates and gives no weight to the historical ERP estimate (11.0%). CAPE is 19, below the 30 threshold, so no historical ERP cap applies, but the CAPE<14 tilt also does not apply. Inverse Gordon (8.8%) carries the largest weight because its building blocks (2.2% dividend yield, 1.2% buyback yield, 4.5% earnings growth, and a modest valuation drag from 50% CAPE reversion) are current and grounded in the snapshot. Regime-adjusted (9.5%) and BL equilibrium (7.3%) follow as the regime and market-implied anchors. Implied ERP (5.3%) is the low outlier, reflecting the CAPE earnings yield, and is kept at 10% to flag the disagreement rather than ignore it. Survey (7.0%) is a consensus cross-check at 10%. Flagged disagreements: the historical ERP sits about 6 pp above the implied ERP, and the spread should be explained to the committee. Signals are mixed for the CMA: 12-1 momentum (+33.6%) and trend (+12.9% vs 10-month MA) are positive, while the 5-year z-score (0.75) does not fire mean reversion, so signals neither confirm nor materially hedge the blend. Value's financials and energy weight with a steeper curve is a modest support for the value premium, but stagflation risk argues against leaning on the historical premia. The blend lands near 8.1%, inside the method range.  
Final vs auto-blend: +0.04%

## Signals
{
 "momentum_12_1": 0.33637510910046453,
 "trend_vs_10m_ma": 0.12896912652050352,
 "five_year_return_z": 0.7511999827481594,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 5.26% / Base 8.13% / Bull 11.00%

## Key considerations
- Financials and energy heavy; benefits from steeper curves
