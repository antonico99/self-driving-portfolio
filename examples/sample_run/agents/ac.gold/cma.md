# Gold — investment case

**Expected return (3y, nominal):** 6.16%  
**Volatility:** 17.28%  
**Confidence:** 0.56

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| real_yield_model | 4.14% | 0.50 | Inflation plus premium, penalized by real yields. |
| historical | 5.95% | 0.40 | Realized annualized return. |
| regime_adjusted | 9.46% | 0.45 | Defensive premium in late-cycle/recession. |
| bl_equilibrium | 4.53% | 0.40 | Market-implied return. |
| auto_blend | 6.01% | | confidence-weighted |

## Judge
Choice: custom_blend; weights: real_yield_model 35%, regime_adjusted 30%, historical 20%, bl_equilibrium 15%.  
Dispersion is moderate (about 5.3 pp, between the 3 and 6 pp bands), so the auto-blend is not automatically accepted. The late-cycle regime with stagflation risk tilts weight toward the fundamental real_yield_model (inflation plus premium, penalized by a 1.7% real yield) and the regime_adjusted method, which carries the defensive premium. Historical realized return (about 6.0%) is kept at a moderate weight as a long-sample anchor. BL equilibrium gets a smaller weight because its implied premium is thin. Signals confirm a modest positive tilt: 12-1 momentum and trend are both positive, and mean reversion is neutral (z about -0.24, below the |z|>1 threshold). The high central-bank demand supports the premium but is not separately quantified, so it is reflected only through the method inputs. The blend keeps the result inside the method range. The regime_adjusted estimate is the high outlier and is held to under a third of total weight to limit its influence. Gold has no CAPE, so the valuation-context rule does not apply. No flag is raised on method disagreement beyond the moderate dispersion noted above.  
Final vs auto-blend: +0.15%

## Signals
{
 "momentum_12_1": 0.20723769357635113,
 "trend_vs_10m_ma": 0.035827860647567045,
 "five_year_return_z": -0.23931977113595868,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 4.14% / Base 6.16% / Bull 9.46%

## Key considerations
- No cash flow; geopolitical and central-bank demand
