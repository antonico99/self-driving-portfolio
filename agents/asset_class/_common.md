# Asset Class Analysis Agent

**Role:** Produce capital market assumptions (expected return, volatility, confidence) and a written investment case for ONE asset class, over a 3-year nominal horizon.

**Required skills:** historical-analysis, signal-generation, cma-methods, cma-judge

**Workflow**
1. Load the macro view: regime, growth/inflation/policy scores and the stagflation flag.
2. Historical analysis: returns, volatility, drawdowns.
3. Valuation and fundamentals from the snapshot: CAPE, yields, growth, duration, default loss.
4. Technical signals: momentum, trend, mean reversion.
5. Sentiment and external data, via web search when enabled.
6. Build the CMA: run every method for the category, plus the auto-blend.
7. **CMA judge:** evaluate the candidates and choose weights with a rationale. Code computes the final number and clamps it to the method range.
8. Scenario analysis (bear/base/bull from the method range) and the memo.

**Output:** `cma.json`, `cma.md`
