# Board Memo — Strategic Asset Allocation Recommendation

**As of:** 2026-03-31 · **Prepared by:** CIO agent (agentic SAA pipeline) · **For:** Investment Committee

> **Synthetic market data:** generated for demonstration, not real prices. A language model made all judgment calls, within limits enforced by code. Not investment advice.

## 1. Recommendation
Adopt the allocation below, constructed with the **trimmed mean** ensemble of 21 portfolio-construction methods.

| | Recommended | 60/40 benchmark |
|---|---|---|
| Expected return (3y, nominal) | 5.65% | 6.19% |
| Ex-ante volatility | 6.38% | 9.92% |
| Backtested Sharpe (static, in-sample) | 0.39 | 0.45 |
| Backtested max drawdown (static, in-sample) | -14.4% | -18.1% |
| Ex-ante tracking error vs 60/40 | 5.01% | — |
| Effective number of assets (1/Σw²) | 8.6 | 1.9 |

Sleeves: equity 31.2% · fixed income 61.9% · real assets 6.2% · cash 0.6%

## 2. Why this portfolio
The trimmed-mean ensemble is the recommended allocation. It averages each asset's weight across the candidate portfolios after removing the most extreme 10% at each end. This keeps it close to the consensus of the candidates without letting any single outlier drive the result. It passes all hard limits: it holds only permitted assets, no asset exceeds 40%, and its tracking error versus the 60/40 benchmark is 5.01%, under the 6% limit. Its method-weight entropy is 1.00, so it spreads evenly across methods, which suits a late-cycle regime with stagflation risk. Among eligible candidates, it has the highest backtest Sharpe ratio (0.39) and the shallowest backtest drawdown (-14.4%). Its expected return of 5.65% nominal implies about 3.15% real, inside the 3-4% target. Its volatility of 6.4% is below the 8-12% band. This is a deliberate, explained miss: in a late-cycle regime with growth slowing, adding risk to reach the band would work against the regime analysis. The backtests are in-sample and illustrative only. This ensemble is also the furthest from the consensus centre among eligible candidates, so it carries more method disagreement than its peers.

Largest method weights in the ensemble: n/a.

## 3. Macro rationale
Regime: **late-cycle** (confidence 72%, stagflation risk); recession probability 32%.
Late-cycle regime (code arg-max probability 0.72; no override). Growth is decelerating: real GDP growth 1.40% YoY versus 2.10% previously, nonfarm payrolls -25,000 jobs, unemployment 4.40% versus a 4.00% 12-month low (+40bp), and ISM manufacturing 48.5. Inflation is firm: CPI 2.40% YoY, core CPI 2.50%, 5-year expectations 2.80%, and Brent up 22.00% over 3 months on a Middle East supply shock. Stagflation risk is flagged because the inflation score (0.655) is positive while the growth score (-0.69) is negative. The policy rate fell 50bp over 6 months to 3.75%, the 10y-2y curve is 40bp, and HY spreads widened +30bp to 320bp, with the financial conditions index at 0.1. Textual evidence shows the latest GDP revision decelerated, and major forecasters put 12-month recession probability at 25-35%, consistent with the model's 0.32. The recession regime probability is 0.194. No web refresh was performed, so all readings are as of 2026-03-31.

## 4. Allocation
| Asset class | Category | Weight | Risk contribution |
|---|---|---|---|
| Intermediate Treasuries | fixed income | 20.8% | 1.8% |
| Short-Term Treasuries | fixed income | 19.2% | 0.6% |
| US Large Cap | equity | 12.3% | 27.9% |
| US Value | equity | 7.8% | 17.6% |
| Long-Term Treasuries | fixed income | 7.6% | 1.4% |
| High-Yield Corporates | fixed income | 4.0% | 4.3% |
| Investment-Grade Corporates | fixed income | 3.7% | 1.9% |
| Emerging Markets | equity | 3.3% | 9.8% |
| US Small Cap | equity | 3.1% | 8.4% |
| US Growth | equity | 2.7% | 5.8% |
| Gold | real assets | 2.4% | 2.4% |
| Commodities | real assets | 2.4% | 4.0% |
| International Sovereign Bonds | fixed income | 2.3% | 1.3% |
| International Corporates | fixed income | 2.2% | 1.6% |
| USD Emerging Market Debt | fixed income | 2.1% | 2.5% |
| International Developed | equity | 2.1% | 4.8% |
| REITs | real assets | 1.4% | 3.9% |
| Cash | cash | 0.6% | 0.0% |

Largest positions: Intermediate Treasuries 20.8%, Short-Term Treasuries 19.2%, US Large Cap 12.3%, US Value 7.8%, Long-Term Treasuries 7.6%.

## 5. Changes since last review
- First review: no prior allocation on record.

## 6. Key assumptions
- The current late-cycle regime, with slowing growth and firm inflation, persists over the three-year horizon.
- Expected returns and volatilities are estimated correctly. Backtests are in-sample and illustrative only.
- Inflation averages about 2.5% a year, as the IPS assumes.
- Bond and equity correlations behave roughly as they have historically, so diversification holds.
- Quarterly rebalancing, with a 5% drift trigger, is practical and its costs are modest.
- The volatility shortfall below the 8% band is acceptable, because adding risk in a late-cycle regime would conflict with the regime analysis.

## 7. What would make this portfolio no longer valid
- A recession signal firms up, for example unemployment rising further or the 12-month recession probability moving well above 35%. The defensive tilt may then need to be revisited.
- Inflation expectations rise further, or the oil shock deepens. Real returns could then fall below the 3% target.
- Credit spreads widen sharply beyond current levels, which would signal stress in corporate and high-yield bonds.
- Tracking error rises toward the 6% limit, for example through a sustained rally in small caps or growth stocks relative to the benchmark.
- The regime model shifts to recovery or expansion. A more growth-oriented allocation would then be better suited, and the volatility shortfall would no longer be justified.
- Backtest results prove to rely on a short sample period that does not repeat in live markets.

## 8. Key risks to monitor and rebalancing plan
- Rebalance **quarterly**; off-cycle rebalance if any weight drifts more than 5 percentage points from target, or if ex-ante TE approaches 6%.
- Stagflation: positive inflation score with negative growth score
- Oil supply shock from Middle East conflict pushing Brent higher (+22.00% over 3 months)
- Labor market deterioration: payrolls -25,000 and unemployment up 40bp from 12-month low
- Recession probability 0.32 (model) vs 25-35% (forecasters)
- Credit spread widening: HY spread 320bp, +30bp over 6 months
- Growth deceleration: real GDP growth 1.40% vs 2.10% prior

## 9. Dissenting views
- Adversarial Diversifier (bottom-flagged by 20 agents)

## 10. IPS compliance statement
Hard constraints (universe, long-only, max weight 40%, TE ≤ 6%): **ALL SATISFIED**.


**Soft-target deviations flagged for the committee:**
- **volatility_band** — Ex-ante volatility 6.38% sits below the 8% floor — a deliberate de-risking in a late-cycle regime. The CIO does not add risk to reach the band.  
  *Committee response required:* ☐ accept ☐ reject ☐ amend

---
*Backtest figures apply today's weights to history and are in-sample; LLM-based judgments cannot be cleanly backtested (look-ahead bias, non-determinism). Read as process evidence, not performance evidence. Full audit trail: `agents/`, `llm_calls.jsonl`, `manifest.json`.*
