#!/usr/bin/env bash
set -euo pipefail

build_script="scripts/build_motion_v10_natural60.sh"
! grep -q "minterpolate" "$build_script"

for file in assets/motion/v10/moki-walk.mp4 assets/motion/v10/luma-wait-wave.mp4 assets/motion/v10/couple-hug.mp4; do
  test -s "$file"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$file")" = "60/1"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of csv=p=0 "$file")" = "60/1"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$file")" = "240"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$file")" = "4.000000"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$file")" = "628x628"
  ffmpeg -v error -xerror -i "$file" -an -f null -
done

for frame in assets/motion/v10/normalized/moki/frame-*.png assets/motion/v10/normalized/luma/frame-*.png; do
  height="$(convert "$frame" -fuzz 10% -transparent '#00B140' -trim -format '%h' info:)"
  awk -v height="$height" 'BEGIN { exit !(height >= 518 && height <= 520) }'
done
for frame in assets/motion/v10/normalized/hug/frame-*.png; do
  height="$(convert "$frame" -fuzz 10% -transparent '#00B140' -trim -format '%h' info:)"
  awk -v height="$height" 'BEGIN { exit !(height >= 503 && height <= 505) }'
done

echo "motion-v10-natural60-fixed-scale: PASS"
