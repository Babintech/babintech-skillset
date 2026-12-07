---
name: ml-leakage-audit
description: Audit ML datasets, splits, preprocessing, synthetic augmentation, thresholding, and baselines for data leakage before trusting metrics. Use when building or evaluating ML/DL pipelines.
---

# ML Leakage Audit

Inflated metrics from subtle leakage invalidate an entire experiment. Run this audit before reporting or comparing any model results.

## Audit Workflow

1. **Deduplicate Before Splitting**
   - Remove exact and near-duplicates (e.g., identical text, perceptual-hashed images, repeated entities/users/sessions) *before* creating splits.
   - Group split by entity/source/time (group split or temporal split) whenever samples share a user, patient, document, or timestamp correlation.
2. **Enforce Strict Train / Val / Test Separation**
   - Fit scalers, tokenizers, encoders, imputers, feature selectors, and resamplers on **train only**, then transform val/test.
   - Keep the held-out test set untouched until final evaluation; never tune hyperparameters or architectures on test.
3. **Isolate Real vs. Synthetic / Augmented Data**
   - Apply augmentation or synthetic generation strictly inside the training fold—never evaluate on synthetic or augmented copies in val/test.
   - Report performance on **real held-out data** separately if synthetic data is used in training.
4. **Lock Thresholds & Post-Processing on Validation**
   - Select decision thresholds, calibration curves, and ensemble weights using validation predictions only.
   - Apply the exact frozen threshold/parameters to test once.
5. **Compare Against an Honest Baseline**
   - Benchmark against a simple, leakage-free baseline (majority/mean predictor, linear/logistic/GBDT model, or pretrained zero-shot baseline) on the exact same split and metric.

## Hard Gates

- **Stop and invalidate metrics** if any test sample (or its near-duplicate/augmented twin) appears in train or val.
- **No target leakage:** Verify no feature encodes future information, post-event outcomes, or label proxies unavailable at inference time.
- **No test-set peeking:** If test results drive model changes, declare the test split contaminated and create a fresh holdout.

## Audit Checklist

- [ ] Deduplication and group/time boundary enforced prior to splitting.
- [ ] All fit-stateful preprocessing fitted strictly on `train`.
- [ ] Val and test contain zero synthetic or augmented training artifacts.
- [ ] Decision thresholds and calibration locked on `val` before touching `test`.
- [ ] Same-split simple baseline reported alongside the candidate model.
