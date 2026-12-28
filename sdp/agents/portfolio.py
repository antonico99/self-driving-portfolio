"""Step 4 — Portfolio-construction (PC) agents, the PC researcher, the adversarial diversifier,
and the CRO agent (neutral risk assessor; does not vote)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import yaml

from .. import pc_methods as M
from ..agent import ROOT, Agent
from ..analytics import (backtest, benchmark_vector, effective_number_of_bets, effective_n_weights,
                         ips_check, port_vol, repair_to_ips, risk_contributions, tracking_error)

# Parameters an agent may revise, with hard bounds (parametric control, Johnson et al. 2017)
REVISABLE = {"max_weight": (0.10, 0.40), "shrink_mu": (0.0, 0.8), "risk_aversion": (1.0, 12.0),
             "sharpe_floor": (0.3, 0.95), "kappa": (0.0, 2.0), "vol_target": (0.05, 0.14),
             "max_dd_limit": (-0.35, -0.10), "exposure_tolerance": (0.02, 0.25)}


def clamp_params(p: dict) -> dict:
    out = {}
    for k, v in (p or {}).items():
        if k in REVISABLE:
            lo, hi = REVISABLE[k]
            out[k] = float(np.clip(float(v), lo, hi))
    return out


def registry_path() -> Path:
    return ROOT / "config" / "pc_registry.yaml"


def load_registry() -> dict:
    p = registry_path()
    if p.exists():
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return {"active": list(M.FIXED), "researcher_added": [], "decommissioned": []}


def build_inputs(ctx, cmas: dict, cov: dict, macro: dict) -> M.Inputs:
    A = ctx.assets
    return M.Inputs(assets=A, mu=np.array([cmas[a]["expected_return"] for a in A]),
                    cov=np.array(cov["covariance"]), hist=ctx.data.returns[A].fillna(0).values,
                    rf=ctx.universe["risk_free_rate"],
                    mkt=np.array([ctx.universe["assets"][a]["market_cap_weight"] for a in A]),
                    bench=benchmark_vector(ctx.ips, A), cap=ctx.ips["max_weight_per_asset"],
                    params=ctx.params["pc"], regime=macro["regime"])


def summarize(w, I: M.Inputs, ctx) -> dict:
    bt = backtest(w, ctx.data.returns[I.assets], I.rf)
    return {"expected_return": float(w @ I.mu), "ex_ante_vol": port_vol(w, I.cov),
            "ex_ante_sharpe": float(M.sharpe(w, I)), "tracking_error": tracking_error(w, I.bench, I.cov),
            "backtest": bt, "enb": effective_number_of_bets(w, I.cov), "effective_n": effective_n_weights(w),
            "max_weight": float(w.max())}


class PCAgent(Agent):
    description_file = "pc_agent.md"
    skills = ("portfolio-construction", "strategy-review")
    contract = "proposal.schema.json"
    enforce_ips = True

    def __init__(self, ctx, method_id: str, I: M.Inputs, macro: dict, category: str | None = None,
                 fn=None, name=None, reference=None):
        cat = category or M.FIXED[method_id][0]
        super().__init__(ctx, agent_id=f"pc.{cat}.{method_id}")
        self.method_id, self.I, self.macro, self.category = method_id, I, macro, cat
        if fn is None:
            _, name, reference, fn = M.FIXED[method_id]
        self.fn, self.name, self.reference = fn, name, reference
        self.params: dict = {}

    def construct(self, params: dict | None = None, revision_note: str | None = None, revision: int = 0) -> dict:
        self.params = dict(params or self.params)
        raw = self.fn(self.I, self.params)
        if self.enforce_ips:
            w, notes = repair_to_ips(raw, self.I.cov, self.ctx.ips, self.I.assets)
        else:  # adversarial diversifier: orthogonal by construction; breaches are flagged by the CRO, not repaired
            w, notes = np.asarray(raw, float), ["not repaired to IPS by design (ensemble ingredient only)"]
        stats = summarize(w, self.I, self.ctx)

        def fallback():
            top = sorted(zip(self.I.assets, w), key=lambda x: -x[1])[:3]
            return {"rationale": (f"{self.name} ({self.reference}) in a {self.macro['regime']} regime. "
                                  f"Largest positions: " + ", ".join(f"{a} {x:.0%}" for a, x in top) + ". "
                                  f"Ex-ante vol {stats['ex_ante_vol']:.1%}, TE {stats['tracking_error']:.1%}."
                                  + (" IPS repair: " + "; ".join(notes) if notes else ""))}
        j = self.llm.judge(agent_id=self.agent_id, system=self.system_prompt(),
                           prompt=(f"You run the {self.name} method. Weights (computed by code): "
                                   f"{json.dumps(dict(zip(self.I.assets, np.round(w, 4).tolist())))}\nStats: {json.dumps(stats)}\n"
                                   f"IPS repair notes: {notes}\n"
                                   + (f"Revision context: {revision_note}\n" if revision_note else "")
                                   + "Return JSON {rationale: <=120 words written justification of this proposal}."),
                           fallback=fallback)
        out = {"agent": self.agent_id, "method_id": self.method_id, "method": self.name, "category": self.category,
               "category_name": M.CATEGORY_NAMES[self.category], "reference": self.reference,
               "weights": dict(zip(self.I.assets, w.tolist())), "raw_weights": dict(zip(self.I.assets, np.asarray(raw).tolist())),
               "params": self.params, "ips_repairs": notes, "stats": stats, "rationale": j.get("rationale", ""),
               "revision": revision, "revision_note": revision_note or ""}
        return self.emit(out, name=f"proposal_r{revision}")

    def propose_revision(self, my_reviews: list[dict], all_reviews: list[dict], cro_report: dict) -> dict:
        """Revise after peer review + CRO report. LLM chooses parameter changes within REVISABLE bounds."""
        def fallback():
            p, why = dict(self.params), []
            if cro_report["metrics"]["max_weight"] > 0.30:
                p["max_weight"] = 0.30
                why.append("reviewers/CRO flagged concentration: cap single-asset weight at 30%")
            if self.category in ("B", "E") and self.method_id not in ("adversarial_diversifier",):
                p["shrink_mu"] = 0.30
                why.append("reduce estimation risk: shrink expected returns 30% toward the cross-sectional mean")
            if not cro_report["ips"]["soft"]["volatility_band"]["ok"] and cro_report["metrics"]["ex_ante_vol"] > 0.12:
                p["max_weight"] = min(p.get("max_weight", 0.4), 0.25)
                why.append("ex-ante vol above IPS band")
            return {"params": p, "response_to_reviews": "; ".join(why) or "no material change warranted"}

        j = self.llm.judge(agent_id=self.agent_id, system=self.system_prompt(),
                           prompt=(f"Your proposal: {json.dumps({k: v for k, v in self._last().items() if k != 'raw_weights'})}\n"
                                   f"Reviews of your proposal: {json.dumps(my_reviews)}\nAll other reviews: {json.dumps(all_reviews)[:12000]}\n"
                                   f"CRO risk report: {json.dumps(cro_report)}\n"
                                   f"Revisable parameters and bounds: {json.dumps(REVISABLE)}\n"
                                   "Return JSON {params: {...}, response_to_reviews: str}."),
                           fallback=fallback)
        return self.construct(clamp_params(j.get("params")), j.get("response_to_reviews", ""), revision=1)

    def _last(self) -> dict:
        return json.loads((self.out_dir / "proposal_r0.json").read_text(encoding="utf-8"))


MIN_ACTIVE_SHARE = 0.02  # half the sum of the weight differences to any registered method


def registered_functions(reg: dict) -> list:
    ids = [k for k in [*reg.get("active", []), *reg.get("researcher_added", [])] if k not in reg.get("decommissioned", [])]
    return [M.FIXED[k][3] if k in M.FIXED else M.RESEARCH_LIBRARY[k][2] for k in ids]


class PCResearcherAgent(PCAgent):
    """20th PC agent: proposes a method not spanned by the current registry."""
    description_file = "pc_researcher.md"
    skills = ("portfolio-construction", "pc-research")

    def __init__(self, ctx, I, macro):
        Agent.__init__(self, ctx, agent_id="pc.E.researcher")
        self.I, self.macro, self.category, self.params = I, macro, "E", {}
        reg = load_registry()
        avail = {k: v for k, v in M.RESEARCH_LIBRARY.items()
                 if k not in reg.get("active", []) and k not in reg.get("researcher_added", [])
                 and k not in reg.get("decommissioned", [])}
        # A new objective can still end in an existing portfolio: without a binding Sharpe floor, maximum entropy is
        # equal weight. Such a candidate would only double an opinion in the vote.
        present = [fn(I, {}) for fn in registered_functions(reg)]
        distinct = {k: v for k, v in avail.items() if all(np.abs(v[2](I, {}) - w).sum() / 2 > MIN_ACTIVE_SHARE for w in present)}
        avail = distinct or avail
        lib = {k: {"name": v[0], "reference": v[1], "objective": v[3]} for k, v in avail.items()}

        def fallback():
            k = next(iter(lib))
            return {"method_id": k, "why_not_spanned": f"{lib[k]['name']} optimises an objective "
                    f"({lib[k]['objective']}) that none of the registered methods target.", "params": {}}

        def validate(o):
            assert o["method_id"] in lib
            return o
        j = self.llm.judge(agent_id=self.agent_id, system=self.system_prompt(),
                           prompt=(f"Registered methods: {json.dumps(reg.get('active', []))}\n"
                                   f"Candidate methods available to implement: {json.dumps(lib, indent=1)}\n"
                                   f"Macro regime: {macro['regime']}.\nPick the method that adds the most to the "
                                   "registry. Return JSON {method_id, why_not_spanned, params}."),
                           fallback=fallback, validate=validate)
        self.method_id = j["method_id"]
        self.name, self.reference, self.fn, _ = M.RESEARCH_LIBRARY[self.method_id]
        self.params = clamp_params(j.get("params"))
        self.proposal_note = j.get("why_not_spanned", "")
        (self.out_dir / "research_proposal.json").write_text(json.dumps({
            "proposed_method": self.method_id, "name": self.name, "reference": self.reference,
            "why_not_spanned": self.proposal_note, "source": j["_source"]}, indent=2))


class AdversarialDiversifierAgent(PCAgent):
    """21st PC agent: maximises tracking variance vs. the ensemble centroid, subject to a Sharpe floor."""
    description_file = "pc_adversarial.md"
    enforce_ips = False

    def __init__(self, ctx, I, macro, centroid: np.ndarray):
        Agent.__init__(self, ctx, agent_id="pc.E.adversarial_diversifier")
        self.I, self.macro, self.category, self.params = I, macro, "E", {}
        self.method_id, self.name, self.reference = "adversarial_diversifier", "Adversarial Diversifier", "—"
        self.fn = lambda I_, p: M.adversarial_diversifier(I_, p, centroid)


class CROAgent(Agent):
    agent_id = "cro"
    description_file = "cro.md"
    skills = ("risk-report", "ips-compliance")
    contract = "risk_report.schema.json"

    def __init__(self, ctx, I: M.Inputs):
        super().__init__(ctx)
        self.I = I

    def report(self, proposal: dict, tag: str = "") -> dict:
        I, ctx = self.I, self.ctx
        w = np.array([proposal["weights"][a] for a in I.assets])
        chk = ips_check(w, I.mu, I.cov, ctx.data.returns[I.assets], ctx.ips, I.assets, I.rf)
        s = proposal["stats"]
        rc = risk_contributions(w, I.cov)
        eqi = [i for i, a in enumerate(I.assets) if ctx.universe["assets"][a]["category"] == "equity"]
        dur = sum(w[i] * ctx.universe["assets"][a].get("snapshot", {}).get("duration", 0) for i, a in enumerate(I.assets))
        metrics = {"ex_ante_vol": s["ex_ante_vol"], "backtest_vol": s["backtest"]["ann_vol"],
                   "var95_monthly": s["backtest"]["var95_monthly"], "cvar95_monthly": s["backtest"]["cvar95_monthly"],
                   "max_drawdown": s["backtest"]["max_drawdown"], "tracking_error": s["tracking_error"],
                   "max_weight": s["max_weight"], "hhi": float(np.sum(w ** 2)), "enb": s["enb"],
                   "effective_n_assets": s["effective_n"],
                   "top_risk_contributor": I.assets[int(np.argmax(rc))], "top_risk_share": float(rc.max()),
                   "equity_weight": float(w[eqi].sum()), "equity_risk_share": float(rc[eqi].sum()),
                   "portfolio_duration": float(dur)}
        flags = []
        if not chk["hard_ok"]:
            flags.append("HARD IPS BREACH: " + ", ".join(k for k, v in chk["hard"].items() if not v))
        for k, v in chk["soft"].items():
            if not v["ok"]:
                flags.append(f"soft target missed: {k} = {v['value']:.2%} vs {v['target']}")
        if metrics["top_risk_share"] > 0.5:
            flags.append(f"risk concentration: {metrics['top_risk_contributor']} contributes {metrics['top_risk_share']:.0%} of risk")
        commentary = (f"{proposal['method']}: vol {metrics['ex_ante_vol']:.1%}, max DD {metrics['max_drawdown']:.1%}, "
                      f"TE {metrics['tracking_error']:.1%}, eff. N {metrics['effective_n_assets']:.1f}, equity risk share {metrics['equity_risk_share']:.0%}. "
                      + ("Flags: " + "; ".join(flags) if flags else "No flags."))
        out = {"agent": proposal["agent"], "method": proposal["method"], "revision": proposal["revision"],
               "metrics": metrics, "ips": chk, "flags": flags, "commentary": commentary}
        return self.emit(out, name=f"risk_{proposal['method_id']}{tag}")
