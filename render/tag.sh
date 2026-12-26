#!/bin/sh
# Preserve the original sRGB transfer curve in the H.264 stream and MP4 tags.
# Stream copy keeps the picture samples and AAC packets intact.
set -eu
case "$1" in
    .work/60/finished.mp4|.work/60/stride.mp4) ;;
    *) echo "Expected a temporary export from master.sh or web.sh" >&2; exit 1 ;;
esac
test "$1" != "$2"
ffmpeg -v error -y -i "$1" -map 0 -c copy \
    -bsf:v 'h264_metadata=colour_primaries=1:transfer_characteristics=13:matrix_coefficients=1' \
    -color_primaries bt709 -color_trc iec61966-2-1 -colorspace bt709 \
    -movflags +faststart "$1.tagged.mp4"
mv "$1.tagged.mp4" "$2"
rm "$1"
