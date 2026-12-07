#!/usr/bin/env python3
"""Validate babintech-skillset repository structure, SKILL.md files, and installer."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / "skills"
INSTALL_SCRIPT = REPO_ROOT / "scripts" / "install.sh"
AGENTS_TEMPLATE = REPO_ROOT / "templates" / "AGENTS.md"

EXPECTED_PACKS = {
    "core": {
        "brainstorm-plan",
        "tdd-verify",
        "debug-root-cause",
        "pr-review",
        "docs-honesty",
    },
    "ai-ml": {
        "ml-leakage-audit",
        "experiment-log",
        "llm-structured",
    },
    "backend-data": {
        "api-contract",
        "data-pipeline",
    },
    "systems-ops": {
        "container-hygiene",
        "ci-gate",
    },
}

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MIN_LINES = 25
MAX_LINES = 110


def parse_frontmatter(text: str, path: Path) -> tuple[dict[str, str], str]:
    """Parse simple YAML frontmatter (key: value) delimited by --- lines."""
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        raise ValueError(f"{path}: missing opening '---' YAML frontmatter delimiter")

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError(f"{path}: missing closing '---' YAML frontmatter delimiter")

    fm: dict[str, str] = {}
    for raw_line in lines[1:end_idx]:
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in raw_line:
            raise ValueError(f"{path}: invalid YAML frontmatter line: {raw_line!r}")
        key, value = raw_line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            raise ValueError(f"{path}: empty key in YAML frontmatter")
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if key in fm:
            raise ValueError(f"{path}: duplicate frontmatter key {key!r}")
        fm[key] = value

    body = "\n".join(lines[end_idx + 1 :]).strip()
    return fm, body


def validate_required_files(errors: list[str]) -> None:
    for rel in ("README.md", "LICENSE", "templates/AGENTS.md", "scripts/install.sh"):
        p = REPO_ROOT / rel
        if not p.is_file():
            errors.append(f"Missing required file: {rel}")
        elif p.stat().st_size == 0:
            errors.append(f"Required file is empty: {rel}")

    if INSTALL_SCRIPT.is_file() and not os.access(INSTALL_SCRIPT, os.X_OK):
        errors.append("scripts/install.sh is not executable (chmod +x required)")

    if AGENTS_TEMPLATE.is_file():
        content = AGENTS_TEMPLATE.read_text(encoding="utf-8")
        for needle in (
            "Think -> Attempt -> Ask -> Verify -> Explain",
            "Foundation",
            "Experiment",
            "Project",
            "Product",
        ):
            if needle not in content:
                errors.append(f"templates/AGENTS.md missing expected section/phrase: {needle!r}")


def validate_skills(errors: list[str]) -> dict[str, list[str]]:
    discovered: dict[str, list[str]] = {}
    seen_skill_names: dict[str, str] = {}

    if not SKILLS_ROOT.is_dir():
        errors.append(f"Skills root directory missing: {SKILLS_ROOT}")
        return discovered

    pack_dirs = sorted(p for p in SKILLS_ROOT.iterdir() if p.is_dir())
    if not pack_dirs:
        errors.append("No skill packs found under skills/")
        return discovered

    for pack_dir in pack_dirs:
        pack_name = pack_dir.name
        skill_dirs = sorted(p for p in pack_dir.iterdir() if p.is_dir())
        if not skill_dirs:
            errors.append(f"Pack '{pack_name}' contains no skill directories")
            continue

        discovered[pack_name] = []
        for skill_dir in skill_dirs:
            skill_folder = skill_dir.name
            skill_file = skill_dir / "SKILL.md"
            if not skill_file.is_file():
                errors.append(f"Missing SKILL.md in {skill_dir.relative_to(REPO_ROOT)}")
                continue

            raw = skill_file.read_text(encoding="utf-8")
            lines = raw.splitlines()
            if not raw.strip():
                errors.append(f"Empty SKILL.md: {skill_file.relative_to(REPO_ROOT)}")
                continue

            if not (MIN_LINES <= len(lines) <= MAX_LINES):
                errors.append(
                    f"{skill_file.relative_to(REPO_ROOT)}: line count {len(lines)} "
                    f"outside expected lean range [{MIN_LINES}, {MAX_LINES}]"
                )

            try:
                fm, body = parse_frontmatter(raw, skill_file.relative_to(REPO_ROOT))
            except ValueError as exc:
                errors.append(str(exc))
                continue

            name = fm.get("name", "")
            desc = fm.get("description", "")

            if not name:
                errors.append(f"{skill_file.relative_to(REPO_ROOT)}: missing 'name' in frontmatter")
            elif not NAME_RE.match(name):
                errors.append(
                    f"{skill_file.relative_to(REPO_ROOT)}: invalid kebab-case name {name!r}"
                )
            elif name != skill_folder:
                errors.append(
                    f"{skill_file.relative_to(REPO_ROOT)}: frontmatter name {name!r} "
                    f"does not match folder name {skill_folder!r}"
                )

            if not desc:
                errors.append(
                    f"{skill_file.relative_to(REPO_ROOT)}: missing 'description' in frontmatter"
                )
            elif not (20 <= len(desc) <= 400):
                errors.append(
                    f"{skill_file.relative_to(REPO_ROOT)}: description length {len(desc)} "
                    f"outside [20, 400]"
                )

            if not body or "## " not in body:
                errors.append(
                    f"{skill_file.relative_to(REPO_ROOT)}: body must contain structured markdown sections"
                )

            if name:
                if name in seen_skill_names:
                    errors.append(
                        f"Duplicate skill name {name!r} in packs "
                        f"{seen_skill_names[name]!r} and {pack_name!r}"
                    )
                else:
                    seen_skill_names[name] = pack_name

            discovered[pack_name].append(skill_folder)

    # Verify expected packs/skills are present
    for pack, expected_skills in EXPECTED_PACKS.items():
        actual = set(discovered.get(pack, []))
        missing = expected_skills - actual
        if missing:
            errors.append(f"Pack '{pack}' missing expected skills: {sorted(missing)}")

    return discovered


def run_cmd(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def validate_installer(discovered: dict[str, list[str]], errors: list[str]) -> None:
    # 1. Bash syntax check
    res = run_cmd(["bash", "-n", str(INSTALL_SCRIPT)])
    if res.returncode != 0:
        errors.append(f"bash -n scripts/install.sh failed:\n{res.stderr}")
        return

    # 2. --help check
    res = run_cmd([str(INSTALL_SCRIPT), "--help"])
    if res.returncode != 0 or "--packs" not in res.stdout:
        errors.append(f"install.sh --help failed (rc={res.returncode}): {res.stderr}")

    # 3. --list check
    res = run_cmd([str(INSTALL_SCRIPT), "--list"])
    if res.returncode != 0:
        errors.append(f"install.sh --list failed (rc={res.returncode}): {res.stderr}")
    else:
        for pack, skills in discovered.items():
            if f"{pack} (" not in res.stdout:
                errors.append(f"install.sh --list output missing pack '{pack}'")
            for skill in skills:
                if f"- {skill}" not in res.stdout:
                    errors.append(f"install.sh --list output missing skill '{skill}'")

    # 4. --dry-run must not write anything
    with tempfile.TemporaryDirectory(prefix="babintech-dryrun-") as tmp:
        tmp_path = Path(tmp)
        res = run_cmd(
            [
                str(INSTALL_SCRIPT),
                "--target",
                tmp,
                "--packs",
                "core,ai-ml",
                "--agent",
                "all",
                "--with-agents-md",
                "--dry-run",
            ]
        )
        if res.returncode != 0:
            errors.append(f"install.sh --dry-run failed (rc={res.returncode}): {res.stderr}")
        elif list(tmp_path.iterdir()):
            errors.append(f"install.sh --dry-run modified target directory: {list(tmp_path.iterdir())}")

    # 5. Default install (core + agy), safe refusal on existing skill dirs without --force,
    #    AGENTS.md preservation without --force, and explicit overwrite with --force
    with tempfile.TemporaryDirectory(prefix="babintech-core-") as tmp:
        tmp_path = Path(tmp)
        agents_file = tmp_path / "AGENTS.md"
        sentinel = "# custom repo rules\n"
        agents_file.write_text(sentinel, encoding="utf-8")

        # Installing into a repo with a pre-existing AGENTS.md (but no skills yet) must succeed
        # and leave AGENTS.md untouched without --force.
        res = run_cmd([str(INSTALL_SCRIPT), "--target", tmp, "--with-agents-md"])
        if res.returncode != 0:
            errors.append(f"Default install failed (rc={res.returncode}): {res.stderr}")
        else:
            for skill in discovered.get("core", []):
                target_skill = tmp_path / ".agents" / "skills" / skill / "SKILL.md"
                if not target_skill.is_file():
                    errors.append(f"Default install missing {target_skill}")
            if (tmp_path / ".claude").exists():
                errors.append("Default agy install unexpectedly created .claude directory")
            if agents_file.read_text(encoding="utf-8") != sentinel:
                errors.append("install.sh overwrote existing AGENTS.md without --force")

            # Add a custom marker inside an installed skill directory and attempt re-install without --force.
            sample_skill = sorted(discovered.get("core", []))[0]
            marker_file = tmp_path / ".agents" / "skills" / sample_skill / "LOCAL_MARKER.txt"
            marker_file.write_text("keep-me\n", encoding="utf-8")

            res2 = run_cmd([str(INSTALL_SCRIPT), "--target", tmp, "--with-agents-md"])
            if res2.returncode == 0:
                errors.append("Re-install over existing skill directories unexpectedly succeeded without --force")
            elif "--force" not in res2.stderr:
                errors.append(f"Re-install failure stderr should mention --force, got: {res2.stderr!r}")
            if not marker_file.is_file():
                errors.append("install.sh deleted existing skill directory contents without --force")
            if agents_file.read_text(encoding="utf-8") != sentinel:
                errors.append("Failed re-install modified AGENTS.md without --force")

            # Explicit --force must overwrite both existing skill directories and AGENTS.md.
            res3 = run_cmd([str(INSTALL_SCRIPT), "--target", tmp, "--with-agents-md", "--force"])
            if res3.returncode != 0:
                errors.append(f"--force install failed (rc={res3.returncode}): {res3.stderr}")
            else:
                if marker_file.exists():
                    errors.append("install.sh --force did not cleanly replace existing skill directory")
                if agents_file.read_text(encoding="utf-8") == sentinel:
                    errors.append("install.sh --force did not overwrite AGENTS.md")

    # 5b. Symlink containment guard: .agents/skills pointing outside target must be rejected even with --force
    with tempfile.TemporaryDirectory(prefix="babintech-escape-target-") as tmp, tempfile.TemporaryDirectory(
        prefix="babintech-escape-outside-"
    ) as outside:
        tmp_path = Path(tmp)
        (tmp_path / ".agents").mkdir()
        (tmp_path / ".agents" / "skills").symlink_to(outside)
        res_escape = run_cmd([str(INSTALL_SCRIPT), "--target", tmp, "--packs", "core", "--force"])
        if res_escape.returncode == 0:
            errors.append("install.sh allowed installation through symlink escaping target directory")
        elif list(Path(outside).iterdir()):
            errors.append("install.sh wrote files outside target directory via symlink")

    # 6. Multi-pack + all agents install
    with tempfile.TemporaryDirectory(prefix="babintech-all-") as tmp:
        tmp_path = Path(tmp)
        res = run_cmd(
            [str(INSTALL_SCRIPT), "--target", tmp, "--packs", "all", "--agent", "all"]
        )
        if res.returncode != 0:
            errors.append(f"Full install failed (rc={res.returncode}): {res.stderr}")
        else:
            all_skills = [s for skills in discovered.values() for s in skills]
            for base in (".agents/skills", ".claude/skills"):
                for skill in all_skills:
                    p = tmp_path / base / skill / "SKILL.md"
                    if not p.is_file():
                        errors.append(f"Full install missing {base}/{skill}/SKILL.md")

    # 7. Multi-pack CSV subset + claude agent only
    with tempfile.TemporaryDirectory(prefix="babintech-claude-") as tmp:
        tmp_path = Path(tmp)
        res = run_cmd(
            [
                str(INSTALL_SCRIPT),
                "--target",
                tmp,
                "--packs",
                "backend-data,systems-ops",
                "--agent",
                "claude",
            ]
        )
        if res.returncode != 0:
            errors.append(f"Claude subset install failed (rc={res.returncode}): {res.stderr}")
        else:
            expected_subset = set(discovered.get("backend-data", [])) | set(
                discovered.get("systems-ops", [])
            )
            installed_claude = {p.name for p in (tmp_path / ".claude" / "skills").iterdir()}
            if installed_claude != expected_subset:
                errors.append(
                    f"Claude subset mismatch: got {sorted(installed_claude)}, "
                    f"expected {sorted(expected_subset)}"
                )
            if (tmp_path / ".agents").exists():
                errors.append("Claude-only install unexpectedly created .agents directory")

    # 8. Invalid arguments must fail cleanly
    with tempfile.TemporaryDirectory(prefix="babintech-invalid-") as tmp:
        invalid_cases = [
            (["--target", tmp, "--packs", "nonexistent"], "unknown pack"),
            (["--target", tmp, "--agent", "bogus"], "invalid agent"),
            (["--target", tmp, "--packs", "all,core"], "all combined with pack"),
            (["--target", "/nonexistent/babintech/path"], "missing target dir"),
            (["--target", "/"], "filesystem root target"),
            (["--unknown-flag"], "unknown flag"),
        ]
        for args, label in invalid_cases:
            res = run_cmd([str(INSTALL_SCRIPT), *args])
            if res.returncode == 0:
                errors.append(f"Expected non-zero exit for {label} ({args}), got 0")


def main() -> int:
    errors: list[str] = []
    validate_required_files(errors)
    discovered = validate_skills(errors)
    if not errors:
        validate_installer(discovered, errors)

    total_skills = sum(len(v) for v in discovered.values())
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"VALIDATION PASSED: {len(discovered)} packs, {total_skills} skills, "
        f"templates/AGENTS.md, and scripts/install.sh verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
