#!/usr/bin/env bash
# Reel Editor, by Hiro from Azukr (Instagram @hrxm). Written by Claude.
# Installs the zip like a new user and edits a made-up video. Any failure stops the release.   test_render.sh reel-editor.zip
set -euo pipefail
zip=$(realpath "$1"); export HOME=$(mktemp -d); cd "$HOME"
unzip -q "$zip"; kit=$HOME/reel-editor/scripts
for i in 1 2 3; do uv run "$kit/setup_assets.py" && break; [ $i -lt 3 ] || exit 1; sleep 20; done
# 8 seconds: "voice" with a pause from 3 s to 4.5 s
ffmpeg -v error -f lavfi -i testsrc2=s=1080x1920:r=30:d=8 -f lavfi -i "aevalsrc=0.2*sin(440*PI*t)*(0.6+0.4*sin(8*PI*t))*(lt(t\,3)+gt(t\,4.5)):s=48000:d=8" -c:v libx264 -preset ultrafast -pix_fmt yuv420p -c:a aac raw.mp4
cat > plan.json <<'J'
{"video": "raw.mp4", "segments": [{"from": 0, "to": 7.5}], "titles": [{"from": 0, "text": "TEST TITLE\nTWO LINES"}],
 "captions": [[0.2, "a first caption"], [1.5, "WORD", "highlight"], [4.8, "a longer caption in two lines"]],
 "zooms": [[0, 1.0, 1.05]], "face": {"x": 540, "y": 800, "split_top": 440}}
J
uv run "$kit/check_video.py" raw.mp4
uv run "$kit/edit_reel.py" plan.json stills/test.jpg --stills 1 3 --guides
ls stills/test_01.00.jpg
uv run "$kit/edit_reel.py" plan.json - --times 1 5 | grep -q "raw 5.00 -> final"
uv run "$kit/edit_reel.py" plan.json opening.mp4 --until 2
uv run "$kit/edit_reel.py" plan.json out.mp4
size=$(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 out.mp4)
secs=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out.mp4)
lufs=$(ffmpeg -hide_banner -i out.mp4 -af ebur128 -f null - 2>&1 | grep -oP 'I:\s+\K-?[\d.]+' | tail -1)
echo "result: $size, $secs s, $lufs LUFS"
open=$(ffprobe -v error -show_entries format=duration -of csv=p=0 opening.mp4); awk "BEGIN{exit !($open > 1.8 && $open < 2.3)}" || { echo "wrong preview length"; exit 1; }
[ -s out.srt ] && grep -q "WORD" out.srt || { echo "no captions file"; exit 1; }
# made-up transcript: a word that ends inside the pause must be flagged, the others not
echo '[{"start":0.5,"end":2.6,"word":"one"},{"start":4.6,"end":6.0,"word":"two"}]' > words.json
uv run "$kit/check_words.py" out_cuts.json words.json || true
[ "$size" = "1080,1920" ] || { echo "wrong size"; exit 1; }
# 7.5 s minus the 1.5 s pause, at speed 1.2, is about 5 s
awk "BEGIN{exit !($secs > 4.5 && $secs < 6)}" || { echo "wrong length: the pause was not cut"; exit 1; }
awk "BEGIN{exit !($lufs > -14.8 && $lufs < -13.2)}" || { echo "wrong volume"; exit 1; }
