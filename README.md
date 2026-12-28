# Self-Driving Portfolio

[![CI](https://github.com/antonico99/self-driving-portfolio/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/antonico99/self-driving-portfolio/actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.12+-blue)
![license](https://img.shields.io/badge/license-MIT-green)

**44 AI agents that prepare an investment committee's asset allocation**, from the economic outlook to a board memo. They forecast returns, build 21 competing portfolios, review and vote on each other's work, and recommend one within strict investment rules. See a [finished board memo](examples/sample_run/BOARD_MEMO.md), written with Claude, and a [review of what it got right and wrong](examples/sample_run/REVIEW.md).

This is an independent implementation of the paper [*The Self-Driving Portfolio: Agentic Architecture for Institutional Asset Management*](https://arxiv.org/abs/2604.02279) by Ang, Azimbayev and Kim (2026). It is not affiliated with the authors.

> **Not investment advice.** The default market data is synthetic, also in the sample run, so its numbers demonstrate the process, not performance.

**What to look at**

- **The model never does the maths:** Python computes every number; the LLM only judges, interprets and writes.
- **Guardrails in code:** every model decision is validated. Invalid output falls back to a rule, and hard investment limits can't be overridden.
- **Failures are visible:** each run reports how many decisions came from a model, a rule or a fallback.
- **Audit trail:** every prompt, answer, parameter and seed is saved with the run.
- **Human approval:** the self-improvement agent can propose changes, but larger ones wait for a person and the investment policy is never editable.

## Quick start

```
pip install -r requirements.txt
python run.py run                        # whole pipeline, offline, a few seconds, no API key
python run.py run --provider anthropic   # LLM judgments on Claude (set ANTHROPIC_API_KEY)
python -m pytest -q
```

A run with a real model makes over 100 calls and sends roughly 350,000 input tokens, so check the price of the model in `config/models.yaml` first.

Output lands in `runs/<run-id>/`. Start with `BOARD_MEMO.md`. `examples/sample_run/` holds a complete run with Claude Haiku 5.5 (about 4 minutes), made before the fixes of 28 December 2026 described in its [review](examples/sample_run/REVIEW.md).

## Architecture

```mermaid
flowchart LR
  IPS[[IPS<br/>config/ips.yaml]] --> WM{{Workflow manager}}
  WM --> MA[1 · Macro agent]
  MA --> AC[2 · 18 asset-class agents<br/>parallel · CMA judge]
  AC --> COV[3 · Covariance agent]
  COV --> PC[4 · 19 PC agents + PC researcher<br/>parallel]
  PC --> ADV[Adversarial diversifier<br/>orthogonal to centroid]
  ADV --> SR[5 · Strategy review<br/>CRO reports · 42 peer reviews<br/>modified Borda vote · top-5 revise]
  SR --> CIO[6 · CIO agent<br/>7 ensembles · LLM-as-judge]
  CIO --> OUT[(Allocation +<br/>Board memo)]
  OUT -. realized returns .-> META[Meta agent<br/>self-improvement]
  META -. change-controlled edits .-> AC
```

**The 44 agents:** 1 macro, 18 asset-class, 1 covariance, 19 fixed PC, 1 PC researcher, 1 adversarial diversifier, 1 CRO, 1 CIO and 1 meta agent. The strategy review is a protocol that the PC agents carry out among themselves, not a separate agent.

## Anatomy of an agent (paper, Appendix A.1)

| Component | Where |
|---|---|
| **Description**: a markdown job description read at runtime | `agents/*.md`, `agents/asset_class/<slug>.md` |
| **Skills**: shared knowledge modules | `skills/<name>/SKILL.md` (14 skills) |
| **Scripts**: all arithmetic and optimization | `sdp/*.py`. The LLM never computes numbers. |
| **Output contract**: JSON schema plus a markdown report | `contracts/*.schema.json`, validated on every emit |

The LLM handles judgment, interpretation and narrative. Every LLM decision has a validator, and every agent has a rule-based fallback that encodes its skill. If the model returns invalid JSON, an unknown method, or a choice that breaks a hard constraint, the code falls back to the rule and records the fallback in `llm_calls.jsonl`.

## How the paper maps onto the code

| Paper | Implementation |
|---|---|
| Macro agent: four-dimension scoring, four regimes | `sdp/agents/macro.py`, skill `macro-regime` |
| AC agents: six CMA methods, auto-blend, CMA judge clamped to the method range | `sdp/agents/asset_class.py`, skills `cma-methods`, `cma-judge` (Exhibit A.2) |
| Covariance agent | Ledoit–Wolf + EWMA, rescaled to the AC agents' forward vols (`covariance.py`) |
| 19 PC methods (Exhibit 3) | `sdp/pc_methods.py`: equal/cap/inverse-vol/inverse-variance/vol-target, max Sharpe, BL, robust MV, resampled, Sortino, GMV, ERC, HRP, max-diversification, min-correlation, CVaR (LP), max-DD-constrained, tail-risk parity, TPA two-factor |
| PC researcher | Picks an objective the registry doesn't span from `RESEARCH_LIBRARY` (max entropy, diversified risk parity, min tail dependence, fractional Kelly). Methods whose portfolio repeats a registered one are left out. A human promotes it with `run.py promote` |
| Adversarial diversifier | Maximizes (w−c)ᵀΣ(w−c) subject to Sharpe ≥ 75% of max Sharpe. Never repaired to the IPS; flagged instead |
| CRO agent | Neutral risk report and IPS check per candidate and per revision. Does not vote |
| Strategy review (Exhibit 4) | Seeded intra- plus inter-category reviews (42), simultaneous release, top-5 (5…1) plus bottom flag (−2), regime-weighted blend with metrics, ≥3 families in the top five, top five revise, dissent reports |
| CIO (Exhibit 5) | 7 ensembles plus the best single method, the same diagnostics, the six-dimension rubric (25/15/15/20/15/10), non-negotiable hard IPS, board memo with committee checkboxes |
| Hard vs soft IPS (§4.1) | `analytics.ips_check` / `repair_to_ips`. The CIO output contract rejects `hard_ok = false` |
| Meta agent (§6.2) | `sdp/agents/meta.py`: regime accuracy, rank IC, hit rates, per-method MAE → confidence-multiplier edits under a materiality threshold, counted from the last value a person approved, so small steps cannot add up unnoticed. Larger edits wait in `runs/_meta/pending/` (`run.py approve <id>`). The IPS is never writable |
| Monoculture mitigation (§5.2) | `config/models.yaml`: a different provider or model per agent or per PC family |
| Audit trail (§5.3) | `manifest.json` (seed, params, models, data range), every agent's JSON and markdown, every prompt and response in `llm_calls.jsonl` |

## Configuration

| File | Purpose |
|---|---|
| `config/ips.yaml` | Universe, hard constraints, soft targets, benchmark, TE budget, escalation threshold |
| `config/universe.yaml` | 18 asset classes: proxy ETF, cap weight, valuation snapshot, asset-specific considerations |
| `config/macro_snapshot.yaml` | Point-in-time macro readings. Use `--fetch-fred` to refresh them from FRED (no key needed) |
| `config/models.yaml` | Provider and model per agent: `offline`, `anthropic`, `openai` or `ollama`, with optional web search for the macro agent |
| `config/method_params.yaml` | Tunable parameters, and the meta agent's write target |
| `config/pc_registry.yaml` | Active PC methods. This list grows as researcher proposals are promoted |

## Data

- **Default:** synthetic but roughly calibrated monthly history for 1996–2026, including dot-com, GFC, COVID and 2022 episodes. It is for development only, and the board memo says which data source produced it.
- **Your data:** `data/returns.csv`, with a date index and one column per asset slug of monthly total returns. It is picked up automatically.
- **ETF proxies:** `pip install yfinance` and run `python run.py run --source yfinance`. Most ETFs start in the mid-2000s.

## Self-improvement loop

```
python run.py backfill 2014-12-31 2016-12-31 2018-12-31 2020-12-31 2022-12-31
python run.py meta              # small changes are applied, material ones queue for approval
python run.py approve <change-id>
```

Backfilled runs reuse the current macro snapshot unless you pass `--macro` per date. That demonstrates the mechanics; it does not evaluate the macro agent fairly.

## Deliberate departures from the paper

1. **The researcher picks; it does not write code.** It chooses from a vetted method library and justifies why its pick isn't spanned by the registry. Running LLM-generated optimizers would need sandboxing (§5.6), so new methods are added to the library by a person.
2. **The offline mode is rule-based.** The rules encode each skill (for example, Exhibit A.2's judge rules), so the whole pipeline runs and is testable without a model. With a provider configured, the LLM makes those judgments and the rules become the validated fallback.
3. **The proprietary look-ahead mitigations (§5.1) are not reproduced.** If you use an LLM on historical dates, treat the results as illustrative. The prompts carry only code-computed evidence, which helps but doesn't eliminate look-ahead bias.

## Layout

```
run.py                CLI
sdp/                  workflow, LLM client, data, analytics, PC library, agents/
agents/               agent description files (job descriptions read at runtime)
skills/               14 shared skills (SKILL.md)
contracts/            JSON output contracts
config/               IPS, universe, macro snapshot, models, params, PC registry
tests/                pytest suite
examples/sample_run/  one complete run with Claude, plus a review
```

## Background and license

The code was written with Claude (Anthropic), working from the paper. Released under the [MIT License](LICENSE); the paper belongs to its authors.
