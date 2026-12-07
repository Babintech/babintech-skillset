#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
REPO_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd -P)"
SKILLS_ROOT="${REPO_ROOT}/skills"
AGENTS_TEMPLATE="${REPO_ROOT}/templates/AGENTS.md"

LIST_ONLY=0
TARGET_DIR=""
PACKS_ARG="core"
AGENT_ARG="agy"
WITH_AGENTS_MD=0
DRY_RUN=0
FORCE=0

usage() {
  cat <<'EOF'
Usage: install.sh [OPTIONS]

Install Babintech engineering skill packs into a target repository.

Options:
  --list                     List available packs and skills, then exit
  --target <dir>             Target repository directory (required for install)
  --packs <csv|all>          Comma-separated packs or 'all' (default: core)
  --agent <agy|claude|all>   Target agent layout (default: agy)
                               agy    -> .agents/skills/<skill> (Antigravity/Codex/Cursor)
                               claude -> .claude/skills/<skill> (Claude Code)
                               all    -> both .agents/skills and .claude/skills
  --with-agents-md           Copy templates/AGENTS.md into <target>/AGENTS.md if missing
  --force                    Overwrite existing skill directories, AGENTS.md, or self-target
  --dry-run                  Show planned actions without writing files
  -h, --help                 Show this help message

Examples:
  ./scripts/install.sh --list
  ./scripts/install.sh --target /path/to/repo
  ./scripts/install.sh --target /path/to/repo --packs core,ai-ml --with-agents-md
  ./scripts/install.sh --target /path/to/repo --packs all --agent all --dry-run
EOF
}

die() {
  printf 'Error: %s\n' "$*" >&2
  exit 1
}

discover_packs() {
  local pack_dir
  [[ -d "${SKILLS_ROOT}" ]] || die "Skills directory not found: ${SKILLS_ROOT}"
  for pack_dir in "${SKILLS_ROOT}"/*; do
    [[ -d "${pack_dir}" ]] || continue
    basename -- "${pack_dir}"
  done | LC_ALL=C sort
}

discover_pack_skills() {
  local pack="$1"
  local skill_dir
  for skill_dir in "${SKILLS_ROOT}/${pack}"/*; do
    [[ -d "${skill_dir}" && -f "${skill_dir}/SKILL.md" ]] || continue
    basename -- "${skill_dir}"
  done | LC_ALL=C sort
}

list_packs() {
  local pack skill
  local -a packs=()
  local -a skills=()
  while IFS= read -r pack; do
    packs+=("${pack}")
  done < <(discover_packs)
  [[ ${#packs[@]} -gt 0 ]] || die "No skill packs found under ${SKILLS_ROOT}"

  for pack in "${packs[@]}"; do
    skills=()
    while IFS= read -r skill; do
      skills+=("${skill}")
    done < <(discover_pack_skills "${pack}")
    printf '%s (%d):\n' "${pack}" "${#skills[@]}"
    for skill in "${skills[@]}"; do
      printf '  - %s\n' "${skill}"
    done
  done
}

require_value() {
  local flag="$1"
  local remaining="$2"
  if (( remaining < 2 )); then
    die "Option '${flag}' requires a value."
  fi
}

parse_args() {
  while (( $# > 0 )); do
    case "$1" in
      --list)
        LIST_ONLY=1
        shift
        ;;
      --target)
        require_value "$1" "$#"
        TARGET_DIR="$2"
        shift 2
        ;;
      --target=*)
        TARGET_DIR="${1#*=}"
        [[ -n "${TARGET_DIR}" ]] || die "Option '--target' requires a non-empty value."
        shift
        ;;
      --packs)
        require_value "$1" "$#"
        PACKS_ARG="$2"
        shift 2
        ;;
      --packs=*)
        PACKS_ARG="${1#*=}"
        [[ -n "${PACKS_ARG}" ]] || die "Option '--packs' requires a non-empty value."
        shift
        ;;
      --agent)
        require_value "$1" "$#"
        AGENT_ARG="$2"
        shift 2
        ;;
      --agent=*)
        AGENT_ARG="${1#*=}"
        [[ -n "${AGENT_ARG}" ]] || die "Option '--agent' requires a non-empty value."
        shift
        ;;
      --with-agents-md)
        WITH_AGENTS_MD=1
        shift
        ;;
      --force)
        FORCE=1
        shift
        ;;
      --dry-run)
        DRY_RUN=1
        shift
        ;;
      -h|--help)
        usage
        exit 0
        ;;
      *)
        die "Unknown argument: '$1'. Run with --help for usage."
        ;;
    esac
  done
}

canonicalize_path() {
  local raw_path="$1"
  [[ -n "${raw_path}" ]] || die "Cannot canonicalize empty path."

  if [[ -d "${raw_path}" ]]; then
    (cd -- "${raw_path}" && pwd -P)
    return 0
  fi

  local suffix=""
  local probe="${raw_path}"
  local base parent resolved_parent
  while [[ ! -d "${probe}" ]]; do
    base="$(basename -- "${probe}")"
    parent="$(dirname -- "${probe}")"
    if [[ "${parent}" == "${probe}" ]]; then
      die "Unable to resolve path: ${raw_path}"
    fi
    if [[ -z "${suffix}" ]]; then
      suffix="${base}"
    else
      suffix="${base}/${suffix}"
    fi
    probe="${parent}"
  done

  resolved_parent="$(cd -- "${probe}" && pwd -P)"
  if [[ "${resolved_parent}" == "/" ]]; then
    printf '/%s\n' "${suffix}"
  else
    printf '%s/%s\n' "${resolved_parent}" "${suffix}"
  fi
}

validate_skill_dest() {
  local dest_base="$1"
  local skill_name="$2"
  local dest_dir="${dest_base}/${skill_name}"

  [[ -n "${TARGET_DIR}" && "${TARGET_DIR}" != "/" ]] \
    || die "Refusing to operate on unsafe target directory: '${TARGET_DIR:-<empty>}'."
  [[ -n "${skill_name}" && "${skill_name}" != "." && "${skill_name}" != ".." && "${skill_name}" != */* ]] \
    || die "Refusing unsafe skill name: '${skill_name}'."

  local canonical_base canonical_dest
  canonical_base="$(canonicalize_path "${dest_base}")"
  canonical_dest="$(canonicalize_path "${dest_dir}")"

  [[ -n "${canonical_base}" && "${canonical_base}" != "/" ]] \
    || die "Refusing unsafe destination base: '${canonical_base:-<empty>}'."
  [[ "${canonical_base}" == "${TARGET_DIR}/"* ]] \
    || die "Destination base escapes target directory: '${canonical_base}' (target: '${TARGET_DIR}')."
  [[ -n "${canonical_dest}" && "${canonical_dest}" != "/" ]] \
    || die "Refusing unsafe destination path: '${canonical_dest:-<empty>}'."
  [[ "${canonical_dest}" != "${canonical_base}" && "${canonical_dest}" == "${canonical_base}/"* ]] \
    || die "Destination path escapes base directory: '${canonical_dest}' (base: '${canonical_base}')."
  [[ "${canonical_dest}" == "${TARGET_DIR}/"* ]] \
    || die "Destination path escapes target directory: '${canonical_dest}' (target: '${TARGET_DIR}')."

  if [[ -L "${dest_dir}" ]]; then
    die "Refusing to overwrite symlink destination: ${dest_dir}"
  fi

  if [[ -e "${dest_dir}" && "${FORCE}" -eq 0 ]]; then
    die "Destination already exists: ${dest_dir}. Pass --force to overwrite."
  fi
}

install_skill() {
  local src_dir="$1"
  local dest_base="$2"
  local skill_name="$3"
  local dest_dir="${dest_base}/${skill_name}"

  validate_skill_dest "${dest_base}" "${skill_name}"

  if (( DRY_RUN )); then
    if [[ -e "${dest_dir}" ]]; then
      printf '[dry-run] overwrite %s -> %s\n' "${src_dir}" "${dest_dir}"
    else
      printf '[dry-run] install %s -> %s\n' "${src_dir}" "${dest_dir}"
    fi
    return 0
  fi

  mkdir -p -- "${dest_base}"
  # Re-verify canonical containment after mkdir -p before any destructive removal.
  validate_skill_dest "${dest_base}" "${skill_name}"

  if [[ -e "${dest_dir}" ]]; then
    if (( FORCE == 0 )); then
      die "Destination already exists: ${dest_dir}. Pass --force to overwrite."
    fi
    rm -rf -- "${dest_dir}"
  fi

  cp -R -- "${src_dir}" "${dest_dir}"
  printf 'installed %s -> %s\n' "${skill_name}" "${dest_dir}"
}

install_agents_md() {
  local target_file="${TARGET_DIR}/AGENTS.md"
  [[ -f "${AGENTS_TEMPLATE}" ]] || die "Template not found: ${AGENTS_TEMPLATE}"

  if [[ -e "${target_file}" && "${FORCE}" -eq 0 ]]; then
    if (( DRY_RUN )); then
      printf '[dry-run] skip %s (already exists; pass --force to overwrite)\n' "${target_file}"
    else
      printf 'skipped %s (already exists; pass --force to overwrite)\n' "${target_file}"
    fi
    return 0
  fi

  if (( DRY_RUN )); then
    if [[ -e "${target_file}" ]]; then
      printf '[dry-run] overwrite %s <- %s\n' "${target_file}" "${AGENTS_TEMPLATE}"
    else
      printf '[dry-run] copy %s -> %s\n' "${AGENTS_TEMPLATE}" "${target_file}"
    fi
    return 0
  fi

  cp -- "${AGENTS_TEMPLATE}" "${target_file}"
  printf 'wrote %s\n' "${target_file}"
}

main() {
  parse_args "$@"

  if (( LIST_ONLY )); then
    list_packs
    exit 0
  fi

  [[ -n "${TARGET_DIR}" ]] || die "Missing required option '--target <dir>'. Run with --help for usage."
  [[ -d "${TARGET_DIR}" ]] || die "Target directory does not exist: ${TARGET_DIR}"
  TARGET_DIR="$(cd -- "${TARGET_DIR}" && pwd -P)"
  [[ -n "${TARGET_DIR}" && "${TARGET_DIR}" != "/" ]] || die "Refusing to install into unsafe target directory: '${TARGET_DIR:-<empty>}'."

  if [[ "${TARGET_DIR}" == "${REPO_ROOT}" && "${FORCE}" -eq 0 ]]; then
    die "Refusing to install into the skillset repository itself (${REPO_ROOT}); pass --force to override."
  fi

  local -a agent_dirs=()
  case "${AGENT_ARG}" in
    agy)
      agent_dirs=(".agents/skills")
      ;;
    claude)
      agent_dirs=(".claude/skills")
      ;;
    all)
      agent_dirs=(".agents/skills" ".claude/skills")
      ;;
    *)
      die "Invalid --agent value '${AGENT_ARG}'. Expected one of: agy, claude, all."
      ;;
  esac

  local -a available_packs=()
  local discovered_pack
  while IFS= read -r discovered_pack; do
    available_packs+=("${discovered_pack}")
  done < <(discover_packs)
  [[ ${#available_packs[@]} -gt 0 ]] || die "No skill packs found under ${SKILLS_ROOT}"

  local -a selected_packs=()
  if [[ "${PACKS_ARG}" == "all" ]]; then
    selected_packs=("${available_packs[@]}")
  else
    local -a raw_packs=()
    local item trimmed known seen found
    local -a deduped=()
    IFS=',' read -r -a raw_packs <<< "${PACKS_ARG}"
    [[ ${#raw_packs[@]} -gt 0 ]] || die "Invalid --packs value: '${PACKS_ARG}'."

    for item in "${raw_packs[@]}"; do
      trimmed="${item#"${item%%[![:space:]]*}"}"
      trimmed="${trimmed%"${trimmed##*[![:space:]]}"}"
      [[ -n "${trimmed}" ]] || die "Empty pack name in --packs '${PACKS_ARG}'."

      if [[ "${trimmed}" == "all" ]]; then
        die "Cannot combine 'all' with other pack names in --packs '${PACKS_ARG}'."
      fi

      found=0
      for known in "${available_packs[@]}"; do
        if [[ "${known}" == "${trimmed}" ]]; then
          found=1
          break
        fi
      done
      (( found )) || die "Unknown pack '${trimmed}'. Available packs: ${available_packs[*]}"

      seen=0
      for known in "${deduped[@]+"${deduped[@]}"}"; do
        if [[ "${known}" == "${trimmed}" ]]; then
          seen=1
          break
        fi
      done
      if (( ! seen )); then
        deduped+=("${trimmed}")
      fi
    done
    selected_packs=("${deduped[@]}")
  fi

  local pack skill rel_dir
  local -a skills=()
  local -a planned_srcs=()
  local -a planned_bases=()
  local -a planned_names=()
  local installed_count=0

  # Pre-flight validation: verify every target path and fail cleanly before modifying anything.
  for pack in "${selected_packs[@]}"; do
    skills=()
    while IFS= read -r skill; do
      skills+=("${skill}")
    done < <(discover_pack_skills "${pack}")
    [[ ${#skills[@]} -gt 0 ]] || die "Pack '${pack}' contains no valid skills."
    for skill in "${skills[@]}"; do
      for rel_dir in "${agent_dirs[@]}"; do
        validate_skill_dest "${TARGET_DIR}/${rel_dir}" "${skill}"
        planned_srcs+=("${SKILLS_ROOT}/${pack}/${skill}")
        planned_bases+=("${TARGET_DIR}/${rel_dir}")
        planned_names+=("${skill}")
      done
    done
  done

  local idx
  for idx in "${!planned_srcs[@]}"; do
    install_skill "${planned_srcs[${idx}]}" "${planned_bases[${idx}]}" "${planned_names[${idx}]}"
    installed_count=$((installed_count + 1))
  done

  if (( WITH_AGENTS_MD )); then
    install_agents_md
  fi

  if (( DRY_RUN )); then
    printf '[dry-run] summary: %d skill install(s) planned for packs [%s], agent [%s], target [%s]\n' \
      "${installed_count}" "${selected_packs[*]}" "${AGENT_ARG}" "${TARGET_DIR}"
  else
    printf 'Done: %d skill install(s) completed for packs [%s], agent [%s], target [%s]\n' \
      "${installed_count}" "${selected_packs[*]}" "${AGENT_ARG}" "${TARGET_DIR}"
  fi
}

main "$@"
