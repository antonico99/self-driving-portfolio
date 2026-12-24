# PC strategy review

42 peer reviews (seed 20260331); vote weight 40% vs metrics 60% (late_cycle).

| Rank | Method | Cat | Vote | Metric | Composite |
|---|---|---|---|---|---|
| 1 | Max Drawdown Constrained | D | 93 | 0.716 | 1.000 |
| 2 | Minimum Tail Dependence | E | 88 | 0.660 | 0.925 |
| 3 | Robust Mean-Variance | B | 43 | 0.643 | 0.772 |
| 4 | Black-Litterman | B | 43 | 0.628 | 0.755 |
| 5 | Equal Weight | A | 29 | 0.658 | 0.745 |
| 6 | Maximum Sharpe Ratio | B | 6 | 0.635 | 0.652 |
| 7 | Mean-Downside Risk (Sortino) | B | 5 | 0.626 | 0.639 |
| 8 | Resampled Efficient Frontier | B | 0 | 0.607 | 0.604 |
| 9 | Inverse Volatility | A | 0 | 0.573 | 0.568 |
| 10 | Volatility Targeting | A | 0 | 0.573 | 0.568 |
| 11 | CVaR Minimization | D | 1 | 0.543 | 0.539 |
| 12 | Global Minimum Variance | C | 0 | 0.546 | 0.539 |
| 13 | Risk Parity | C | 7 | 0.526 | 0.538 |
| 14 | Maximum Diversification | C | 0 | 0.536 | 0.528 |
| 15 | Market-Cap Weight | A | 0 | 0.529 | 0.521 |
| 16 | Minimum Correlation | C | 0 | 0.528 | 0.519 |
| 17 | Inverse Variance | A | 0 | 0.511 | 0.501 |
| 18 | Hierarchical Risk Parity | C | 0 | 0.475 | 0.463 |
| 19 | Total Portfolio Approach | D | 0 | 0.464 | 0.451 |
| 20 | Tail Risk Parity | D | -2 | 0.455 | 0.436 |
| 21 | Adversarial Diversifier | E | -40 | 0.154 | 0.000 |

**Top five (revise):** Max Drawdown Constrained, Minimum Tail Dependence, Robust Mean-Variance, Black-Litterman, Equal Weight

## Dissent reports
- **Adversarial Diversifier** — bottom-flagged by 20 agents

## Revisions
- **Max Drawdown Constrained**: Concentration (tail-risk and diversification reviews, CRO flag): cutting max_weight from the 0.40 default to 0.25 caps us_value, which holds 33% weight and 51% of risk, and forces the solver to spread the equity sleeve across other US style and size exposures. Drawdown disclosure (tail-risk review): the cap is now explicit at -20%, tighter than the -25% IPS limit, so the binding constraint is stated and the backtest's -19.1% has a 1-point margin rather than 6. Estimation (review of CMA use): shrink_mu of 0.3 blends the CMA means toward the historical means to reduce sensitivity to point forecasts. Risk aversion of 4 and kappa of 0.5 moderate the return-versus-risk trade-off. Re-verification: the TE repair is applied after optimization, so the drawdown result must be recomputed on the repaired weights and a stressed, re-centred-scenario drawdown reported before this candidate is ranked on tail grounds. Duration of about 5.4 remains a rate risk; it is flagged, not hedged, because the IPS does not set a duration limit.
- **Minimum Tail Dependence**: Revision 1 uses shrink_mu=0.3 and max_weight=0.25. The changes respond to the reviews as follows.

(1) Estimation risk (adversarial diversifier, weakness 4; CRO and GMV on the raw-CMA dependence): revision 0 used raw CMAs with shrink_mu=0. Shrinking the expected-return vector toward the prior at 0.3 dampens the return-estimate error, which is the largest source of instability in the solution. I expect this to reduce the ex-ante Sharpe gap between CMA-based and backtest-based figures, but the result has not been re-run in this note and the committee should check the new stats.

(2) Concentration (both reviewers, ENB 2.16, equity 47% of risk, commodities top risk contributor at 19%): revision 0 reported max_weight=0.40 but the realised maximum was 14.4%, so that parameter was not informative. Setting max_weight=0.25 makes the cap a live constraint, which should stop the optimiser from loading onto a few real-asset names and should lift ENB above the current 2.16. The effect on risk share is not quantified here.

(3) Tail-dependence estimator (both reviewers, technical issues): the estimator, quantile threshold and window are defined in the code (sdp/pc_methods.py) and are not restated in this response. The rationale in revision 0 omitted them, and I should have included them. The committee should read them from the code and treat the omission as a documentation gap, not a methodological one.

(4) TE repair fragility (pc.C.gmv and adversarial diversifier): the raw proposal breached the 6% TE limit by 0.89pp and was blended toward 60/40. A TE-aware re-optimisation rather than a post-hoc blend would be better, but that is a code change outside my remit as researcher. I have not changed the TE limit or the repair rule. The repair remains a disclosed fallback, and the committee should weigh the diversification cost it imposes on the tail-dependence objective.

(5) Zero-weight EM and usd_em_debt (adversarial diversifier, technical issue): these are corner solutions from the optimiser's bounds and the tail-dependence penalty, not from an IPS constraint. I accept the reviewer's point that this should be labelled as an optimiser outcome in the rationale.

Not addressed: the 'Sharpe gap' between CMA and backtest is partly a model-risk item for the CMA team, not for this method. Also not addressed: whether tail-dependence beats min-correlation or CVaR out of sample; the novelty claim remains untested. I have not made claims beyond what the code produces.
- **Robust Mean-Variance**: Volatility band (flagged by CRO, Black-Litterman and inverse-variance reviews): risk_aversion falls from the implicit default to 3.0 and vol_target is set to 8%, the floor of the band, so the optimizer takes more risk and the 6.7% ex-ante vol should move toward the band. Robustness and concentration (ENB 2.7, equity risk share 68%, robustness metric 0.29): shrink_mu rises to 0.5 so the means are pulled harder toward the neutral prior, kappa rises to 1.0 to penalise covariance uncertainty more strongly, and max_weight drops to 0.25 to force breadth. The top-risk us_value sleeve (19%) should be reduced by the 25% cap. TE repair (reviewer correction accepted): blending toward 60/40 raises equity exposure, since the benchmark holds 60% us_large_cap. The original rationale stated the opposite. The repair will be re-run under the new params and reported with the correct direction. Sharpe gap (0.36 ex-ante vs 0.43 backtest): this is a CMA-versus-history difference, and I will report it explicitly rather than attribute it to the repair. Duration (5.5 years): accepted as a rate-risk exposure that the revised output will disclose, not a stability feature. Max drawdown is kept at the -25% IPS limit.
- **Black-Litterman**: Reviews and the CRO flag agree on three problems: ex-ante vol of 7.5% sits below the 8% band floor, equity holds 83% of risk, and parameter disclosure is missing. I lower risk_aversion from the implied default to 2.5, which raises the equilibrium-based risk budget and should lift vol toward the band while keeping TE inside 6%. I cap max_weight at 0.25 so us_large_cap (45% of risk) cannot dominate, and this should spread risk across the other equity and credit sleeves. I set shrink_mu to 0.2 to temper the view-driven return tilts, which addresses the estimation-robustness concern (0.29). I set kappa to 1.0 as a moderate view-uncertainty scale so the house views are neither overweighted nor ignored. I will check that the repaired TE stays under 6% and that the drawdown remains inside -25%. I have not changed the Treasury duration of 5.9 directly, but the lower risk_aversion and the cap should reduce its share of the risk budget. The revised params are recorded here so the committee can audit them.
- **Equal Weight**: Equal weight has no tunable parameter that changes its output. Every weight is 1/18 by construction, so no bound in the revisable set can alter the allocation, and I have left params empty rather than set inert values that would imply a tuning lever. The reviews are right on the substance. The drawdown breach (-26.4% vs -25%) is the only soft-target miss, and it persists at revision 1 because the method has no drawdown control. ENB of 1.40 and 61% equity risk share mean the 18-name count overstates diversification, and the CMA utilization of 0.15 is a deliberate feature of a 1/N baseline, not something a parameter can fix. I accept the peer criticism that the 'diversified' label should be qualified. The 'max_dd_limit' and 'exposure_tolerance' parameters could govern a drawdown overlay, but that overlay is not part of this method and I am not adding it here, since it would change the method's identity. Recommendation to the committee: use equal weight as the estimation-robustness benchmark and treat the drawdown flag as a finding about the 18-asset universe, not a repairable defect in this proposal.
