#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 3 ]; then
  echo "usage: $0 <sprite-sheet.png> <output-dir> <slug>" >&2
  exit 64
fi

source_sheet=$1
output_dir=$2
slug=$3
work_dir="${output_dir}/${slug}-frames"
clean_sheet="${output_dir}/${slug}-transparent.png"

mkdir -p "$work_dir"
rm -f "$work_dir"/frame-*.png "$work_dir"/frame-*.png~

# The generator can render its transparency preview as a very light checkerboard.
# Flood filling from the outer border removes only that connected background;
# black character outlines protect enclosed white fur and clothing details.
convert "$source_sheet" \
  -alpha on \
  -bordercolor white -border 1 \
  -fuzz 12% -fill none -draw 'color 0,0 floodfill' \
  -shave 1x1 \
  -resize 1256x1256! \
  "$clean_sheet"

convert "$clean_sheet" -crop 314x314 +adjoin "${work_dir}/frame-%02d.png"

minimum_area=120
# The waiting/waving source contains deliberate red/grey motion-guide marks
# outside the character. They are not animation content and must not survive
# into the transparent delivery frames.
if [ "$slug" = "luma-wait-wave" ]; then
  minimum_area=2000
fi

python scripts/clean_alpha_components.py \
  "$work_dir"/frame-*.png \
  --minimum-area "$minimum_area" \
  --resize 628

# Normalize generated cell registration to one stable bottom-center anchor.
# Whole-layer translation is added by the renderer, never baked into the cycle.
python scripts/normalize_character_registration.py \
  "$work_dir"/frame-*.png

for frame in "$work_dir"/frame-*.png; do
  channels=$(identify -format '%[channels]' "$frame")
  dimensions=$(identify -format '%wx%h' "$frame")
  case "$channels" in
    *a*) ;;
    *) echo "missing alpha channel: $frame" >&2; exit 65 ;;
  esac
  if [ "$dimensions" != "628x628" ]; then
    echo "invalid frame dimensions ${dimensions}: $frame" >&2
    exit 66
  fi
done

ffmpeg -hide_banner -loglevel error -y \
  -framerate 12 \
  -i "${work_dir}/frame-%02d.png" \
  -c:v libvpx-vp9 \
  -lossless 1 \
  -g 1 \
  -pix_fmt yuva420p \
  -auto-alt-ref 0 \
  -metadata:s:v:0 alpha_mode=1 \
  "${output_dir}/${slug}.webm"

# Make's Supabase module does not accept video/webm. The delivery copy uses a
# mathematically flat chroma plate; JSON2Video removes it on the video layer.
ffmpeg -hide_banner -loglevel error -y \
  -framerate 12 \
  -i "${work_dir}/frame-%02d.png" \
  -filter_complex \
    "color=c=0x00B140:s=628x628:r=12[bg];[bg][0:v]overlay=shortest=1:format=auto,format=yuv420p" \
  -frames:v 16 \
  -c:v libx264 \
  -preset slow \
  -crf 12 \
  -g 1 \
  -movflags +faststart \
  "${output_dir}/${slug}.mp4"

identify -format '%f %wx%h %[channels]\n' "$clean_sheet"
ffprobe -v error \
  -count_frames \
  -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames:stream_tags=alpha_mode \
  -of default=noprint_wrappers=1 \
  "${output_dir}/${slug}.webm"
ffprobe -v error \
  -count_frames \
  -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames \
  -of default=noprint_wrappers=1 \
  "${output_dir}/${slug}.mp4"
