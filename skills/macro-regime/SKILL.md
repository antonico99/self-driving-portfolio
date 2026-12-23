---
name: macro-regime
description: Classify the economic regime (expansion, late-cycle, recession, recovery) from macro and market indicators.
scripts: sdp/agents/macro.py (score_dimensions, regime_probabilities, recession_probability)
---
# Macro regime classification

## Four scored dimensions (each on −2 … +2, computed by code)
| Dimension | Inputs | Sign convention |
|---|---|---|
| Growth | real GDP level and momentum, payrolls, ISM, Sahm-style unemployment gap | + = strong |
| Inflation | headline and core CPI vs 2%, 5y expectations, 3m oil change | + = hot |
| Monetary policy | policy-rate level and 6m change, curve slope | + = restrictive |
| Financial conditions | HY spread level and change, financial-conditions index | + = tight |

## Regimes
- **Expansion** — growth positive and rising, inflation contained, conditions easy.
- **Late-cycle** — growth decelerating from a positive or flat level, inflation sticky or rising, curve flat, spreads tight but widening.
- **Recession** — growth clearly negative, unemployment gap > 0.5 pp and rising, spreads widening sharply.
- **Recovery** — growth momentum turning up from a low level, policy easing, spreads tightening.

## Rules
1. The code produces regime probabilities. Override the arg-max only with a written reason grounded in the textual or web evidence.
2. Flag **stagflation risk** when inflation > +0.3 while growth < 0.
3. Confidence labels: > 0.60 high, > 0.45 medium-high, > 0.30 medium, otherwise low.
4. Output `macro-view.json` and a narrative of at most 150 words. Downstream agents read the regime, confidence and stagflation flag.
