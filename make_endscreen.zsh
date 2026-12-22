#!/usr/bin/env zsh
# https://ffmpeg.org/ffmpeg-filters.html
set -e

basebuild="$HOME/raylife/movie_build"
readydir="$basebuild/movie_ready"
endclip="$readydir/endscreen_hook.mp4"

mkdir -p "$readydir"

ffmpeg -y -f lavfi -i "color=c=0x090d16:s=1920x1080:r=30:d=5" \
  -f lavfi -i "sine=frequency=523.25:sample_rate=48000:duration=5" \
  -t 5 \
  -vf "drawbox=x=120:y=160:w=1680:h=760:color=0x00e5ff@0.18:t=fill,\
drawbox=x=120:y=160:w=1680:h=760:color=0x00e5ff@0.85:t=8,\
drawbox=x=220:y=290:w=1480:h=130:color=0xff9e00@0.85:t=fill,\
drawbox=x=220:y=460:w=1480:h=130:color=0x00f5d4@0.85:t=fill,\
drawbox=x=220:y=630:w=1480:h=150:color=0x111827@0.92:t=fill,\
drawbox=x=220:y=630:w=1480:h=150:color=0xffffff@0.60:t=4,\
format=yuv420p" \
  -af "afade=t=in:st=0:d=0.3,afade=t=out:st=4.4:d=0.6" \
  -c:v libx264 -preset fast -crf 18 -g 30 \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart \
  -shortest "$endclip"

xattr -cr "$endclip" 2>/dev/null || true
chmod 644 "$endclip"

echo "=== Endscreen Hook Ready ==="
ls -lh "$endclip"
