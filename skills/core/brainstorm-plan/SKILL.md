---
name: brainstorm-plan
description: Clarify problem scope, weigh concrete trade-offs, and write a verifiable step-by-step plan before editing code. Use before non-trivial features, refactors, or architecture changes.
---

# Brainstorm & Plan

Operationalizes the **Think -> Attempt -> Ask** phase of Babintech's `AI_USAGE.md`. Do not jump into implementation when scope, constraints, or trade-offs are unclear.

## When to Use

- Multi-file features, refactors, schema/API changes, or unfamiliar codebases.
- Skip for trivial one-line fixes where the scope and acceptance criteria are already explicit.

## Workflow

1. **Inspect First**
   - Read the relevant files, tests, and existing conventions before proposing changes.
   - Identify the repository's maturity level (`Foundation`, `Experiment`, `Project`, or `Product`) and scale rigor accordingly.
2. **Clarify Scope & Constraints**
   - State the exact problem, target files/modules, non-goals, and acceptance criteria.
   - Surface missing requirements or ambiguities with concrete questions and a recommended default. Do not silently invent requirements.
3. **Weigh 2-3 Real Options**
   - Compare viable approaches briefly: simplicity, blast radius, maintainability, and failure modes.
   - Recommend the simplest option that satisfies the actual requirement (YAGNI).
4. **Write the Execution Plan**
   - Ordered, small, testable steps (typically 3-7 steps).
   - List exact files to add/modify and the verification command(s) for each milestone.
   - Call out risks, migrations, or rollback steps if the change is stateful or breaking.

## Hard Gates

- **No speculative abstractions:** Do not add frameworks, plugin layers, or config knobs without a concrete current need.
- **No silent scope creep:** Keep unrelated cleanup out of the plan; note follow-ups separately.
- **Confirm before high-impact edits:** Get explicit user sign-off before destructive operations, schema/API breaks, or large refactors.

## Output Checklist

- [ ] Problem statement, scope, and explicit non-goals stated.
- [ ] Trade-offs weighed and chosen approach justified in 2-4 lines.
- [ ] Concrete file-level steps and verification commands defined.
- [ ] Open questions or risks surfaced before writing code.
