#!/usr/bin/env zsh
set -e
for rc in "$HOME/.zshenv" "$HOME/.zshrc" "$HOME/.zprofile"; do
  if [ -z "${GITHUB_TOKEN:-}" ] && [ -f "$rc" ]; then
    source "$rc" 2>/dev/null || true
  fi
done
if [ -z "${GITHUB_TOKEN:-}" ] && command -v gh >/dev/null 2>&1; then
  GITHUB_TOKEN="$(gh auth token 2>/dev/null || true)"
  export GITHUB_TOKEN
fi
: "${GITHUB_TOKEN:?Missing GITHUB_TOKEN and gh auth token}"
python3 grow_v1.py
