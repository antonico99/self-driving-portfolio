#!/usr/bin/env python3
"""Self-Driving Portfolio — command line.

  python run.py run                         # full 44-agent pipeline, offline (no API key needed)
  python run.py run --provider anthropic    # LLM-as-judge steps via Claude (ANTHROPIC_API_KEY)
  python run.py run --as-of 2019-12-31      # point-in-time run on data up to a date
  python run.py backfill 2014-12 2016-12 2018-12 2020-12 2022-12
  python run.py meta                        # meta agent: score past runs, propose/apply improvements
  python run.py approve <change-id>         # human approval of a material meta-agent change
  python run.py promote max_entropy         # add a researcher-proposed method to the PC registry
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from sdp import workflow  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--provider", choices=["offline", "anthropic", "openai", "ollama"])
    r.add_argument("--source", default="auto", choices=["auto", "synthetic", "csv", "yfinance"])
    r.add_argument("--as-of")
    r.add_argument("--macro", type=Path, help="alternative macro snapshot yaml")
    r.add_argument("--fetch-fred", action="store_true", help="refresh macro indicators from FRED first")
    r.add_argument("--run-id")
    r.add_argument("--seed", type=int)
    r.add_argument("--workers", type=int, default=8)
    b = sub.add_parser("backfill")
    b.add_argument("dates", nargs="+")
    b.add_argument("--source", default="auto")
    m = sub.add_parser("meta")
    m.add_argument("--source", default="auto")
    m.add_argument("--provider", choices=["offline", "anthropic", "openai", "ollama"])
    a = sub.add_parser("approve")
    a.add_argument("change_id")
    p = sub.add_parser("promote")
    p.add_argument("method_id")
    a = ap.parse_args()

    if a.cmd == "run":
        macro_path = a.macro
        if a.fetch_fred:
            import yaml
            from sdp.data import fetch_fred_snapshot
            snap = yaml.safe_load((ROOT / "config" / "macro_snapshot.yaml").read_text(encoding="utf-8"))
            snap["indicators"].update(fetch_fred_snapshot())
            macro_path = ROOT / "config" / "macro_snapshot.fred.yaml"
            macro_path.write_text(yaml.safe_dump(snap, sort_keys=False))
        ctx = workflow.make_context(a.run_id, a.source, a.as_of, macro_path, a.seed, a.provider)
        workflow.run_pipeline(ctx, a.workers)
    elif a.cmd == "backfill":
        for d in a.dates:
            ctx = workflow.make_context(f"asof-{d}", a.source, d)
            workflow.run_pipeline(ctx)
    elif a.cmd == "meta":
        from sdp.agents.meta import MetaAgent
        MetaAgent.cycle(source=a.source, provider=a.provider)
    elif a.cmd == "approve":
        from sdp.agents.meta import approve
        approve(a.change_id)
    elif a.cmd == "promote":
        from sdp.agents.meta import promote_method
        promote_method(a.method_id)


if __name__ == "__main__":
    main()
