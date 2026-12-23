"""Step 5 — PC strategy review (Section 3.4, Exhibit 4).

CRO report per candidate -> 2 peer reviews per agent (1 intra-, 1 inter-category; seeded) ->
all reviews released at once -> modified Borda vote (top-5: 5..1, bottom flag: -2, no self-votes)
-> blend with metric score (regime-dependent weight) -> diversity constraint (>=3 families in
top 5) -> top 5 revise.
"""
from __future__ import annotations

import json
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from ..agent import Agent

# what each PC family "cares about" when it reviews and votes (diverse priors)
PRIORS = {
    "A": {"estimation_robustness": 0.35, "diversification": 0.25, "ips_compliance": 0.2, "backtest_sharpe": 0.2},
    "B": {"backtest_sharpe": 0.35, "cma_utilization": 0.30, "regime_fit": 0.15, "ips_compliance": 0.2},
    "C": {"diversification": 0.40, "regime_fit": 0.25, "estimation_robustness": 0.2, "ips_compliance": 0.15},
    "D": {"regime_fit": 0.40, "ips_compliance": 0.2, "diversification": 0.2, "backtest_sharpe": 0.2},
    "E": {"novelty": 0.5, "diversification": 0.3, "backtest_sharpe": 0.2},
}
EST_ROBUST = {"A": 1.0, "C": 0.85, "D": 0.65, "E": 0.55, "B": 0.35}
CMA_UTIL = {"B": 1.0, "D": 0.6, "E": 0.6, "A": 0.15, "C": 0.15}


def assign_reviewers(agents: list[str], cats: dict[str, str], seed: int) -> list[tuple[str, str, str]]:
    """Returns (reviewer, target, kind). Each agent reviews 1 intra + 1 inter; each target gets 1 of each."""
    rng = np.random.default_rng(seed)
    pairs = []
    by_cat: dict[str, list[str]] = {}
    for a in agents:
        by_cat.setdefault(cats[a], []).append(a)
    for c, members in by_cat.items():
        if len(members) < 2:
            continue
        perm = list(rng.permutation(members))
        for i, r in enumerate(perm):
            pairs.append((r, perm[(i + 1) % len(perm)], "intra"))
    for _ in range(10000):
        perm = list(rng.permutation(agents))
        if all(cats[r] != cats[t] for r, t in zip(agents, perm)):
            pairs += [(r, t, "inter") for r, t in zip(agents, perm)]
            break
    return pairs


def _norm(x):
    x = np.asarray(x, float)
    rng = x.max() - x.min()
    return (x - x.min()) / rng if rng > 0 else np.full_like(x, 0.5)


def metric_table(props: dict, cro: dict, regime: str, weights: dict, centroid: np.ndarray, assets) -> dict:
    ids = list(props)
    sh = _norm([props[i]["stats"]["backtest"]["sharpe"] for i in ids])
    comp = np.array([cro[i]["ips"]["compliance_score"] for i in ids])
    div = _norm([cro[i]["metrics"]["effective_n_assets"] for i in ids])
    vol = np.array([cro[i]["metrics"]["ex_ante_vol"] for i in ids])
    dd = np.array([cro[i]["metrics"]["max_drawdown"] for i in ids])
    eqr = np.array([cro[i]["metrics"]["equity_risk_share"] for i in ids])
    er = np.array([props[i]["stats"]["expected_return"] for i in ids])
    if regime in ("late_cycle", "recession"):
        fit = _norm(0.4 * _norm(dd) + 0.3 * (1 - _norm(eqr)) + 0.3 * (1 - np.abs(vol - 0.08) / 0.08))
    else:
        fit = _norm(0.5 * _norm(er) + 0.3 * (1 - np.abs(vol - 0.10) / 0.10) + 0.2 * _norm(dd))
    rob = np.array([EST_ROBUST[props[i]["category"]] * (0.6 + 0.4 * min(cro[i]["metrics"]["effective_n_assets"] / 9, 1)) for i in ids])
    util = np.array([CMA_UTIL[props[i]["category"]] for i in ids])
    W = np.array([[props[i]["weights"][a] for a in assets] for i in ids])
    nov = _norm(np.linalg.norm(W - centroid, axis=1))
    cols = {"backtest_sharpe": sh, "ips_compliance": comp, "diversification": div, "regime_fit": fit,
            "estimation_robustness": rob, "cma_utilization": util, "novelty": nov}
    score = sum(weights[k] * cols[k] for k in weights)
    return {i: {**{k: float(v[n]) for k, v in cols.items()}, "metric_score": float(score[n])} for n, i in enumerate(ids)}


class StrategyReview(Agent):
    """Coordinator of the deliberation; individual reviews/votes are made *as* each PC agent."""
    agent_id = "strategy_review"
    description_file = "strategy_review.md"
    skills = ("strategy-review",)
    contract = "review.schema.json"

    def run(self, pc_agents: dict, proposals: dict, cro_agent, macro: dict) -> dict:
        ctx = self.ctx
        P = ctx.params["review"]
        regime = macro["regime"]
        assets = ctx.assets
        ids = list(proposals)
        cats = {i: proposals[i]["category"] for i in ids}
        cro = {i: cro_agent.report(proposals[i]) for i in ids}
        W = np.array([[proposals[i]["weights"][a] for a in assets] for i in ids])
        centroid = W.mean(0)
        metrics = metric_table(proposals, cro, regime, P["metric_weights"], centroid, assets)

        # ---- peer reviews (simultaneous release)
        pairs = assign_reviewers(ids, cats, ctx.seed)

        def do_review(pair):
            r, t, kind = pair
            agent = pc_agents[r]
            prior = PRIORS[cats[r]]
            m = metrics[t]

            def fallback():
                s = sum(prior.get(k, 0) * m.get(k, 0.5) for k in prior) / sum(prior.values())
                strengths = [k for k in prior if m.get(k, 0) >= 0.6]
                weak = [k for k in prior if m.get(k, 0) < 0.35]
                tech = list(cro[t]["flags"])
                if proposals[t]["ips_repairs"]:
                    tech.append("required IPS repair: " + "; ".join(proposals[t]["ips_repairs"]))
                return {"score": round(1 + 9 * s, 1), "strengths": strengths, "weaknesses": weak,
                        "technical_issues": tech,
                        "summary": (f"From a {cats[r]}-family ({kind}-category) perspective: "
                                    f"{proposals[t]['method']} scores {1 + 9 * s:.1f}/10."
                                    + (f" Concerns: {', '.join(weak)}." if weak else ""))}
            j = agent.llm.judge(agent_id=r, system=agent.system_prompt(),
                                prompt=(f"Review the proposal of {t} ({kind}-category review).\n"
                                        f"Proposal: {json.dumps({k: v for k, v in proposals[t].items() if k != 'raw_weights'})}\n"
                                        f"CRO report: {json.dumps(cro[t])}\nMetric scores (0-1): {json.dumps(m)}\n"
                                        "Return JSON {score (1-10), strengths [], weaknesses [], technical_issues [], summary}."),
                                fallback=fallback)
            return {"reviewer": r, "target": t, "kind": kind, **{k: j.get(k) for k in
                    ("score", "strengths", "weaknesses", "technical_issues", "summary")}, "source": j["_source"]}

        with ThreadPoolExecutor(max_workers=8) as ex:
            reviews = list(ex.map(do_review, pairs))

        # ---- modified Borda vote
        def do_vote(voter):
            agent = pc_agents[voter]
            prior = PRIORS[cats[voter]]
            rng = np.random.default_rng(zlib.crc32(f"{ctx.seed}:{voter}".encode()))
            others = [i for i in ids if i != voter]
            rev_score = {i: np.mean([float(x["score"] or 5) for x in reviews if x["target"] == i]) for i in others}

            def fallback():
                u = {i: (sum(prior.get(k, 0) * metrics[i].get(k, 0.5) for k in prior) / sum(prior.values())
                         + 0.03 * (rev_score[i] - 5) + 0.05 * rng.standard_normal()
                         - (0.0 if cats[voter] == "E" else 0.5) * (not cro[i]["ips"]["hard_ok"])) for i in others}
                order = sorted(others, key=lambda i: -u[i])
                return {"top5": order[:5], "bottom": order[-1],
                        "rationale": f"Ranked by {cats[voter]}-family priors over metrics and peer-review scores."}

            def validate(o):
                assert len(o["top5"]) == 5 and len(set(o["top5"])) == 5
                assert all(i in others for i in o["top5"]) and o["bottom"] in others and o["bottom"] not in o["top5"]
                return o
            table = {i: {"method": proposals[i]["method"], "category": cats[i], **{k: round(v, 3) for k, v in metrics[i].items()},
                         "peer_review_avg": round(rev_score[i], 2), "cro_flags": cro[i]["flags"]} for i in others}
            j = agent.llm.judge(agent_id=voter, system=agent.system_prompt(),
                                prompt=(f"Vote (you are {voter}; you may not vote for yourself).\nCandidates: {json.dumps(table, indent=1)}\n"
                                        f"All reviews: {json.dumps([{k: r[k] for k in ('reviewer', 'target', 'score', 'summary')} for r in reviews])[:15000]}\n"
                                        "Return JSON {top5: [5 agent ids best first], bottom: agent id, rationale}."),
                                fallback=fallback, validate=validate)
            return {"voter": voter, "top5": j["top5"], "bottom": j["bottom"], "rationale": j.get("rationale", ""),
                    "source": j["_source"]}

        with ThreadPoolExecutor(max_workers=8) as ex:
            votes = list(ex.map(do_vote, ids))
        tally = {i: 0 for i in ids}
        top5_count = {i: 0 for i in ids}
        bottom_count = {i: 0 for i in ids}
        for v in votes:
            for pts, i in zip((5, 4, 3, 2, 1), v["top5"]):
                tally[i] += pts
                top5_count[i] += 1
            tally[v["bottom"]] -= 2
            bottom_count[v["bottom"]] += 1

        vw = P["vote_weight_by_regime"][regime]
        vn = _norm([tally[i] for i in ids])
        mn = _norm([metrics[i]["metric_score"] for i in ids])
        comp = _norm(vw * vn + (1 - vw) * mn)
        composite = {i: float(comp[n]) for n, i in enumerate(ids)}
        ranking = sorted(ids, key=lambda i: -composite[i])

        # ---- diversity constraint on the top-5 shortlist
        top5 = ranking[:5]
        need = P["min_families_in_top5"]
        swaps = []
        while len({cats[i] for i in top5}) < need:
            fam_counts = {c: sum(cats[i] == c for i in top5) for c in {cats[i] for i in top5}}
            drop = next(i for i in reversed(top5) if fam_counts[cats[i]] > 1)
            add = next(i for i in ranking if i not in top5 and cats[i] not in fam_counts)
            top5[top5.index(drop)] = add
            swaps.append({"dropped": drop, "added": add})

        dissent = [{"target": i, "bottom_flags": bottom_count[i], "method": proposals[i]["method"],
                    "reasons": [r["summary"] for r in reviews if r["target"] == i]}
                   for i in ids if bottom_count[i] >= max(3, len(ids) // 4)]

        # ---- top five revise
        revised = {}
        for i in top5:
            mine = [r for r in reviews if r["target"] == i]
            revised[i] = pc_agents[i].propose_revision(mine, reviews, cro[i])
            cro[i + "#r1"] = cro_agent.report(revised[i], tag="_r1")

        table = [{"rank": n + 1, "agent": i, "method": proposals[i]["method"], "category": cats[i],
                  "vote": tally[i], "top5_votes": top5_count[i], "bottom_flags": bottom_count[i],
                  "metric": metrics[i]["metric_score"], "composite": composite[i]} for n, i in enumerate(ranking)]
        out = {"regime": regime, "vote_weight": vw, "pairs_seed": ctx.seed, "n_reviews": len(reviews),
               "reviews": reviews, "votes": votes, "ranking": table, "top5": top5, "diversity_swaps": swaps,
               "dissent_reports": dissent, "metrics": metrics, "revised": {i: revised[i]["weights"] for i in top5},
               "revision_notes": {i: revised[i]["revision_note"] for i in top5}}
        md = ("# PC strategy review\n\n"
              f"{len(reviews)} peer reviews (seed {ctx.seed}); vote weight {vw:.0%} vs metrics {1 - vw:.0%} ({regime}).\n\n"
              "| Rank | Method | Cat | Vote | Metric | Composite |\n|---|---|---|---|---|---|\n"
              + "".join(f"| {r['rank']} | {r['method']} | {r['category']} | {r['vote']} | {r['metric']:.3f} | {r['composite']:.3f} |\n" for r in table)
              + f"\n**Top five (revise):** {', '.join(proposals[i]['method'] for i in top5)}\n"
              + (f"\nDiversity swaps: {swaps}\n" if swaps else "")
              + "\n## Dissent reports\n" + "".join(f"- **{d['method']}** — bottom-flagged by {d['bottom_flags']} agents\n" for d in dissent)
              + "\n## Revisions\n" + "".join(f"- **{proposals[i]['method']}**: {revised[i]['revision_note']}\n" for i in top5))
        self._cro = cro
        return self.emit(out, md, name="strategy_review")
