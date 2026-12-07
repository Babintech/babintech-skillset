---
name: debug-root-cause
description: Systematically reproduce failures, isolate the true root cause before patching, and lock the fix with a regression test. Use when debugging bugs, test failures, or runtime errors.
---

# Root-Cause Debugging

Never patch symptoms blindly. Isolate why the failure happens before changing production code.

## Workflow

1. **Reproduce Deterministically**
   - Capture the exact command, input, environment, stack trace, and exit code.
   - Shrink the reproduction to the smallest failing test case or command.
2. **Gather Evidence Before Editing**
   - Read the failing code path, recent `git diff`/`git log`, config, and logs.
   - Check assumptions explicitly: data shapes, encodings, nullability, timezones, file paths, versions, concurrency, or environment variables.
3. **Form and Test Hypotheses**
   - State one falsifiable hypothesis at a time (e.g., "parser strips trailing slash before route match").
   - Verify with targeted instrumentation, debugger, or a minimal probe—avoid shotgun edits.
4. **Fix the Root Cause**
   - Apply the minimal fix at the source of the defect, not a downstream workaround.
   - If fixing a shared invariant, audit nearby call sites for the same bug class.
5. **Lock with a Regression Test**
   - Add an automated test that fails before the fix and passes after it.
   - Re-run the full relevant test suite and remove any temporary debug prints/files.

## Hard Gates

- **No blind retries:** Do not apply 3+ speculative patches in a row without new diagnostic evidence. Stop and re-examine your mental model.
- **No silent suppression:** Never hide a failure with broad `try/except`, default fallbacks, or swallowed exit codes unless the recovery behavior is explicit and tested.
- **No unverified fixes:** Re-run the exact original failing command after the fix to prove the failure is gone.

## Done Checklist

- [ ] Root cause explained clearly in 1-3 sentences.
- [ ] Minimal fix applied at the true source of the bug.
- [ ] Regression test added and verified failing-before / passing-after.
- [ ] Temporary debug artifacts removed and relevant test suite passing.
