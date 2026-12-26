"""Read the Blender GLB and bake open/closed ambient visibility with Embree."""

import hashlib
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

layers = ["Upper", "Lining", "Support", "Insole", "Foam", "Plate", "Outsole"]


def visibility(pos, norm, faces, samples):
    scene = EmbreeScene()
    mesh = TriangleMesh(
        scene,
        np.ascontiguousarray(pos),
        np.ascontiguousarray(faces.reshape(-1, 3), "i4"),
    )
    # Fibonacci sphere projected into a cosine-weighted hemisphere about each normal.
    origin = np.ascontiguousarray(pos + norm * 0.0015, "f4")
    vis = np.zeros(len(pos), "f4")
    for i in range(samples):
        y = (i + 0.5) * 2 / samples - 1
        a = i * 2.39996323
        d = norm + np.array(
            [np.sin(a) * np.sqrt(1 - y * y), y, np.cos(a) * np.sqrt(1 - y * y)], "f4"
        )
        d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-5)
        t = scene.run(origin, np.ascontiguousarray(d), query="DISTANCE")
        vis += 1 / (1 + (0.145 / np.maximum(t, 0.0001)) ** 1.4)
    return vis / samples


def load(path="web/public/shoe.glb", samples=48):
    path = Path(path)
    Path(".work").mkdir(exist_ok=True)
    cache = Path(".work") / (
        "bake-" + hashlib.sha256(path.read_bytes()).hexdigest()[:10] + f"-{samples}.npz"
    )
    if cache.exists():
        a = np.load(cache)
        return a["data"], a["idx"], a["names"].tolist()
    doc = GLTF2().load(str(path))
    buf = doc.binary_blob()

    def read(id):
        acc = doc.accessors[id]
        v = doc.bufferViews[acc.bufferView]
        dt = np.dtype(
            {5121: "u1", 5123: "u2", 5125: "u4", 5126: "f4"}[acc.componentType]
        )
        cols = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc.type]
        a = np.ndarray(
            (acc.count, cols),
            dt,
            buf,
            (v.byteOffset or 0) + (acc.byteOffset or 0),
            (v.byteStride or dt.itemsize * cols, dt.itemsize),
        )
        return a.astype("f4") / np.iinfo(dt).max if acc.normalized else a

    names = [m.name for m in doc.materials]
    data = []
    idx = []
    base = 0
    for node in doc.nodes:
        if node.mesh is None:
            continue
        print(node.name, node.translation, node.rotation, node.scale, flush=True)
        layer = layers.index(node.name)
        for part in doc.meshes[node.mesh].primitives:
            attrs = part.attributes
            xyz = read(attrs.POSITION)
            n = read(attrs.NORMAL)
            uv = (
                read(attrs.TEXCOORD_0)
                if attrs.TEXCOORD_0 is not None
                else np.zeros((len(xyz), 2))
            )
            mat = doc.materials[part.material].pbrMetallicRoughness
            color = np.broadcast_to(mat.baseColorFactor[:3], xyz.shape)
            if attrs.COLOR_0 is not None:
                color = color * read(attrs.COLOR_0)[:, :3]
            info = np.broadcast_to(
                [layer, part.material, mat.roughnessFactor, mat.metallicFactor],
                (len(xyz), 4),
            )
            data.append(np.column_stack([xyz, n, uv, color, info]))
            idx.append(read(part.indices).flatten().astype("i4") + base)
            base += len(xyz)
    data = np.vstack(data).astype("f4")
    idx = np.concatenate(idx)
    print(names, len(data), len(idx) // 3, flush=True)
    opened = np.ones(len(data), "f4")
    for i, l in enumerate(layers):
        sel = data[:, 11] == i
        p = data[sel, :3]
        print(l, p.min(0), p.max(0), flush=True)
        if samples:
            f = idx[sel[idx]] - sel.argmax()
            opened[sel] = visibility(p, data[sel, 3:6], f, samples // 2)
    closed = visibility(data[:, :3], data[:, 3:6], idx, samples) if samples else opened
    data = np.column_stack([data, closed, opened])
    np.savez(cache, data=data, idx=idx, names=names)
    return data, idx, names


if __name__ == "__main__":
    load()
