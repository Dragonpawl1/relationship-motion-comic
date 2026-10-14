#!/usr/bin/env bash
set -euo pipefail

file="assets/audio/v4/foley/waiting-foot-taps-v9.mp3"
test -s "$file"
test "$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$file")" = "mp3"
test "$(ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of csv=p=0 "$file")" = "48000"
test "$(ffprobe -v error -select_streams a:0 -show_entries stream=channels -of csv=p=0 "$file")" = "1"
duration="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$file")"
awk -v duration="$duration" 'BEGIN { exit !(duration >= 4 && duration <= 4.05) }'
ffmpeg -v error -xerror -i "$file" -f null -

echo "foley-v9-four-taps: PASS"
