"""Check the model and camera against the actual perspective divide."""

import numpy as np
from motion import view
from geometry import load

a, indices, names = load()
sole = a[a[:, 11] == 6, :3]
print("Triangles", len(indices) // 3, "sole clearance", sole[:, 1].min())
assert np.isfinite(a).all() and set(a[:, 11]) == set(range(7))
assert abs(sole[:, 1].min()) < 0.0001


def bounds(t, mode):
    shot = view(t, sole, mode)
    angle, h, pressure, _ = shot["pose"]
    c = np.cos(angle)
    s = np.sin(angle)
    x, y, z = a[:, :3].T.astype("f8")

    def ease(t):
        t = t.clip(0, 1)
        return t * t * (3 - 2 * t)

    load = pressure * (0.67 + 0.33 * ease((x + 0.8) / 1.65))
    foam = ease((y - 0.03) / 0.37)
    y -= 0.151 * foam * load
    z *= 1 + 0.117 * load * np.sin(np.pi * foam)
    delta = shot["sep"][a[:, 11].astype(int)]
    delta[a[:, 12] == names.index("Foam Stone")] = (
        shot["sep"][5] * 0.48 + shot["sep"][6] * 0.52
    )
    y += delta
    world = np.stack((c * x - s * y, s * x + c * y + h, z, np.ones_like(x)))
    projected = shot["vp"] @ world
    margin = 0.5 - 0.5 * np.abs(projected[:2] / projected[3]).max()
    return margin, world[1].min()


for mode, start, end in [
    ("hero", 0, 6),
    ("layers", 0, 6),
    ("film", 25, 29),
    ("film", 30, 36),
]:
    fps = 60 if mode == "film" else 24
    result = np.array([bounds(f / fps, mode) for f in range(start * fps, end * fps)])
    print(
        mode,
        start,
        end,
        "min. margin",
        round(result[:, 0].min(), 4),
        "minimum height",
        round(result[:, 1].min(), 5),
    )
    assert result[:, 0].min() > 0
    if mode == "film":
        assert result[:, 1].min() > -0.003
