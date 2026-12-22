#!/usr/bin/env python3
"""YouTube Data API v3 CLI using YOUTUBE_API_KEY and saving JSON output."""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = "https://youtube.googleapis.com/youtube/v3"
OUT_DIR = Path.home() / "raylife" / "movie_build" / "yt_meta_work"


def get_api_key() -> str:
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key or key == "AIzaSyYourRealYouTubeDataApiKey":
        sys.exit("Error: Set YOUTUBE_API_KEY to your real Google API key first.")
    return key


def api_get(endpoint: str, params: dict) -> dict:
    clean_params = {k: v for k, v in params.items() if v is not None and v != ""}
    url = f"{BASE_URL}/{endpoint}?{urllib.parse.urlencode(clean_params)}"
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        sys.exit(f"HTTP {exc.code} calling {endpoint}: {body}")


def save_json(name: str, payload: dict) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_path = OUT_DIR / f"{name}_{stamp}.json"
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out_path


def cmd_channel(api_key: str, target: str) -> Path:
    params = {
        "part": "snippet,statistics,contentDetails",
        "key": api_key,
    }
    if target.startswith("@"):
        params["forHandle"] = target.lstrip("@")
    else:
        params["id"] = target
    return save_json("channel_stats", api_get("channels", params))


def cmd_search(api_key: str, query: str, max_results: int = 10) -> Path:
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": max(1, min(max_results, 50)),
        "key": api_key,
    }
    return save_json("search_videos", api_get("search", params))


def cmd_videos(api_key: str, video_ids_csv: str) -> Path:
    ids = [v.strip() for v in video_ids_csv.split(",") if v.strip()][:50]
    if not ids:
        sys.exit("Error: Provide at least one video ID.")
    params = {
        "part": "snippet,statistics,contentDetails",
        "id": ",".join(ids),
        "key": api_key,
    }
    return save_json("video_details", api_get("videos", params))


def usage() -> None:
    print(
        "Usage:\n"
        "  yt_api_v3.py channel <CHANNEL_ID_OR_@HANDLE>\n"
        "  yt_api_v3.py search <QUERY> [MAX_RESULTS]\n"
        "  yt_api_v3.py videos <ID1,ID2,...>\n"
    )
    sys.exit(1)


def main() -> None:
    if len(sys.argv) < 3:
        usage()
    api_key = get_api_key()
    mode = sys.argv[1].lower()
    if mode == "channel":
        out = cmd_channel(api_key, sys.argv[2])
    elif mode == "search":
        limit = int(sys.argv[3]) if len(sys.argv) > 3 else 10
        out = cmd_search(api_key, sys.argv[2], limit)
    elif mode == "videos":
        out = cmd_videos(api_key, sys.argv[2])
    else:
        usage()
    print(f"Saved JSON: {out}")


if __name__ == "__main__":
    main()
