---
name: covariance-estimation
description: Forward-looking covariance matrix for the asset universe.
scripts: sdp/agents/covariance.py
---
# Covariance estimation
1. Ledoit–Wolf shrinkage of the monthly sample covariance.
2. Blend with an EWMA covariance (half-life and blend weight in `method_params.yaml`).
3. Extract the correlation matrix, then rescale the diagonal to the AC agents' forward volatilities, which are already regime-scaled.
4. In recession, push correlations toward stress levels.
5. Project to the nearest positive semi-definite matrix and report the condition number.
