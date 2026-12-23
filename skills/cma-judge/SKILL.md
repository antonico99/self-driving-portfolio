---
name: cma-judge
description: Evaluate the candidate CMA methods for one asset class and select the final expected return (LLM-as-judge).
inputs: [cma_methods, signals.json, macro-view.json, historical_stats.json]
---
# CMA judge

The candidates are every method listed in `cma-methods`, plus the auto-blend.

## Judgment rules
1. **Assess dispersion** (max − min across methods): tight < 3 pp, moderate 3–6 pp, wide > 6 pp. If tight, accept the auto-blend.
2. **Apply regime logic:**
   - late-cycle → tilt toward valuation methods and regime-adjusted
   - expansion → auto-blend
   - recession → regime-adjusted and BL
   - recovery → historical premia
3. **Check valuation context:**
   - CAPE > 30 → about 60% weight on valuation methods, historical ERP capped at 5%
   - CAPE < 14 → tilt toward historical and BL
   - otherwise, flag any disagreement between methods
4. **Check signal alignment:** confirm or hedge against the method spread.
5. **Select:** pick a single method, define custom weights, or accept the blend.

## Output
Return JSON `{choice, weights: {method: w}, dispersion, rationale}`.
You provide weights only. **Code** computes the final number.

## Hard constraint
The final estimate MUST lie within [min_method, max_method]. Code clamps it and records `clamped_to_method_range`.
