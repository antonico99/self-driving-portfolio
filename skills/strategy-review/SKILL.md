---
name: strategy-review
description: Peer review and modified-Borda voting among PC agents.
scripts: sdp/agents/review.py
---
# Strategy review protocol

**1. CRO report.** The CRO writes a risk report for every candidate. The CRO is neutral and does not vote.

**2. Peer reviews.** Each agent reviews two peers:
- one from its own family (intra-category), to catch technical errors within a shared framework;
- one from a different family (inter-category), to challenge foundational assumptions.

Assignments are randomized with a recorded seed: 42 reviews for 21 candidates. The cost is linear because each agent reviews only two peers. All reviews are released at once.

**3. Review format.** Return JSON `{score 1–10, strengths, weaknesses, technical_issues, summary}`. Review from your family's priors:
- A: estimation robustness
- B: return efficiency
- C: diversification
- D: tail and drawdown
- E: novelty

**4. Vote.** Return JSON `{top5: [best … 5th], bottom: id}`.
- Top-five places score 5, 4, 3, 2, 1 points; the bottom flag scores −2.
- You may not vote for yourself. Weigh peer reviews, CRO flags and metrics.

**5. Composite score.** Composite = w_vote(regime) × norm(votes) + (1 − w_vote) × norm(metric score). The metric weights are backtest Sharpe 25%, IPS compliance 15%, diversification 15%, regime fit 20%, estimation robustness 15% and CMA utilization 10%.

**6. Diversity constraint.** At least 3 of the 5 families must appear in the top five.

**7. Revision.** The top five revise their proposals in response to the reviews and the CRO report.

**8. Dissent reports.** A dissent report is filed for any method bottom-flagged by a large minority of agents.
