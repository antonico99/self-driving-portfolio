"""End-to-end and governance tests.  Run:  python -m pytest -q"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from sdp import workflow  # noqa: E402
from sdp.agents import meta  # noqa: E402
from sdp.agents.macro import with_units  # noqa: E402
from sdp.agents.review import assign_reviewers  # noqa: E402
from sdp import llm  # noqa: E402
from sdp.llm import LLMClient, LLMError, ModelSpec  # noqa: E402


@pytest.fixture(scope="module")
def offline_run(tmp_path_factory):
    ctx = workflow.make_context("t-offline", "synthetic", runs_dir=tmp_path_factory.mktemp("runs"))
    return ctx, workflow.run_pipeline(ctx)


def test_agent_count_and_outputs(offline_run):
    ctx, s = offline_run
    man = json.loads((ctx.run_dir / "manifest.json").read_text(encoding="utf-8"))
    assert man["n_agents"] == 44
    assert len(list((ctx.run_dir / "agents").glob("ac.*/cma.json"))) == 18
    assert len(list((ctx.run_dir / "agents").glob("pc.*/proposal_r0.json"))) == 21
    assert (ctx.run_dir / "BOARD_MEMO.md").exists()


def test_cma_within_method_range(offline_run):
    for c in offline_run[1]["cmas"].values():
        est = [m["estimate"] for m in c["method_estimates"].values()]
        assert min(est) - 1e-12 <= c["expected_return"] <= max(est) + 1e-12


def test_review_protocol(offline_run):
    r = offline_run[1]["review"]
    assert r["n_reviews"] == 42
    kinds = Counter((x["target"], x["kind"]) for x in r["reviews"])
    assert all(v == 1 for v in kinds.values())              # each target: 1 intra + 1 inter
    for v in r["votes"]:
        assert v["voter"] not in v["top5"] and v["voter"] != v["bottom"]
        assert len(set(v["top5"])) == 5
    cats = {x["agent"]: x["category"] for x in r["ranking"]}
    assert len({cats[i] for i in r["top5"]}) >= 3              # diversity constraint
    total = sum(x["vote"] for x in r["ranking"])
    assert total == 21 * (15 - 2)                              # Borda points conserved


def test_final_allocation_respects_hard_ips(offline_run):
    ctx, s = offline_run
    c = s["cio"]
    w = np.array(list(c["weights"].values()))
    assert abs(w.sum() - 1) < 1e-6 and (w >= -1e-9).all()
    assert w.max() <= ctx.ips["max_weight_per_asset"] + 1e-6
    assert c["tracking_error"] <= ctx.ips["tracking_error_limit"] + 1e-6
    for k, v in c["ips_check"]["soft"].items():
        if not v["ok"]:
            assert any(d["target"] == k for d in c["deviations_for_committee"])


def test_reviewer_assignment_is_seeded():
    ids = [f"a{i}" for i in range(21)]
    cats = {a: "ABCDE"[i % 5] for i, a in enumerate(ids)}
    assert assign_reviewers(ids, cats, 1) == assign_reviewers(ids, cats, 1)


def test_bad_llm_output_falls_back(tmp_path, monkeypatch):
    """A provider that returns garbage / invalid choices must never break governance."""
    calls = {"n": 0}

    def fake(self, system, prompt):
        calls["n"] += 1
        if "cma-judge" in prompt:          # out-of-range weights -> clamped by code
            return '{"choice":"single","weights":{"survey": 5, "made_up_method": 3},"rationale":"x"}'
        if "Select one candidate" in prompt:
            return '{"selected":"does_not_exist"}'   # invalid -> rule-based CIO
        return "I refuse to output JSON."
    monkeypatch.setattr(LLMClient, "_complete", fake)
    ctx = workflow.make_context("t-llm", "synthetic", provider="anthropic", runs_dir=tmp_path)
    s = workflow.run_pipeline(ctx)
    assert calls["n"] > 60
    assert s["cio"]["ips_check"]["hard_ok"]
    log = [json.loads(l) for l in (ctx.run_dir / "llm_calls.jsonl").read_text(encoding="utf-8").splitlines()]
    assert any(r["source"] == "fallback" for r in log)
    assert any(r["source"] == "anthropic" for r in log)    # the judge weights were accepted (then clamped)


def test_meta_agent_cannot_touch_ips():
    with pytest.raises(AssertionError):
        meta.MetaAgent._propose(object.__new__(meta.MetaAgent), "config/ips.yaml", "text_append",
                                {"append": "x"}, {}, "", True)


def test_param_edit_preserves_comments():
    txt = "cma:\n  # note\n  method_confidence_multiplier:\n    survey: 1.0\n"
    out = meta._apply(txt, "param", {"path": ["cma", "method_confidence_multiplier", "survey"], "old": 1.0, "new": 0.9})
    assert "# note" in out and "survey: 0.9" in out


class FakeResponse:
    def __init__(self, status, body, headers=None):
        self.status_code, self._body, self.headers = status, body, headers or {}
        self.text = json.dumps(body)

    def json(self):
        return self._body


def anthropic_client(monkeypatch, responses):
    sent = []

    def post(url, **kw):
        sent.append(kw["json"])
        return responses.pop(0)
    monkeypatch.setenv("TEST_KEY", "x")
    monkeypatch.setattr(llm.requests, "post", post)
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    return LLMClient(ModelSpec(provider="anthropic", base_url="http://x", api_key_env="TEST_KEY")), sent


OK = {"stop_reason": "end_turn", "content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": "hi"}]}


def test_no_sampling_parameters_by_default(monkeypatch):
    """Current Claude models answer HTTP 400 if temperature or top_p is sent."""
    client, sent = anthropic_client(monkeypatch, [FakeResponse(200, OK)])
    assert client._complete("s", "p") == "hi"
    assert not {"temperature", "top_p"} & sent[0].keys()


def test_rate_limit_is_retried(monkeypatch):
    client, sent = anthropic_client(monkeypatch, [FakeResponse(429, {}, {"retry-after": "1"}), FakeResponse(200, OK)])
    assert client._complete("s", "p") == "hi" and len(sent) == 2


def test_rejected_request_is_not_retried_and_keeps_the_message(monkeypatch):
    client, sent = anthropic_client(monkeypatch, [FakeResponse(400, {"error": "temperature not supported"})])
    with pytest.raises(LLMError, match="temperature not supported"):
        client._complete("s", "p")
    assert len(sent) == 1


def test_failed_model_calls_are_reported(tmp_path, monkeypatch, capsys):
    def fail(self, system, prompt):
        raise LLMError("HTTP 400: nope")
    monkeypatch.setattr(LLMClient, "_complete", fail)
    ctx = workflow.make_context("t-fail", "synthetic", provider="anthropic", runs_dir=tmp_path)
    workflow.run_pipeline(ctx)
    assert "WARNING" in capsys.readouterr().out
    memo = (ctx.run_dir / "BOARD_MEMO.md").read_text(encoding="utf-8")
    assert "Synthetic market data" in memo and "without a language model" in memo
    assert json.loads((ctx.run_dir / "manifest.json").read_text(encoding="utf-8"))["llm_calls"]["by_source"]["fallback"] > 60


def test_parallel_agents_do_not_corrupt_the_log(tmp_path):
    """Each agent has its own client but all write to one file. On Windows, lines were once mixed up."""
    log = tmp_path / "log.jsonl"

    def write(i):
        client = LLMClient(ModelSpec(), log_path=str(log))
        for _ in range(20):
            client._log(f"agent-{i}", "s", "x" * 15000, "raw", {}, "offline", None, 0.0)
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(write, range(8)))
    lines = log.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 160 and all(json.loads(line)["source"] == "offline" for line in lines)


def test_macro_indicators_carry_their_units():
    """Claude once read hy_spread 0.032 as 32bp; it is 320bp."""
    shown = with_units(yaml.safe_load((ROOT / "config" / "macro_snapshot.yaml").read_text(encoding="utf-8"))["indicators"])
    assert "= 320bp" in shown["hy_spread"] and shown["hy_spread_6m_change"] == "+30bp"
    assert "= 40bp" in shown["yield_curve_10y2y"] and shown["policy_rate"] == "3.75%"


def test_cio_is_told_how_candidates_rank(offline_run):
    ctx, s = offline_run
    ens = {k: v for k, v in s["cio"]["ensembles"].items() if v["eligible"]}
    first = [k for k, v in ens.items() if v["rank_among_eligible"]["shallowest_drawdown"].startswith("1 of")]
    assert first and ens[first[0]]["max_drawdown"] == max(v["max_drawdown"] for v in ens.values())


def test_every_candidate_portfolio_is_different(offline_run):
    """Two identical methods would count one opinion twice in the vote."""
    ctx, _ = offline_run
    files = sorted((ctx.run_dir / "agents").glob("pc.*/proposal_r0.json"))
    weights = {f.parent.name: json.loads(f.read_text(encoding="utf-8"))["weights"] for f in files}
    names = list(weights)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert max(abs(weights[a][k] - weights[b][k]) for k in weights[a]) > 1e-3, (a, b)


def test_small_steps_add_up_to_a_material_change(tmp_path, monkeypatch):
    monkeypatch.setattr(meta, "META_DIR", tmp_path)

    def log(status, old, new):
        rec = {"kind": "param", "status": status, "spec": {"path": ["cma", "method_confidence_multiplier", "survey"], "old": old, "new": new}}
        with open(tmp_path / "changelog.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")

    assert meta.approved_value("survey", 1.0) == 1.0
    log("applied", 1.0, 1.08)
    log("applied", 1.08, 1.09)
    log("pending_approval", 1.09, 1.2)
    assert meta.approved_value("survey", 1.09) == 1.0  # so 1.17 is a 17% change, not 7%
    log("approved", 1.09, 1.2)
    assert meta.approved_value("survey", 1.2) == 1.2
    assert meta.approved_value("carry_model", 0.9) == 0.9
