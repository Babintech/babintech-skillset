# babintech-skillset

Modular, high-signal engineering skills and base agent rules for [Babintech](https://github.com/Babintech) repositories.

Designed to be lean, language-agnostic at its core, and directly compatible across modern coding agents (Antigravity, Claude Code, Codex, Cursor) and stacks (Python, C#/.NET, TypeScript, Go, Bash, Linux, AI/ML).

## Pack Architecture

Skills are grouped into four opt-in packs so repositories only install what they need—avoiding context bloat and tool inflation.

| Pack | Purpose | Skills |
|---|---|---|
| `core` | Language-agnostic fundamentals for every repo (installed by default) | `brainstorm-plan`, `tdd-verify`, `debug-root-cause`, `pr-review`, `docs-honesty` |
| `ai-ml` | Leakage-safe modeling, disciplined experiments, safe LLM integration | `ml-leakage-audit`, `experiment-log`, `llm-structured` |
| `backend-data` | Explicit service contracts and fail-loud data pipelines | `api-contract`, `data-pipeline` |
| `systems-ops` | Hardened containers and honest CI quality gates | `container-hygiene`, `ci-gate` |

Shared repository template:

- [`templates/AGENTS.md`](./templates/AGENTS.md) — Reusable base rule file embedding Babintech's `AI_USAGE.md`, `PROJECT_LEVELS.md`, `DEFINITION_OF_DONE.md`, and secret/PII hygiene.

## Supported Agents

| `--agent` flag | Install path | Target agents |
|---|---|---|
| `agy` (default) | `.agents/skills/<skill>/SKILL.md` | Antigravity, Codex, Cursor |
| `claude` | `.claude/skills/<skill>/SKILL.md` | Claude Code |
| `all` | Both `.agents/skills/` and `.claude/skills/` | Multi-agent repos |

## Quick Install

Clone this repository once, then install the packs your target project needs:

```bash
# List available packs and skills
./scripts/install.sh --list

# Install the default core pack into a repo (Antigravity / Codex / Cursor)
./scripts/install.sh --target /path/to/repo

# Install core + ai-ml packs and copy templates/AGENTS.md (if missing)
./scripts/install.sh --target /path/to/repo --packs core,ai-ml --with-agents-md

# Install all packs for both .agents/skills and .claude/skills
./scripts/install.sh --target /path/to/repo --packs all --agent all

# Preview changes without modifying the target repository
./scripts/install.sh --target /path/to/repo --packs core,backend-data --dry-run

# Re-install / overwrite existing skill directories and AGENTS.md explicitly
./scripts/install.sh --target /path/to/repo --packs core --with-agents-md --force
```

Existing skill directories and `AGENTS.md` files are never overwritten unless you explicitly pass `--force`. Without `--force`, attempting to install over an existing skill directory fails cleanly with an error before modifying any files.

## Mapping to Babintech Standards

This skillset operationalizes Babintech's organization policies in [Babintech/.github](https://github.com/Babintech/.github):

| Organization Policy | Enforced By |
|---|---|
| [`AI_USAGE.md`](https://github.com/Babintech/.github/blob/main/AI_USAGE.md) (`Think -> Attempt -> Ask -> Verify -> Explain`) | `templates/AGENTS.md`, `brainstorm-plan`, `tdd-verify`, `pr-review` |
| [`DEFINITION_OF_DONE.md`](https://github.com/Babintech/.github/blob/main/DEFINITION_OF_DONE.md) (verified tests, honest docs, limitations, review) | `tdd-verify`, `pr-review`, `docs-honesty`, `ci-gate` |
| [`PROJECT_LEVELS.md`](https://github.com/Babintech/.github/blob/main/docs/PROJECT_LEVELS.md) (Foundation -> Experiment -> Project -> Product) | `templates/AGENTS.md`, `experiment-log`, `container-hygiene`, `api-contract` |

## Validation

Run the local validation suite before committing changes to this repository:

```bash
bash -n scripts/install.sh
shellcheck scripts/install.sh
python3 scripts/validate.py
```

`scripts/validate.py` checks YAML frontmatter, folder-to-name alignment, skill conciseness, duplicate names across packs, required repository files, and end-to-end installer behavior in temporary directories.

## License

[MIT](./LICENSE) — Copyright (c) 2026 Babintech.
