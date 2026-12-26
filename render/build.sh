#!/bin/sh
# Run from the repository root. Generated files are reproducible and replaced.
set -eu
mkdir -p .work film/public out web/public/media
blender -b --factory-startup --python-exit-code 1 -P model/build.py
uv run sound/mix.py
ln -f sound/stride.wav film/public/stride.wav
.venv/bin/python render/check.py
.venv/bin/python render/assets.py
.venv/bin/python render/shoot.py -w 3840 -s 4 --crf 12 -o film/public/picture.mp4
(cd film && npx remotion render Stride ../out/STRIDE-4K.mp4 --concurrency=4 --jpeg-quality=99 --crf=14 --audio-bitrate=320k --timeout=150000 --x264-preset=fast)
sh render/web.sh
