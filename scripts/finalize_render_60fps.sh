#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "usage: $0 SOURCE_MP4 OUTPUT_MP4" >&2
  exit 64
fi

source_mp4=$1
output_mp4=$2

command -v ffmpeg >/dev/null
command -v ffprobe >/dev/null
test -s "$source_mp4"

mkdir -p "$(dirname "$output_mp4")"
source_duration=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$source_mp4")

# JSON2Video currently returns 25 fps even when the movie payload requests 60.
# Generate a constant 60 fps review master with motion-compensated intermediate
# frames. Scene cuts are detected so interpolation does not blend two scenes.
ffmpeg -hide_banner -loglevel error -y \
  -i "$source_mp4" \
  -map 0:v:0 -map '0:a?' \
  -vf "tpad=stop_mode=clone:stop_duration=1,minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff:scd_threshold=10" \
  -fps_mode cfr \
  -t "$source_duration" \
  -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p \
  -c:a aac -b:a 192k \
  -movflags +faststart \
  "$output_mp4"

r_frame_rate=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$output_mp4")
avg_frame_rate=$(ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of csv=p=0 "$output_mp4")
frames=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$output_mp4")
duration=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$output_mp4")

if [[ $r_frame_rate != "60/1" || $avg_frame_rate != "60/1" ]]; then
  echo "final encoder rejected output: r_frame_rate=$r_frame_rate, avg_frame_rate=$avg_frame_rate" >&2
  exit 65
fi

expected=$(awk -v duration="$duration" 'BEGIN { printf "%.0f", duration * 60 }')
delta=$((frames - expected))
(( delta < 0 )) && delta=$((-delta))
if (( delta > 1 )); then
  echo "final encoder rejected output: frames=$frames expected=$expected duration=$duration" >&2
  exit 66
fi

echo "final-60fps: PASS fps=60/1 frames=$frames duration=$duration"
