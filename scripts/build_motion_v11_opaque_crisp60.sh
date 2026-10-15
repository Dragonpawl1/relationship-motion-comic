#!/usr/bin/env bash
set -euo pipefail

source_root="assets/motion/v4"
output_root="assets/motion/v11"
normalized_root="$output_root/normalized"
mkdir -p "$normalized_root/moki" "$normalized_root/luma" "$normalized_root/hug"
find "$normalized_root" -type f -name '*.tmp.png' -delete

normalize_frame() {
  local source_path="$1"
  local output_path="$2"
  local target_height="$3"
  local temporary_path="${output_path}.tmp.png"
  convert -size 778x778 xc:'#00B140' \
    \( "$source_path" -trim +repage -filter Lanczos -resize "x${target_height}" \) \
    -gravity south -geometry +0+47 -composite \
    -depth 8 "PNG24:${temporary_path}"
  test -s "$temporary_path"
  identify "$temporary_path" >/dev/null
  mv "$temporary_path" "$output_path"
}

# Build at the exact 778x778 delivery size. The previous 628px master was
# enlarged by the renderer and made Moki visibly soft.
for frame in "$source_root"/moki-walk-frames/frame-*.png; do
  normalize_frame "$frame" "$normalized_root/moki/$(basename "$frame")" 644
done
for frame in "$source_root"/luma-wait-wave-frames/frame-*.png; do
  normalize_frame "$frame" "$normalized_root/luma/$(basename "$frame")" 644
done
for frame in "$source_root"/couple-hug-frames/frame-*.png; do
  normalize_frame "$frame" "$normalized_root/hug/$(basename "$frame")" 625
done

# High-quality 4:2:0 remains broadly decoder-compatible. A tight hard key in
# the render contract prevents Luma's white fur from becoming translucent.
ffmpeg -hide_banner -loglevel error -y \
  -framerate 4 -start_number 0 -i "$normalized_root/moki/frame-%02d.png" \
  -vf "fps=60:round=near,trim=end_frame=240,setpts=N/(60*TB)" \
  -an -r 60 -fps_mode cfr -c:v libx264 -preset slow -tune animation -crf 10 \
  -pix_fmt yuv420p -movflags +faststart "$output_root/moki-walk.mp4"

write_timed_sequence() {
  local list_path="$1"
  shift
  : > "$list_path"
  while [ "$#" -gt 1 ]; do
    printf "file '%s'\nduration %s\n" "$(realpath "$1")" "$2" >> "$list_path"
    shift 2
  done
  printf "file '%s'\n" "$(realpath "$1")" >> "$list_path"
}

luma_list="$output_root/luma-natural.concat"
write_timed_sequence "$luma_list" \
  "$normalized_root/luma/frame-00.png" 0.20 \
  "$normalized_root/luma/frame-01.png" 0.20 \
  "$normalized_root/luma/frame-02.png" 0.30 \
  "$normalized_root/luma/frame-03.png" 0.20 \
  "$normalized_root/luma/frame-02.png" 0.45 \
  "$normalized_root/luma/frame-04.png" 0.25 \
  "$normalized_root/luma/frame-06.png" 0.35 \
  "$normalized_root/luma/frame-08.png" 0.35 \
  "$normalized_root/luma/frame-10.png" 0.70 \
  "$normalized_root/luma/frame-12.png" 0.25 \
  "$normalized_root/luma/frame-13.png" 0.25 \
  "$normalized_root/luma/frame-14.png" 0.25 \
  "$normalized_root/luma/frame-15.png" 0.25 \
  "$normalized_root/luma/frame-15.png"
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$luma_list" \
  -vf "fps=60:round=near,trim=end_frame=240,setpts=N/(60*TB)" \
  -an -r 60 -fps_mode cfr -c:v libx264 -preset slow -tune animation -crf 10 \
  -pix_fmt yuv420p -movflags +faststart "$output_root/luma-wait-wave.mp4"

hug_list="$output_root/hug-natural.concat"
write_timed_sequence "$hug_list" \
  "$normalized_root/hug/frame-00.png" 0.55 \
  "$normalized_root/hug/frame-01.png" 0.40 \
  "$normalized_root/hug/frame-03.png" 0.40 \
  "$normalized_root/hug/frame-05.png" 0.40 \
  "$normalized_root/hug/frame-07.png" 0.45 \
  "$normalized_root/hug/frame-09.png" 1.80 \
  "$normalized_root/hug/frame-09.png"
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$hug_list" \
  -vf "fps=60:round=near,trim=end_frame=240,setpts=N/(60*TB)" \
  -an -r 60 -fps_mode cfr -c:v libx264 -preset slow -tune animation -crf 10 \
  -pix_fmt yuv420p -movflags +faststart "$output_root/couple-hug.mp4"

for file in "$output_root"/*.mp4; do
  ffprobe -v error -select_streams v:0 \
    -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,duration \
    -of default=nw=1 "$file"
done
