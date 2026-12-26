"""Decode the exports, check duration, channel layout, image coverage and sync."""

import subprocess as sp
import json
import os
from pathlib import Path
import numpy as np


def probe(path, width, count, fps, has_audio=False):
    meta = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )
    video = next(t for t in meta["streams"] if t["codec_type"] == "video")
    assert video["width"] == width and video["height"] == width * 9 // 16
    assert video["r_frame_rate"] == video["avg_frame_rate"] == f"{fps}/1"
    assert int(video["nb_frames"]) == count
    assert abs(float(video["duration"]) - count / fps) < 0.0001
    # Sorting by PTS accounts for B-frame decode order. Test each presentation time.
    packets = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "packet=pts_time",
                "-of",
                "json",
                str(path),
            ]
        )
    )["packets"]
    pts = sorted(float(pkt["pts_time"]) for pkt in packets)
    np.testing.assert_allclose(pts, np.arange(count) / fps, rtol=0, atol=1e-6)
    audio = [t for t in meta["streams"] if t["codec_type"] == "audio"]
    if has_audio:
        assert video["color_space"] == video["color_primaries"] == "bt709"
        assert video["color_transfer"] == "iec61966-2-1"
        assert len(audio) == 1 and audio[0]["channels"] == 2
        assert int(audio[0]["sample_rate"]) == 48000
        assert abs(float(audio[0]["duration"]) - 40) < 0.001
    else:
        assert not audio
    print(path, width, fps, "fps", count, "frames", path.stat().st_size, "bytes")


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


def audio_digest(path):
    return sp.check_output(
        [
            "ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0",
            "-c:a", "copy", "-f", "hash", "-hash", "sha256", "-",
        ],
        text=True,
    ).strip()


def luma(path):
    return (
        decode(path, ["-an", "-vf", "scale=128:72,format=gray", "-f", "rawvideo"], "u1")
        .reshape(-1, 72, 128)
        .astype("f4")
    )


def identical_neighbors(path, pictures):
    # Scaling and rounding the first fade to 8-bit gray can erase subtle changes.
    # Resolve each ambiguous pair using its original full-size YUV planes.
    candidates = np.flatnonzero(np.all(pictures[1:] == pictures[:-1], axis=(1, 2)))
    duplicates = []
    for i in candidates:
        frames = decode(
            path,
            [
                "-an", "-vf", f"select=between(n\\,{i}\\,{i + 1})",
                "-frames:v", "2", "-fps_mode", "passthrough", "-f", "rawvideo",
            ],
            "u1",
        ).reshape(2, -1)
        assert frames.size
        if np.array_equal(frames[0], frames[1]):
            duplicates.append(int(i))
    return duplicates


media = Path("web/public/media")
for name in ["hero", "layers"]:
    path = media / (name + ".mp4")
    probe(path, 1600, 144, 24)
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
reference = audio_digest(os.environ.get("STRIDE_AUDIO") or "out/STRIDE-4K.mp4")
print("Reference audio", reference)
probe(Path("film/public/picture.mp4"), 3840, 2400, 60)
plate = luma("film/public/picture.mp4")
for path, width in [(Path("out/STRIDE-4K.mp4"), 3840), (media / "stride.mp4", 1920)]:
    probe(path, width, 2400, 60, has_audio=True)
    assert audio_digest(path) == reference
    audio = samples(path)
    correlation = np.corrcoef(mix, audio)[0, 1]
    print("Audio correlation", round(correlation, 4))
    assert correlation > 0.95
    picture = luma(path)
    assert len(picture) == len(plate) == 2400
    delta = np.abs(plate - picture).mean((1, 2))
    visible = np.ones(len(plate), bool)
    visible[683:870] = False
    visible[1205:1345] = False
    visible[2140:] = False
    print("Max mean luminance difference outside titles", delta[visible].max())
    assert delta[visible].max() < 10
    assert picture[2255].std() > 40 and picture[-1].std() < 5
    # Check every moving section, excluding the intentionally held end card.
    duplicates = identical_neighbors(path, picture[:2140])
    print("Identical adjacent motion frames", len(duplicates))
    assert not duplicates, duplicates
    # The transitions should affect the same regions at both resolutions.
    for frame in (750, 1230, 2155, 2255):
        assert np.max(np.abs(picture[frame] - plate[frame])) > 55
