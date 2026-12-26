#!/bin/sh
set -eu
ffmpeg -v warning -y -i out/STRIDE-4K.mp4 -vf 'scale=1920:1080:flags=lanczos:out_color_matrix=bt709,format=yuv420p' \
    -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset slow \
    -crf 17 -maxrate 16M -bufsize 30M -g 48 -c:a copy -movflags +faststart web/public/media/stride.mp4
(cd web && npm run build)
