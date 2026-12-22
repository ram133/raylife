#!/usr/bin/env zsh
# https://developers.google.com/oauthplayground/
set -e

ids_file="$HOME/raylife/movie_build/yt_ids.txt"
sync_script="$HOME/raylife/yt_public_sync.zsh"

echo "Checking ~/raylife and home folder for existing OAuth or token files..."
find "$HOME/raylife" "$HOME/Downloads" "$HOME/Desktop" -maxdepth 3 \
  \( -name "*token*.json" -o -name "*client_secret*.json" -o -name "*credentials*.json" \) 2>/dev/null || true

if [[ -z "${YT_ACCESS_TOKEN:-}" || "$YT_ACCESS_TOKEN" == *"your_real_token"* || "$YT_ACCESS_TOKEN" == *"paste_your"* ]]; then
  echo "No active token in environment. Opening Google OAuth 2.0 Playground..."
  open "https://developers.google.com/oauthplayground/" 2>/dev/null || true
  echo "In OAuth Playground: select 'YouTube Data API v3' -> Authorize -> Exchange authorization code for tokens -> copy Access token (ya29...)."
  read -s "YT_ACCESS_TOKEN?Paste your ya29... access token and press Enter: "
  echo ""
fi

export YT_ACCESS_TOKEN
"$sync_script" "$ids_file"
