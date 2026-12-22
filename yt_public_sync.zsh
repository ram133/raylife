#!/usr/bin/env zsh
# https://developers.google.com/youtube/data/reference/rest/v3/videos/update
set -e

: "${YT_ACCESS_TOKEN:?Set YT_ACCESS_TOKEN with a YouTube Data API OAuth bearer token first}"
if [[ "$YT_ACCESS_TOKEN" == "ya29.your_access_token_here" || -z "$YT_ACCESS_TOKEN" ]]; then
  echo "Replace YT_ACCESS_TOKEN with your real ya29... OAuth bearer token before running."
  exit 1
fi

workdir="$HOME/raylife/movie_build/yt_meta_work"
mkdir -p "$workdir"
log_csv="$workdir/privacy_audit.csv"
echo "video_id,old_privacy,made_for_kids,http_code,result" > "$log_csv"

source_target="${1:-}"
ids_file="$workdir/video_ids.txt"
: > "$ids_file"

if [[ -n "$source_target" && -f "$source_target" ]]; then
  while IFS= read -r line; do
    [[ -z "$line" || "$line" == \#* ]] && continue
    clean="${line##*/}"
    clean="${clean%%\?*}"
    clean="${clean#watch?v=}"
    print -r -- "$clean" >> "$ids_file"
  done < "$source_target"
elif [[ -n "$source_target" ]]; then
  yt-dlp --flat-playlist --print "%(id)s" "$source_target" >> "$ids_file"
else
  echo "Usage: YT_ACCESS_TOKEN=... $0 <channel_or_playlist_url | ids_file.txt>"
  exit 1
fi

sort -u "$ids_file" -o "$ids_file"
total=$(wc -l < "$ids_file" | tr -d ' ')
echo "Found $total unique video IDs to check."

while IFS= read -r vid; do
  [[ -z "$vid" ]] && continue

  meta_json="$workdir/meta_${vid}.json"
  get_code=$(curl -s -o "$meta_json" -w "%{http_code}" \
    -H "Authorization: Bearer $YT_ACCESS_TOKEN" \
    "https://youtube.googleapis.com/youtube/v3/videos?part=snippet,status&id=${vid}")

  if [[ "$get_code" != "200" ]]; then
    echo "$vid,unknown,unknown,$get_code,get_failed" >> "$log_csv"
    continue
  fi

  old_priv=$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); items=d.get("items",[]); print(items[0]["status"].get("privacyStatus","") if items else "")' "$meta_json")
  kids=$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); items=d.get("items",[]); print(items[0]["status"].get("madeForKids", False) if items else "")' "$meta_json")

  if [[ -z "$old_priv" ]]; then
    echo "$vid,missing,unknown,200,not_found_or_inaccessible" >> "$log_csv"
    continue
  fi

  if [[ "$kids" == "True" ]]; then
    echo "$vid,$old_priv,True,200,skipped_made_for_kids" >> "$log_csv"
    continue
  fi

  if [[ "$old_priv" == "public" ]]; then
    echo "$vid,public,False,200,already_public" >> "$log_csv"
    continue
  fi

  payload_json="$workdir/put_${vid}.json"
  resp_json="$workdir/resp_${vid}.json"

  python3 - "$meta_json" "$payload_json" "$vid" <<'PY'
import json, sys
src, dst, vid = sys.argv[1], sys.argv[2], sys.argv[3]
item = json.load(open(src))["items"][0]
sn = item["snippet"]
st = item["status"]
body = {
    "id": vid,
    "snippet": {
        "title": sn["title"],
        "description": sn.get("description", ""),
        "categoryId": sn.get("categoryId", "22"),
    },
    "status": {
        "privacyStatus": "public",
        "selfDeclaredMadeForKids": bool(st.get("selfDeclaredMadeForKids", False)),
    },
}
with open(dst, "w") as f:
    json.dump(body, f)
PY

  put_code=$(curl -s -o "$resp_json" -w "%{http_code}" -X PUT \
    -H "Authorization: Bearer $YT_ACCESS_TOKEN" \
    -H "Content-Type: application/json" \
    -d @"$payload_json" \
    "https://youtube.googleapis.com/youtube/v3/videos?part=snippet,status")

  if [[ "$put_code" == "200" ]]; then
    echo "$vid,$old_priv,False,200,updated_to_public" >> "$log_csv"
  else
    err_reason=$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); errs=d.get("error",{}).get("errors",[]); print(errs[0].get("reason","api_error") if errs else "api_error")' "$resp_json")
    echo "$vid,$old_priv,False,$put_code,failed_${err_reason}" >> "$log_csv"
  fi
done < "$ids_file"

echo "=== Audit Complete ==="
column -t -s ',' "$log_csv" | tail -n 30
echo "Full log saved to: $log_csv"
