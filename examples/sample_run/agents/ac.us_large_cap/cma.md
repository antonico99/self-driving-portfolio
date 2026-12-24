# US Large Cap — investment case

**Expected return (3y, nominal):** 7.18%  
**Volatility:** 17.46%  
**Confidence:** 0.38

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| historical_erp | 11.50% | 0.45 | Long-run realized ERP over cash plus current risk-free rate. |
| regime_adjusted | 9.94% | 0.55 | Historical ERP scaled for the late_cycle regime. |
| bl_equilibrium | 7.52% | 0.60 | Market-implied return from cap weights (delta=2.5). |
| inverse_gordon | 4.65% | 0.65 | Grinold–Kroner building blocks: yield + growth + valuation change. |
| implied_erp | 4.00% | 0.55 | CAPE earnings yield as a return proxy. |
| survey | 6.50% | 0.45 | Consensus / survey forecast. |
| auto_blend | 7.17% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: inverse_gordon 25%, bl_equilibrium 20%, regime_adjusted 20%, survey 15%, implied_erp 10%, historical_erp 10%.  
Dispersion is wide, so the auto-blend alone is not accepted; a custom blend is used. The late_cycle regime (confidence 0.72) with stagflation_risk=True favours valuation-based and regime-adjusted methods, so inverse_gordon (0.25) and regime_adjusted (0.20) carry the most weight. Inverse Gordon captures the explicit building blocks (1.3% dividend yield, 1.5% buyback yield, 5.5% earnings growth) and the 50% CAPE reversion to 20x, which penalises the current CAPE of 25. Buyback yield is a material component, consistent with the asset guidance of roughly 1-3% p.a. CAPE is 25, which is between 14 and 30, so the 60% valuation-weight rule does not strictly apply. The disagreement between valuation methods and historical ERP is therefore flagged, not resolved by rule. Historical_erp (11.5%) is kept at only 0.10 because it assumes the 1996-2026 realised premium persists and ignores the current valuation starting point. Implied_erp (4.0%) is kept at 0.10 because it is a crude earnings-yield proxy that ignores growth. Bl_equilibrium (0.20) anchors to cap-weighted market-implied returns, consistent with the recession/late-cycle guidance. Survey (0.15) provides an external consensus check at 6.5%. Signals are mildly bullish (momentum 12-1 +24%, trend +12.9% vs 10m MA, mean-reversion inactive at |z|=0.16 < 1), so they support modest upside but do not set the CMA. Concentration risk (top-10 possibly above 30% of index) argues against a higher point estimate because index returns depend on a few mega-cap names. The blend sits near the auto-blend (about 7.2%) but is tilted lower by the valuation weighting, giving a more conservative estimate. The committee should respond to the flagged valuation-versus-history disagreement.  
Final vs auto-blend: +0.01%

## Signals
{
 "momentum_12_1": 0.2398499390174813,
 "trend_vs_10m_ma": 0.1291304804369282,
 "five_year_return_z": 0.15865107339007672,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 4.00% / Base 7.18% / Bull 11.50%

## Key considerations
- S&P 500 is the benchmark — most investors compare everything against it
- Concentration risk: top 10 stocks may exceed 30% of index weight
- Buyback yield is a significant CMA component (~1–3% p.a.)
