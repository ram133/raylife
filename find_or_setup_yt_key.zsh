#!/usr/bin/env zsh
# https://console.cloud.google.com/apis/credentials
set -e

echo "Scanning shell config and ~/raylife for existing AIza... keys..."
found_key=$(grep -RhoE 'AIza[0-9A-Za-z_-]{35}' \
  "$HOME/.zshrc" "$HOME/.zprofile" "$HOME/.zshenv" "$HOME/.bashrc" "$HOME/.bash_profile" "$HOME/raylife" 2>/dev/null \
  | head -n 1 || true)

if [[ -n "$found_key" ]]; then
  echo "Found an existing AIza key locally. Testing with yt_api_v3.py..."
  export YOUTUBE_API_KEY="$found_key"
  "$HOME/raylife/yt_api_v3.py" videos "xISXzpK5KbY,HrWbAAQFmnI"
  exit 0
fi

echo "No AIza key found locally. Opening Google Cloud Credentials & OAuth Playground..."
open "https://console.cloud.google.com/apis/credentials" 2>/dev/null || true
open "https://developers.google.com/oauthplayground/" 2>/dev/null || true

echo "1) In Google Cloud Console: pick/create a project -> enable 'YouTube Data API v3' -> create an API key (AIza...) or OAuth token (ya29...)."
read -s "YOUTUBE_API_KEY?Paste your API key (AIza...) or OAuth token (ya29...) and press Enter: "
echo ""

if [[ "$YOUTUBE_API_KEY" == ya29.* ]]; then
  export YT_ACCESS_TOKEN="$YOUTUBE_API_KEY"
  "$HOME/raylife/yt_public_sync.zsh" "$HOME/raylife/movie_build/yt_ids.txt"
else
  export YOUTUBE_API_KEY
  "$HOME/raylife/yt_api_v3.py" videos "xISXzpK5KbY,HrWbAAQFmnI"
fi
