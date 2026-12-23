# PC strategy review

42 peer reviews (seed 20260331); vote weight 40% vs metrics 60% (late_cycle).

| Rank | Method | Cat | Vote | Metric | Composite |
|---|---|---|---|---|---|
| 1 | Max Drawdown Constrained | D | 52 | 0.725 | 1.000 |
| 2 | Equal Weight | A | 61 | 0.664 | 0.974 |
| 3 | Maximum Entropy | E | 50 | 0.641 | 0.902 |
| 4 | Mean-Downside Risk (Sortino) | B | 22 | 0.655 | 0.795 |
| 5 | Robust Mean-Variance | B | 20 | 0.663 | 0.794 |
| 6 | Maximum Sharpe Ratio | B | 23 | 0.636 | 0.779 |
| 7 | Black-Litterman | B | 17 | 0.630 | 0.746 |
| 8 | Resampled Efficient Frontier | B | 12 | 0.621 | 0.714 |
| 9 | Inverse Volatility | A | 20 | 0.582 | 0.707 |
| 10 | Volatility Targeting | A | 12 | 0.582 | 0.672 |
| 11 | Market-Cap Weight | A | 8 | 0.531 | 0.600 |
| 12 | Minimum Correlation | C | 6 | 0.536 | 0.597 |
| 13 | CVaR Minimization | D | 1 | 0.551 | 0.591 |
| 14 | Global Minimum Variance | C | 0 | 0.554 | 0.590 |
| 15 | Risk Parity | C | 4 | 0.533 | 0.585 |
| 16 | Maximum Diversification | C | 0 | 0.543 | 0.578 |
| 17 | Inverse Variance | A | 1 | 0.518 | 0.556 |
| 18 | Hierarchical Risk Parity | C | -2 | 0.482 | 0.504 |
| 19 | Total Portfolio Approach | D | 0 | 0.465 | 0.494 |
| 20 | Tail Risk Parity | D | 0 | 0.436 | 0.463 |
| 21 | Adversarial Diversifier | E | -34 | 0.142 | 0.000 |

**Top five (revise):** Max Drawdown Constrained, Equal Weight, Maximum Entropy, Mean-Downside Risk (Sortino), Robust Mean-Variance

## Dissent reports
- **Adversarial Diversifier** — bottom-flagged by 19 agents

## Revisions
- **Max Drawdown Constrained**: reviewers/CRO flagged concentration: cap single-asset weight at 30%
- **Equal Weight**: no material change warranted
- **Maximum Entropy**: reduce estimation risk: shrink expected returns 30% toward the cross-sectional mean
- **Mean-Downside Risk (Sortino)**: reviewers/CRO flagged concentration: cap single-asset weight at 30%; reduce estimation risk: shrink expected returns 30% toward the cross-sectional mean
- **Robust Mean-Variance**: reviewers/CRO flagged concentration: cap single-asset weight at 30%; reduce estimation risk: shrink expected returns 30% toward the cross-sectional mean
