# Review of this run

A model wrote the reasoning in this memo, so its text was checked against the numbers saved with the run. The memo itself is unedited.

| | |
|---|---|
| Model | `claude-haiku-5-5` for all agents |
| Judgment calls | 115 made by the model, 0 fallbacks |
| Duration | 3.5 minutes |
| Hard limits | All met |

## Correct

- The allocation, return, risk and tracking-error figures match `agents/cio/allocation.json`.
- The macro figures match `inputs/macro_snapshot.yaml`, including the high-yield spread of 320bp.
- Among the six eligible candidates, the chosen one does have the highest backtested Sharpe ratio and the smallest drawdown.

## Weak points

- **Section 2 contradicts itself.** It says the portfolio is "close to the consensus", then that it is the furthest from it among the eligible candidates. The second statement is true, but the distances are all small (0.7% tracking error at most). It does not follow that this candidate "carries more method disagreement".
- **"Method-weight entropy is 1.00" says nothing here.** The trimmed mean works on each asset, not on each method, so it has no method weights. The code assigns it 1.0 by definition. The "n/a" for the largest method weights has the same cause.
- **Two of the 21 candidates were the same portfolio.** "Volatility Targeting" never reached its target, so it was never scaled and repeated "Inverse Volatility". That opinion counted twice in the vote. Found on 28 December 2026 and fixed: the method now scales the market portfolio, and a test compares all candidates. This run was not repeated.

## What an earlier run got wrong

The first run with this model called a spread of 320bp "32 basis points" and a drawdown "the shallowest" that ranked third. The code now gives the model units and rankings, and no longer lets it rewrite the finished memo.

## Compared with the rule-based offline mode, same version of the code

| | This run | Offline |
|---|---|---|
| Ensemble chosen | trimmed mean | composite score |
| Expected return | 5.65% | 5.62% |
| Volatility | 6.38% | 6.50% |
| Tracking error vs 60/40 | 5.01% | 5.10% |
| Backtested max drawdown | -14.4% | -15.5% |

The two portfolios are close. With synthetic data, this shows how the process behaves, not which mode invests better.
