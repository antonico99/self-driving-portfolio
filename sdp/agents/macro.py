"""Step 1 — Macro agent: classify the economic regime; conditions every downstream agent."""
from __future__ import annotations

import json

import numpy as np

from ..agent import Agent

REGIMES = ["expansion", "late_cycle", "recession", "recovery"]


def _clip(x, lo=-2.0, hi=2.0):
    return float(np.clip(x, lo, hi))


def score_dimensions(ind: dict) -> dict:
    """macro-regime skill: four dimensions scored on [-2, +2]."""
    g_lvl = (ind["real_gdp_growth_yoy"] - 0.02) / 0.01
    g_mom = (ind["real_gdp_growth_yoy"] - ind["real_gdp_growth_prev"]) / 0.005
    payrolls = ind["nonfarm_payrolls_chg_k"] / 100
    ism = (ind["ism_manufacturing"] - 50) / 3
    sahm = (ind["unemployment_rate"] - ind["unemployment_rate_12m_low"]) / 0.005
    growth = _clip(0.30 * g_lvl + 0.20 * g_mom + 0.20 * payrolls + 0.20 * ism - 0.10 * sahm)
    inflation = _clip(0.35 * (ind["cpi_yoy"] - 0.02) / 0.01 + 0.35 * (ind["core_cpi_yoy"] - 0.02) / 0.01
                      + 0.20 * (ind["inflation_expectations_5y"] - 0.025) / 0.005
                      + 0.10 * ind["brent_oil_3m_change"] / 0.10)
    # positive = restrictive
    policy = _clip(0.5 * (ind["policy_rate"] - 0.03) / 0.01 + 0.3 * (ind["policy_rate"] - ind["policy_rate_6m_ago"]) / 0.0025
                   - 0.2 * ind["yield_curve_10y2y"] / 0.005)
    # positive = tight / stressed
    fin = _clip(0.4 * (ind["hy_spread"] - 0.04) / 0.01 + 0.3 * (ind["hy_spread"] - ind["hy_spread_6m_ago"]) / 0.005
                + 0.3 * ind["financial_conditions_index"] / 0.3)
    return {"growth": growth, "inflation": inflation, "monetary_policy": policy, "financial_conditions": fin,
            "growth_momentum": _clip(0.5 * g_mom + 0.5 * payrolls), "sahm_gap": float(sahm)}


def with_units(ind: dict) -> dict:
    """Indicators as text with units. A bare 0.032 was once reported as a spread of 32bp instead of 320bp."""
    def fmt(k, v):
        if k == "nonfarm_payrolls_chg_k":
            return f"{v * 1000:+,.0f} jobs"
        if k in ("ism_manufacturing", "financial_conditions_index"):
            return f"{v:g} (index)"
        if k.startswith(("hy_spread", "yield_curve")):
            return f"{v * 100:.2f} percentage points = {v * 1e4:.0f}bp"
        return f"{v * 100:.2f}%"
    out = {k: fmt(k, v) for k, v in ind.items()}
    for name, now, before in (("policy_rate_6m_change", "policy_rate", "policy_rate_6m_ago"),
                              ("hy_spread_6m_change", "hy_spread", "hy_spread_6m_ago"),
                              ("unemployment_rise_from_12m_low", "unemployment_rate", "unemployment_rate_12m_low")):
        out[name] = f"{(ind[now] - ind[before]) * 1e4:+.0f}bp"
    return out


def regime_probabilities(s: dict) -> dict:
    g, i, p, f, m = s["growth"], s["inflation"], s["monetary_policy"], s["financial_conditions"], s["growth_momentum"]
    in_band = 1.0 if -1.2 < g < 0.5 else 0.0
    raw = {
        "expansion": 1.0 * g + 0.6 * m - 0.4 * abs(i) - 0.4 * f,
        "late_cycle": 0.6 - 0.5 * m + 0.4 * max(i, 0) + 0.3 * max(p, 0) + 0.3 * f + 0.3 * in_band - 0.5 * max(-g - 1.2, 0),
        "recession": -1.0 * g - 0.3 * m + 0.6 * f + 0.6 * max(s["sahm_gap"] - 1, 0) - 0.4,
        "recovery": -0.5 * g + 1.0 * m - 0.4 * p - 0.3 * f,
    }
    z = np.array([raw[r] for r in REGIMES]) / 0.8
    e = np.exp(z - z.max())
    pr = e / e.sum()
    return {r: float(v) for r, v in zip(REGIMES, pr)}


def recession_probability(ind: dict, s: dict) -> float:
    x = (-1.8 - 0.8 * s["growth"] - 0.6 * s["growth_momentum"] + 0.5 * s["financial_conditions"]
         - 20 * min(ind["yield_curve_10y2y"], 0.01) + 0.3 * max(s["sahm_gap"] - 0.5, 0))
    return float(1 / (1 + np.exp(-x)))


class MacroAgent(Agent):
    agent_id = "macro"
    description_file = "macro.md"
    skills = ("macro-regime",)
    contract = "macro_view.schema.json"

    def run(self) -> dict:
        ind = self.ctx.macro_inputs["indicators"]
        text = self.ctx.macro_inputs.get("textual_context", [])
        scores = score_dimensions(ind)
        probs = regime_probabilities(scores)
        rec_p = recession_probability(ind, scores)

        def fallback():
            regime = max(probs, key=probs.get)
            conf = probs[regime]
            label = "high" if conf > 0.6 else "medium-high" if conf > 0.45 else "medium" if conf > 0.3 else "low"
            stag = scores["inflation"] > 0.3 and scores["growth"] < 0
            return {"regime": regime, "confidence": conf, "confidence_label": label,
                    "stagflation_risk": bool(stag),
                    "narrative": (f"Scores: growth {scores['growth']:+.2f}, inflation {scores['inflation']:+.2f}, "
                                  f"policy {scores['monetary_policy']:+.2f}, financial conditions "
                                  f"{scores['financial_conditions']:+.2f}. Classified as {regime.replace('_', '-')}"
                                  f"{' with stagflationary risk' if stag else ''}. Context: " + "; ".join(text)),
                    "key_risks": text[:3]}

        def validate(o):
            assert o["regime"] in REGIMES
            o["confidence"] = float(np.clip(float(o["confidence"]), 0, 1))
            return o

        prompt = (f"Indicators (as of {self.ctx.macro_inputs.get('as_of')}):\n{json.dumps(with_units(ind), indent=1)}\n"
                  f"Textual context: {json.dumps(text)}\n"
                  f"Code-computed dimension scores: {json.dumps(scores)}\n"
                  f"Code-computed regime probabilities: {json.dumps(probs)}\n"
                  f"Recession probability (model): {rec_p:.2f}\n"
                  "Decide the regime. Return JSON: {regime, confidence (0-1), confidence_label, "
                  "stagflation_risk (bool), narrative (<=150 words), key_risks (list)}. "
                  "Copy numbers and units exactly as given above. "
                  "If you have web search, check for newer readings and mention them in the narrative.")
        j = self.llm.judge(agent_id=self.agent_id, system=self.system_prompt(), prompt=prompt,
                           fallback=fallback, validate=validate)
        out = {"as_of": self.ctx.macro_inputs.get("as_of"), "regime": j["regime"],
               "confidence": j["confidence"], "confidence_label": j.get("confidence_label", ""),
               "stagflation_risk": bool(j.get("stagflation_risk", False)),
               "scores": scores, "regime_probabilities": probs, "recession_probability": rec_p,
               "narrative": j.get("narrative", ""), "key_risks": j.get("key_risks", []), "source": j["_source"]}
        md = (f"# Macro view — {out['as_of']}\n\n**Regime:** {out['regime'].replace('_', '-')} "
              f"(confidence {out['confidence']:.0%}, {out['confidence_label']})  \n"
              f"**Stagflation risk:** {out['stagflation_risk']}  \n**Recession probability:** {rec_p:.0%}\n\n"
              + "| Dimension | Score |\n|---|---|\n"
              + "".join(f"| {k} | {v:+.2f} |\n" for k, v in scores.items())
              + f"\n{out['narrative']}\n")
        return self.emit(out, md, name="macro-view")
