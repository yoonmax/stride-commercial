"""Rebuild the STRIDE prototype. blender -b -t 6 --factory-startup -P model/build.py"""

import bpy, bmesh, numpy as np
from mathutils import Vector as V
from math import *
from pathlib import Path
from collections import defaultdict

root = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
mats = {}


def material(name, color, r=0.6, m=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = mat.node_tree.nodes.get("Principled BSDF")
    mat.diffuse_color = p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = r
    p.inputs["Metallic"].default_value = m
    mats[name] = mat
    return name


shell = material("Mesh Ecru", (0.83, 0.805, 0.735))
foam = material("Foam Chalk", (0.91, 0.888, 0.80), 0.68)
bone = material("Overlay Bone", (0.73, 0.71, 0.64), 0.39)
warm = material("Foam Stone", (0.51, 0.50, 0.45), 0.64)
black = material("Rubber Obsidian", (0.014, 0.016, 0.018), 0.72)
carbon = material("Plate Carbon", (0.022, 0.025, 0.027), 0.31, 0.45)
ink = material("Print Ink", (0.018, 0.021, 0.022), 0.42)
char = material("Lining Graphite", (0.028, 0.03, 0.032), 0.9)
fiery = material("Accent Signal", (1, 0.085, 0.003), 0.39)
safety = material("Rubber Ember", (0.89, 0.059, 0.002), 0.68)
lace = material("Lace Cotton", (0.88, 0.855, 0.784), 0.82)
stitch = material("Stitch Silk", (0.94, 0.91, 0.86), 0.51)
silver = material("Reflective Pewter", (0.44, 0.45, 0.44), 0.34, 0.4)


# Seamless knit, yarn and polymer relief
def surface(name, width, h, tint, amp):
    mat = mats[name]
    tree = mat.node_tree

    def connect(data, normal):
        img = bpy.data.images.new(
            name + (" Relief" if normal else " Fibre"),
            width=width,
            height=width,
            alpha=False,
        )
        if normal:
            img.colorspace_settings.name = "Non-Color"
        pixels = np.ones((width, width, 4), dtype=np.float32)
        pixels[:, :, :3] = np.clip(data, 0, 1)
        img.pixels.foreach_set(pixels.ravel())
        img.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = img
        node.location = (-690, -315 if normal else 100)
        link = node.outputs[0]
        if normal:
            n = tree.nodes.new("ShaderNodeNormalMap")
            n.location = (-330, -260)
            tree.links.new(link, n.inputs["Color"])
            link = n.outputs[0]
        tree.links.new(
            link,
            tree.nodes["Principled BSDF"].inputs["Normal" if normal else "Base Color"],
        )

    if tint is not None:
        connect(tint[:, :, None] * np.array(mat.diffuse_color[:3]) ** (1 / 2.2), False)
    grad = np.stack(
        [(np.roll(h, 1, i) - np.roll(h, -1, i)) * amp for i in [1, 0]]
        + [np.ones_like(h)],
        axis=2,
    )
    connect(0.5 + 0.5 * grad / np.linalg.norm(grad, axis=2, keepdims=True), True)


N = 512
y, x = np.indices((N, N)) / N
rng = np.random.default_rng(42)
g = rng.normal(size=x.shape)
u, v = x * 14, y * 16
r = ((u + 0.5 * (np.floor(v) % 2)) % 1 - 0.5) ** 2 + 1.25 * (v % 1 - 0.5) ** 2
hole = np.exp(-((r / 0.075) ** 2))
yarn = np.cos(2 * pi * (x * 62 + 0.29 * np.cos(y * 82 * pi))) + np.cos(
    2 * pi * (y * 44 - 0.4 * abs(np.sin(62 * pi * x)))
)
surface(
    shell,
    N,
    0.35 * yarn - 1.6 * hole + 0.08 * g,
    0.934 - 0.423 * hole + 0.042 * yarn + 0.027 * g,
    0.83,
)
surface(foam, N, g, None, 0.047)
surface(black, N, g, None, 0.085)
surface(
    lace,
    N,
    np.sin(104 * pi * (x + y)) + np.cos(104 * pi * (x - y)) + 0.25 * g,
    None,
    0.28,
)
surface(char, N, yarn, None, 0.48)

store = defaultdict(lambda: [[], [], [], []])


def grid(layer, mat, n, m, f, wrap=False, cap=False, uv=None, flip=False):
    vs, fs, ms, us = store[layer]
    start = len(vs)
    for i in range(n + 1):
        for j in range(m + 1 - int(wrap)):
            a, b = i / n, j / m
            pt = f(a, b)
            vs.append(tuple(pt))
            us.append(
                uv(a, b) if uv else (pt[0] * 3 + pt[1] * 0.7, pt[2] * 3 + pt[1] * 2)
            )
    k = m + 1 - int(wrap)
    for i in range(n):
        for j in range(m):
            p = start + i * k + j
            q = start + i * k + (j + 1) % k
            fs.append((p, p + k, q + k, q)[:: (-1 if flip else 1)])
            ms.append(mat)
    if cap:
        for i in [0, n]:
            fs.append(
                tuple(start + i * k + j for j in range(k))[:: (-1 if i == n else 1)]
            )
            ms.append(mat)


def tube(layer, mat, pts, r, sides=8, oval=1, axis=(0, 0, 1)):
    pts = list(map(V, pts))
    frames = []
    u = V(axis)
    length = 0
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        v = d.cross(u)
        if v.length < 1e-5:
            v = d.orthogonal()
        v.normalize()
        u = v.cross(d).normalized()
        if i:
            length += (p - pts[i - 1]).length
        frames.append((p, u * r * oval, v * r, length))

    def point(a, b):
        p, u, v, l = frames[round(a * (len(pts) - 1))]
        return p + cos(2 * pi * b) * u + sin(2 * pi * b) * v

    grid(
        layer,
        mat,
        len(pts) - 1,
        sides,
        point,
        True,
        True,
        lambda a, b: (a * length * 3, b * 6 * r * 3),
    )


def line(layer, mat, fn, r, n=48, **kw):
    tube(layer, mat, [fn(i / n) for i in range(n + 1)], r, **kw)


def sewn(layer, mat, fn, n=28, r=0.002):
    for i in range(n):
        tube(layer, mat, [fn((i + t) / n) for t in (0, 0.72)], r, 5)


def sat(x):
    return min(1, max(0, x))


def smooth(x):
    x = sat(x)
    return x * x * (3 - 2 * x)


def gauss(x, c, w):
    return exp(-(((x - c) / w) ** 2))


def signpow(x, p):
    return copysign(abs(x) ** p, x)


def spline(points):
    def eval(x):
        if x <= points[0][0]:
            return points[0][1]
        for i, (b, bv) in enumerate(points[1:]):
            if x <= b:
                a, av = points[i]
                d, dv = points[max(0, i - 1)]
                c, cv = points[min(len(points) - 1, i + 2)]
                s = (x - a) / (b - a)
                return (
                    av
                    + (bv - av) * smooth(s)
                    + (b - a)
                    * s
                    * (1 - s)
                    * ((1 - s) * (bv - dv) / (b - d) - s * (cv - av) / (c - a))
                )
        return points[-1][1]

    return eval


# Height fields for the rocker, shank and perimeter
def floorz(x):
    return (
        0.245 * max(0, (-x - 0.63) / 0.87) ** 2.4
        + 0.112 * max(0, (x - 1.01) / 0.49) ** 2
        + 0.057 * gauss(x, 0.28, 0.31)
    )


def base(x):
    return (
        0.28
        + 0.133 * smooth((x + 0.64) / 1.52)
        + 0.114 * max(0, (-x - 0.65) / 0.85) ** 2
        + 0.047 * gauss(x, 1.22, 0.28)
    )


def split(x):
    return floorz(x) * 0.77 + 0.122 + 0.135 * smooth((x + 0.36) / 1.54)


def center(x):
    return -0.039 * gauss(x, -1, 0.49) + 0.03 * gauss(x, 0.35, 0.48)


def width(x):
    return (
        (0.53 - 0.159 * gauss(x, 0.28, 0.49) - 0.062 * gauss(x, 1, 0.6))
        * sqrt(max(0, 1 - max(0, (-x - 0.75) / 0.75) ** 2))
        * sqrt(max(0, 1 - max(0, (x - 0.944) / 0.556) ** 2))
    )


# Closed, shaped perimeter rings with variable rake and custom edge profiles
def deck(layer, mat, bottom, top, profile, extent=1.5, scale=1, cx=0, steps=144):
    def f(t, b):
        h, w = profile[round(b * (len(profile) - 1))]
        x = cx + extent * cos(2 * pi * t)
        spine = 1.5 * cos(2 * pi * t)
        y = width(spine) * scale * (-1 if t > 0.5 else 1)
        edge = sat(abs(spine) / 1.5) ** 7
        return (
            x + w * edge * copysign(1, spine),
            center(x) + y + w * (1 - edge) * copysign(1, y),
            bottom(x) * (1 - h) + top(x) * h,
        )

    # stitch seam and cap the flat upper and lower surfaces with crosswise quads
    vs, fs, ms, us = store[layer]
    start = len(vs)
    m = len(profile)
    grid(layer, mat, steps, m - 1, f)
    for j in (0, m - 1):
        for i in range(steps // 2):
            inds = [start + p * m + j for p in (i, i + 1, steps - i - 1, steps - i)]
            fs.append(tuple(dict.fromkeys(inds)))
            ms.append(mat)


bevel = [(0, -0.013), (0.08, -0.004), (0.22, 0), (0.78, 0), (0.92, -0.004), (1, -0.013)]
deck(
    "Foam",
    warm,
    lambda x: floorz(x) + 0.048,
    lambda x: split(x) - 0.006,
    [
        (0, -0.049),
        (0.04, -0.032),
        (0.13, -0.014),
        (0.34, 0.001),
        (0.47, 0.004),
        (0.54, 0.003),
        (0.83, -0.016),
        (0.93, -0.032),
        (1, -0.053),
    ],
)
deck(
    "Plate",
    carbon,
    lambda x: split(x) - 0.007,
    lambda x: split(x) + 0.015,
    bevel,
    1.456,
    0.943,
)
deck(
    "Foam",
    foam,
    lambda x: split(x) + 0.014,
    base,
    [
        (0, -0.047),
        (0.03, -0.034),
        (0.13, -0.011),
        (0.23, -0.005),
        (0.29, -0.006),
        (0.40, -0.016),
        (0.445, -0.022),
        (0.495, -0.018),
        (0.54, -0.013),
        (0.81, -0.024),
        (0.93, -0.033),
        (0.98, -0.043),
        (1, -0.058),
    ],
)
deck("Insole", fiery, base, lambda x: base(x) + 0.035, bevel, 1.291, 0.632, -0.036)
deck(
    "Outsole",
    black,
    lambda x: floorz(x) + 0.029,
    lambda x: floorz(x) + 0.05,
    bevel,
    1.443,
    0.928,
    -0.01,
)
# Molded siped tread, changes pitch in the waist
for i in range(24):
    for j in range(6):

        def pod(a, b):
            z, shrink = bevel[round(5 * b)]
            x, y = signpow(cos(2 * pi * a), 0.49), signpow(sin(2 * pi * a), 0.49)
            t = (j + 0.5) / 3 - 1 + y * (0.15 + 1.35 * shrink)
            q = -1.396 + 0.116 * i + (0.052 + 0.63 * shrink) * x + 0.046 * abs(t)
            q = min(q, 1.418)
            return q, center(q) + t * (width(q / 0.962) * 0.947), floorz(q) + 0.032 * z

        grid(
            "Outsole",
            safety
            if (i < 7 and j in [0, 1, 4, 5]) or (i > 19 and j in [0, 5])
            else black,
            5,
            16,
            lambda a, b: pod(b, a),
            True,
            True,
        )

# Last and collar. Angles run from the tongue to the lasting margin.
vamp = spline(
    [
        (-1.42, 0.39),
        (-1.37, 0.495),
        (-1.28, 0.535),
        (-1, 0.567),
        (-0.74, 0.61),
        (-0.45, 0.676),
        (-0.18, 0.79),
        (0.12, 0.958),
        (0.35, 1.073),
        (0.46, 1.075),
        (0.8, 1.04),
        (1.05, 1.125),
        (1.19, 1.131),
        (1.25, 1.107),
        (1.31, 1.036),
        (1.365, 0.926),
        (1.38, 0.76),
    ]
)


def uw(x):
    return (
        (0.457 - 0.132 * gauss(x, 0.385, 0.464) - 0.115 * gauss(x, 1.15, 0.501))
        * sqrt(max(0, 1 - max(0, (-x - 0.81) / 0.61) ** 2))
        * sqrt(max(0, 1 - max(0, (x - 1.007) / 0.373) ** 2))
    )


def throat(x):
    return (
        1.01
        * sqrt(max(0, 1 - ((x - 0.796) / 0.434) ** 2))
        * (1 - 0.12 * gauss(x, 1.14, 0.11))
    )


def upper(x, a, d=0):
    z = base(x)
    t = smooth((x - 1.11) / 0.27)
    t2 = smooth((-x - 1.29) / 0.13)
    # close the heel and tip seams with continuity across the midline
    return V(
        (
            x + t * (d - 0.035 * cos(a) ** 2) - t2 * d,
            center(x) + (uw(x) + d * (1 - max(t, t2))) * sin(a) * (1 - 0.14 * cos(a)),
            z + (vamp(x) - z + d) * cos(a),
        )
    )


def side(s, x, t, d=0):
    a = throat(x)
    return upper(x, s * (a + (pi / 2 - a) * t), d)


for s in [-1, 1]:

    def sheet(u, v):
        x = -1.42 + 2.8 * u
        return side(s, x, v)

    def knit_uv(u, v):
        x = -1.42 + 2.8 * u
        theta = throat(x) * (1 - v) + v * pi / 2
        # The circumference and aspect ratio of the last vary along its length.
        dist = theta * (
            (uw(x) + vamp(x) - base(x)) * 0.5
            + (uw(x) - vamp(x) + base(x)) * 0.205 * sin(2 * theta) / (2 * theta + 1e-8)
        )
        # Blend into the tangent plane near the toe to prevent radial pinch.
        toe = smooth((-x - 1.10) / 0.22)
        p = upper(x, theta)
        u0 = x + 0.10 * (vamp(x) - base(x))
        u1 = x + 0.38 * (p.z - 0.467)
        v1 = p.y - center(x)
        return 3.05 * ((1 - toe) * u0 + toe * u1), s * (
            (1 - toe) * dist + toe * v1
        ) * 3.1

    grid("Upper", shell, 204, 40, sheet, uv=knit_uv, flip=s < 0)
    grid(
        "Lining",
        char,
        90,
        16,
        lambda a, b: side(s, -1.31 + a * 2.636, b, -0.038),
        flip=s > 0,
    )

    def collar(a):
        x = 0.796 + 0.434 * cos(pi * a)
        return side(s, x, 0, -0.014)

    line("Lining", char, collar, 0.043, 76, sides=12)
    line(
        "Upper",
        bone,
        lambda a: side(s, 0.796 + 0.434 * cos(pi * a), 0.046, 0.003),
        0.013,
        72,
    )

    # welded toe bumper
    def bumper(a, b):
        x = -1.42 + 0.915 * a
        z = 0.335 + 0.191 * gauss(a, 0, 0.315) - 0.047 * smooth(a)
        h = vamp(x) - base(x) + 0.006
        a0 = acos(sat((z - base(x)) / h))
        return upper(x, s * (a0 + b * (pi / 2 - a0)), 0.006)

    grid("Upper", bone, 104, 8, bumper, flip=s < 0)

    # sculptural rear yoke
    def counter(a, b, d=0.008):
        x = 0.54 + a * 0.84
        t = 1 - (1 - b) * (
            0.42 * smooth(a / 0.44) + 0.30 * a * a + 0.28 * smooth((a - 0.916) / 0.084)
        )
        return side(s, x, t, d)

    grid("Support", bone, 100, 14, counter, flip=s < 0)
    sewn("Support", stitch, lambda a: counter(a, 0.1, 0.011), 34)
    for i in range(15):
        t = 0.236 + i * 0.016
        line(
            "Support",
            silver if i == 8 else warm,
            lambda a: counter(t + 0.085 * a, 0.36 - 0.28 * a, 0.013),
            0.0035,
            9,
            sides=5,
        )

    # tongue and eyestays
    def ribbon(a, b, z):
        x = -0.663 + a * 1.013 - 0.018 * b
        return upper(x, s * (0.39 + 0.271 * b + 0.029 * cos(a * 12 * pi)), z)

    grid("Support", bone, 86, 8, lambda a, b: ribbon(a, b, 0.016), flip=s < 0)
    line("Support", ink, lambda a: ribbon(a, 0.02, 0.018), 0.008, 80)
    sewn("Support", stitch, lambda a: ribbon(a, 0.92, 0.019), 46)
    grid(
        "Upper",
        lace,
        57,
        9,
        lambda a, b: upper(
            -0.69 + a * (1.111 - 0.049 * b * b), s * b * 0.432, 0.012 + 0.028 * a**6
        ),
        flip=s < 0,
    )
    line(
        "Upper",
        lace,
        lambda a: upper(-0.689 + a * 1.061, s * 0.415, 0.013 + 0.029 * a**6),
        0.013,
        40,
    )
    for i in range(7):
        x = -0.628 + i * 0.152

        def eye(a):
            return upper(
                x + 0.031 * cos(a * 2 * pi), s * (0.53 + 0.067 * sin(a * 2 * pi)), 0.021
            )

        line("Support", fiery if i == 6 else silver, eye, 0.008, 22)
        grid(
            "Support",
            ink,
            4,
            22,
            lambda a, b: upper(
                x + 0.029 * a * cos(2 * pi * b),
                s * (0.53 + 0.064 * a * sin(2 * pi * b)),
                0.020,
            ),
            True,
            flip=s < 0,
        )
        if i == 6:
            continue

        def cord(a):
            q = x + 0.152 * (0.72 * a + 0.28 * (0.5 - 0.5 * cos(a * pi)))
            return upper(
                q,
                s * 0.529 * (1 - a * 2),
                0.011
                + 0.011 * sin(a * pi) ** 0.28
                + (0.013 + 0.010 * s) * sin(a * pi)
                + 0.015 * sin(a * pi) * (i == 5),
            )

        line("Upper", lace, cord, 0.029, 28, oval=0.29, sides=12, axis=(-0.5, 0, 1))

    # Signal ribbons, projected onto sidewalls
    def patch(x, z, d=0.006):
        return upper(x, s * acos(sat((z - base(x)) / (vamp(x) - base(x) + d))), d)

    for j in range(2):

        def mark(a, b):
            if j == 0:
                x = -0.676 + 0.757 * a + 0.166 * b
                z = 0.355 + 0.263 * a**1.44 + (0.152 + 0.039 * a) * b
            else:
                x = -0.345 + 0.712 * a + 0.162 * b
                z = 0.361 + 0.178 * a**1.41 + (0.096 + 0.067 * a) * b
            return patch(x, z, 0.009)

        grid("Support", fiery if j == 0 else ink, 64, 7, mark, flip=s < 0)
    # Interlocking weft guide
    for j in range(7):
        line(
            "Upper",
            warm,
            lambda a: side(s, -0.56 + 0.134 * j + 0.17 * a, 0.35 + 0.628 * a, 0.002),
            0.0033,
            22,
            sides=6,
        )
        sewn(
            "Upper",
            stitch,
            lambda a: side(s, -0.551 + 0.134 * j + 0.17 * a, 0.35 + 0.628 * a, 0.002),
            18,
        )
    # Raised custom lettering
    glyphs = [
        [
            [
                (6, 7),
                (1, 7),
                (0, 6),
                (0, 4),
                (1, 3.5),
                (5, 3.5),
                (6, 3),
                (6, 1),
                (5, 0),
                (0, 0),
            ]
        ],
        [[(0, 7), (6, 7)], [(3, 7), (3, 0)]],
        [[(0, 0), (0, 7), (5, 7), (6, 6), (6, 4), (5, 3), (0, 3)], [(3, 3), (6, 0)]],
        [[(1, 7), (1, 0)]],
        [[(0, 0), (0, 7), (4.5, 7), (6, 5.5), (6, 1.5), (4.5, 0), (0, 0)]],
        [[(6, 7), (0, 7), (0, 0), (6, 0)], [(0, 3.5), (5, 3.5)]],
    ]

    def word(mark, r):
        offset = 0
        for glyph in glyphs:
            for path in glyph:
                tube(
                    "Support",
                    ink,
                    [mark((offset + a + 2 * b / 7) / 49, b / 7) for a, b in path],
                    r,
                    12,
                    oval=0.61,
                    axis=(0, -1, 0),
                )
            offset += 5 if glyph == glyphs[3] else 9

    word(
        lambda a, b: patch(
            1.016 + 0.248 * (a if s < 0 else 1 - a),
            0.554 + 0.049 * b + 0.032 * (a if s < 0 else 1 - a),
            0.0105,
        ),
        0.0051,
    )

    # Embroidered toe edge
    def seam(a):
        u = 0.108 + 0.748 * a
        p = bumper(u, 0.113)
        p.z += 0.0006
        return p

    sewn("Upper", warm, seam, 27, 0.0019)
    # quarter harness and trim
    sewn(
        "Upper", warm, lambda a: side(s, 0.796 + 0.434 * cos(pi * a), 0.215, 0.002), 48
    )

    # Bright rear stabilizer, feathering into the midsole
    def wedge(a, b):
        x = 0.50 + 0.87 * a
        z = base(x) + 0.002 + b * 0.086 * sin(pi * a) ** 0.9
        return patch(x, z, 0.013)

    grid("Support", fiery, 65, 6, wedge, flip=s < 0)
# Bar lace between first eyelets and a woven pull tab
line(
    "Upper",
    lace,
    lambda a: upper(-0.628, (2 * a - 1) * 0.52, 0.009 + 0.019 * sin(pi * a) ** 0.23),
    0.028,
    32,
    oval=0.36,
    sides=12,
)


def rear(a, b):
    angle = -1.27 + 3.99 * a
    return V(
        (
            1.279 + 0.119 * cos(angle) + 0.041 * sin(angle),
            0.061 * (2 * b - 1),
            1.017 + 0.152 * sin(angle),
        )
    )


grid("Support", fiery, 54, 10, rear)
for j in (0, 1):
    line("Support", fiery, lambda a: rear(a, j), 0.005, 48)
for j in (0.10, 0.90):
    sewn("Support", ink, lambda a: rear(a, j), 19, 0.0018)
# Assemble, weld panel seams and orient manifold islands
for layer, (vs, fs, ms, us) in store.items():
    geom = bpy.data.meshes.new(layer)
    geom.from_pydata(vs, [], fs)
    unique = list(dict.fromkeys(ms))
    for label in unique:
        geom.materials.append(mats[label])
    uv = geom.uv_layers.new()
    for loop in geom.loops:
        uv.data[loop.index].uv = us[loop.vertex_index]
    for poly, mat in zip(geom.polygons, ms):
        poly.material_index = unique.index(mat)
        poly.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(geom)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.00002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(geom)
    bm.free()
    obj = bpy.data.objects.new(layer, geom)
    bpy.context.collection.objects.link(obj)
    print(layer, len(geom.vertices), len(geom.loop_triangles))
bpy.ops.export_scene.gltf(
    filepath=str(root.parent / "web/public/shoe.glb"),
    export_format="GLB",
    export_animations=False,
)
# Studio
scene = bpy.context.scene
scene.world = bpy.data.worlds.new("Shadow")
scene.world.color = (0.075, 0.075, 0.075)
scene.render.engine = "CYCLES"
scene.render.fps = 60
scene.render.fps_base = 1.0
scene.frame_start, scene.frame_end = 1, 2400
scene.cycles.samples = 6
scene.render.resolution_x = 1440
scene.render.resolution_y = 810


def point(obj):
    obj.rotation_euler = (
        (V((0, 0, 0.58)) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )


for pos, power, size in [
    ((-2, -1.7, 3), 146, 2.1),
    ((1.1, 1.3, 1.8), 181, 1.65),
    ((2, -1, 1.5), 39, 1),
]:
    bpy.ops.object.light_add(type="AREA", location=pos)
    light = bpy.context.object
    light.data.energy = power
    light.data.shape = "DISK"
    light.data.size = size
    point(light)
bpy.ops.object.camera_add(location=(-2.1, -6, 2.25))
cam = scene.camera = bpy.context.object
cam.data.lens = 67
point(cam)
bpy.ops.wm.save_as_mainfile(filepath=str(root / "stride.blend"), compress=True)
