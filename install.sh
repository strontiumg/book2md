#!/usr/bin/env bash
set -euo pipefail

# Cross-agent installer for book2md (compatible with macOS bash 3.2 and Linux bash).

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
SKILL_NAME="book2md"
TARGET_DIR="${HOME}/.agents/skills/${SKILL_NAME}"
MODE="symlink"
DRY_RUN=0
FORCE=0
UNINSTALL=0
CUSTOM_TARGET=0

AGENT_DIRS=(
  "${HOME}/.gemini/config/skills"
  "${HOME}/.gemini/antigravity/skills"
  "${HOME}/.gemini/skills"
  "${HOME}/.claude/skills"
  "${HOME}/.codex/skills"
  "${HOME}/.cursor/skills"
  "${HOME}/.windsurf/skills"
  "${HOME}/.config/opencode/skills"
  "${HOME}/.copilot/skills"
  "${HOME}/.roo/skills"
  "${HOME}/.continue/skills"
)

usage() {
  cat <<EOF
Usage: ./install.sh [options]

Options:
  --target <dir>   Canonical install directory (default: ~/.agents/skills/book2md)
  --copy           Copy payload into detected agent dirs instead of symlinking
  --force          Replace existing non-symlink book2md directories
  --dry-run        Print planned actions without writing
  --uninstall      Remove book2md from canonical dir and detected agent dirs
  -h, --help       Show this help
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      [[ $# -ge 2 ]] || { echo "ERROR: --target requires a directory" >&2; exit 2; }
      TARGET_DIR="$2"
      CUSTOM_TARGET=1
      shift 2
      ;;
    --copy) MODE="copy"; shift ;;
    --force) FORCE=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    --uninstall) UNINSTALL=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "ERROR: unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

run() {
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] $*"
  else
    "$@"
  fi
}

real_dir() {
  (cd "$1" && pwd -P)
}

copy_payload() {
  local dest="$1"
  if [[ -e "$dest" || -L "$dest" ]]; then
    if [[ -L "$dest" ]]; then
      run rm -f "$dest"
    elif [[ "$FORCE" -eq 1 ]]; then
      run rm -rf "$dest"
    else
      echo "SKIP (existing directory; use --force to replace): $dest"
      return 1
    fi
  fi
  run mkdir -p "$dest/scripts" "$dest/references"
  run cp "$SCRIPT_DIR/SKILL.md" "$dest/SKILL.md"
  run cp "$SCRIPT_DIR/LICENSE" "$dest/LICENSE"
  run cp "$SCRIPT_DIR/scripts/book2md.py" "$dest/scripts/book2md.py"
  run chmod +x "$dest/scripts/book2md.py"
  run cp "$SCRIPT_DIR/references/templates.md" "$dest/references/templates.md"
  run cp "$SCRIPT_DIR/references/routing-rules.md" "$dest/references/routing-rules.md"
  echo "INSTALLED (copy): $dest"
  return 0
}

link_target() {
  local dest="$1"
  local src="$2"
  if [[ -L "$dest" ]]; then
    run rm -f "$dest"
  elif [[ -e "$dest" ]]; then
    if [[ "$FORCE" -eq 1 ]]; then
      run rm -rf "$dest"
    else
      echo "SKIP (existing non-symlink directory; use --force to replace): $dest"
      return 0
    fi
  fi
  run ln -s "$src" "$dest"
  echo "LINKED: $dest -> $src"
}

remove_entry() {
  local dest="$1"
  if [[ -L "$dest" ]]; then
    run rm -f "$dest"
    echo "REMOVED (symlink): $dest"
  elif [[ -d "$dest" ]]; then
    if [[ "$FORCE" -eq 1 ]]; then
      run rm -rf "$dest"
      echo "REMOVED (dir): $dest"
    else
      echo "SKIP (non-symlink dir; pass --force to remove): $dest"
    fi
  fi
}

if [[ "$UNINSTALL" -eq 1 ]]; then
  if [[ "$CUSTOM_TARGET" -eq 0 ]]; then
    seen="|"
    for parent in "${AGENT_DIRS[@]}"; do
      [[ -d "$parent" ]] || continue
      rp="$(real_dir "$parent")"
      case "$seen" in *"|$rp|"*) continue ;; esac
      seen="${seen}${rp}|"
      remove_entry "$parent/$SKILL_NAME"
    done
  fi
  remove_entry "$TARGET_DIR"
  exit 0
fi

# Verify source files exist before touching any target directory.
for req in SKILL.md LICENSE scripts/book2md.py references/templates.md references/routing-rules.md; do
  [[ -f "$SCRIPT_DIR/$req" ]] || { echo "ERROR: missing required file: $SCRIPT_DIR/$req" >&2; exit 1; }
done

copy_payload "$TARGET_DIR" || {
  # If canonical dir exists without --force, stop rather than linking stale contents.
  if [[ ! -d "$TARGET_DIR" ]]; then
    exit 1
  fi
}

# Skip auto-linking global agent folders when user explicitly passed --target.
if [[ "$CUSTOM_TARGET" -eq 1 ]]; then
  exit 0
fi

parent_dir="$(dirname "$TARGET_DIR")"
if [[ -d "$parent_dir" ]]; then
  canonical_parent="$(real_dir "$parent_dir")"
else
  canonical_parent="$parent_dir"
fi
seen="|${canonical_parent}|"
for parent in "${AGENT_DIRS[@]}"; do
  [[ -d "$parent" ]] || continue
  rp="$(real_dir "$parent")"
  case "$seen" in
    *"|$rp|"*)
      echo "SKIP (aliased parent already covered): $parent -> $rp"
      continue
      ;;
  esac
  seen="${seen}${rp}|"
  dest="$parent/$SKILL_NAME"
  if [[ "$MODE" == "copy" ]]; then
    copy_payload "$dest" || true
  else
    link_target "$dest" "$TARGET_DIR"
  fi
done
