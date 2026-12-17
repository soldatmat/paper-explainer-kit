#!/usr/bin/env bash
# Render the film end to end: narration -> frames -> MP4.
#
#   tools/render.sh path/to/project/video            full render
#   tools/render.sh path/to/project/video --keep     keep frames/ afterwards
#
# Frames are deleted when done unless --keep is given; they run to hundreds of
# megabytes and are reproducible from scenes.html + timeline.json at any time.
set -euo pipefail

DIRECTORY="${1:-.}"
KEEP="${2:-}"
TOOLS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIRECTORY="$(cd "$DIRECTORY" && pwd)"

command -v ffmpeg >/dev/null || { echo "ffmpeg is not installed"; exit 1; }

echo "==> narration and timeline"
python3 "$TOOLS/build_audio.py" "$DIRECTORY"

echo "==> frames"
python3 "$TOOLS/capture.py" "$DIRECTORY"

echo "==> encoding"
FPS="$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['fps'])" "$DIRECTORY/timeline.json")"
OUT="$DIRECTORY/explainer.mp4"
ffmpeg -y -loglevel error \
  -framerate "$FPS" -i "$DIRECTORY/frames/%05d.jpg" \
  -i "$DIRECTORY/narration.wav" \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest "$OUT"

if [ "$KEEP" != "--keep" ]; then rm -rf "$DIRECTORY/frames"; fi

echo
echo "wrote $OUT"
ffprobe -v error -show_entries format=duration \
  -show_entries stream=codec_type,width,height \
  -of default=noprint_wrappers=1 "$OUT"
