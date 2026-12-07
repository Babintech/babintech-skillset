---
name: docs-honesty
description: Write and audit READMEs, setup guides, and result reports with reproducible commands, honest metrics, and explicit limitations. Use when creating or updating documentation.
---

# Honest Documentation

Documentation at Babintech must match the code as it actually works today—not aspirational features or unverified numbers.

## Workflow

1. **Verify Every Command & Path**
   - Cross-check all CLI flags, file paths, environment variables, and install commands against the current repository.
   - Run setup/usage commands where feasible, or clearly mark prerequisites (OS, runtime version, credentials, hardware).
2. **Report Honest Metrics**
   - State dataset/benchmark, split, sample size, hardware/runtime context, and evaluation command next to any claimed metric.
   - Never cherry-pick best runs without reporting variance, baseline, or failure modes.
3. **State Known Limitations Explicitly**
   - Include a concise **Limitations** or **Scope** section covering what is not supported, known edge cases, and current maturity level (`Foundation`, `Experiment`, `Project`, `Product`).
4. **Keep Structure Scannable**
   - Lead with what the repo/component does, how to install/run it, and how to verify it.
   - Prefer concise tables and copy-pasteable commands over marketing prose.

## Hard Gates

- **Zero placeholder claims:** Never leave `TODO`, `TBD`, fake badges, fabricated benchmarks, or unimplemented flags presented as working features.
- **No stale instructions:** When changing CLI options, config keys, or directory layout, update the docs in the same branch/PR.
- **No leaked internals:** Never paste real secrets, internal tokens, personal paths (`/home/<user>/...` unless clearly an example), or raw private data into docs.

## Documentation Checklist

- [ ] Every documented path, flag, and command exists in the repository.
- [ ] Prerequisites and reproducible local setup steps are accurate.
- [ ] Any numbers/metrics include context, baseline, and reproduction path.
- [ ] Known limitations and non-goals are documented plainly.
- [ ] No placeholder text, fake results, or sensitive values remain.
