---
name: portfolio-construction
description: Shared rules for all portfolio-construction (PC) agents.
scripts: sdp/pc_methods.py (method library), sdp/analytics.py (repair_to_ips, stats)
---
# Portfolio construction
- Every optimizer runs in code (`sdp/pc_methods.py`). The agent's job is to explain the proposal and, during revision, choose method parameters within bounds.
- Inputs are the CMAs (μ), the covariance (Σ), historical scenarios re-centred on μ, cap weights and the benchmark.
- Risk-structured methods (inverse vol/variance, GMV, ERC, HRP, max-diversification, min-correlation, CVaR, tail-risk parity) allocate across risky assets only.
- After construction, `repair_to_ips` enforces the hard IPS constraints (max weight, TE ≤ limit) with the minimal blend toward the benchmark. Every repair is recorded.
  - Exception: the adversarial diversifier is never repaired. It is an ensemble ingredient, and the CRO flags its breaches.
- Revisable parameters and their bounds: `max_weight` [0.10, 0.40] · `shrink_mu` [0, 0.8] · `risk_aversion` [1, 12] · `sharpe_floor` [0.3, 0.95] · `kappa` [0, 2] · `vol_target` [5%, 14%] · `max_dd_limit` [−35%, −10%] · `exposure_tolerance` [0.02, 0.25].

| Cat | Family | Methods |
|---|---|---|
| A | Heuristic | equal weight, market cap, inverse vol, inverse variance, vol targeting |
| B | Return-optimized | max Sharpe, Black–Litterman, robust MV, resampled frontier, mean–downside |
| C | Risk-structured | GMV, risk parity (ERC), HRP, max diversification, min correlation |
| D | Non-traditional | CVaR min, max-drawdown constrained, tail-risk parity, TPA two-factor |
| E | Agentic | PC researcher, adversarial diversifier |
