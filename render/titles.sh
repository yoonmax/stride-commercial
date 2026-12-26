#!/bin/sh
# Export only the transparent parts of the 60 Hz Remotion timeline.
set -eu
mkdir -p .work/60/empty
cd film
for frames in 683-869 1205-1344 2140-2399; do
    npx remotion render Titles "../.work/60/$frames" --sequence --image-format=png \
        --frames="$frames" --concurrency=4 --timeout=150000 --public-dir ../.work/60/empty
done
