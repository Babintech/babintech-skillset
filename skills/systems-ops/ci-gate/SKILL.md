---
name: ci-gate
description: Design and audit CI pipelines with fast lint, formatting, unit tests, and secret/artifact hygiene checks that fail loudly without hiding broken checks. Use when authoring or updating CI workflows.
---

# CI Quality Gates

CI exists to catch broken code, drift, and hygiene failures early and loudly. A green checkmark that hides real failures is worse than no CI.

## Workflow

1. **Order Fast Checks First**
   - Run quick static checks early: syntax checks (`bash -n`), linters (`ruff`, `eslint`, `shellcheck`, `dotnet format --verify-no-changes`), formatting, and type checks.
   - Follow with deterministic unit/integration tests and repository validation scripts.
2. **Enforce Secret & Artifact Hygiene**
   - Check for accidentally committed secrets, `.env` files, private keys, or unwanted build/temp artifacts where appropriate.
   - Keep workflow permissions minimal (`permissions: contents: read` unless write access is explicitly required).
3. **Keep Pipelines Reproducible & Pinned**
   - Pin runtime versions and GitHub Action versions (major tag or commit SHA for sensitive workflows).
   - Use lockfile-based installs (`npm ci`, `uv sync --frozen`, `pip install -r` with pinned versions, `dotnet restore --locked-mode`) and enable dependency caching cleanly.
4. **Fail Loudly & Run Locally Identically**
   - Mirror the exact commands contributors run locally so CI failures are trivially reproducible on a developer machine.
   - Keep failure logs concise and actionable.

## Hard Gates

- **No silent failure masking:** Never use `continue-on-error: true`, `|| true`, or disabled/skipped assertions to make a broken check appear green.
- **No unpinned wildcards or unguarded `pull_request_target`:** Never run untrusted PR code under `pull_request_target` with elevated secrets/write permissions.
- **No broken main:** Require CI checks to pass on PRs targeting `main`.

## Checklist

- [ ] Triggers cover `push` and `pull_request` on `main` (and relevant branches).
- [ ] Fast lint/format/syntax checks + unit tests run with lockfile/pinned runtimes.
- [ ] Minimal `permissions` set on workflow/jobs.
- [ ] Zero `continue-on-error: true` or `|| true` hiding real check failures.
- [ ] Every CI command verified locally before opening the PR.
