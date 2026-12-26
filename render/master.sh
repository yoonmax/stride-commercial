#!/bin/sh
# Native 60p photography and alpha passes share a 1/60 time base.
# No frame-rate conversion is performed on either input.
set -eu
mkdir -p .work/60 out
.venv/bin/python render/rgba.py
plate=film/public/picture.mp4
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate,nb_frames -of csv=p=0 "$plate")" = '60/1,2400'
# The release uses the original approved AAC bitstream. For a new mix,
# supply the corresponding stereo WAV and generate a fresh AAC stream.
if [ -n "${STRIDE_AUDIO:-}" ]; then
    track="$STRIDE_AUDIO"
else
    track=.work/60/rebuilt.m4a
    ffmpeg -y -v error -i sound/stride.wav -c:a aac -b:a 320k "$track"
fi
ffmpeg -v warning -stats -y -i "$plate" \
    -framerate 60 -start_number 683 -i '.work/60/683-869/element-%03d.png' \
    -framerate 60 -start_number 1205 -i '.work/60/1205-1344/element-%04d.png' \
    -framerate 60 -start_number 2140 -i '.work/60/2140-2399/element-%04d.png' \
    -i "$track" -filter_complex_threads 6 -filter_complex '
    [0:v]settb=1/60[base];
    [1:v]setpts=PTS+683,scale=out_color_matrix=bt709,format=yuva420p[structure];
    [2:v]setpts=PTS+1205,scale=out_color_matrix=bt709,format=yuva420p[impact];
    [3:v]setpts=PTS+2140,scale=out_color_matrix=bt709,format=yuva420p[lockup];
    [base][structure]overlay=eof_action=pass:repeatlast=0[a];
    [a][impact]overlay=eof_action=pass:repeatlast=0[b];
    [b][lockup]overlay=eof_action=pass:repeatlast=0[film]' \
    -map '[film]' -map 4:a:0 -c:a copy -fps_mode passthrough \
    -c:v libx264 -preset fast -crf 14 -g 120 -pix_fmt yuv420p \
    -color_primaries bt709 -colorspace bt709 -color_trc bt709 -movflags +faststart \
    .work/60/finished.mp4
sh render/tag.sh .work/60/finished.mp4 out/STRIDE-4K.mp4
