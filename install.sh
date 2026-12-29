#!/usr/bin/env bash
set -euo pipefail

DRY_RUN=0
if [[ "${1:-}" == "--dry-run" ]]; then
  DRY_RUN=1
  echo "[DRY RUN MODE — no files will be written]"
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HOME_DIR="$HOME"
echo "Art Director Studio — Multi-Agent Installer (POSIX)"

copy_dir() {
  local src="$1" dst="$2"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "  [would copy] $src -> $dst"
    return
  fi
  rm -rf "$dst"
  mkdir -p "$(dirname "$dst")"
  cp -R "$src" "$dst"
  echo "  [installed]  $dst"
}

installed=0

# 1. Antigravity plugin
if [[ -d "$HOME_DIR/.gemini" || "$DRY_RUN" -eq 1 ]]; then
  echo ""
  echo "Detected Antigravity:"
  agy_dst="$HOME_DIR/.gemini/config/plugins/art-director-studio"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "  [would install plugin] $agy_dst"
  else
    rm -rf "$agy_dst"
    mkdir -p "$agy_dst"
    cp "$REPO_ROOT/plugin.json" "$REPO_ROOT/README.md" "$agy_dst/"
    cp -R "$REPO_ROOT/assets" "$REPO_ROOT/skills" "$REPO_ROOT/agents" "$agy_dst/"
    echo "  [installed plugin] $agy_dst"
  fi
  installed=$((installed + 1))
fi

# 2. Claude Code / Cursor / Codex / Generic Agent Skills
for entry in \
  "Claude Code:$HOME_DIR/.claude:$HOME_DIR/.claude/skills:$HOME_DIR/.claude/agents" \
  "Cursor:$HOME_DIR/.cursor:$HOME_DIR/.cursor/skills:" \
  "Codex:$HOME_DIR/.codex:$HOME_DIR/.codex/skills:" \
  "Skills.sh:$HOME_DIR/.agents:$HOME_DIR/.agents/skills:"; do
  IFS=: read -r name check_dir skills_dir agents_dir <<< "$entry"
  if [[ -d "$check_dir" ]]; then
    echo ""
    echo "Detected $name:"
    for sk in "$REPO_ROOT/skills"/*/; do
      copy_dir "$sk" "$skills_dir/$(basename "$sk")"
    done
    if [[ -n "$agents_dir" ]]; then
      for ag in "$REPO_ROOT/agents"/*.md; do
        if [[ "$DRY_RUN" -eq 1 ]]; then
          echo "  [would copy] $ag -> $agents_dir/$(basename "$ag")"
        else
          mkdir -p "$agents_dir"
          cp "$ag" "$agents_dir/$(basename "$ag")"
          echo "  [installed]  $agents_dir/$(basename "$ag")"
        fi
      done
    fi
    installed=$((installed + 1))
  fi
done

echo ""
echo "Done. Configured $installed agent environment(s)."
echo "Tip: python3 \"$REPO_ROOT/cli/scaffold_brief.py\" --interactive"
