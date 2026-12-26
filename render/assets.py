"""Generate web posters, macro plates and two perfectly periodic six-second loops."""

from shoot import Stage
from pathlib import Path

out = Path("web/public/media")
out.mkdir(exist_ok=True, parents=True)
stage = Stage(2560)
for name, t, mode in [
    ("hero", 0, "hero"),
    ("layers", 3, "layers"),
    ("wire", 3.65, "wire"),
    ("mesh", 4.98, "film"),
    ("sole", 7.04, "film"),
    ("thumbnail", 2.93, "film"),
    ("lace", 6.13, "film"),
    ("tread", 8.95, "film"),
]:
    stage.still(t, out / (name + ".jpg"), mode, 5)
stage = Stage(1600)
for mode in ("hero", "layers"):
    stage.video(out / (mode + ".mp4"), 0, 6, mode, 4, 19, fps=24)
