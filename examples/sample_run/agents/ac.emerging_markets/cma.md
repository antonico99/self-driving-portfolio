# Emerging Markets — investment case

**Expected return (3y, nominal):** 9.55%  
**Volatility:** 25.13%  
**Confidence:** 0.35

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 9.50% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 8.34% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 8.58% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 15.44% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 7.69% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 8.00% | 0.45 | Consensus / survey forecast. |
| auto_blend | 9.81% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: bl_equilibrium 30%, regime_adjusted 20%, historical_erp 15%, inverse_gordon 15%, implied_erp 10%, survey 10%.  
Dispersion is wide, so the auto-blend is not accepted by default. The spread is driven mainly by inverse_gordon, which sits at the top of the range because it reverts CAPE from 13x toward 20x. Regime is late_cycle, which tilts toward valuation and regime-adjusted methods. CAPE is below 14, which tilts toward historical and BL methods. Those two rules pull in partly different directions, so the weights blend them. BL equilibrium carries the largest weight (0.30) because it is market-implied and CAPE is low. Regime_adjusted (0.20) reflects the late-cycle regime and the stagflation flag, which argue for haircutting the historical ERP. Historical_erp (0.15) keeps a long-run anchor, but the 2026 max drawdown of about -75% and the China and geopolitical risk limit its weight. Inverse_gordon (0.15) is kept at a moderate weight so the valuation-reversion upside is included without letting it dominate. Implied_erp (0.10) and survey (0.10) are low-weight cross-checks. Signals are mixed to positive: 12-1 momentum and trend are both positive, and the 5-year z-score is below the |1| threshold, so there is no mean-reversion signal. The momentum and trend signals support the upper-middle of the range but do not justify the top. The final number is computed in code from these weights and clamped to the method range.  
Final vs auto-blend: -0.26%

## Signals
{
 "momentum_12_1": 0.6345906403718169,
 "trend_vs_10m_ma": 0.18703315132792286,
 "five_year_return_z": 0.8100024148877353,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 7.69% / Base 9.55% / Bull 15.44%

## Key considerations
- China weight and geopolitics; commodity linkage
