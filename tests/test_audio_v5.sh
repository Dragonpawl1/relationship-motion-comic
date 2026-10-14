#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
work_dir="$(mktemp -d)"
trap 'rm -rf "$work_dir"' EXIT

music="$project_root/assets/audio/v5/music/soft-lofi-piano-mastered-cc0.mp3"
walk="$project_root/assets/audio/v4/foley/walking-in-socks.mp3"
rustle="$project_root/assets/audio/v4/foley/clothing-rustle.mp3"
mix="$work_dir/waiting-by-the-door-v7.wav"

ffmpeg -hide_banner -loglevel error -y -stream_loop -1 -i "$music" \
  -i "$walk" -i "$walk" -i "$rustle" -i "$rustle" \
  -filter_complex "[0:a]atrim=0:12,asetpts=PTS-STARTPTS,volume=0.8,afade=t=in:st=0:d=0.5,afade=t=out:st=11.3:d=0.7[m];[1:a]atrim=0:3.2,asetpts=PTS-STARTPTS,volume=1.2,adelay=350|350[f1];[2:a]atrim=0:2.4,asetpts=PTS-STARTPTS,volume=0.9,adelay=4600|4600[f2];[3:a]atrim=0:1.15,asetpts=PTS-STARTPTS,volume=1.0,adelay=5100|5100[f3];[4:a]atrim=0:1.15,asetpts=PTS-STARTPTS,volume=1.4,adelay=8850|8850[f4];[m][f1][f2][f3][f4]amix=inputs=5:normalize=0,atrim=0:12,alimiter=limit=0.891251:attack=5:release=50[out]" \
  -map '[out]' -ar 48000 -ac 2 -c:a pcm_s24le "$mix"

duration="$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$mix")"
analysis="$(ffmpeg -hide_banner -nostats -i "$mix" -af ebur128=peak=true -f null - 2>&1)"
lufs="$(sed -n 's/^    I:[[:space:]]*\([-0-9.]*\) LUFS/\1/p' <<<"$analysis" | tail -n 1)"
true_peak="$(sed -n 's/^    Peak:[[:space:]]*\([-0-9.]*\) dBFS/\1/p' <<<"$analysis" | tail -n 1)"

awk -v value="$duration" 'BEGIN { exit !(value >= 11.999 && value <= 12.001) }'
awk -v value="$lufs" 'BEGIN { exit !(value >= -17 && value <= -15) }'
awk -v value="$true_peak" 'BEGIN { exit !(value <= -1) }'

printf 'audio-v8 private-asset mix: PASS (duration=%ss, integrated=%s LUFS, true_peak=%s dBTP)\n' "$duration" "$lufs" "$true_peak"
