# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "soundfile==0.14.0"]
# ///
"""STRIDE • theatrical sound edit, 24 frames per second, 2,000 samples per frame."""

from pathlib import Path

import numpy as np
from scipy import ndimage, signal
import soundfile as sf

ROOT = Path(__file__).resolve().parent
FS = 48_000
N = FS * 40


def read(name):
    x, rate = sf.read(ROOT / "sources" / f"{name}.flac", always_2d=True)
    assert rate == FS and x.shape[1] == 2
    return x


def db(decibels):
    return np.power(10.0, np.asarray(decibels) / 20)


def eq(x, hz, mode):
    sos = signal.butter(2, hz, mode, output="sos", fs=FS)
    return signal.sosfilt(sos, x, axis=0)


score, foley, air = map(read, ["score", "foley", "air"])
assert score.shape == (N, 2)
fx = np.zeros_like(score)
duck = np.zeros(N)
time = np.arange(N) / FS

# The middle time in each region marks its sync point, independently of pre-roll.
takes = {
    "wake": (air, 0.02, 0.235, 0.46),
    "silk": (air, 2, 2.215, 2.47),
    "slip": (air, 4, 4.235, 4.52),
    "bass": (air, 5.945, 5.998, 7.905),
    "body": (air, 7.945, 8.002, 9.89),
    "pin": (air, 9.955, 10.004, 10.38),
    "catch": (air, 10.46, 10.89, 11),
    "ratchet": (air, 11.01, 11.25, 11.54),
    "guide": (air, 11.53, 11.888, 12.02),
    "spring": (air, 12.02, 12.17, 12.34),
    "slide": (air, 12.34, 12.73, 13.01),
    "hiss": (air, 13.02, 13.42, 13.65),
    "lift": (air, 14.025, 16.995, 17.12),
    "lace": (foley, 10.065, 10.275, 11.81),
    "tie": (foley, 11.46, 11.945, 12.12),
    "grain": (foley, 10.76, 11, 11.425),
    "grip": (foley, 14.495, 14.76, 15.41),
    "snap": (foley, 15.48, 15.665, 16.08),
    "lock": (foley, 17.115, 17.185, 17.39),
    "clip": (foley, 17.434, 17.5, 17.84),
    "tick": (foley, 17.96, 18, 18.3),
    "clasp": (foley, 18.46, 18.535, 18.79),
}
for i, strike in enumerate(
    [0.280, 1.352, 1.985, 3.142, 3.795, 4.44, 6.228, 6.873, 7.555, 8.175]
):
    takes[i] = (foley, strike - 0.055, strike, strike + 0.542)


def cue(source, at, level, speed=1, pan=0, hp=40, lp=None, depth=0):
    """Match the transient to picture. A negative rate plays back from the tail."""
    tape, start, mark, end = takes[source]
    sample = tape[round(start * FS) : round(end * FS)].copy()
    # Short cosine fades prevent clicks without dulling an onset.
    n = round(0.012 * FS)
    window = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    sample[:n] *= window[:, None]
    sample[-n:] *= window[::-1, None]
    if speed < 0:
        sample = sample[::-1]
    if abs(speed) != 1:
        sample = signal.resample(sample, round(len(sample) / abs(speed)), axis=0)
    sample = eq(sample, hp, "highpass")
    if lp:
        sample = eq(sample, lp, "lowpass")
    # Center is unity. The power sum remains constant over the pan trajectory.
    origin = round(
        FS * (at - ((mark - start) if speed > 0 else (end - mark)) / abs(speed))
    )
    seconds = (np.arange(len(sample)) + origin) / FS - at
    if isinstance(pan, tuple):
        pan = np.interp(seconds, [-0.23, 0.23], pan)
    sample *= db(level) / np.max(np.abs(sample))
    sample *= np.sqrt(np.stack([1 - pan, 1 + pan], axis=-1))
    first = max(0, origin)
    last = min(N, origin + len(sample))
    fx[first:last] += sample[first - origin : last - origin]
    # Brief openings in the score keep each downstroke audible on small speakers.
    if depth:
        window = np.interp(
            time[first:last] - at,
            [-0.04, -0.005, 0.045, 0.18],
            [0, depth, depth, 0],
            right=0,
        )
        duck[first:last] = np.maximum(duck[first:last], window)


# Reveal. The first pressure wave moves across the field before the score opens.
cue("slip", 0.224, -8, 0.70, (0.9, -0.8))
cue("body", 0.25, -6, 0.92, hp=27)
cue(0, 0.25, -10, 0.78)
cue("grain", 0.32, -19, 0.45, (0.1, -0.7))
cue("lift", 1.99, -17, 1.4, (-0.5, 0.15))
cue("wake", 1.96, -12, 0.53, (-0.7, 0.45))
cue("snap", 2, -15, 0.55, depth=1.6)
cue("silk", 3.934, -13, 0.52, (0.8, -0.5))

# Macros. The laces and stretched lining are given their own stereo positions.
cue("lace", 4, -15, 1.12, (-0.22, 0.12), hp=240)
cue("pin", 4, -16, 1.42)
cue("tie", 5.5, -12, 0.79, 0.18)
cue("grip", 5.56, -16, 1.27, 0.21)
cue("silk", 5.46, -17, 1.15, (-0.47, 0.28))
cue("wake", 6.96, -16, 0.79, (0.28, -0.41))
cue(2, 7, -10, 0.87, -0.08, depth=2)
cue("grip", 7.12, -16, 0.73, -0.22)
cue("snap", 8.5, -13, 0.61, -0.08)
cue("body", 8.5, -13, 1.28)
cue("lift", 9.99, -12, 1.51, (-0.5, 0.1))
cue("slide", 9.50, -19, 1.27, 0.27)

# Disassembly. Seven clicks step apart and recede from the listener.
cue("wake", 9.97, -13, 0.74, (-0.8, 0.55))
cue("bass", 10, -11, 1.05, hp=31, depth=1)
for i, part in enumerate(["catch", "lock", "guide", "clip", "spring", "tick", "hiss"]):
    cue(
        part,
        10.5 + i * 0.3125,
        -12 - i * 0.54,
        0.74 + 0.08 * i,
        -0.45 + 0.15 * i,
        hp=180,
    )
cue("lift", 12.5, -22, 1.11, (-0.45, 0.35))
cue("silk", 14.475, -15, 0.46, (-0.79, 0.9))
cue("ratchet", 15, -13, 0.87, 0.31)
cue("silk", 16.23, -15, 0.95, (0.8, -0.6))
cue("body", 17.29, -16, -1.12, hp=31)
cue("slide", 17.188, -14, 0.95, -0.34)
cue("clasp", 17.333, -10, 0.80, depth=1.7)
cue("snap", 17.343, -12, 0.82)
cue("slip", 17.89, -12, 0.66, (-0.35, 0.39))
cue("pin", 18, -16, 0.54, 0.14)

# Pressure and rebound. Use the same physical textures in reverse on release.
cue("grain", 18.44, -15, 0.32, (-0.5, 0.22))
for t, rate, level in [(20.5, 0.86, 0), (23, 1.13, 0.5)]:
    cue("lift", t, -17 + level, rate * 1.43, (0.2, -0.22))
    cue("wake", t - 0.059, -13 + level, 0.77 * rate, (0.36, -0.23))
    cue(6, t, -6 + level, rate, hp=45, depth=5.5)
    cue("bass", t, -8 + level, 0.84 * rate, hp=24)
    cue("snap", t + 0.008, -10 + level, rate * 0.7)
    cue("grip", t + 0.184, -12 + level, rate * 0.85, -0.18)
    cue("silk", t + 0.526, -14 + level, -0.58 * rate, (-0.35, 0.45))
    cue("grain", t + 0.72, -20 + level, -0.85 * rate, 0.35)
cue("silk", 22.483, -15, 0.66, (-0.42, 0.69))
cue("lock", 24.50, -15, 1.2)
cue("clip", 24.75, -14, 0.95)
cue("slip", 24.976, -10, 0.62, (0.85, -0.8))

# Ground contacts. Leave space between the airborne whooshes for the lead.
cue("body", 25, -12, 1.06, hp=29, depth=1.6)
for i, step in enumerate([0, 3, 5, 7, 4, 8, 2, 6]):
    t = 25.5 + i
    side = (-1) ** i
    cue(
        step,
        t,
        -6.5,
        [1.01, 0.93, 1.11, 0.88, 1.03, 0.96, 0.91, 0.86][i],
        side * 0.11,
        depth=3.6,
    )
    cue("grain", t + 0.054, -20, 1.85 - i * 0.075, -side * 0.35, hp=670)
    if i % 2 == 0:
        cue("wake" if i < 4 else "slip", t - 0.07, -15, 1.18 - i * 0.086, (0.85, -0.78))
    else:
        cue("silk", t + 0.139, -17, -0.85 - i * 0.03, (0.5, -0.8))

# Float and end lockup. Preserve the last chord's natural tail.
cue("lift", 32.99, -15, 1.65)
cue("slip", 32.992, -12, 0.49, (0.83, -0.56))
cue("pin", 33, -18, 0.38, lp=5800)
cue("lift", 36, -21, 0.94)
cue("catch", 36, -16, 0.61, 0.09)
cue("body", 36, -13, 1.18, hp=36, depth=0.8)

# Early reflections from a hard studio floor and side walls. Damping keeps the
# low end centered and prevents brittle high-frequency echoes on the clicks.
reflections = eq(eq(fx, 310, "highpass"), 6400, "lowpass")
for delay, gain in [
    (0.016, -19),
    (0.029, -21),
    (0.048, -23),
    (0.083, -26),
    (0.129, -29),
]:
    lag = round(delay * FS)
    fx[lag:] += db(gain) * reflections[:-lag, ::-1]

mix = eq(score * db(-duck)[:, None] + fx, 24, "highpass")
# Linked lookahead limiting, followed by a fourfold intersample peak check.
peak = np.max(np.abs(mix), axis=1)
ceiling = ndimage.maximum_filter1d(peak, size=3841, origin=960)
gain = ndimage.uniform_filter1d(
    np.minimum(1, db(-1.6) / np.maximum(ceiling, 1e-8)), 1201
)
mix *= gain[:, None]
true_peak = max(np.max(np.abs(signal.resample_poly(ch, 4, 1))) for ch in mix.T)
mix *= db(-1.3) / true_peak
sf.write(ROOT / "stride.wav", mix, FS, subtype="PCM_24")
