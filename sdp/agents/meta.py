"""Meta agent (Section 6.2): self-improvement cycle after each rebalancing period.

1. Feedback: compare past macro/AC forecasts with realized returns over a rolling 3-year window
   (regime accuracy, cross-sectional rank IC, signal hit rates, per-method error by asset and regime).
2. Diagnose systematic weaknesses; research fixes (here: re-weighting method confidence, judge thresholds).
3. Modify DECLARED files only. Below the IPS materiality threshold -> applied + logged.
   Above -> written to runs/_meta/pending/ for human approval (`run.py approve <id>`).
   The IPS and IPS-compliance skill are never writable.
"""
from __future__ import annotations

import difflib
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.stats import spearmanr

from ..agent import ROOT, Agent, RunContext, to_jsonable
from ..llm import LLMClient, resolve_model

WRITABLE = ["config/method_params.yaml", "skills/cma-judge/SKILL.md", "skills/macro-regime/SKILL.md",
            "skills/cma-methods/SKILL.md", "agents/asset_class/_common.md"]
FORBIDDEN = ["config/ips.yaml", "skills/ips-compliance/SKILL.md"]
META_DIR = ROOT / "runs" / "_meta"


def realized_regime(eq_12m: float, bd_12m: float, eq_prev_12m: float) -> str:
    if eq_12m < -0.10:
        return "recession"
    if eq_prev_12m < -0.05 and eq_12m > 0.10:
        return "recovery"
    if eq_12m > 0.08 and bd_12m < eq_12m:
        return "expansion"
    return "late_cycle"


class MetaAgent(Agent):
    agent_id = "meta"
    description_file = "meta.md"
    skills = ("self-improvement",)

    @classmethod
    def cycle(cls, source="auto", provider=None):
        from ..workflow import make_context
        ctx = make_context(run_id="_meta", source=source, provider=provider)
        return cls(ctx).run()

    # ------------------------------------------------------------- feedback
    def feedback(self) -> pd.DataFrame:
        R = self.ctx.data.returns
        rows = []
        for run in sorted((ROOT / "runs").glob("*/agents/macro/macro-view.json")):
            rd = run.parents[2]
            if rd.name.startswith("_"):
                continue
            macro = json.loads(run.read_text(encoding="utf-8"))
            t0 = pd.Timestamp(macro["as_of"]) + pd.offsets.MonthEnd(0)
            fwd = R.loc[R.index > t0].iloc[:36]
            if len(fwd) < 12:
                continue
            ann = (1 + fwd).prod() ** (12 / len(fwd)) - 1
            eq12 = (1 + fwd["us_large_cap"].iloc[:12]).prod() - 1
            bd12 = (1 + fwd["intermediate_treasuries"].iloc[:12]).prod() - 1
            back = R.loc[R.index <= t0].iloc[-12:]
            eqp = (1 + back["us_large_cap"]).prod() - 1
            real_reg = realized_regime(eq12, bd12, eqp)
            for cma_p in (rd / "agents").glob("ac.*/cma.json"):
                c = json.loads(cma_p.read_text(encoding="utf-8"))
                a = c["asset"]
                nxt12 = (1 + fwd[a].iloc[:12]).prod() - 1 - (1 + fwd["cash"].iloc[:12]).prod() + 1
                for m, v in c["method_estimates"].items():
                    rows.append({"run": rd.name, "as_of": macro["as_of"], "asset": a, "regime": macro["regime"],
                                 "realized_regime": real_reg, "method": m, "estimate": v["estimate"],
                                 "final": c["expected_return"], "realized": float(ann[a]), "months": len(fwd),
                                 "momentum_signal": c["signals"]["momentum_signal"], "next12_excess": float(nxt12)})
        return pd.DataFrame(rows)

    def run(self) -> dict:
        META_DIR.mkdir(parents=True, exist_ok=True)
        fb = self.feedback()
        if fb.empty:
            msg = ("No evaluable past runs (need runs whose as-of date has >= 12 months of realized data). "
                   "Try: python run.py backfill 2014-12 2016-12 2018-12 2020-12 2022-12")
            print(msg)
            return {"status": "no_feedback", "message": msg}
        fb.to_csv(META_DIR / "feedback.csv", index=False)
        finals = fb.drop_duplicates(["run", "asset"])
        regime_acc = float((finals.drop_duplicates("run")["regime"] == finals.drop_duplicates("run")["realized_regime"]).mean())
        ics = [spearmanr(g["final"], g["realized"]).correlation for _, g in finals.groupby("run") if len(g) > 3]
        hit = float((np.sign(finals["momentum_signal"]) == np.sign(finals["next12_excess"])).mean())
        fb["abs_err"] = (fb["estimate"] - fb["realized"]).abs()
        by_method = fb.groupby("method")["abs_err"].mean().sort_values()
        by_method_regime = fb.groupby(["regime", "method"])["abs_err"].mean().unstack().round(4)
        final_mae = float((finals["final"] - finals["realized"]).abs().mean())
        summary = {"runs_evaluated": int(fb["run"].nunique()), "regime_accuracy": regime_acc,
                   "rank_ic_mean": float(np.nanmean(ics)) if ics else None, "momentum_hit_rate": hit,
                   "final_cma_mae": final_mae, "method_mae": by_method.to_dict(),
                   "method_mae_by_regime": by_method_regime.to_dict(orient="index")}

        # ---------------------------------------------- research + decide changes
        params_path = ROOT / "config" / "method_params.yaml"
        params = yaml.safe_load(params_path.read_text(encoding="utf-8"))
        mult = params["cma"]["method_confidence_multiplier"]
        med = float(by_method.median())
        proposed = {}
        for m, mae in by_method.items():
            if m not in mult or m == "auto_blend":
                continue
            target = float(np.clip(med / mae, 0.7, 1.2)) ** 0.5   # shrink toward 1: partial adjustment
            new = round(float(mult[m]) * target, 3)
            if abs(new - mult[m]) >= 0.01:
                proposed[m] = new

        def fallback():
            worst = by_method.index[-1]
            return {"param_changes": proposed,
                    "skill_amendment": (f"Meta-agent note ({time.strftime('%Y-%m-%d')}): over {summary['runs_evaluated']} evaluated runs, "
                                        f"`{worst}` had the largest mean absolute error ({by_method.iloc[-1]:.1%}). "
                                        f"Treat it as a secondary input unless methods are tightly clustered."),
                    "reasoning": f"Method confidence re-weighted toward median MAE {med:.2%}; partial (square-root) adjustment, bounded [0.7, 1.2]."}
        j = self.llm.judge(agent_id=self.agent_id, system=self.system_prompt(),
                           prompt=(f"Feedback summary: {json.dumps(to_jsonable(summary), indent=1)}\n"
                                   f"Current method confidence multipliers: {json.dumps(mult)}\n"
                                   f"Code-proposed multiplier changes: {json.dumps(proposed)}\n"
                                   f"You may write only these files: {WRITABLE}. Never {FORBIDDEN}.\n"
                                   "Return JSON {param_changes: {method: new_multiplier}, skill_amendment: str (text to append "
                                   "to skills/cma-judge/SKILL.md, or empty), reasoning}."),
                           fallback=fallback)
        changes = []
        thr = self.ctx.ips["escalation"]["meta_agent_materiality_threshold"]
        # parameter edits: one change record each
        for m, new in (j.get("param_changes") or {}).items():
            if m not in mult:
                continue
            new = float(np.clip(float(new), 0.3, 2.0))
            base = approved_value(m, mult[m])
            rel = abs(new - base) / max(base, 1e-9)
            changes.append(self._propose("config/method_params.yaml", "param",
                                         {"path": ["cma", "method_confidence_multiplier", m], "old": mult[m], "new": new},
                                         evidence={"method_mae": by_method[m], "median_mae": med, "last_approved_value": base},
                                         reasoning=j.get("reasoning", ""), material=rel > thr))
        amend = (j.get("skill_amendment") or "").strip()
        if amend:
            changes.append(self._propose("skills/cma-judge/SKILL.md", "text_append", {"append": amend},
                                         evidence={"method_mae": by_method.to_dict()}, reasoning=j.get("reasoning", ""),
                                         material=True))  # natural-language instruction changes always need a human
        report = {"summary": summary, "changes": changes}
        (META_DIR / f"report-{time.strftime('%Y%m%d-%H%M%S')}.json").write_text(json.dumps(to_jsonable(report), indent=2))
        print(json.dumps(to_jsonable({k: summary[k] for k in ("runs_evaluated", "regime_accuracy", "rank_ic_mean", "momentum_hit_rate", "final_cma_mae")}), indent=2))
        for c in changes:
            print(f"  [{c['status']}] {c['change_id']} {c['file']}: {c['summary']}")
        return report

    # ---------------------------------------------------------- change control
    def _propose(self, file: str, kind: str, spec: dict, evidence: dict, reasoning: str, material: bool) -> dict:
        assert file in WRITABLE and file not in FORBIDDEN, f"meta agent may not modify {file}"
        path = ROOT / file
        old = path.read_text(encoding="utf-8")
        new = _apply(old, kind, spec)
        diff = "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), file, file))
        cid = f"{time.strftime('%Y%m%d%H%M%S')}-{abs(hash(json.dumps(spec, default=str))) % 10**6:06d}"
        summary = (f"{'.'.join(spec['path'][-1:])}: {spec['old']} -> {spec['new']}" if kind == "param" else "append guidance to skill")
        rec = {"change_id": cid, "file": file, "kind": kind, "spec": spec, "evidence": evidence, "reasoning": reasoning,
               "diff": diff, "material": material, "summary": summary,
               "status": "pending_approval" if material else "applied", "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
        if material:
            (META_DIR / "pending").mkdir(parents=True, exist_ok=True)
            (META_DIR / "pending" / f"{cid}.json").write_text(json.dumps(to_jsonable(rec), indent=2))
        else:
            path.write_text(new, encoding="utf-8")
        with open(META_DIR / "changelog.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(to_jsonable(rec)) + "\n")
        return rec


def approved_value(parameter: str, current: float) -> float:
    """
    The value a person last approved, or the one before the meta agent's first change.

    Materiality is measured from here. Measured from the current value, repeated 9% steps would never need approval.
    """
    log = META_DIR / "changelog.jsonl"
    base = None
    for line in log.read_text(encoding="utf-8").splitlines() if log.exists() else []:
        rec = json.loads(line)
        if rec["kind"] != "param" or rec["spec"]["path"][-1] != parameter:
            continue
        if rec["status"] == "approved":
            base = rec["spec"]["new"]
        elif rec["status"] == "applied" and base is None:
            base = rec["spec"]["old"]
    return float(current if base is None else base)


def _apply(text: str, kind: str, spec: dict) -> str:
    if kind == "text_append":
        return text.rstrip() + "\n\n" + spec["append"].strip() + "\n"
    if kind == "param":
        # edit the YAML line in place so comments survive
        import re
        key = spec["path"][-1]
        pat = re.compile(rf"^(\s*){re.escape(key)}:\s*[-\d.eE]+\s*$", re.M)
        if pat.search(text):
            return pat.sub(lambda m: f"{m.group(1)}{key}: {spec['new']}", text, count=1)
        data = yaml.safe_load(text)
        d = data
        for k in spec["path"][:-1]:
            d = d[k]
        d[key] = spec["new"]
        return yaml.safe_dump(data, sort_keys=False)
    raise ValueError(kind)


def approve(change_id: str):
    p = META_DIR / "pending" / f"{change_id}.json"
    rec = json.loads(p.read_text(encoding="utf-8"))
    assert rec["file"] in WRITABLE and rec["file"] not in FORBIDDEN
    path = ROOT / rec["file"]
    path.write_text(_apply(path.read_text(encoding="utf-8"), rec["kind"], rec["spec"]), encoding="utf-8")
    rec["status"] = "approved"
    rec["approved_ts"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    with open(META_DIR / "changelog.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    p.unlink()
    print(f"approved and applied {change_id} to {rec['file']}")


def promote_method(method_id: str):
    """Human decision: add a researcher-proposed method to the PC registry for subsequent runs."""
    from .. import pc_methods as M
    from .portfolio import load_registry, registry_path
    assert method_id in M.RESEARCH_LIBRARY, f"unknown research method {method_id}"
    reg = load_registry()
    if method_id not in reg["researcher_added"]:
        reg["researcher_added"].append(method_id)
    registry_path().write_text(yaml.safe_dump(reg, sort_keys=False))
    print(f"{method_id} promoted: it now runs as a standing PC agent; the researcher will look for a different method next run")
