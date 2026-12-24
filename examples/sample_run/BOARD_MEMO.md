# Board Memo — Strategic Asset Allocation Recommendation

**As of:** 2026-03-31 · **Prepared by:** CIO agent (agentic SAA pipeline) · **For:** Investment Committee

> **Synthetic market data:** generated for demonstration, not real prices. All decisions were made by fixed rules, without a language model. Not investment advice.

## 1. Recommendation
Adopt the allocation below, constructed with the **composite score** ensemble of 21 portfolio-construction methods.

| | Recommended | 60/40 benchmark |
|---|---|---|
| Expected return (3y, nominal) | 5.62% | 5.93% |
| Ex-ante volatility | 6.50% | 9.92% |
| Backtested Sharpe (static, in-sample) | 0.38 | 0.45 |
| Backtested max drawdown (static, in-sample) | -15.5% | -18.1% |
| Ex-ante tracking error vs 60/40 | 5.10% | — |
| Effective number of assets (1/Σw²) | 9.9 | 1.9 |

Sleeves: equity 30.9% · fixed income 59.9% · real assets 6.8% · cash 2.4%

## 2. Why this portfolio
In a late-cycle regime expected returns are poorly measured, so the CIO weights robustness — staying close to where many of the 21 methods agree — over single-method quality; candidates concentrated in few methods (meta_optimization, single:pc.D.max_dd_constrained) were not eligible. 'composite_score' scores highest on the six-dimension rubric (0.825 vs 0.722 for 'sharpe_weighted'): backtest Sharpe 0.38, max drawdown -15.5%, effective number of assets 9.9, distance to the method centroid 0.46%, all hard IPS constraints satisfied.

Largest method weights in the ensemble: max_dd_constrained 7.3%, equal_weight 7.1%, researcher 6.6%, mean_downside 5.8%, robust_mv 5.8%.

## 3. Macro rationale
Regime: **late-cycle** (confidence 72%, stagflation risk); recession probability 32%.
Scores: growth -0.69, inflation +0.65, policy -0.39, financial conditions -0.04. Classified as late-cycle with stagflationary risk. Context: Oil supply shock from Middle East conflict pushing Brent crude higher; Most recent GDP revision shows deceleration; Major forecasters place 12-month recession probability around 25–35%

## 4. Allocation
| Asset class | Category | Weight | Risk contribution |
|---|---|---|---|
| Short-Term Treasuries | fixed income | 17.9% | 0.5% |
| Intermediate Treasuries | fixed income | 17.4% | 1.3% |
| US Large Cap | equity | 12.1% | 26.8% |
| Long-Term Treasuries | fixed income | 8.8% | 1.5% |
| US Value | equity | 6.6% | 14.3% |
| High-Yield Corporates | fixed income | 4.9% | 5.2% |
| Emerging Markets | equity | 4.7% | 14.2% |
| Investment-Grade Corporates | fixed income | 3.8% | 1.9% |
| International Developed | equity | 3.2% | 7.5% |
| Gold | real assets | 3.0% | 3.1% |
| US Growth | equity | 2.5% | 5.1% |
| Cash | cash | 2.4% | 0.0% |
| International Corporates | fixed income | 2.4% | 1.7% |
| International Sovereign Bonds | fixed income | 2.4% | 1.3% |
| Commodities | real assets | 2.3% | 4.1% |
| USD Emerging Market Debt | fixed income | 2.2% | 2.6% |
| US Small Cap | equity | 1.9% | 5.0% |
| REITs | real assets | 1.4% | 3.9% |

Largest positions: Short-Term Treasuries 17.9%, Intermediate Treasuries 17.4%, US Large Cap 12.1%, Long-Term Treasuries 8.8%, US Value 6.6%.

## 5. Changes since last review
- First review: no prior allocation on record.

## 6. Key assumptions
- CMAs from 18 AC agents over a 3-year horizon
- Covariance: shrunk historical correlations with regime-scaled forward vols (late_cycle)
- Static weights rebalanced quarterly

## 7. What would make this portfolio no longer valid
- Macro regime shifts to recession (growth score < -1) or a clear re-acceleration (expansion)
- Equity valuations re-rate such that the CMA judge's valuation markdowns reverse
- Stock–bond correlation turns persistently positive (duration hedge fails in an inflation shock)
- Any hard IPS constraint becomes binding after market drift (TE > limit)

## 8. Key risks to monitor and rebalancing plan
- Rebalance **quarterly**; off-cycle rebalance if any weight drifts more than 5% from target, or if ex-ante TE approaches 6%.
- Oil supply shock from Middle East conflict pushing Brent crude higher
- Most recent GDP revision shows deceleration
- Major forecasters place 12-month recession probability around 25–35%

## 9. Dissenting views
- Adversarial Diversifier (bottom-flagged by 19 agents)

## 10. IPS compliance statement
Hard constraints (universe, long-only, max weight 40%, TE ≤ 6%): **ALL SATISFIED**.


**Soft-target deviations flagged for the committee:**
- **volatility_band** — Ex-ante volatility 6.50% sits below the 8% floor — a deliberate de-risking in a late-cycle regime. The CIO does not add risk to reach the band.  
  *Committee response required:* ☐ accept ☐ reject ☐ amend

---
*Backtest figures apply today's weights to history and are in-sample; LLM-based judgments cannot be cleanly backtested (look-ahead bias, non-determinism). Read as process evidence, not performance evidence. Full audit trail: `agents/`, `llm_calls.jsonl`, `manifest.json`.*
