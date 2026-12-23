"""Step 2 — Asset-class (AC) agents: one per asset class, run in parallel.

Each agent: load macro view -> historical analysis -> valuation & signals -> run several CMA
methods (+ auto-blend) -> CMA judge (LLM-as-judge, cma-judge skill) -> memo.
"""
from __future__ import annotations

import json

import numpy as np

from ..agent import Agent

FAIR_CAPE = {"equity": 20.0, "real_assets": 20.0}
VALUATION_METHODS = {"inverse_gordon", "implied_erp", "yield_based", "real_yield_model", "carry_model"}


def historical_stats(r) -> dict:
    nav = np.cumprod(1 + r.values)
    dd = nav / np.maximum.accumulate(nav) - 1
    return {"ann_return": float(nav[-1] ** (12 / len(r)) - 1), "ann_mean_arith": float(r.mean() * 12),
            "ann_vol": float(r.std(ddof=1) * np.sqrt(12)), "max_drawdown": float(dd.min()),
            "vol_3y": float(r.iloc[-36:].std(ddof=1) * np.sqrt(12)), "months": int(len(r)),
            "start": str(r.index[0].date()), "end": str(r.index[-1].date())}


def signals(r) -> dict:
    nav = np.cumprod(1 + r.values)
    mom = float(nav[-2] / nav[-13] - 1) if len(nav) > 13 else 0.0
    trend = float(nav[-1] / nav[-10:].mean() - 1)
    r5 = float(nav[-1] / nav[-61] - 1) if len(nav) > 61 else 0.0
    roll5 = [nav[i] / nav[i - 60] - 1 for i in range(60, len(nav))]
    z5 = float((r5 - np.mean(roll5)) / (np.std(roll5) + 1e-9)) if roll5 else 0.0
    return {"momentum_12_1": mom, "trend_vs_10m_ma": trend, "five_year_return_z": z5,
            "momentum_signal": int(np.sign(mom)), "trend_signal": int(np.sign(trend)),
            "mean_reversion_signal": int(-np.sign(z5)) if abs(z5) > 1 else 0}


class AssetClassAgent(Agent):
    description_file = "asset_class/_common.md"
    skills = ("historical-analysis", "signal-generation", "cma-methods", "cma-judge")
    contract = "cma.schema.json"

    def __init__(self, ctx, slug: str, macro_view: dict):
        super().__init__(ctx, agent_id=f"ac.{slug}")
        self.slug = slug
        self.cfg = ctx.universe["assets"][slug]
        self.macro = macro_view

    def description(self) -> str:
        from ..agent import ROOT
        common = super().description()
        p = ROOT / "agents" / "asset_class" / f"{self.slug}.md"
        specific = p.read_text(encoding="utf-8") if p.exists() else ""
        return common + "\n\n" + specific

    # ---------------------------------------------------------------- methods
    def _methods(self, hist: dict, rets) -> dict:
        P = self.ctx.params["cma"]
        mult = P["method_confidence_multiplier"]
        rf = self.ctx.universe["risk_free_rate"]
        infl = self.ctx.ips["objective"]["expected_inflation"]
        regime = self.macro["regime"]
        rmult = P["regime_erp_multiplier"][regime]
        cat = self.cfg["category"]
        snap = self.cfg.get("snapshot", {})
        cash_r = self.ctx.data.returns["cash"]
        excess = float((rets - cash_r).mean() * 12)
        m: dict[str, dict] = {}

        def add(name, est, conf, comps, why):
            m[name] = {"estimate": float(est), "confidence": float(np.clip(conf * mult.get(name, 1.0), 0.05, 1.0)),
                       "components": comps, "rationale": why}

        # Black–Litterman equilibrium (delta * Sigma * w_mkt), from sample covariance
        R = self.ctx.data.returns
        assets = list(R.columns)
        wm = np.array([self.ctx.universe["assets"][a]["market_cap_weight"] for a in assets])
        wm = wm / wm.sum()
        S = R.cov().values * 12
        pi = 2.5 * S @ wm
        bl = rf + float(pi[assets.index(self.slug)])

        if cat in ("equity",) or (cat == "real_assets" and "cape" in snap):
            add("historical_erp", rf + excess, 0.45, {"rf": rf, "hist_erp": excess}, "Long-run realized ERP over cash plus current risk-free rate.")
            add("regime_adjusted", rf + excess * rmult, 0.55, {"rf": rf, "erp": excess, "regime_mult": rmult},
                f"Historical ERP scaled for the {regime} regime.")
            add("bl_equilibrium", bl, 0.60, {"rf": rf, "implied_premium": bl - rf}, "Market-implied return from cap weights (delta=2.5).")
            cape = snap["cape"]
            val_chg = (FAIR_CAPE[cat] / cape) ** (0.5 / self.ctx.ips["horizon_years"]) - 1  # 50% reversion over horizon
            g = snap["dividend_yield"] + snap.get("buyback_yield", 0) + snap["earnings_growth"] + val_chg
            add("inverse_gordon", g, 0.65, {"dividend_yield": snap["dividend_yield"], "buyback_yield": snap.get("buyback_yield", 0),
                                             "earnings_growth": snap["earnings_growth"], "valuation_change": val_chg},
                "Grinold–Kroner building blocks: yield + growth + valuation change.")
            add("implied_erp", 1 / cape, 0.55, {"earnings_yield": 1 / cape, "cape": cape}, "CAPE earnings yield as a return proxy.")
            add("survey", snap.get("survey_return", rf + excess), 0.45, {}, "Consensus / survey forecast.")
        elif cat == "fixed_income":
            y, dur, dl = snap["yield"], snap["duration"], snap.get("expected_default_loss", 0.0)
            # expected yield change by regime (bp/yr), effect spread over horizon
            dy = {"expansion": 0.0025, "late_cycle": -0.0025, "recession": -0.0075, "recovery": 0.0}[regime]
            if dl > 0:  # credit: spreads widen late-cycle / recession
                dy += {"expansion": -0.001, "late_cycle": 0.003, "recession": 0.008, "recovery": -0.004}[regime]
            price = -dur * dy / self.ctx.ips["horizon_years"]
            add("yield_based", y - dl + price, 0.75, {"yield": y, "default_loss": dl, "duration": dur, "exp_yield_change": dy,
                                                      "price_effect_pa": price}, "Starting yield less expected losses plus duration effect.")
            add("historical", hist["ann_return"], 0.35, {}, "Realized annualized return over full history.")
            add("regime_adjusted", rf + excess * (2 - rmult) if dl == 0 else rf + excess * rmult, 0.45,
                {"excess": excess, "regime_mult": rmult}, "Historical excess return conditioned on regime (duration benefits late-cycle).")
            add("bl_equilibrium", bl, 0.45, {"implied_premium": bl - rf}, "Market-implied return from cap weights.")
        elif cat == "cash":
            path = {"expansion": 0.0, "late_cycle": -0.004, "recession": -0.012, "recovery": 0.0}[regime]
            add("yield_based", snap["yield"] + path, 0.85, {"yield": snap["yield"], "policy_path_adj": path}, "Current cash yield adjusted for expected policy path.")
            add("historical", hist["ann_return"], 0.25, {}, "Realized cash return.")
        elif self.slug == "gold":
            ry = snap.get("real_yield", 0.015)
            add("real_yield_model", infl + 0.03 - 0.8 * ry, 0.50, {"inflation": infl, "real_yield": ry}, "Inflation plus premium, penalized by real yields.")
            add("historical", hist["ann_return"], 0.40, {}, "Realized annualized return.")
            add("regime_adjusted", rf + excess * (1.2 if regime in ("late_cycle", "recession") else 0.8), 0.45, {}, "Defensive premium in late-cycle/recession.")
            add("bl_equilibrium", bl, 0.40, {"implied_premium": bl - rf}, "Market-implied return.")
        else:  # commodities
            add("carry_model", snap.get("collateral_yield", rf) + snap.get("roll_yield", 0) + infl * 0.5, 0.55,
                {"collateral": snap.get("collateral_yield", rf), "roll": snap.get("roll_yield", 0)}, "Collateral + roll + partial inflation beta.")
            add("historical", hist["ann_return"], 0.35, {}, "Realized annualized return.")
            add("regime_adjusted", rf + excess * (1.3 if self.macro.get("stagflation_risk") else rmult), 0.45, {}, "Supply-shock / stagflation adjustment.")
            add("bl_equilibrium", bl, 0.40, {"implied_premium": bl - rf}, "Market-implied return.")
        return m

    # ------------------------------------------------------------------ judge
    def _rule_judge(self, methods: dict, auto: float) -> dict:
        """cma-judge skill, Exhibit A.2, as deterministic rules."""
        P = self.ctx.params["cma"]
        est = {k: v["estimate"] for k, v in methods.items()}
        disp = max(est.values()) - min(est.values())
        dispersion = "tight" if disp < 0.03 else "moderate" if disp <= 0.06 else "wide"
        regime = self.macro["regime"]
        snap = self.cfg.get("snapshot", {})
        names = list(methods)
        w = {k: methods[k]["confidence"] for k in names}
        tilt_val = [k for k in names if k in VALUATION_METHODS]
        notes = [f"Method dispersion {disp:.1%} ({dispersion})."]
        if dispersion == "tight":
            notes.append("Methods broadly agree: accept auto-blend.")
            return {"choice": "auto_blend", "weights": {k: methods[k]["confidence"] / sum(w.values()) for k in names},
                    "dispersion": dispersion, "rationale": " ".join(notes)}
        if regime == "late_cycle":
            for k in tilt_val + ["regime_adjusted"]:
                if k in w:
                    w[k] *= 2.0
            notes.append("Late-cycle: tilt to valuation and regime-adjusted methods.")
        elif regime == "recession":
            for k in ("regime_adjusted", "bl_equilibrium"):
                if k in w:
                    w[k] *= 2.0
            notes.append("Recession: tilt to regime-adjusted and BL.")
        elif regime == "recovery":
            for k in ("historical_erp", "historical"):
                if k in w:
                    w[k] *= 1.5
            notes.append("Recovery: tilt toward historical premia.")
        cape = snap.get("cape")
        if cape is not None and tilt_val:
            thr = P["valuation_tilt_cape_threshold"]
            if cape > thr:
                tot = sum(w.values())
                val = sum(w[k] for k in tilt_val)
                target = P["valuation_tilt_weight"]
                for k in names:
                    w[k] = (w[k] / val * target * tot) if k in tilt_val else (w[k] / (tot - val) * (1 - target) * tot)
                if "historical_erp" in w:
                    w["historical_erp"] = min(w["historical_erp"], 0.05 * tot)
                notes.append(f"CAPE {cape:.0f} > {thr}: {target:.0%} weight to valuation methods, historical ERP capped at 5%.")
            elif cape < 14:
                for k in ("historical_erp", "bl_equilibrium"):
                    if k in w:
                        w[k] *= 1.5
                notes.append(f"CAPE {cape:.0f} is cheap: tilt toward historical and BL.")
        # signal alignment: hedge when momentum disagrees with the blend's direction vs history
        s = sum(w.values())
        w = {k: v / s for k, v in w.items()}
        return {"choice": "custom_blend", "weights": w, "dispersion": dispersion, "rationale": " ".join(notes)}

    def run(self) -> dict:
        rets = self.ctx.data.returns[self.slug].dropna()
        hist = historical_stats(rets)
        sig = signals(rets)
        methods = self._methods(hist, rets)
        cw = np.array([v["confidence"] for v in methods.values()])
        ev = np.array([v["estimate"] for v in methods.values()])
        auto = float(cw @ ev / cw.sum())
        lo, hi = float(ev.min()), float(ev.max())
        candidates = {**{k: v["estimate"] for k, v in methods.items()}, "auto_blend": auto}

        def validate(o):
            wts = {k: float(v) for k, v in (o.get("weights") or {}).items() if k in methods and float(v) >= 0}
            if o.get("choice") == "auto_blend" or not wts:
                wts = {k: methods[k]["confidence"] for k in methods}
            s = sum(wts.values())
            assert s > 0
            o["weights"] = {k: v / s for k, v in wts.items()}
            return o

        prompt = (f"Asset class: {self.cfg['name']} ({self.slug}), category {self.cfg['category']}.\n"
                  f"Macro view: regime={self.macro['regime']}, confidence={self.macro['confidence']:.2f}, "
                  f"stagflation_risk={self.macro.get('stagflation_risk')}\n"
                  f"Snapshot (valuation inputs): {json.dumps(self.cfg.get('snapshot', {}))}\n"
                  f"Asset-specific considerations: {json.dumps(self.cfg.get('considerations', []))}\n"
                  f"Historical stats: {json.dumps(hist)}\nSignals: {json.dumps(sig)}\n"
                  f"Candidate CMA methods: {json.dumps(methods, indent=1)}\nAuto-blend: {auto:.4f}\n"
                  "Apply the cma-judge skill. Return JSON {choice: 'single'|'custom_blend'|'auto_blend', "
                  "weights: {method: weight}, dispersion, rationale}. Code computes the final number from your weights "
                  "and enforces that it lies within [min, max] of the methods.")
        j = self.llm.judge(agent_id=self.agent_id, system=self.system_prompt(), prompt=prompt,
                           fallback=lambda: self._rule_judge(methods, auto), validate=validate)
        final = float(sum(j["weights"][k] * methods[k]["estimate"] for k in j["weights"]))
        clamped = final < lo or final > hi
        final = float(np.clip(final, lo, hi))  # HARD constraint of the skill
        vol = hist["ann_vol"] * self.ctx.params["covariance"]["regime_vol_multiplier"][self.macro["regime"]] \
            if self.cfg["category"] != "cash" else hist["ann_vol"]
        disp = hi - lo
        conf = float(np.clip(1 - disp / 0.12, 0.2, 0.95))
        scen = {"bear": lo, "base": final, "bull": hi}
        out = {"asset": self.slug, "name": self.cfg["name"], "category": self.cfg["category"],
               "expected_return": final, "volatility": float(vol), "confidence": conf, "horizon_years": self.ctx.ips["horizon_years"],
               "method_estimates": methods, "auto_blend": auto,
               "judge": {"choice": j.get("choice"), "weights": j["weights"], "dispersion": j.get("dispersion"),
                         "rationale": j.get("rationale", ""), "delta_vs_auto_blend": final - auto,
                         "clamped_to_method_range": clamped, "source": j["_source"]},
               "signals": sig, "historical_stats": hist, "scenarios": scen}
        md = self._memo(out)
        return self.emit(out, md, name="cma")

    def _memo(self, o: dict) -> str:
        rows = "".join(f"| {k} | {v['estimate']:.2%} | {v['confidence']:.2f} | {v['rationale']} |\n"
                       for k, v in o["method_estimates"].items())
        wts = ", ".join(f"{k} {v:.0%}" for k, v in sorted(o["judge"]["weights"].items(), key=lambda x: -x[1]))
        return (f"# {o['name']} — investment case\n\n"
                f"**Expected return (3y, nominal):** {o['expected_return']:.2%}  \n"
                f"**Volatility:** {o['volatility']:.2%}  \n**Confidence:** {o['confidence']:.2f}\n\n"
                f"## Macro context\nRegime: {self.macro['regime']} — {self.macro.get('narrative', '')[:400]}\n\n"
                f"## CMA methods\n| Method | Estimate | Confidence | Rationale |\n|---|---|---|---|\n{rows}"
                f"| auto_blend | {o['auto_blend']:.2%} | | confidence-weighted |\n\n"
                f"## Judge\nChoice: {o['judge']['choice']}; weights: {wts}.  \n{o['judge']['rationale']}  \n"
                f"Final vs auto-blend: {o['judge']['delta_vs_auto_blend']:+.2%}\n\n"
                f"## Signals\n{json.dumps(o['signals'], indent=1)}\n\n"
                f"## Scenarios\nBear {o['scenarios']['bear']:.2%} / Base {o['scenarios']['base']:.2%} / Bull {o['scenarios']['bull']:.2%}\n\n"
                f"## Key considerations\n" + "".join(f"- {c}\n" for c in self.cfg.get("considerations", [])))
