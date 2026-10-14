#!/usr/bin/env bash
set -euo pipefail

source_file="assets/audio/v4/foley/walking-in-socks.mp3"
output_file="assets/audio/v4/foley/waiting-foot-taps-v9.mp3"

# Extract one clean soft foot contact and place four discrete taps exactly at
# the visible raised-foot poses: 0.25, 0.75, 3.00 and 3.50 seconds.
ffmpeg -hide_banner -loglevel error -y -i "$source_file" -filter_complex "[0:a]atrim=start=0.68:end=0.84,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.01,afade=t=out:st=0.12:d=0.04,volume=4,asplit=4[t1][t2][t3][t4];[t1]adelay=250|250[a1];[t2]adelay=750|750[a2];[t3]adelay=3000|3000[a3];[t4]adelay=3500|3500[a4];anullsrc=r=48000:cl=mono:d=4[s];[s][a1][a2][a3][a4]amix=inputs=5:normalize=0,atrim=duration=4,alimiter=limit=0.85[out]" -map "[out]" -ar 48000 -ac 1 -c:a libmp3lame -b:a 128k "$output_file"

ffprobe -v error -show_entries format=duration,size:stream=codec_name,sample_rate,channels -of default=nw=1 "$output_file"
