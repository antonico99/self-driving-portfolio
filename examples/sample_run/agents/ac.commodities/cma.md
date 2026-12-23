# Commodities — investment case

**Expected return (3y, nominal):** 4.37%  
**Volatility:** 22.60%  
**Confidence:** 0.54

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| carry_model | 4.45% | 0.55 | Collateral + roll + partial inflation beta. |
| historical | 0.89% | 0.35 | Realized annualized return. |
| regime_adjusted | 4.74% | 0.45 | Supply-shock / stagflation adjustment. |
| bl_equilibrium | 6.37% | 0.40 | Market-implied return. |
| auto_blend | 4.25% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: carry_model 40%, regime_adjusted 33%, bl_equilibrium 15%, historical 13%.  
Method dispersion 5.5% (moderate). Late-cycle: tilt to valuation and regime-adjusted methods.  
Final vs auto-blend: +0.12%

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
Bear 0.89% / Base 4.37% / Bull 6.37%

## Key considerations
- Oil supply shock exposure; contango drag
