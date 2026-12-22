#!/usr/bin/env zsh
# https://ffmpeg.org/ffmpeg-filters.html
set -e

basebuild="$HOME/raylife/movie_build"
readydir="$basebuild/movie_ready"
tmpdir="$basebuild/end_work"
main_in="$readydir/assembled_movie.mp4"
hook_in="$readydir/endscreen_hook.mp4"
final_out="$readydir/assembled_movie_with_hook.mp4"

if [ ! -f "$main_in" ]; then
  echo "Missing main movie: $main_in"
  exit 1
fi

if [ ! -f "$hook_in" ]; then
  "$HOME/raylife/make_endscreen.zsh"
fi

rm -rf "$tmpdir"
mkdir -p "$tmpdir"

ffmpeg -y -i "$main_in" \
  -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black,fps=30,format=yuv420p" \
  -af "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo" \
  -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  "$tmpdir/main_norm.mp4"

ffmpeg -y -i "$hook_in" \
  -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black,fps=30,format=yuv420p" \
  -af "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo" \
  -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  "$tmpdir/hook_norm.mp4"

printf "file '%s'\nfile '%s'\n" "$tmpdir/main_norm.mp4" "$tmpdir/hook_norm.mp4" > "$tmpdir/list.txt"

ffmpeg -y -f concat -safe 0 -i "$tmpdir/list.txt" \
  -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart \
  "$final_out"

cp "$final_out" "$main_in"
rm -rf "$tmpdir"

xattr -cr "$main_in" 2>/dev/null || true
chmod 644 "$main_in"

osascript -e 'tell application "QuickTime Player" to quit' 2>/dev/null || true
sleep 0.5
open -a "QuickTime Player" "$main_in"

echo "=== Movie With Endscreen Ready ==="
ls -lh "$main_in"
