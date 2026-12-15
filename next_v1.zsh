#!/usr/bin/env zsh
set -e
if [ -f .github/workflows/factory_cron.yml ]; then
  git rm -f .github/workflows/factory_cron.yml
fi
python3 product_innovator_v2.py
git add -A
if ! git diff --cached --quiet; then
  git commit -m "chore: retire legacy factory_cron and update v2 catalog"
fi
git pull --rebase origin main
git push
