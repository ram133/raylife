#!/usr/bin/env python3
"""Authenticate with OAuth Desktop client and fetch owned YouTube channel + uploads."""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
RAYLIFE_DIR = Path.home() / "raylife"
CLIENT_SECRET = RAYLIFE_DIR / "client_secret.json"
TOKEN_FILE = RAYLIFE_DIR / "yt_token.json"
OUT_DIR = RAYLIFE_DIR / "movie_build" / "yt_meta_work"


def get_credentials() -> Credentials:
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            matches = sorted(RAYLIFE_DIR.glob("client_secret*.json"))
            secret_path = CLIENT_SECRET if CLIENT_SECRET.exists() else (matches[0] if matches else None)
            if not secret_path:
                sys.exit(
                    f"Missing OAuth client JSON in {RAYLIFE_DIR}. "
                    "Download your Desktop app OAuth JSON from Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(secret_path), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return creds


def main() -> None:
    creds = get_credentials()
    youtube = build("youtube", "v3", credentials=creds)

    ch_resp = youtube.channels().list(
        part="snippet,statistics,contentDetails",
        mine=True,
    ).execute()

    items = ch_resp.get("items", [])
    if not items:
        sys.exit("No YouTube channel found for the authorized Google account.")

    channel = items[0]
    uploads_id = channel["contentDetails"]["relatedPlaylists"]["uploads"]

    pl_resp = youtube.playlistItems().list(
        part="snippet,contentDetails",
        playlistId=uploads_id,
        maxResults=25,
    ).execute()

    payload = {
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
        "channel": channel,
        "recent_uploads": pl_resp.get("items", []),
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_file = OUT_DIR / f"my_channel_{stamp}.json"
    out_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    sn = channel["snippet"]
    st = channel["statistics"]
    print(f"Channel: {sn.get('title')} ({channel['id']})")
    print(f"Subscribers: {st.get('subscriberCount')} | Views: {st.get('viewCount')} | Videos: {st.get('videoCount')}")
    print(f"Saved JSON: {out_file}")


if __name__ == "__main__":
    main()
