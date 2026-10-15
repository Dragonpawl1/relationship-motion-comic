#!/usr/bin/env bash
set -euo pipefail

build_script="scripts/build_motion_v11_opaque_crisp60.sh"
! grep -q "minterpolate" "$build_script"
! grep -q "eval" "$build_script"
grep -q -- "-size 778x778" "$build_script"
grep -q -- "-crf 10" "$build_script"

for file in assets/motion/v11/moki-walk.mp4 assets/motion/v11/luma-wait-wave.mp4 assets/motion/v11/couple-hug.mp4; do
  test -s "$file"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$file")" = "60/1"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of csv=p=0 "$file")" = "60/1"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$file")" = "240"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$file")" = "4.000000"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$file")" = "778x778"
  ffmpeg -v error -xerror -i "$file" -an -f null -
done

for frame in assets/motion/v11/normalized/moki/frame-[0-9][0-9].png assets/motion/v11/normalized/luma/frame-[0-9][0-9].png; do
  height="$(convert "$frame" -fuzz 10% -transparent '#00B140' -trim -format '%h' info:)"
  awk -v height="$height" 'BEGIN { exit !(height >= 642 && height <= 644) }'
done
for frame in assets/motion/v11/normalized/hug/frame-[0-9][0-9].png; do
  height="$(convert "$frame" -fuzz 10% -transparent '#00B140' -trim -format '%h' info:)"
  awk -v height="$height" 'BEGIN { exit !(height >= 621 && height <= 625) }'
done

echo "motion-v11-opaque-crisp60-native-size: PASS"
