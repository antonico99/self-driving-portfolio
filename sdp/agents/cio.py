"""Step 6 — CIO agent (Section 3.5, Exhibit 5): ensemble combination as LLM-as-judge + board memo."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

from ..agent import Agent
from ..analytics import (backtest, benchmark_vector, effective_n_weights, effective_number_of_bets, ips_check, normalize,
                         port_vol, repair_to_ips, risk_contributions, tracking_error)

REGIME_CATEGORY_WEIGHTS = {
    "expansion":  {"A": 0.20, "B": 0.35, "C": 0.15, "D": 0.15, "E": 0.15},
    "late_cycle": {"A": 0.20, "B": 0.10, "C": 0.35, "D": 0.25, "E": 0.10},
    "recession":  {"A": 0.15, "B": 0.05, "C": 0.40, "D": 0.30, "E": 0.10},
    "recovery":   {"A": 0.20, "B": 0.30, "C": 0.20, "D": 0.15, "E": 0.15},
}


def _entropy(p):
    p = np.asarray(p)
    p = p[p > 1e-12]
    return float(-(p * np.log(p)).sum())


class CIOAgent(Agent):
    agent_id = "cio"
    description_file = "cio.md"
    skills = ("ensemble-combination", "ips-compliance", "board-memo")
    contract = "cio.schema.json"

    def run(self, I, proposals: dict, review: dict, cro: dict, macro: dict, cmas: dict) -> dict:
        ctx = self.ctx
        A = I.assets
        ids = list(proposals)
        # top-five use their revised portfolios
        Wd = {i: np.array([(review["revised"].get(i) or proposals[i]["weights"])[a] for a in A]) for i in ids}
        W = np.array([Wd[i] for i in ids])
        cats = [proposals[i]["category"] for i in ids]
        R = ctx.data.returns[A]
        rf = I.rf
        mw = ctx.params["review"]["metric_weights"]
        scores = {i: review["metrics"][i] for i in ids}
        comp = np.array([next(r["composite"] for r in review["ranking"] if r["agent"] == i) for i in ids])
        bts = np.array([backtest(Wd[i], R, rf)["sharpe"] for i in ids])
        centroid = W.mean(0)

        # ---------------------------------------------------- seven ensembles
        ens: dict[str, np.ndarray] = {}
        n = len(ids)
        ens["simple_average"] = np.full(n, 1 / n)
        te_c = np.array([tracking_error(w, centroid, I.cov) for w in W])
        ens["inverse_tracking_error"] = normalize(1 / np.maximum(te_c, 1e-4))
        ens["sharpe_weighted"] = normalize(np.clip(bts, 0, None) + 1e-6)
        Sig = W @ I.cov @ W.T
        mu_p = W @ I.mu
        r = minimize(lambda m: -((m @ mu_p - rf) / np.sqrt(m @ Sig @ m)), np.full(n, 1 / n), method="SLSQP",
                     bounds=[(0, 0.25)] * n, constraints=[{"type": "eq", "fun": lambda m: m.sum() - 1}])
        ens["meta_optimization"] = normalize(r.x)
        cw = REGIME_CATEGORY_WEIGHTS[macro["regime"]]
        cnt = {c: cats.count(c) for c in set(cats)}
        ens["regime_conditional"] = normalize(np.array([cw[c] / cnt[c] for c in cats]))
        ens["composite_score"] = normalize(comp + 1e-6)
        trimmed = []
        for j in range(len(A)):
            col = np.sort(W[:, j])
            k = max(1, int(0.1 * n))
            trimmed.append(col[k:-k].mean())
        trimmed = normalize(np.array(trimmed))

        candidates = {}
        for name, m in ens.items():
            candidates[name] = {"method_weights": dict(zip(ids, m.tolist())), "raw": m @ W}
        candidates["trimmed_mean"] = {"method_weights": None, "raw": trimmed}
        best_single = ids[int(np.argmax(comp))]
        candidates[f"single:{best_single}"] = {"method_weights": {best_single: 1.0}, "raw": Wd[best_single]}

        diag = {}
        for name, c in candidates.items():
            w, notes = repair_to_ips(c["raw"], I.cov, ctx.ips, A)
            chk = ips_check(w, I.mu, I.cov, R, ctx.ips, A, rf)
            bt = backtest(w, R, rf)
            mwts = c["method_weights"]
            diag[name] = {"weights": w, "repairs": notes, "expected_return": float(w @ I.mu), "ex_ante_vol": port_vol(w, I.cov),
                          "backtest_sharpe": bt["sharpe"], "max_drawdown": bt["max_drawdown"], "enb": effective_number_of_bets(w, I.cov), "effective_n": effective_n_weights(w),
                          "tracking_error": chk["tracking_error"], "hard_ok": chk["hard_ok"],
                          "soft_missed": [k for k, v in chk["soft"].items() if not v["ok"]],
                          "method_weight_entropy": _entropy(list(mwts.values())) / np.log(n) if mwts else 1.0,
                          "distance_to_centroid": tracking_error(w, centroid, I.cov)}

        robust_regime = macro["regime"] in ("late_cycle", "recession")
        # ensemble-combination skill: in late-cycle/recession, do not concentrate in a single method
        pool = [k for k, v in diag.items() if v["hard_ok"] and not (robust_regime and v["method_weight_entropy"] < 0.75)]
        pool = pool or [k for k, v in diag.items() if v["hard_ok"]]

        def score(d):
            def nz(key, hi_good=True):
                v = np.array([diag[k][key] for k in pool])
                x = (d[key] - v.min()) / (v.max() - v.min() + 1e-12)
                return x if hi_good else 1 - x
            return (mw["backtest_sharpe"] * nz("backtest_sharpe") + mw["ips_compliance"] * (1.0 * d["hard_ok"] - 0.1 * len(d["soft_missed"]))
                    + mw["diversification"] * nz("effective_n") + mw["regime_fit"] * (nz("max_drawdown") if robust_regime else nz("expected_return"))
                    + mw["estimation_robustness"] * (0.5 * nz("distance_to_centroid", False) + 0.5 * d["method_weight_entropy"])
                    + mw["cma_utilization"] * nz("expected_return"))

        def fallback():
            sc = {k: score(diag[k]) for k in pool}
            ranked = sorted(sc, key=sc.get, reverse=True)
            pick, alt = ranked[0], ranked[1] if len(ranked) > 1 else None
            d = diag[pick]
            excluded = [k for k in diag if k not in pool]
            why = (f"In a {macro['regime'].replace('_', '-')} regime expected returns are poorly measured, so the CIO "
                   f"weights robustness — staying close to where many of the {n} methods agree — over single-method quality"
                   + (f"; candidates concentrated in few methods ({', '.join(excluded)}) were not eligible" if excluded and robust_regime else "")
                   + f". '{pick}' scores highest on the six-dimension rubric ({sc[pick]:.3f}"
                   + (f" vs {sc[alt]:.3f} for '{alt}'" if alt else "") + f"): backtest Sharpe {d['backtest_sharpe']:.2f}, "
                   f"max drawdown {d['max_drawdown']:.1%}, effective number of assets {d['effective_n']:.1f}, "
                   f"distance to the method centroid {d['distance_to_centroid']:.2%}, all hard IPS constraints satisfied.")
            return {"selected": pick, "rationale": why, "ensemble_scores": sc}

        def validate(o):
            assert o["selected"] in diag and diag[o["selected"]]["hard_ok"]
            return o
        # The model must not have to compare the candidates itself: it once called a drawdown "the shallowest" that ranked third.
        def rank(key, k, best=max):
            values = sorted((round(diag[x][key], 6) for x in pool), reverse=best is max)
            return f"{values.index(round(diag[k][key], 6)) + 1} of {len(pool)}"
        for k, d in diag.items():
            d["eligible"] = k in pool
            d["rank_among_eligible"] = ({"backtest_sharpe": rank("backtest_sharpe", k), "shallowest_drawdown": rank("max_drawdown", k),
                                         "expected_return": rank("expected_return", k), "effective_n": rank("effective_n", k),
                                         "closest_to_centroid": rank("distance_to_centroid", k, min)} if k in pool else None)
        table = {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk != "weights"} for k, v in diag.items()}
        j = self.llm.judge(agent_id=self.agent_id, system=self.system_prompt(),
                           prompt=(f"Macro view: {json.dumps({k: macro[k] for k in ('regime', 'confidence', 'stagflation_risk', 'narrative')})}\n"
                                   f"Strategy-review ranking: {json.dumps(review['ranking'])}\n"
                                   f"Dissent reports: {json.dumps(review['dissent_reports'])}\n"
                                   f"Ensemble diagnostics (computed by code): {json.dumps(table, indent=1)}\n"
                                   "method_weight_entropy: how evenly weight is spread over the methods (1 = equally). It does not say whether methods agree.\n"
                                   f"Tracking-error limit: {ctx.ips['tracking_error_limit']:.0%}. It is binding only for a candidate at the limit.\n"
                                   "The strategy-review ranking ranks single methods, not these candidates.\n"
                                   "Say 'highest', 'lowest' or 'shallowest' only where rank_among_eligible is 1.\n"
                                   "Your text goes into the memo unchanged. Write for non-technical trustees: short sentences, explain technical terms, "
                                   "no code names.\n"
                                   "IPS hard constraints are non-negotiable. Select one candidate. "
                                   "Return JSON {selected, rationale (<=200 words), what_would_invalidate: [..], key_assumptions: [..]}."),
                           fallback=fallback, validate=validate)
        pick = j["selected"]
        final = diag[pick]
        w = final["weights"]
        chk = ips_check(w, I.mu, I.cov, R, ctx.ips, A, rf)
        bench = benchmark_vector(ctx.ips, A)
        bt, bt_b = backtest(w, R, rf), backtest(bench, R, rf)
        rc = risk_contributions(w, I.cov)
        cat_of = {a: ctx.universe["assets"][a]["category"] for a in A}
        sleeves = {c: float(sum(w[k] for k, a in enumerate(A) if cat_of[a] == c)) for c in ("equity", "fixed_income", "real_assets", "cash")}
        deviations = [{"target": k, "value": v["value"], "bound": v["target"],
                       "explanation": self._explain(k, v, macro)} for k, v in chk["soft"].items() if not v["ok"]]
        prev = self._previous_allocation()
        changes = {a: float(w[k] - prev.get(a, 0.0)) for k, a in enumerate(A)} if prev else None
        invalidate = j.get("what_would_invalidate") or [
            "Macro regime shifts to recession (growth score < -1) or a clear re-acceleration (expansion)",
            "Equity valuations re-rate such that the CMA judge's valuation markdowns reverse",
            "Stock–bond correlation turns persistently positive (duration hedge fails in an inflation shock)",
            "Any hard IPS constraint becomes binding after market drift (TE > limit)"]
        assumptions = j.get("key_assumptions") or [
            f"CMAs from {len(cmas)} AC agents over a {ctx.ips['horizon_years']}-year horizon",
            f"Covariance: shrunk historical correlations with regime-scaled forward vols ({macro['regime']})",
            "Static weights rebalanced quarterly"]
        alloc = sorted(({"asset": a, "name": ctx.universe["assets"][a]["name"], "category": cat_of[a],
                         "weight": float(w[k]), "risk_contribution": float(rc[k])} for k, a in enumerate(A)),
                       key=lambda x: -x["weight"])
        out = {"selected_method": pick, "rationale": j.get("rationale", ""), "source": j["_source"],
               "allocation": alloc, "weights": dict(zip(A, w.tolist())), "sleeves": sleeves,
               "method_weights": candidates[pick]["method_weights"],
               "expected_return": float(w @ I.mu), "ex_ante_vol": port_vol(w, I.cov),
               "tracking_error": chk["tracking_error"], "enb": effective_number_of_bets(w, I.cov),
               "effective_n_assets": effective_n_weights(w),
               "backtest": bt, "benchmark_backtest": bt_b, "benchmark_expected_return": float(bench @ I.mu),
               "benchmark_vol": port_vol(bench, I.cov), "ips_check": chk, "repairs": final["repairs"],
               "deviations_for_committee": deviations, "what_would_invalidate": invalidate, "key_assumptions": assumptions,
               "changes_since_last_review": changes,
               "ensembles": {k: {kk: vv for kk, vv in v.items() if kk != "weights"} for k, v in diag.items()}}
        self.emit(out, name="allocation")
        memo = self._board_memo(out, macro, review, I)
        (self.out_dir / "board_memo.md").write_text(memo, encoding="utf-8")
        (self.ctx.run_dir / "BOARD_MEMO.md").write_text(memo, encoding="utf-8")
        return out

    @staticmethod
    def _explain(k, v, macro):
        if k == "volatility_band" and v["value"] < v["target"][0]:
            return (f"Ex-ante volatility {v['value']:.2%} sits below the {v['target'][0]:.0%} floor — a deliberate de-risking in a "
                    f"{macro['regime'].replace('_', '-')} regime. The CIO does not add risk to reach the band.")
        if k == "max_drawdown_limit":
            return f"Backtested static-weight drawdown {v['value']:.1%} breaches the {v['target']:.0%} soft limit (in-sample; illustrative)."
        if k == "real_return_target":
            return f"Expected real return {v['value']:.2%} misses the CPI+{v['target'][0]:.0%} target given current CMAs."
        return f"{k}: {v['value']} vs {v['target']}"

    def _previous_allocation(self) -> dict | None:
        runs = sorted(p for p in self.ctx.run_dir.parent.glob("*/agents/cio/allocation.json") if self.ctx.run_dir not in p.parents)
        if not runs:
            return None
        return json.loads(Path(runs[-1]).read_text(encoding="utf-8"))["weights"]

    def _provenance(self) -> str:
        """State what the numbers rest on, so the memo can't be mistaken for real advice when read on its own."""
        data = self.ctx.data.source
        market = ("**Synthetic market data:** generated for demonstration, not real prices."
                  if data == "synthetic" else f"Market data source: {data}.")
        log = self.ctx.run_dir / "llm_calls.jsonl"
        sources = [json.loads(line)["source"] for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
        by_model = sum(s not in ("offline", "fallback") for s in sources)
        how = ("A language model made all judgment calls, within limits enforced by code." if sources and by_model == len(sources) else
               f"A language model made {by_model} of the {len(sources)} decisions, fixed rules made the rest."
               if by_model else "All decisions were made by fixed rules, without a language model.")
        return f"> {market} {how} Not investment advice."

    def _board_memo(self, o, macro, review, I) -> str:
        ips = self.ctx.ips
        alloc_rows = "".join(f"| {x['name']} | {x['category'].replace('_', ' ')} | {x['weight']:.1%} | {x['risk_contribution']:.1%} |\n"
                             for x in o["allocation"])
        top = o["allocation"][:5]
        dev = "".join(f"- **{d['target']}** — {d['explanation']}  \n  *Committee response required:* ☐ accept ☐ reject ☐ amend\n"
                      for d in o["deviations_for_committee"]) or "- None. All soft targets met.\n"
        names = {x["asset"]: x["name"] for x in o["allocation"]}
        moved = sorted(((a, d) for a, d in (o["changes_since_last_review"] or {}).items() if abs(d) >= 0.0005), key=lambda x: -abs(x[1]))
        chg = ("- First review: no prior allocation on record.\n" if o["changes_since_last_review"] is None else
               "".join(f"- {names[a]}: {d * 100:+.1f} percentage points\n" for a, d in moved[:6]) or "- No changes.\n")
        dissent = "".join(f"- {d['method']} (bottom-flagged by {d['bottom_flags']} agents)\n" for d in review["dissent_reports"]) or "- None\n"
        mw = o["method_weights"] or {}
        top_mw = sorted(mw.items(), key=lambda x: -x[1])[:5]
        # Assembled by code from the numbers above and the CIO's own text. A model used to rewrite the finished memo,
        # which changed the meaning of some statements after they had been checked.
        return f"""# Board Memo — Strategic Asset Allocation Recommendation

**As of:** {macro['as_of']} · **Prepared by:** CIO agent (agentic SAA pipeline) · **For:** {ips['owner']}

{self._provenance()}

## 1. Recommendation
Adopt the allocation below, constructed with the **{o['selected_method'].replace('_', ' ')}** ensemble of {len(review['ranking'])} portfolio-construction methods.

| | Recommended | 60/40 benchmark |
|---|---|---|
| Expected return (3y, nominal) | {o['expected_return']:.2%} | {o['benchmark_expected_return']:.2%} |
| Ex-ante volatility | {o['ex_ante_vol']:.2%} | {o['benchmark_vol']:.2%} |
| Backtested Sharpe (static, in-sample) | {o['backtest']['sharpe']:.2f} | {o['benchmark_backtest']['sharpe']:.2f} |
| Backtested max drawdown (static, in-sample) | {o['backtest']['max_drawdown']:.1%} | {o['benchmark_backtest']['max_drawdown']:.1%} |
| Ex-ante tracking error vs 60/40 | {o['tracking_error']:.2%} | — |
| Effective number of assets (1/Σw²) | {o['effective_n_assets']:.1f} | {1 / sum(x ** 2 for x in ips['benchmark']['weights'].values()):.1f} |

Sleeves: equity {o['sleeves']['equity']:.1%} · fixed income {o['sleeves']['fixed_income']:.1%} · real assets {o['sleeves']['real_assets']:.1%} · cash {o['sleeves']['cash']:.1%}

## 2. Why this portfolio
{o['rationale']}

Largest method weights in the ensemble: {', '.join(f"{k.split('.')[-1]} {v:.1%}" for k, v in top_mw) or 'n/a'}.

## 3. Macro rationale
Regime: **{macro['regime'].replace('_', '-')}** (confidence {macro['confidence']:.0%}{', stagflation risk' if macro.get('stagflation_risk') else ''}); recession probability {macro['recession_probability']:.0%}.
{macro['narrative']}

## 4. Allocation
| Asset class | Category | Weight | Risk contribution |
|---|---|---|---|
{alloc_rows}
Largest positions: {', '.join(f"{x['name']} {x['weight']:.1%}" for x in top)}.

## 5. Changes since last review
{chg}
## 6. Key assumptions
{''.join(f'- {a}' + chr(10) for a in o['key_assumptions'])}
## 7. What would make this portfolio no longer valid
{''.join(f'- {a}' + chr(10) for a in o['what_would_invalidate'])}
## 8. Key risks to monitor and rebalancing plan
- Rebalance **{ips['rebalancing']['frequency']}**; off-cycle rebalance if any weight drifts more than {ips['rebalancing']['drift_trigger_abs'] * 100:.0f} percentage points from target, or if ex-ante TE approaches {ips['tracking_error_limit']:.0%}.
{''.join(f'- {r}' + chr(10) for r in macro.get('key_risks', []))}
## 9. Dissenting views
{dissent}
## 10. IPS compliance statement
Hard constraints (universe, long-only, max weight {ips['max_weight_per_asset']:.0%}, TE ≤ {ips['tracking_error_limit']:.0%}): **{'ALL SATISFIED' if o['ips_check']['hard_ok'] else 'BREACHED — DO NOT APPROVE'}**.
{('IPS repairs applied by code: ' + '; '.join(o['repairs'])) if o['repairs'] else ''}

**Soft-target deviations flagged for the committee:**
{dev}
---
*Backtest figures apply today's weights to history and are in-sample; LLM-based judgments cannot be cleanly backtested (look-ahead bias, non-determinism). Read as process evidence, not performance evidence. Full audit trail: `agents/`, `llm_calls.jsonl`, `manifest.json`.*
"""
