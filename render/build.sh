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
sh render/titles.sh
sh render/master.sh
sh render/web.sh
.venv/bin/python render/verify.py
