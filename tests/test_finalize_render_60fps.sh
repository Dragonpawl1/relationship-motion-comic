#!/usr/bin/env bash
set -euo pipefail

repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tmp_dir=$(mktemp -d)
trap 'rm -rf "$tmp_dir"' EXIT

ffmpeg -hide_banner -loglevel error -y \
  -f lavfi -i 'testsrc2=size=320x568:rate=25:duration=1' \
  -f lavfi -i 'sine=frequency=440:sample_rate=48000:duration=1' \
  -c:v libx264 -pix_fmt yuv420p -c:a aac "$tmp_dir/source.mp4"

bash "$repo_root/scripts/finalize_render_60fps.sh" \
  "$tmp_dir/source.mp4" "$tmp_dir/final.mp4"

test "$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$tmp_dir/final.mp4")" = '60/1'
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of csv=p=0 "$tmp_dir/final.mp4")" = '60/1'
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$tmp_dir/final.mp4")" = '60'

echo 'finalize-render-60fps-test: PASS'
