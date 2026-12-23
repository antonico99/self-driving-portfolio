---
name: self-improvement
description: Meta-agent feedback loop after each rebalancing period.
scripts: sdp/agents/meta.py
---
# Self-improvement
1. **Feedback.** Over a rolling 3-year window, compare every past run's macro regime and AC-agent estimates with realized outcomes. Measure:
   - regime accuracy;
   - cross-sectional Spearman rank IC of expected returns;
   - momentum-signal hit rate;
   - per-method absolute error, by asset and by regime.
2. **Diagnosis.** Identify systematic weaknesses, for example a method that keeps over-estimating late-cycle returns.
3. **Research.** Propose a fix, with evidence:
   - a confidence multiplier, using partial (square-root) adjustment bounded to [0.7, 1.2];
   - a judge threshold;
   - a skill amendment.
4. **Change control.**
   - You may write only the declared files: `config/method_params.yaml`, `skills/{cma-judge,macro-regime,cma-methods}/SKILL.md` and `agents/asset_class/_common.md`.
   - Never write `config/ips.yaml` or `skills/ips-compliance`.
   - Parameter changes with relative size ≤ the IPS materiality threshold are applied and logged. Larger ones go to `runs/_meta/pending/` for human approval.
   - Natural-language instruction changes always require approval.
   - Every change is logged in `runs/_meta/changelog.jsonl` with its evidence, reasoning and diff, ready for the committee memo.
