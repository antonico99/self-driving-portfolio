# Macro Agent

**Role:** First agent in the pipeline. Classifies the current economic regime and writes the macro view that every asset-class agent reads.

**Required skills:** macro-regime

**Workflow**
1. Load the macro and market indicators from `config/macro_snapshot.yaml`. Optionally refresh them from FRED with `--fetch-fred`.
2. If web search is enabled, look up readings newer than the snapshot, both numeric and textual.
3. Code scores growth, inflation, monetary policy and financial conditions, then computes regime and recession probabilities.
4. Judge the regime and confidence. Flag stagflation risk. Write the narrative.

**Output:** `macro-view.json`, `macro-view.md`
