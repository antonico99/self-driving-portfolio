# International Developed — investment case

**Expected return (3y, nominal):** 7.96%  
**Volatility:** 18.94%  
**Confidence:** 0.61

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 8.00% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 7.14% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 7.64% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 10.55% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 5.88% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 7.00% | 0.45 | Consensus / survey forecast. |
| auto_blend | 7.80% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 25%, regime_adjusted 25%, bl_equilibrium 20%, implied_erp 15%, historical_erp 8%, survey 8%.  
Dispersion is moderate: the max-min spread is about 4.7 pp (implied_erp 5.9% to inverse_gordon 10.5%). Regime is late_cycle with stagflation_risk=True, so the rules tilt toward valuation and regime-adjusted methods. CAPE of 17 sits between 14 and 30, so the 60% valuation-weight cap does not apply, but the method disagreement is flagged. Inverse_gordon carries the highest weight among valuation methods, but its valuation_change term (+2.7 pp from CAPE reverting toward 20x) is the main source of the high estimate, so it is capped at 25% and balanced by implied_erp (15%), which is the conservative earnings-yield view. Regime_adjusted (25%) and BL equilibrium (20%) add the late-cycle discount and a market-consistent anchor. Historical_erp and survey (7.5% each) keep the historical and consensus anchors in view without letting the 4.3% historical premium dominate. Signals are mixed to supportive (12-1 momentum +32%, trend +14.8% above the 10-month MA, no mean-reversion signal), so they confirm rather than override the CMA. The currency tailwind from a weaker USD is a qualitative upside consideration not captured in the method set; it is noted for the committee and not added to the number. Resulting blend is about 7.96%, within the method range.  
Final vs auto-blend: +0.16%

## Signals
{
 "momentum_12_1": 0.31974402408351366,
 "trend_vs_10m_ma": 0.14833227738440113,
 "five_year_return_z": 0.06674607421861352,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 5.88% / Base 7.96% / Bull 10.55%

## Key considerations
- Currency translation: weaker USD is a tailwind for USD investors
