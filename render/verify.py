"""Decode the exports, check duration, channel layout, image coverage and sync."""

import subprocess as sp
import json
from pathlib import Path
import numpy as np


def probe(path, width, count):
    meta = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )
    video = next(t for t in meta["streams"] if t["codec_type"] == "video")
    assert video["width"] == width and video["height"] == width * 9 // 16
    assert video["r_frame_rate"] == "24/1" and int(video["nb_frames"]) == count
    audio = [t for t in meta["streams"] if t["codec_type"] == "audio"]
    if count == 960:
        assert len(audio) == 1 and audio[0]["channels"] == 2
        assert abs(float(audio[0]["duration"]) - 40) < 0.05
    else:
        assert not audio
    print(path, width, count, "frames", path.stat().st_size, "bytes")


def decode(path, args, dtype):
    return np.frombuffer(
        sp.check_output(
            ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), *args, "-"]
        ),
        dtype,
    )


def samples(path):
    return decode(path, ["-vn", "-ac", "1", "-ar", "12000", "-f", "f32le"], "f4")[
        :480000
    ]


def luma(path):
    return (
        decode(path, ["-an", "-vf", "scale=128:72,format=gray", "-f", "rawvideo"], "u1")
        .reshape(-1, 72, 128)
        .astype("f4")
    )


media = Path("web/public/media")
for name in ["hero", "layers"]:
    path = media / (name + ".mp4")
    probe(path, 1600, 144)
    a = luma(path)
    change = np.abs(a - np.roll(a, 1, axis=0)).mean((1, 2))
    print(
        name,
        "wrap delta",
        round(float(change[0]), 2),
        "maximum interframe delta",
        round(float(change.max()), 2),
    )
    assert change[0] < np.percentile(change, 99) * 1.5

mix = samples("sound/stride.wav")
plate = luma("film/public/picture.mp4")
for path, width in [(Path("out/STRIDE-4K.mp4"), 3840), (media / "stride.mp4", 1920)]:
    probe(path, width, 960)
    audio = samples(path)
    correlation = np.corrcoef(mix, audio)[0, 1]
    print("Audio correlation", round(correlation, 4))
    assert correlation > 0.95
    picture = luma(path)
    assert len(picture) == len(plate) == 960
    delta = np.abs(plate - picture).mean((1, 2))
    visible = np.ones(len(plate), bool)
    visible[273:348] = False
    visible[482:538] = False
    visible[856:] = False
    print("Max mean luminance difference outside titles", delta[visible].max())
    assert delta[visible].max() < 10
    assert picture[902].std() > 40 and picture[-1].std() < 5
