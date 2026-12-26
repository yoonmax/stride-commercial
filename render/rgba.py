"""Normalize opaque Remotion PNGs to RGBA so FFmpeg never resets the filter graph."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image


def normalize(path):
    with Image.open(path) as image:
        if image.mode != "RGBA":
            rgba = image.convert("RGBA")
            rgba.save(path, compress_level=1)


with ThreadPoolExecutor(max_workers=4) as pool:
    for start, end in [(683, 869), (1205, 1344), (2140, 2399)]:
        paths = sorted(Path(f".work/60/{start}-{end}").glob("element-*.png"))
        assert [int(f.stem[8:]) for f in paths] == list(range(start, end + 1))
        list(pool.map(normalize, paths))
