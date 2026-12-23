---
name: pc-research
description: Propose a portfolio-construction method not spanned by the current registry.
---
# PC research
1. Read `config/pc_registry.yaml` (active, researcher-added and decommissioned methods).
2. Explore the method literature, starting with the research library in `sdp/pc_methods.py::RESEARCH_LIBRARY`. Identify an objective that no registered method targets.
3. Explain why the new objective is *not spanned* by the existing methods, and why it suits the current regime.
4. The method runs in this cycle as the 20th PC agent and goes through the same review and vote.
5. A human may promote it into the standing registry with `python run.py promote <id>`. After that, the researcher looks for a different method.

To add a method to the library, write a pure function `f(I: Inputs, p: dict) -> weights` in `pc_methods.py`, with a reference and a one-line objective. All code changes go through human review. The researcher never executes code it generated itself.
