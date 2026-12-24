"""Workflow manager (Exhibit 1): runs the six pipeline steps, parallelising where the paper does."""
from __future__ import annotations

import json
import platform
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import yaml

from . import data as D
from . import pc_methods as M
from .agent import ROOT, RunContext, to_jsonable
from .agents.asset_class import AssetClassAgent
from .agents.cio import CIOAgent
from .agents.covariance import CovarianceAgent
from .agents.macro import MacroAgent
from .agents.portfolio import (AdversarialDiversifierAgent, CROAgent, PCAgent, PCResearcherAgent,
                               build_inputs, load_registry)
from .agents.review import StrategyReview
from .llm import resolve_model


def _y(p: Path) -> dict:
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def log(msg: str):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def make_context(run_id: str | None = None, source: str = "auto", as_of: str | None = None,
                 macro_path: Path | None = None, seed: int | None = None, provider: str | None = None,
                 runs_dir: Path | None = None) -> RunContext:
    ips = _y(ROOT / "config" / "ips.yaml")
    uni = _y(ROOT / "config" / "universe.yaml")
    params = _y(ROOT / "config" / "method_params.yaml")
    models = _y(ROOT / "config" / "models.yaml")
    if provider:
        models["defaults"]["provider"] = provider
    macro_inputs = _y(macro_path or ROOT / "config" / "macro_snapshot.yaml")
    seed = seed if seed is not None else models["defaults"].get("seed", 0)
    md = D.load(source, uni, ROOT, seed=7)
    if as_of:
        md = md.window(as_of)
        macro_inputs["as_of"] = as_of
    run_id = run_id or time.strftime("%Y%m%d-%H%M%S")
    run_dir = (runs_dir or ROOT / "runs") / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    return RunContext(run_dir, ips, uni, params, models, md, macro_inputs, seed)


def _count_calls(path: Path) -> dict:
    """How many decisions came from a model, the offline rules, or a fallback after a failure."""
    by_source, first_error = {}, None
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            by_source[rec["source"]] = by_source.get(rec["source"], 0) + 1
            first_error = first_error or rec["error"]
    return {"by_source": by_source, "first_error": first_error}


def run_pipeline(ctx: RunContext, workers: int = 8) -> dict:
    t0 = time.time()
    manifest = {"run_id": ctx.run_dir.name, "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "seed": ctx.seed,
                "data_source": ctx.data.source, "data_range": [str(ctx.data.returns.index[0].date()), str(ctx.data.returns.index[-1].date())],
                "python": platform.python_version(), "ips_version": ctx.ips.get("version"),
                "models": {}, "params_snapshot": ctx.params, "pc_registry": load_registry()}
    (ctx.run_dir / "inputs").mkdir(exist_ok=True)
    for name, obj in (("ips", ctx.ips), ("universe", ctx.universe), ("macro_snapshot", ctx.macro_inputs)):
        (ctx.run_dir / "inputs" / f"{name}.yaml").write_text(yaml.safe_dump(obj, sort_keys=False))

    log("1/6 macro agent")
    macro = MacroAgent(ctx).run()
    log(f"    regime = {macro['regime']} ({macro['confidence']:.0%})")

    log(f"2/6 {len(ctx.assets)} asset-class agents (parallel)")
    with ThreadPoolExecutor(workers) as ex:
        cmas = dict(zip(ctx.assets, ex.map(lambda a: AssetClassAgent(ctx, a, macro).run(), ctx.assets)))

    log("3/6 covariance agent")
    cov = CovarianceAgent(ctx).run(cmas, macro)

    reg = load_registry()
    I = build_inputs(ctx, cmas, cov, macro)
    fixed = [m for m in reg.get("active", list(M.FIXED)) if m in M.FIXED]
    log(f"4/6 {len(fixed)} PC agents + PC researcher (parallel), then adversarial diversifier")
    agents = {}
    for m in fixed:
        a = PCAgent(ctx, m, I, macro)
        agents[a.agent_id] = a
    # researcher-added methods promoted into the registry in earlier cycles
    for m in reg.get("researcher_added", []):
        if m in M.RESEARCH_LIBRARY:
            name, ref, fn, _ = M.RESEARCH_LIBRARY[m]
            a = PCAgent(ctx, m, I, macro, category="E", fn=fn, name=name, reference=ref)
            agents[a.agent_id] = a
    researcher = PCResearcherAgent(ctx, I, macro)
    agents[researcher.agent_id] = researcher
    with ThreadPoolExecutor(workers) as ex:
        props = dict(zip(agents, ex.map(lambda a: a.construct(), agents.values())))
    centroid = np.mean([[p["weights"][x] for x in ctx.assets] for p in props.values()], axis=0)
    adv = AdversarialDiversifierAgent(ctx, I, macro, centroid)
    agents[adv.agent_id] = adv
    props[adv.agent_id] = adv.construct()
    log(f"    {len(props)} candidate portfolios")

    log("5/6 strategy review: CRO reports, peer reviews, Borda vote, revisions")
    cro = CROAgent(ctx, I)
    sr = StrategyReview(ctx)
    review = sr.run(agents, props, cro, macro)
    log(f"    top five: {', '.join(props[i]['method'] for i in review['top5'])}")

    log("6/6 CIO agent: ensembles, selection, board memo")
    cio = CIOAgent(ctx).run(I, props, review, sr._cro, macro, cmas)
    log(f"    selected {cio['selected_method']}: E[r] {cio['expected_return']:.2%}, vol {cio['ex_ante_vol']:.2%}, "
        f"TE {cio['tracking_error']:.2%}, hard IPS {'OK' if cio['ips_check']['hard_ok'] else 'BREACH'}")

    for aid in ["macro", "covariance", "cro", "cio", "strategy_review"] + [f"ac.{a}" for a in ctx.assets] + list(agents):
        manifest["models"][aid] = resolve_model(ctx.models, aid).public()
    manifest["n_agents"] = 1 + len(ctx.assets) + 1 + len(props) + 1 + 1 + 1  # + meta agent (runs between cycles)
    manifest["llm_calls"] = calls = _count_calls(ctx.run_dir / "llm_calls.jsonl")
    manifest["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    manifest["seconds"] = round(time.time() - t0, 1)
    (ctx.run_dir / "manifest.json").write_text(json.dumps(to_jsonable(manifest), indent=2))
    summary = {"macro": macro, "cio": cio, "review": review, "cmas": cmas}
    log(f"    decisions by source: {', '.join(f'{k} {v}' for k, v in calls['by_source'].items())}")
    if calls["by_source"].get("fallback"):
        log(f"    WARNING: {calls['by_source']['fallback']} model calls failed and used the rule-based fallback. "
            f"First error: {calls['first_error']}")
    log(f"done in {manifest['seconds']}s -> {ctx.run_dir}")
    return summary
