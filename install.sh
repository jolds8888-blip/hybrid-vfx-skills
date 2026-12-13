#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$REPO_DIR/.github/skills"

usage() {
  cat <<EOF
Usage: ./install.sh [--all | --gemini | --claude | --cursor | --agents]

Symlinks curated Agent Skills from .github/skills/ into your local AI coding IDE(s).
EOF
}

link_target() {
  local target_dir="$1"
  mkdir -p "$target_dir"
  for skill in "$SKILLS_SRC"/*; do
    [ -d "$skill" ] || continue
    local name
    name="$(basename "$skill")"
    ln -sfn "$skill" "$target_dir/$name"
    echo "  -> Linked $name => $target_dir/$name"
  done
}

if [ "$#" -eq 0 ]; then
  usage
  exit 1
fi

for arg in "$@"; do
  case "$arg" in
    --all)
      echo "Installing skills for Antigravity, Claude Code, Cursor, and Agents..."
      link_target "$HOME/.gemini/config/skills"
      link_target "$HOME/.claude/skills"
      link_target "$HOME/.cursor/skills"
      link_target "$HOME/.agents/skills"
      ;;
    --gemini) link_target "$HOME/.gemini/config/skills" ;;
    --claude) link_target "$HOME/.claude/skills" ;;
    --cursor) link_target "$HOME/.cursor/skills" ;;
    --agents) link_target "$HOME/.agents/skills" ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; usage; exit 1 ;;
  esac
done

echo "Done! Restart or reload your AI agent session to discover the new skills."
