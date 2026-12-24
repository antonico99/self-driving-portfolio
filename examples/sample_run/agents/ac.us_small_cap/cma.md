# US Small Cap — investment case

**Expected return (3y, nominal):** 8.64%  
**Volatility:** 22.13%  
**Confidence:** 0.50

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 11.00% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 9.54% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 8.05% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 8.00% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 5.00% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 7.50% | 0.45 | Consensus / survey forecast. |
| auto_blend | 8.11% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 35%, regime_adjusted 25%, bl_equilibrium 20%, survey 10%, historical_erp 10%, implied_erp 0%.  
Regime is late_cycle with stagflation_risk=True, so the rules favour valuation-based and regime-adjusted methods. CAPE is 20, which is neither above 30 nor below 14, so no CAPE cap applies, but the method disagreement is flagged. Inverse Gordon (dividend, buyback, and growth building blocks) gets the largest weight because it is grounded in current snapshot fundamentals. Regime-adjusted gets the second-largest weight to reflect the late-cycle haircut. BL equilibrium is included as the cap-weight anchor. Survey and historical ERP get modest weights as cross-checks; historical ERP is down-weighted because it ignores the current regime and valuation. Implied ERP gets zero weight: its earnings-yield proxy omits growth and is the low outlier. Signals: momentum (12-1) and trend are positive, supporting the upper half of the range. The 5-year mean-reversion z-score of 1.30 fires -1, which hedges against extrapolating momentum. Net, the blend tilts toward the middle of the method range. Small-cap rate sensitivity (floating-rate debt share, refinancing risk versus large cap and corporate debt) argues against the upper-tail historical ERP, so the historical ERP weight is capped at 10%. The code-computed blend should be checked against the method range, and the wide dispersion and the rate-sensitivity flag should be escalated to the committee.  
Final vs auto-blend: +0.54%

## Signals
{
 "momentum_12_1": 0.5583239233180137,
 "trend_vs_10m_ma": 0.19448292465043182,
 "five_year_return_z": 1.3024096631354654,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": -1
}

## Scenarios
Bear 5.00% / Base 8.64% / Bull 11.00%

## Key considerations
- Compare against large cap and against corporate debt (refinancing risk)
- Higher floating-rate debt share makes small caps rate-sensitive
