"""Anatomy of an agent (paper, Appendix A.1).

An agent = description (markdown job description read at runtime)
         + scripts (Python computation)
         + skills (shared knowledge modules: SKILL.md + code)
         + output contract (JSON schema + markdown report).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import jsonschema
import numpy as np

from .llm import LLMClient, resolve_model

ROOT = Path(__file__).resolve().parent.parent


def to_jsonable(o: Any):
    if isinstance(o, dict):
        return {str(k): to_jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [to_jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return to_jsonable(o.tolist())
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, float) and (np.isnan(o) or np.isinf(o)):
        return None
    return o


@dataclass
class RunContext:
    run_dir: Path
    ips: dict
    universe: dict
    params: dict
    models: dict
    data: Any            # sdp.data.MarketData
    macro_inputs: dict
    seed: int

    @property
    def assets(self) -> list[str]:
        return list(self.universe["assets"].keys())


class Agent:
    """Base class. Subclasses set `agent_id`, `description_file`, `skills`, `contract`."""

    agent_id: str = "agent"
    description_file: str = ""
    skills: tuple[str, ...] = ()
    contract: str | None = None          # file name in contracts/

    def __init__(self, ctx: RunContext, agent_id: str | None = None):
        self.ctx = ctx
        if agent_id:
            self.agent_id = agent_id
        self.out_dir = ctx.run_dir / "agents" / self.agent_id
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.llm = LLMClient(resolve_model(ctx.models, self.agent_id),
                             log_path=str(ctx.run_dir / "llm_calls.jsonl"))

    # ----------------------------------------------------------- runtime docs
    def description(self) -> str:
        p = ROOT / "agents" / self.description_file
        return p.read_text(encoding="utf-8") if p.exists() else ""

    def skill_text(self) -> str:
        parts = []
        for s in self.skills:
            p = ROOT / "skills" / s / "SKILL.md"
            if p.exists():
                parts.append(f"## Skill: {s}\n" + p.read_text(encoding="utf-8"))
        return "\n\n".join(parts)

    def system_prompt(self) -> str:
        ips = json.dumps(self.ctx.ips, indent=1, default=str)
        return (f"You are agent `{self.agent_id}` in an agentic strategic asset allocation pipeline.\n"
                f"All numbers you see were computed by code; do not do arithmetic yourself beyond comparison.\n"
                f"You must operate within the Investment Policy Statement below.\n\n"
                f"# Your job description\n{self.description()}\n\n# Skills\n{self.skill_text()}\n\n"
                f"# Investment Policy Statement\n{ips}")

    # --------------------------------------------------------- output contract
    def emit(self, payload: dict, report_md: str | None = None, name: str = "output") -> dict:
        payload = to_jsonable(payload)
        if self.contract:
            schema = json.loads((ROOT / "contracts" / self.contract).read_text(encoding="utf-8"))
            jsonschema.validate(payload, schema)
        (self.out_dir / f"{name}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        if report_md is not None:
            (self.out_dir / f"{name}.md").write_text(report_md, encoding="utf-8")
        return payload
