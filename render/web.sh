#!/bin/sh
set -eu
mkdir -p .work/60 web/public/media
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate,nb_frames -of csv=p=0 out/STRIDE-4K.mp4)" = '60/1,2400'
ffmpeg -v warning -stats -y -i out/STRIDE-4K.mp4 \
    -vf 'scale=1920:1080:flags=lanczos:out_color_matrix=bt709,format=yuv420p' \
    -colorspace bt709 -color_trc bt709 -color_primaries bt709 -fps_mode passthrough \
    -c:v libx264 -preset slow -crf 17 -maxrate 19M -bufsize 26M -g 120 \
    -c:a copy -movflags +faststart .work/60/stride.mp4
sh render/tag.sh .work/60/stride.mp4 web/public/media/stride.mp4
(cd web && npm run build)
