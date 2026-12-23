---
name: signal-generation
description: Technical and mean-reversion signals per asset class.
scripts: sdp/agents/asset_class.py (signals)
---
# Signals
- **Momentum 12-1:** sign of the trailing 12-month return, skipping the latest month.
- **Trend:** price relative to its 10-month moving average.
- **Mean reversion:** z-score of the 5-year return against the asset's own history; a signal fires only when |z| > 1.
Signals confirm or hedge the CMA. They never set it.
