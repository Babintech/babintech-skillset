---
name: experiment-log
description: Record ML and engineering experiments with explicit hypotheses, dataset/split hashes, random seeds, metrics, and preserved negative results. Use for Experiment and Project level runs.
---

# Experiment Logging

Aligned with Babintech's `PROJECT_LEVELS.md` (**Experiment**): every run must be reproducible, comparable, and honest—including failed or negative results.

## Workflow

1. **State Hypothesis & Primary Metric Upfront**
   - Define what you are changing, what you expect to improve, and the single primary decision metric *before* running.
   - Record secondary guardrails (latency, memory, false-positive rate, cost) if relevant.
2. **Capture Reproducibility Fingerprint**
   - Log exact git commit SHA (and dirty status if any), runtime/package versions, hardware (CPU/GPU), and random seed(s).
   - Record dataset version plus a deterministic hash of the dataset manifest or train/val/test split IDs.
3. **Log Configuration & Outcomes**
   - Save the exact CLI command or config file alongside metrics on `val` (and `test` only when locked).
   - Compare delta directly against the baseline run using the same split and evaluation script.
4. **Preserve Negative & Inconclusive Results**
   - Never delete or hide runs that underperformed, diverged, or showed no gain.
   - Write a 2-4 line takeaway explaining *why* the hypothesis failed or what remains unknown so teammates do not repeat dead ends.

## Minimum Log Entry Template

```markdown
### Run <id> — <YYYY-MM-DD>
- **Hypothesis:** <one-line change and expected effect>
- **Baseline:** <run-id and primary metric>
- **Code / Env:** `<git-sha>` · `<python/framework versions>` · `<hardware>`
- **Data / Split Hash:** `<dataset-ver>` · `<sha256-of-split-ids>` · `seed=<N>`
- **Command / Config:** `<exact reproducible command>`
- **Results:** `val_<metric>=...` (delta vs baseline: `...`), guardrails: `...`
- **Conclusion:** <keep / discard / iterate + 1-2 line error analysis>
```

## Hard Gates

- **No orphan numbers:** A metric without a dataset/split identifier, commit/config reference, and baseline comparison is not publishable.
- **No survivorship bias:** Failed runs stay in the experiment log marked `discarded` with their metrics intact.

## Checklist

- [ ] Hypothesis and primary metric written before inspecting results.
- [ ] Git SHA, config/command, seed, and dataset/split hash recorded.
- [ ] Baseline comparison uses identical split and evaluation code.
- [ ] Negative/neutral outcomes preserved with concise error analysis.
