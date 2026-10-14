#!/usr/bin/env bash
set -euo pipefail

output_dir="assets/motion/v8"
mkdir -p "$output_dir"

convert_sharp_60fps() {
  local source_file=$1
  local output_file=$2
  ffmpeg -hide_banner -loglevel error -y \
    -i "$source_file" \
    -vf "fps=60:round=near,trim=end_frame=240,setpts=N/(60*TB)" \
    -an -r 60 -fps_mode cfr -c:v libx264 -preset slow -crf 16 \
    -pix_fmt yuv420p -movflags +faststart \
    "$output_file"
}

convert_sharp_60fps "assets/motion/v6/moki-walk.mp4" "$output_dir/moki-walk.mp4"
convert_sharp_60fps "assets/motion/v7/luma-wait-wave.mp4" "$output_dir/luma-wait-wave.mp4"
convert_sharp_60fps "assets/motion/v7/couple-hug.mp4" "$output_dir/couple-hug.mp4"

for file in "$output_dir"/*.mp4; do
  ffprobe -v error -select_streams v:0 \
    -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,duration \
    -of default=nw=1 "$file"
done
