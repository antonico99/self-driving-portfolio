---
name: risk-report
description: Standardized risk report for each candidate portfolio.
scripts: sdp/agents/portfolio.py (CROAgent)
---
# Risk report
The report covers:
- ex-ante and backtest volatility, monthly VaR95 and CVaR95, maximum drawdown and tracking error vs 60/40;
- max weight, HHI, effective number of assets (1/Σw²) and ENB (Meucci);
- the top risk contributor, equity weight and equity risk share, and portfolio duration;
- the full IPS check.

It flags:
- hard breaches;
- missed soft targets, with their values;
- risk concentration, where one asset carries more than 50% of total risk.

The CRO is neutral. It scores and comments, but never votes.
