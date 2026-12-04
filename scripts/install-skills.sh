#!/usr/bin/env bash
# Copy this repo's skills into ~/.claude/skills (Claude Code) and remember where the repo lives.
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
mkdir -p "$DEST"
for d in "$REPO"/skills/*/; do
  name=$(basename "$d"); rm -rf "$DEST/$name"; cp -R "$d" "$DEST/$name"
  # make doc/engine references absolute so the skill works from any folder
  sed -i.bak "s#docs/#$REPO/docs/#g; s#templates/#$REPO/templates/#g; s#engine/#$REPO/engine/#g; s#\`skills/#\`$REPO/skills/#g" "$DEST/$name/SKILL.md" && rm -f "$DEST/$name/SKILL.md.bak"
  echo "installed $name → $DEST/$name"
done
echo "$REPO" > "$DEST/.reel-editor-repo"
echo "Repo path saved to $DEST/.reel-editor-repo. Add to your shell: export PYTHONPATH=$REPO/engine"
