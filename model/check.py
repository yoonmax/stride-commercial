"""Run from the root with blender -b model/stride.blend -P model/check.py

Write review images into .work/model and print contact and topology checks.
"""

from pathlib import Path
import math
import bpy
from mathutils import Vector

scene = bpy.context.scene
assert scene.render.fps / scene.render.fps_base == 60
assert scene.frame_end - scene.frame_start + 1 == 2400
layers = {o.name: o for o in scene.objects if o.type == "MESH"}
assert set(layers) == {
    "Upper",
    "Lining",
    "Support",
    "Insole",
    "Foam",
    "Plate",
    "Outsole",
}
assert abs(min(v.co.z for v in layers["Outsole"].data.vertices)) < 0.0001
for name, obj in layers.items():
    geom = obj.data
    assert all(math.isfinite(x) for v in geom.vertices for x in v.co)
    assert all(p.area > 1e-10 for p in geom.polygons)
    assert obj.location.length == 0
    assert geom.uv_layers.active
    print(name, len(geom.loop_triangles), "triangles", tuple(obj.dimensions))

dest = Path(__file__).resolve().parents[1] / ".work" / "model"
dest.mkdir(exist_ok=True, parents=True)
scene.cycles.samples = 6
scene.render.resolution_percentage = 80
cam = scene.camera
focus = (0, 0, 0.58)
for name, pos, center in [
    ("profile", (0, -6.8, 1), focus),
    ("top", (0, -0.015, 7.36), focus),
    ("heel", (5.88, -3.18, 1.9), focus),
    ("sole", (0, -0.1, -6.4), focus),
    ("type", (1.58, -1.34, 0.73), (1.134, -0.276, 0.594)),
    ("lace", (-0.4, -1.45, 1.9), (-0.1, -0.03, 0.82)),
    ("toe", (-2.2, -1.3, 1.2), (-1.06, 0, 0.4)),
]:
    cam.location = pos
    cam.rotation_euler = (
        (Vector(center) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    scene.render.filepath = str(dest / (name + ".png"))
    bpy.ops.render.render(write_still=True)
