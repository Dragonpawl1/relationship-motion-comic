#!/usr/bin/env bash
set -euo pipefail

output_dir="assets/motion/v6"
mkdir -p "$output_dir"

render_motion() {
  local input_pattern=$1
  local input_fps=$2
  local frame_count=$3
  local hold_seconds=$4
  local output_file=$5
  local active_seconds
  active_seconds=$(awk -v count="$frame_count" -v fps="$input_fps" 'BEGIN { printf "%.6f", count / fps }')

  ffmpeg -hide_banner -loglevel error -y \
    -framerate "$input_fps" -start_number 0 -i "$input_pattern" \
    -f lavfi -i "color=c=#00B140:s=628x628:r=${input_fps}:d=${active_seconds}" \
    -filter_complex "[1:v][0:v]overlay=0:0:shortest=1,format=yuv420p,fps=30:round=up,tpad=stop_mode=clone:stop_duration=4,trim=end_frame=120,setpts=N/(30*TB)[v]" \
    -map "[v]" -an -r 30 -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart \
    "$output_file"
}

render_motion "assets/motion/v4/moki-walk-frames/frame-%02d.png" 5.333333 16 1.0 "$output_dir/moki-walk.mp4"
render_motion "assets/motion/v4/luma-wait-wave-frames/frame-%02d.png" 4 16 0 "$output_dir/luma-wait-wave.mp4"
render_motion "assets/motion/v4/couple-hug-frames/frame-%02d.png" 4 10 1.5 "$output_dir/couple-hug.mp4"

for file in "$output_dir"/*.mp4; do
  ffprobe -v error -select_streams v:0 \
    -show_entries stream=width,height,r_frame_rate,avg_frame_rate,nb_frames,duration \
    -of default=nw=1 "$file"
done
