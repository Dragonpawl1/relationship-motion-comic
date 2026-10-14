#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source_file="$project_root/assets/audio/v4/music/soft-lofi-piano-cc0.mp3"
output_dir="$project_root/assets/audio/v5/music"
output_file="$output_dir/soft-lofi-piano-mastered-cc0.mp3"

mkdir -p "$output_dir"

# The renderer plays this master at 0.8x.  A -14 LUFS source therefore lands
# near -16 LUFS after the renderer gain and short edge fades.  Two-pass EBU
# R128 normalization keeps the result deterministic and caps true peak at
# -1 dBTP before the final provider encode.
measurement="$(ffmpeg -hide_banner -nostats -i "$source_file" \
  -af loudnorm=I=-14:TP=-1:LRA=7:print_format=json -f null - 2>&1)"

input_i="$(sed -n 's/.*"input_i" : "\([^"]*\)".*/\1/p' <<<"$measurement")"
input_tp="$(sed -n 's/.*"input_tp" : "\([^"]*\)".*/\1/p' <<<"$measurement")"
input_lra="$(sed -n 's/.*"input_lra" : "\([^"]*\)".*/\1/p' <<<"$measurement")"
input_thresh="$(sed -n 's/.*"input_thresh" : "\([^"]*\)".*/\1/p' <<<"$measurement")"
target_offset="$(sed -n 's/.*"target_offset" : "\([^"]*\)".*/\1/p' <<<"$measurement")"

test -n "$input_i"
test -n "$input_tp"
test -n "$input_lra"
test -n "$input_thresh"
test -n "$target_offset"

ffmpeg -hide_banner -loglevel error -y -i "$source_file" \
  -af "loudnorm=I=-14:TP=-1:LRA=7:measured_I=$input_i:measured_TP=$input_tp:measured_LRA=$input_lra:measured_thresh=$input_thresh:offset=$target_offset:linear=true:print_format=summary" \
  -ar 48000 -ac 2 -codec:a libmp3lame -b:a 192k "$output_file"

echo "$output_file"
