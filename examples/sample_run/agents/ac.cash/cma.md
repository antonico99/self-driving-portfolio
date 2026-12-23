# Cash — investment case

**Expected return (3y, nominal):** 3.05%  
**Volatility:** 0.65%  
**Confidence:** 0.91

## Macro context
Regime: late_cycle — Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## CMA methods
| Method | Estimate | Confidence | Rationale |
|---|---|---|---|
| yield_based | 3.30% | 0.85 | Current cash yield adjusted for expected policy path. |
| historical | 2.22% | 0.25 | Realized cash return. |
| auto_blend | 3.05% | | confidence-weighted |

## Judge
Choice: auto_blend; weights: yield_based 77%, historical 23%.  
Method dispersion 1.1% (tight). Methods broadly agree: accept auto-blend.  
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
