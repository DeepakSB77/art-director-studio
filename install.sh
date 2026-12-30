#!/usr/bin/env bash
set -euo pipefail

DRY_RUN=0
FORCE=0
HOME_DIR="$HOME"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --force)
      FORCE=1
      shift
      ;;
    --home)
      if [[ $# -lt 2 ]]; then
        echo "ERROR: --home requires a directory argument" >&2
        exit 2
      fi
      HOME_DIR="$2"
      shift 2
      ;;
    -h|--help)
      cat <<EOF
Usage: bash install.sh [--dry-run] [--force] [--home <dir>]

Options:
  --dry-run      Preview detected targets without downloading or writing files.
  --force        Replace existing installs non-interactively (backs up first).
  --home <dir>   Override target home directory (defaults to \$HOME).
EOF
      exit 0
      ;;
    *)
      echo "ERROR: Unknown option: $1" >&2
      exit 2
      ;;
  esac
done

TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_ROOT="$HOME_DIR/.art-director-studio-backups/$TIMESTAMP"
REPO_TAR_URL="https://github.com/DeepakSB77/art-director-studio/archive/refs/heads/main.tar.gz"
REMOTE_MODE=0
REPO_ROOT=""
TMP_DIR=""

cleanup() {
  if [[ -n "$TMP_DIR" && -d "$TMP_DIR" ]]; then
    rm -rf "$TMP_DIR"
  fi
}
trap cleanup EXIT

SCRIPT_SOURCE="${BASH_SOURCE[0]:-}"
if [[ -n "$SCRIPT_SOURCE" ]]; then
  candidate_dir="$(cd "$(dirname "$SCRIPT_SOURCE")" 2>/dev/null && pwd || true)"
  if [[ -n "$candidate_dir" && -d "$candidate_dir/skills" ]]; then
    REPO_ROOT="$candidate_dir"
  fi
fi

echo "Art Director Studio — Multi-Agent Installer (POSIX)"
if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "[DRY RUN MODE — no files will be downloaded or written]"
fi

if [[ -z "$REPO_ROOT" ]]; then
  if [[ "$DRY_RUN" -eq 1 ]]; then
    REMOTE_MODE=1
    echo "  [remote preview] Source archive: $REPO_TAR_URL"
  else
    TMP_DIR="$(mktemp -d)"
    echo "Downloading $REPO_TAR_URL ..."
    curl -fsSL "$REPO_TAR_URL" | tar -xz -C "$TMP_DIR"
    REPO_ROOT="$(find "$TMP_DIR" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
    if [[ -z "$REPO_ROOT" || ! -d "$REPO_ROOT/skills" ]]; then
      echo "ERROR: Downloaded archive did not contain expected skills/ directory." >&2
      exit 1
    fi
  fi
fi

installed=0
skipped=0
backed_up=0

# Move any existing destination safely OUTSIDE scanned skills/plugins directories.
prepare_destination() {
  local dst="$1" label="$2"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    if [[ -e "$dst" ]]; then
      echo "  [would back up & update] $dst -> $BACKUP_ROOT/$label"
    else
      echo "  [would install] $dst"
    fi
    return 10  # dry-run sentinel (skip copy)
  fi

  if [[ -e "$dst" ]]; then
    local replace=0
    if [[ "$FORCE" -eq 1 ]]; then
      replace=1
    elif [[ -t 0 ]]; then
      read -r -p "  Target already exists: $dst. Back up & replace? [y/N] " ans
      case "$ans" in
        [Yy]*) replace=1 ;;
      esac
    else
      echo "  [skipped]   $dst (already exists; pass --force to back up & replace)"
      skipped=$((skipped + 1))
      return 1
    fi

    if [[ "$replace" -eq 0 ]]; then
      echo "  [skipped]   $dst"
      skipped=$((skipped + 1))
      return 1
    fi

    local bak_dst="$BACKUP_ROOT/$label"
    mkdir -p "$(dirname "$bak_dst")"
    mv "$dst" "$bak_dst"
    echo "  [backed up] $bak_dst"
    backed_up=$((backed_up + 1))
  fi

  mkdir -p "$(dirname "$dst")"
  return 0
}

copy_dir_safe() {
  local src="$1" dst="$2" label="$3"
  local rc=0
  prepare_destination "$dst" "$label" || rc=$?
  if [[ "$rc" -ne 0 ]]; then
    return 0
  fi
  cp -R "$src" "$dst"
  echo "  [installed] $dst"
}

copy_file_safe() {
  local src="$1" dst="$2" label="$3"
  local rc=0
  prepare_destination "$dst" "$label" || rc=$?
  if [[ "$rc" -ne 0 ]]; then
    return 0
  fi
  cp "$src" "$dst"
  echo "  [installed] $dst"
}

DEFAULT_SKILLS=(art-director-studio ad-brief ad-research ad-packaging ad-campaign ad-demo-video)
DEFAULT_AGENTS=(art-director-agent.md brand-researcher.md production-qa.md)

# 1. Antigravity plugin (full bundle: plugin.json + skills + agents + cli + assets)
if [[ -d "$HOME_DIR/.gemini" || "$DRY_RUN" -eq 1 ]]; then
  echo ""
  echo "Detected Antigravity:"
  agy_dst="$HOME_DIR/.gemini/config/plugins/art-director-studio"
  rc=0
  prepare_destination "$agy_dst" "antigravity/art-director-studio" || rc=$?
  if [[ "$rc" -eq 0 ]]; then
    mkdir -p "$agy_dst"
    cp "$REPO_ROOT/plugin.json" "$REPO_ROOT/README.md" "$agy_dst/"
    cp -R "$REPO_ROOT/assets" "$REPO_ROOT/skills" "$REPO_ROOT/agents" "$agy_dst/"
    if [[ -d "$REPO_ROOT/cli" ]]; then
      cp -R "$REPO_ROOT/cli" "$agy_dst/"
    fi
    echo "  [installed] $agy_dst"
  fi
  installed=$((installed + 1))
fi

# 2. Claude Code / Cursor / Codex / Generic Agent Skills
for entry in \
  "Claude Code|claude|$HOME_DIR/.claude|$HOME_DIR/.claude/skills|$HOME_DIR/.claude/agents" \
  "Cursor|cursor|$HOME_DIR/.cursor|$HOME_DIR/.cursor/skills|" \
  "Codex|codex|$HOME_DIR/.codex|$HOME_DIR/.codex/skills|" \
  "Skills.sh|agents|$HOME_DIR/.agents|$HOME_DIR/.agents/skills|"; do
  IFS='|' read -r name key check_dir skills_dir agents_dir <<< "$entry"
  if [[ -d "$check_dir" ]]; then
    echo ""
    echo "Detected $name:"
    if [[ "$REMOTE_MODE" -eq 1 ]]; then
      for sn in "${DEFAULT_SKILLS[@]}"; do
        prepare_destination "$skills_dir/$sn" "$key/skills/$sn" || true
      done
      if [[ -n "$agents_dir" ]]; then
        for an in "${DEFAULT_AGENTS[@]}"; do
          prepare_destination "$agents_dir/$an" "$key/agents/$an" || true
        done
      fi
    else
      for sk in "$REPO_ROOT/skills"/*/; do
        sk_name="$(basename "$sk")"
        copy_dir_safe "${sk%/}" "$skills_dir/$sk_name" "$key/skills/$sk_name"
      done
      if [[ -n "$agents_dir" ]]; then
        for ag in "$REPO_ROOT/agents"/*.md; do
          ag_name="$(basename "$ag")"
          copy_file_safe "$ag" "$agents_dir/$ag_name" "$key/agents/$ag_name"
        done
      fi
    fi
    installed=$((installed + 1))
  fi
done

echo ""
echo "Done. Environments processed: $installed | Backed up: $backed_up | Skipped: $skipped"
if [[ "$backed_up" -gt 0 ]]; then
  echo "Backups saved safely outside agent scan dirs at: $BACKUP_ROOT"
fi
echo "Tip: python3 \"$HOME_DIR/.gemini/config/plugins/art-director-studio/skills/ad-brief/scripts/scaffold_brief.py\" --interactive"
