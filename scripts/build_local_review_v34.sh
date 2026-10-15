#!/usr/bin/env bash
set -euo pipefail

output="Moki_Luma_v34_NATURAL60_FIXED_SCALE_REVIEW.mp4"
work_dir="$(mktemp -d)"
font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
trap 'rm -rf "$work_dir"' EXIT

common_text="drawtext=fontfile=${font}:text='MOKI':fontcolor=#2A1A12:fontsize=34:box=1:boxcolor=#F29A3D:boxborderw=10:x=90:y=130,drawtext=fontfile=${font}:text='Back so soon?':fontcolor=#0B1F59:fontsize=68:x=90:y=220,drawtext=fontfile=${font}:text='Missing me':fontcolor=#FF6B61:fontsize=78:x=90:y=308,drawtext=fontfile=${font}:text='already, Luma?':fontcolor=#0B1F59:fontsize=68:x=90:y=396"
ffmpeg -hide_banner -loglevel error -y -loop 1 -t 4 -i assets/backgrounds/v4/apartment_entrance.png -i assets/motion/v10/moki-walk.mp4 \
  -filter_complex "[0:v]scale=1080:1920[bg];[1:v]chromakey=0x00B140:0.18:0.06,scale=778:778[m];[bg][m]overlay=x='248-194*t/4':y=918:shortest=1,${common_text},fps=60,format=yuv420p[v]" \
  -map "[v]" -an -t 4 -r 60 -c:v libx264 -preset medium -crf 18 "$work_dir/scene1.mp4"

luma_text="drawtext=fontfile=${font}:text='LUMA':fontcolor=#2A1A12:fontsize=34:box=1:boxcolor=white:boxborderw=10:x=90:y=130,drawtext=fontfile=${font}:text='Took your time!':fontcolor=#0B1F59:fontsize=68:x=90:y=220,drawtext=fontfile=${font}:text='I thought':fontcolor=#FF6B61:fontsize=78:x=90:y=308,drawtext=fontfile=${font}:text='you got lost!':fontcolor=#0B1F59:fontsize=68:x=90:y=396"
ffmpeg -hide_banner -loglevel error -y -loop 1 -t 4 -i assets/backgrounds/v4/apartment_entrance.png -i assets/motion/v10/luma-wait-wave.mp4 \
  -filter_complex "[0:v]scale=1080:1920[bg];[1:v]chromakey=0x00B140:0.18:0.06,scale=778:778[m];[bg][m]overlay=x=151:y=918:shortest=1,${luma_text},fps=60,format=yuv420p[v]" \
  -map "[v]" -an -t 4 -r 60 -c:v libx264 -preset medium -crf 18 "$work_dir/scene2.mp4"

hug_text="drawtext=fontfile=${font}:text='MOKI':fontcolor=#2A1A12:fontsize=34:box=1:boxcolor=#F29A3D:boxborderw=10:x=90:y=130:enable='between(t,0.2,1.8)',drawtext=fontfile=${font}:text='Lost? Never.':fontcolor=#0B1F59:fontsize=68:x=90:y=220:enable='between(t,0.2,1.8)',drawtext=fontfile=${font}:text='I made sure':fontcolor=#FF6B61:fontsize=78:x=90:y=308:enable='between(t,0.2,1.8)',drawtext=fontfile=${font}:text='you missed me.':fontcolor=#0B1F59:fontsize=68:x=90:y=396:enable='between(t,0.2,1.8)',drawtext=fontfile=${font}:text='LUMA':fontcolor=#2A1A12:fontsize=34:box=1:boxcolor=white:boxborderw=10:x=90:y=130:enable='between(t,2.2,3.9)',drawtext=fontfile=${font}:text='I missed you.':fontcolor=#0B1F59:fontsize=68:x=90:y=220:enable='between(t,2.2,3.9)',drawtext=fontfile=${font}:text='Hold still!':fontcolor=#FF6B61:fontsize=78:x=90:y=308:enable='between(t,2.2,3.9)'"
ffmpeg -hide_banner -loglevel error -y -loop 1 -t 4 -i assets/backgrounds/v4/living_room.png -i assets/motion/v10/couple-hug.mp4 \
  -filter_complex "[0:v]scale=1080:1920[bg];[1:v]chromakey=0x00B140:0.18:0.06,scale=778:778[m];[bg][m]overlay=x=151:y=918:shortest=1,${hug_text},fps=60,format=yuv420p[v]" \
  -map "[v]" -an -t 4 -r 60 -c:v libx264 -preset medium -crf 18 "$work_dir/scene3.mp4"

printf "file '%s'\nfile '%s'\nfile '%s'\n" \
  "$work_dir/scene1.mp4" "$work_dir/scene2.mp4" "$work_dir/scene3.mp4" > "$work_dir/scenes.concat"
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$work_dir/scenes.concat" -c copy "$work_dir/video.mp4"

ffmpeg -hide_banner -loglevel error -y \
  -i "$work_dir/video.mp4" \
  -stream_loop -1 -i assets/audio/v5/music/soft-lofi-piano-mastered-cc0.mp3 \
  -i assets/audio/v4/foley/walking-in-socks.mp3 \
  -i assets/audio/v4/foley/waiting-foot-taps-v9.mp3 \
  -i assets/audio/v4/foley/clothing-rustle.mp3 \
  -i assets/audio/v4/foley/clothing-rustle.mp3 \
  -filter_complex "[1:a]atrim=duration=12,asetpts=PTS-STARTPTS,volume=0.12[music];[2:a]atrim=start=0:end=3.2,asetpts=PTS-STARTPTS,adelay=350|350,volume=0.24[walk];[3:a]atrim=start=0:end=4,asetpts=PTS-STARTPTS,adelay=4000|4000,volume=0.16[taps];[4:a]atrim=start=0:end=1.15,asetpts=PTS-STARTPTS,adelay=5100|5100,volume=0.14[rustle];[5:a]atrim=start=0:end=1.15,asetpts=PTS-STARTPTS,adelay=8950|8950,volume=0.18[hug];[music][walk][taps][rustle][hug]amix=inputs=5:normalize=0,atrim=duration=12[a]" \
  -map 0:v:0 -map "[a]" -vf "fps=60:round=near,tpad=stop_mode=clone:stop_duration=0.2,trim=end_frame=720,setpts=N/(60*TB)" \
  -r 60 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -ac 2 -t 12 -movflags +faststart "$output"

ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,sample_rate,channels -show_entries format=duration,size -of json "$output"
