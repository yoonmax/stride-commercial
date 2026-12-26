"""Camera, mechanical separation and ground-constrained stride cycle. Seconds, Y up."""

from math import sin, cos, pi, radians, exp
import numpy as np

V = lambda *v: np.array(v, float)


def smooth(t, a, b):
    k = min(1, max(0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


def unit(v):
    return v / np.linalg.norm(v)


def view(t, sole, mode="film"):
    yaw, pitch, roll, width, dist = 0, 10, 0, 4.2, 6
    target = V(0, 0.52, 0)
    shift = V(0, 0)
    angle, height, squash, sep, lift, aperture = 0, 0, 0, np.zeros(7), 0, 0
    stage = 0
    age = -1
    gain = 1
    beam = 0
    phase = 0
    if mode == "hero" or t >= 33:
        stage = 5
        if mode == "hero":
            k = cos(t * 2 * pi / 6)
            yaw = -15 + 13 * k
            pitch = 11 + 4 * sin(t * 2 * pi / 6)
            angle = 8 - 2 * k
            height = 0.30 + 0.06 * sin(t * 2 * pi / 6)
            width = 4.14
        else:
            k = 1 - (1 - smooth(t, 32.4, 36.8)) ** 2
            yaw = -104 + 103 * k
            pitch = 24 - 15 * k
            roll = 12 * (1 - k)
            angle = 21 - 15 * k
            height = 0.31 + 0.23 * (1 - k)
            width = 5.78 - 1.78 * k
        target = V(-0.06, 0.53 + height - (0.129 * (1 - k) if mode == "film" else 0), 0)
    elif mode == "layers" or 10 <= t < 18:
        stage = 2
        if mode == "layers":
            k = 0.5 - 0.5 * cos(pi * t / 3)
            u = 0.5 + 0.5 * sin(pi * t / 3)
        else:
            k = smooth(t, 10.05, 12.6) - smooth(t, 16.0, 17.6)
            u = (t - 10) / 8
        # Release from the chassis out, with a damped overshoot.
        for i, (dy, delay) in enumerate(
            [
                (1.77, 0.22),
                (0.76, 0.16),
                (-0.22, 0.08),
                (-0.58, 0),
                (-0.89, 0.08),
                (-1.17, 0.16),
                (-1.63, 0.22),
            ]
        ):
            a = smooth(t, 10.27 + delay, 12.23 + delay) - smooth(
                t, 16.12 - delay, 17.34 - delay
            )
            sep[i] = dy * (k if mode == "layers" else a + 0.028 * sin(2 * pi * a))
        yaw = -48 + 85 * u
        pitch = 7 + 5 * sin(2 * pi * u)
        roll = 12 - 19 * u
        width = 3.65 + 5.88 * k
        dist = 10.4
        target[1] = 0.52 + 0.136 * k
        shift = V(0.114 * k, 0)
        if mode == "layers":
            shift *= 0
        if mode == "film" and 14.5 <= t < 16.25:
            a = (t - 14.5) / 1.75
            width = 2.88 - 0.48 * a
            target = V(0.4 - 0.68 * a, -0.73 + 0.28 * a, 0)
            yaw = 32 - 55 * a
            pitch = 3 - 9 * a
            roll = -13
            shift *= 0
            aperture = 3
        if mode == "film" and t > 17.42:
            s = smooth(t, 17.42, 18)
            width -= 3.49 * s
            roll += (-8 - roll) * s
            pitch += (5 - pitch) * s
            yaw += (25 - yaw) * s
            dist += (2.4 - dist) * s
            target = target * (1 - s) + V(0.86, 0.19, 0.366) * s
    elif t < 4:
        stage = 0
        a = smooth(t, -0.14, 1.96)
        b = smooth(t, 1.65, 3.8)
        width = 0.26 + 4.08 * a - 0.6 * b
        dist = 3 + 3 * a
        yaw = 68 - 106 * a + 34 * b
        pitch = -26 + 32 * a + 5 * b
        roll = -52 + 65 * a - 19 * b
        target = V(0.87 * (1 - a), 0.42 + 0.12 * a, 0.31 * (1 - a))
        gain = 0.03 + 0.24 * a + 0.47 * b
        beam = -2.6 + 5.25 * smooth(t, 0.69, 3.27)
        angle = 12 - 7 * b
        age = t - 0.25
    elif t < 10:
        stage = 1
        u = (t - 4) % 1.5 / 1.5
        aperture = 7
        if t < 5.5:
            yaw = -55 + 30 * u
            pitch = 18 + 13 * u
            roll = 28
            dist = 1.6
            width = 0.138 + 0.29 * u
            target = V(-0.995 + 0.297 * u, 0.493 + 0.071 * u, 0.254)
        elif t < 7:
            yaw = 9 - 32 * u
            pitch = 56 + 15 * u
            roll = -31 + 15 * u
            dist = 1.9
            width = 0.85 + 0.25 * u
            target = V(-0.32 + 0.35 * u, 0.79 + 0.13 * u, 0.07)
            lift = sin(pi * u)
        elif t < 8.5:
            yaw = 4 + 23 * u
            pitch = -3 + 13 * u
            roll = 11
            dist = 2.5
            width = 1.15 - 0.49 * u
            target = V(0.37 + 0.81 * smooth(u, -0.32, 0.93), 0.413 + 0.18 * u, 0.332)
        else:
            yaw = -13 + 26 * u
            pitch = -76 + 20 * u
            roll = -31 - 22 * u
            dist = 2.1
            width = 0.81 + 1.32 * u**2
            target = V(-0.89 + 0.83 * u, 0.03, 0.07)
        beam = -1.5 + 3 * u
    else:
        stage = 3
        if t < 25:
            age = t - (20.5 if t < 22.5 else 23)
            a = smooth(t, 18, 20.64)
            width = 0.16 + 4.25 * a**1.7
            dist = 2.4 + 3.75 * a
            yaw = 25 * (1 - a) - 12 * a
            pitch = 5 + 4 * a
            roll = -8 * (1 - a)
            height = (
                0.76 * (1 - smooth(t, 19.5, 20.5))
                + 0.74 * sin(pi * smooth(t, 20.84, 23))
                + 0.7 * smooth(t, 23.36, 24.9)
            )
            squash = smooth(age, 0, 0.136) * (1 - smooth(age, 0.136, 0.48))
            target = V(
                0.86 * (1 - a),
                0.19 + 0.23 * a + height * (1.0 - 0.33 * a),
                0.366 * (1 - a),
            )
            aperture = 4 * (1 - a)
            if 0 <= age < 0.35:
                target[1] += 0.044 * exp(-age * 10) * sin(age * 44)
            if t >= 22.5:
                u = (t - 22.5) / 2.5
                yaw = 56 - 59 * u
                pitch = 8 + 14 * u
                roll = 6 - 18 * u
                width = 2.04 + 2.25 * smooth(u, 0.27, 0.87)
                target[0] = 0.65 * (1 - u)
                target[1] = 0.26 + 0.2 * u + height * 0.84
        else:
            stage = 4
            phase = (t - 0.5) % 1
            age = phase
            u = smooth(phase, 0.16, 1)
            angle = -7 + 26 * smooth(phase, 0, 0.24) - 26 * u
            squash = 0.84 * smooth(phase, 0, 0.063) * (1 - smooth(phase, 0.063, 0.20))
            rad = radians(angle)
            contact = -np.min(sole[:, 0] * sin(rad) + sole[:, 1] * cos(rad))
            height = contact + (0.57 + 0.11 * cos(pi * t)) * 4 * u * (1 - u)
            target = V(-0.04, 0.515 + 0.89 * height, 0)
            width = 4.52 + 0.22 * cos(t * pi)
            yaw = -12 + 27 * sin((t - 25) * 2)
            pitch = 9 + 7 * cos((t - 25) * 2)
            roll = -5
            if 27 <= t < 28:
                yaw = 120 - 58 * (t - 27)
                pitch = 13
                roll = 16
                width = 4.28
                target[1] = 0.35 + 1.23 * height
            elif 28 <= t < 29:
                yaw = -7 + 23 * (t - 28)
                pitch = 70
                roll = -22
                width = 4.71
            elif 29 <= t < 30:
                width = 2.14
                yaw = -56 + 57 * (t - 29)
                pitch = 6
                target[0] = -0.58
            elif 30 <= t < 32:
                yaw = -64 + 73 * (t - 30) / 2
                pitch = 23 - 9 * (t - 30)
                width = 5.66 - 0.57 * (t - 30)
                roll = 13 - 9 * (t - 30)
            elif t >= 32:
                yaw = -19 - 74 * smooth(t, 32, 33)
                pitch = 6 + 18 * smooth(t, 32, 33)
                roll = 8
                width = 4.18 + 1.53 * smooth(t, 32.23, 33)
                target[1] -= 0.1 * smooth(t, 32.43, 33)
    # Perspective orbit with independent sensor roll and off-axis composition.
    y, p, r = map(radians, (yaw, pitch, roll))
    z = V(sin(y) * cos(p), sin(p), cos(y) * cos(p))
    right = V(cos(y), 0, -sin(y))
    up = np.cross(z, right)
    x = right * cos(r) + up * sin(r)
    eye = target + z * dist
    basis = np.stack([x, np.cross(z, x), z])
    world = np.eye(4)
    world[:3, :3] = basis
    world[:3, 3] = -basis @ eye
    lens = 2 * dist / width
    proj = np.array(
        [
            [lens, 0, -shift[0] * 2, 0],
            [0, lens * 16 / 9, -shift[1] * 2, 0],
            [0, 0, -1.002, -0.1001],
            [0, 0, -1, 0],
        ]
    )
    if mode in ("hero", "layers"):
        t = t * 2 * pi / 6 / 1.52
    return dict(
        vp=proj @ world,
        eye=eye,
        axis=z,
        focus=dist,
        aperture=aperture,
        pose=V(radians(angle), height, squash, lift),
        sep=sep,
        stage=stage,
        age=age,
        gain=gain,
        beam=beam,
        tm=t,
    )
