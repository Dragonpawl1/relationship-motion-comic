#!/usr/bin/env bash
set -euo pipefail

output_dir="assets/motion/v7"
mkdir -p "$output_dir"

# Interpolate Luma's 16 released poses to genuine per-frame motion. Padding
# before interpolation gives the filter enough look-ahead to preserve the
# final pose while producing exactly 120 output frames.
ffmpeg -hide_banner -loglevel error -y \
  -framerate 4 -start_number 0 -i "assets/motion/v4/luma-wait-wave-frames/frame-%02d.png" \
  -f lavfi -i "color=c=#00B140:s=628x628:r=30:d=4" \
  -filter_complex "[0:v]setpts=N/(4*TB),tpad=stop_mode=clone:stop_duration=0.6,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=120,setpts=N/(30*TB)[sprite];[1:v][sprite]overlay=0:0:shortest=1,format=yuv420p[v]" \
  -map "[v]" -an -r 30 -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart \
  "$output_dir/luma-wait-wave.mp4"

# Frame 01 contains a detached white fragment. Use the clean opening pose and
# frames 02-09, interpolate the approach at 30 fps, and hold the completed hug
# for less than one second. The 3.23 s active section exceeds the 70% motion
# coverage gate for the four-second scene.
ffmpeg -hide_banner -loglevel error -y \
  -framerate 4 -start_number 0 -i "assets/motion/v4/couple-hug-frames/frame-%02d.png" \
  -f lavfi -i "color=c=#00B140:s=628x628:r=30:d=4" \
  -filter_complex "[0:v]select='eq(n,0)+between(n,2,9)',setpts=N/(2.2857143*TB),tpad=stop_mode=clone:stop_duration=0.6,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir,tpad=stop_mode=clone:stop_duration=2,trim=end_frame=120,setpts=N/(30*TB)[sprite];[1:v][sprite]overlay=0:0:shortest=1,format=yuv420p[v]" \
  -map "[v]" -an -r 30 -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart \
  "$output_dir/couple-hug.mp4"

for file in "$output_dir/luma-wait-wave.mp4" "$output_dir/couple-hug.mp4"; do
  ffprobe -v error -select_streams v:0 \
    -show_entries stream=width,height,r_frame_rate,avg_frame_rate,nb_frames,duration \
    -of default=nw=1 "$file"
done

