# US Large Cap — investment case

**Expected return (3y, nominal):** 6.80%  
**Volatility:** 17.46%  
**Confidence:** 0.38

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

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
Choice: custom_blend; weights: inverse_gordon 26%, regime_adjusted 22%, implied_erp 22%, bl_equilibrium 12%, historical_erp 9%, survey 9%.  
Method dispersion 7.5% (wide). Late-cycle: tilt to valuation and regime-adjusted methods.  
Final vs auto-blend: -0.37%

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
Bear 4.00% / Base 6.80% / Bull 11.50%

## Key considerations
- S&P 500 is the benchmark — most investors compare everything against it
- Concentration risk: top 10 stocks may exceed 30% of index weight
- Buyback yield is a significant CMA component (~1–3% p.a.)
