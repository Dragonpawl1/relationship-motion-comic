#!/usr/bin/env bash
set -euo pipefail

for file in assets/motion/v8/moki-walk.mp4 assets/motion/v8/luma-wait-wave.mp4 assets/motion/v8/couple-hug.mp4; do
  test -s "$file"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$file")" = "60/1"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of csv=p=0 "$file")" = "60/1"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$file")" = "240"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$file")" = "4.000000"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$file")" = "628x628"
done

echo "motion-v8-60fps: PASS"
