# REITs — investment case

**Expected return (3y, nominal):** 6.98%  
**Volatility:** 21.43%  
**Confidence:** 0.50

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 10.50% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 9.14% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 7.64% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 5.72% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 4.55% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 7.00% | 0.45 | Consensus / survey forecast. |
| auto_blend | 7.29% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 30%, bl_equilibrium 20%, regime_adjusted 20%, implied_erp 15%, survey 10%, historical_erp 5%.  
Dispersion is moderate at about 5.9 pp, so the auto-blend (7.3%) is not accepted by default. The regime is late_cycle with stagflation_risk=True, which the judge rules point to valuation methods and regime-adjusted estimates. CAPE is 22, which is neither above 30 nor below 14, so the rule-3 disagreement flag applies. The historical ERP (10.5%) is the most optimistic candidate and rests on long-run realized premia that do not reflect the current valuation, so it gets only a small weight of 5%. Inverse Gordon (5.7%) is the main anchor, since it builds the return from the 3.8% dividend yield, 3.5% earnings growth and a valuation drag from CAPE reverting toward 20x. Implied ERP (4.5%) is weighted at 15% as a second valuation check. BL equilibrium (7.6%) and regime-adjusted (9.1%) are weighted at 20% each: the first reflects the market-implied return and the second accounts for the late-cycle regime, and both sit above the valuation anchors, which is consistent with REIT rate sensitivity and office/data-centre dispersion being partly priced. Survey (7.0%) gets 10% as an external cross-check. Signals are positive (12-1 momentum, trend above the 10-month MA) but per the skill they only confirm or hedge the CMA and do not set it. Momentum confirms some near-term upside, while the stagflation flag and rate sensitivity argue against leaning on the historical premium. The blend is about 7.0%, a modest haircut to the auto-blend, and falls inside the method range [4.5%, 10.5%].  
Final vs auto-blend: -0.31%

## Signals
{
 "momentum_12_1": 0.32600156271583014,
 "trend_vs_10m_ma": 0.163049371483301,
 "five_year_return_z": 0.3313057039980681,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 4.55% / Base 6.98% / Bull 10.50%

## Key considerations
- Rate-sensitive equity; office vs. data-centre dispersion
