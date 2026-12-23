---
name: cma-methods
description: Candidate expected-return methods by asset category (3-year nominal horizon).
scripts: sdp/agents/asset_class.py (_methods)
---
# CMA methods
Each method returns a point estimate, a confidence score, a component breakdown and a rationale.
Confidence is multiplied by `cma.method_confidence_multiplier` in `config/method_params.yaml`, which the meta agent tunes.

**Equities and REITs:** historical ERP + rf · regime-adjusted ERP · Black–Litterman equilibrium (δ = 2.5, cap weights) · inverse Gordon / Grinold–Kroner (dividend yield + buyback yield + earnings growth + valuation change, with 50% CAPE reversion to 20× over the horizon) · implied ERP (CAPE earnings yield) · survey.

**Fixed income:** yield-based (yield − expected default loss + duration × expected yield change) · historical · regime-adjusted · BL equilibrium.

**Cash:** current yield + expected policy path · historical.

**Gold:** inflation + premium − 0.8 × real yield · historical · regime-adjusted · BL.

**Commodities:** collateral + roll + ½ inflation · historical · regime-adjusted (stagflation-aware) · BL.

**Auto-blend:** the confidence-weighted average of all methods.
