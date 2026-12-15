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
for envfile in "$HOME/.env" "$HOME/.config/github/token" ".env"; do
  if [ -z "${GITHUB_TOKEN:-}" ] && [ -f "$envfile" ]; then
    val="$(grep -E '^GITHUB_TOKEN=' "$envfile" 2>/dev/null | head -n1 | cut -d'=' -f2- | tr -d '"' | tr -d "'")"
    if [ -n "$val" ]; then
      GITHUB_TOKEN="$val"
      export GITHUB_TOKEN
      break
    fi
  fi
done
: "${GITHUB_TOKEN:?Missing GITHUB_TOKEN, gh auth token, or local token file}"
python3 grow_v2.py
git add -A
if ! git diff --cached --quiet; then
  git commit -m "chore: run grow_v2.py stdlib sync and add sync_all_v4.zsh"
fi
git pull --rebase origin main
git push
