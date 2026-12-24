# Cash — investment case

**Expected return (3y, nominal):** 3.05%  
**Volatility:** 0.65%  
**Confidence:** 0.91

## Macro context
Regime: late_cycle — Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stag

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 3.30% | 0.85 | Current cash yield adjusted for expected policy path. |
| historical | 2.22% | 0.25 | Realized cash return. |
| auto_blend | 3.05% | | confidence-weighted |

## Judge
Choice: auto_blend; weights: yield_based 77%, historical 23%.  
Dispersion across the two candidate methods is about 1.1 pp (33.0% yield-based vs 2.2% historical), which is tight under the under-3 pp rule, so the auto-blend is accepted. The late-cycle regime favors valuation-based methods, and the blend already gives yield-based the dominant weight, consistent with that tilt. Yield-based reflects the current policy-rate level directly, while the historical realized return (about 2.2%) spans periods of near-zero policy rates and so is a weaker guide to the forward 3-year cash return. Signals are mixed in meaning for cash: momentum and trend are positive, but mean reversion does not fire (z about 0.98, below the |z| > 1 threshold), so they neither confirm nor hedge the estimate materially. Stagflation risk (flag true) points to a policy-rate path that may ease, which is captured by the -0.4 pp policy-path adjustment already in the yield-based method. Weights are the confidence-weighted shares (0.85 and 0.25 normalized over 1.10), matching the auto-blend construction. Final number is computed in code and must lie within the method range [2.22%, 3.30%].  
Final vs auto-blend: -0.00%

## Signals
{
 "momentum_12_1": 0.020974323521883553,
 "trend_vs_10m_ma": 0.005787387316388282,
 "five_year_return_z": 0.979446349084132,
 "momentum_signal": 1,
 "trend_signal": 1,
 "mean_reversion_signal": 0
}

## Scenarios
Bear 2.22% / Base 3.05% / Bull 3.30%

## Key considerations
- Policy-rate path; reinvestment risk
