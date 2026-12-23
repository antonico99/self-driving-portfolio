---
name: historical-analysis
description: Load monthly total returns and compute realized statistics.
scripts: sdp/agents/asset_class.py (historical_stats), sdp/analytics.py
---
# Historical analysis
Computes the annualized geometric and arithmetic return, full-sample and 3-year volatility, maximum drawdown, and the sample range.
All statistics are computed in code from `data/returns.csv`, the yfinance ETF proxies, or the synthetic history, as recorded in `manifest.json`.
Never estimate a statistic in natural language.
