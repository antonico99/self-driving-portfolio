---
name: ensemble-combination
description: Combine the 21 candidate portfolios into the recommended allocation (CIO, LLM-as-judge).
scripts: sdp/agents/cio.py
---
# Ensemble combination

## Seven ensembles
1. Simple average.
2. Inverse tracking error to the centroid.
3. Backtest-Sharpe weighting.
4. Meta-optimization: maximum Sharpe over the PC portfolios treated as assets, each capped at 25%.
5. Regime-conditional family weights.
6. Composite-score weighting.
7. Per-asset trimmed mean (10%).

The best single method is also a candidate. The top five candidates enter in their revised form.

## Evaluation
Each ensemble gets the same diagnostics as an individual portfolio: expected return, volatility, backtest Sharpe and drawdown, effective number of assets, TE and the IPS check. Each is scored on the six-dimension rubric.

## Selection rules
- IPS hard constraints are non-negotiable. Only `hard_ok` candidates are eligible.
- In late-cycle or recession, do not concentrate. Candidates whose method-weight entropy is below 0.75 (including any single method) are ineligible. Prefer the region where many methods agree.
- The Borda rank measures peer respect; the ensemble weighting measures robustness. The two may diverge, and that is intended.
- Write the rationale, the key assumptions, and what would invalidate the portfolio.
