#!/usr/bin/env zsh
set -e
if [ -z "${GITHUB_TOKEN:-}" ] && [ -f "$HOME/.zshenv" ]; then
  source "$HOME/.zshenv"
fi
if [ -z "${GITHUB_TOKEN:-}" ] && [ -f "$HOME/.zshrc" ]; then
  source "$HOME/.zshrc"
fi
: "${GITHUB_TOKEN:?Missing GITHUB_TOKEN in environment}"
python3 grow_v1.py
