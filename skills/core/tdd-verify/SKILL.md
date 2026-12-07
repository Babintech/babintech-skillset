---
name: tdd-verify
description: Write or update tests alongside code changes and verify every claim with observed command output. Use for any bug fix, feature implementation, or refactor.
---

# TDD & Verification

Operationalizes the **Verify** gate in Babintech's `AI_USAGE.md` and `DEFINITION_OF_DONE.md`. Code is not done until real checks run after the final edit and pass.

## Workflow

1. **Define Observable Behavior First**
   - Identify the smallest unit, integration, or CLI test that proves the requested behavior.
   - For bug fixes, write a failing test reproducing the defect before patching.
2. **Implement Minimal Passing Code**
   - Write the cleanest implementation that makes the test pass without breaking existing contracts.
   - Cover meaningful edge cases (empty input, boundary values, invalid input, error paths)—not trivial getters.
3. **Run Real Verification After Final Edit**
   - Run the project's relevant test suite, typechecker, linter, and/or build command (e.g., `pytest`, `dotnet test`, `npm test`, `go test`, `bash -n`, `shellcheck`).
   - Inspect both the exit code and full summary output.
4. **Report Evidence Honestly**
   - Cite exact commands run and observed pass/fail/skip counts.
   - If a suite cannot run locally (missing service, GPU, credentials), state exactly what ran and what remains unverified.

## Hard Gates

- **No claim without observed output:** Never say "tests pass", "build succeeds", or "verified" based on code inspection alone or a run from before your last edit.
- **No weakening checks to go green:** Never delete assertions, add `@skip`/`continue-on-error`, widen exception catches, or mock away the unit under test just to pass CI.
- **No flaky or order-dependent tests:** Tests must be deterministic, isolated (temp dirs/fixtures), and free of live network calls unless explicitly marked as integration tests.

## Verification Checklist

- [ ] New or updated tests cover happy path and critical failure/edge cases.
- [ ] Exact test/lint/build commands executed after the final edit.
- [ ] Exit code `0` observed and reported with real output counts.
- [ ] Any unrun or environment-blocked checks explicitly disclosed.
