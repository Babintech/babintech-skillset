---
name: pr-review
description: Perform a diff-scoped code review against Babintech Definition of Done, AI code explainability, correctness, and secret/PII hygiene. Use before opening or merging a PR.
---

# Pull Request Review

Reviews must be diff-scoped, evidence-based, and constructive: critique assumptions, code, and evidence—never people.

## Workflow

1. **Inspect Scope First**
   - Read the full diff (`git diff main...HEAD` or PR diff) and PR description.
   - Check that changes match the stated objective and repository project level (`Foundation`, `Experiment`, `Project`, `Product`).
2. **Correctness & Edge Cases**
   - Trace control flow, error handling, boundary inputs, concurrency/state mutations, and resource cleanup.
   - Flag hidden behavioral changes, breaking contracts, or silent fallbacks.
3. **Verification & AI Explainability (`AI_USAGE.md`)**
   - Confirm tests match the diff and were actually executed (not just claimed).
   - Check for AI-generated red flags: unused abstractions, hallucinated flags/APIs, copy-pasted boilerplate, or code the author cannot explain.
4. **Secret, PII & Artifact Hygiene**
   - Scan diff for API keys, tokens, passwords, private keys, personal emails/paths, `.env` files, large binaries, or build artifacts.
5. **Report Findings by Severity**
   - Group feedback into **Blockers** (correctness, security, data loss, missing verification), **Suggestions** (clarity, maintainability), and **Questions** (intent/trade-offs).
   - Cite exact file paths and line numbers for every finding.

## Hard Gates

- **Block merge on:** leaked secrets/PII, unverified claims of passing checks, broken public contracts without migration/docs, or obvious logic/data-loss bugs.
- **Stay diff-scoped:** Do not demand unrelated refactors outside the PR's scope; log them as follow-ups.
- **Be specific:** Every blocker must explain *why* it fails and suggest a concrete fix.

## Review Checklist

- [ ] Problem, scope, and changes are clear and appropriately sized.
- [ ] Logic, error paths, and edge cases checked in the actual diff.
- [ ] Tests/verification evidence reviewed and proportionate to project level.
- [ ] Docs/README updated if setup, CLI flags, or contracts changed.
- [ ] Zero secrets, PII, or stray build/debug artifacts in the diff.
