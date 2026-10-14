#!/usr/bin/env bash
set -euo pipefail

output_dir="assets/motion/v9"
mkdir -p "$output_dir"

# Scene 1 is already the user-approved sharp motion. Re-encode it into the
# immutable v9 release path without synthesizing intermediate pictures.
ffmpeg -hide_banner -loglevel error -y -i "assets/motion/v8/moki-walk.mp4" -vf "fps=60:round=near,trim=end_frame=240,setpts=N/(60*TB)" -an -r 60 -fps_mode cfr -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart "$output_dir/moki-walk.mp4"

# Preserve every approved Luma drawing as a crisp stop-motion pose. The old v7
# path used optical flow and produced blended faces and double contours.
ffmpeg -hide_banner -loglevel error -y -framerate 4 -start_number 0 -i "assets/motion/v4/luma-wait-wave-frames/frame-%02d.png" -f lavfi -i "color=c=#00B140:s=628x628:r=60:d=4" -filter_complex "[0:v]fps=60:round=near,trim=end_frame=240,setpts=N/(60*TB)[sprite];[1:v][sprite]overlay=0:0:shortest=1,format=yuv420p[v]" -map "[v]" -an -r 60 -fps_mode cfr -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart "$output_dir/luma-wait-wave.mp4"

# Use the clean opening pose plus frames 02-09. Each source pose remains sharp;
# the completed hug is held through the end of the scene. No optical-flow frames.
ffmpeg -hide_banner -loglevel error -y -framerate 4 -start_number 0 -i "assets/motion/v4/couple-hug-frames/frame-%02d.png" -f lavfi -i "color=c=#00B140:s=628x628:r=60:d=4" -filter_complex "[0:v]select='eq(n,0)+between(n,2,9)',setpts=N/(2.8125*TB),fps=60:round=near,tpad=stop_mode=clone:stop_duration=1.0,trim=end_frame=240,setpts=N/(60*TB)[sprite];[1:v][sprite]overlay=0:0:shortest=1,format=yuv420p[v]" -map "[v]" -an -r 60 -fps_mode cfr -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart "$output_dir/couple-hug.mp4"

for file in "$output_dir"/*.mp4; do
  ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,duration -of default=nw=1 "$file"
done
