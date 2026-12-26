"""Offline GL stage. Run from the repository root with .venv/bin/python render/shoot.py -h."""

from pathlib import Path
import argparse, subprocess, time
import numpy as np
from PIL import Image
import moderngl as gl
from geometry import load
from motion import view

root = Path(__file__).parent
FILM_FPS = 60


class Stage:
    def __init__(self, width):
        self.size = (width, width * 9 // 16)
        self.ctx = ctx = gl.create_standalone_context(require=330)
        print(ctx.info["GL_RENDERER"], self.size, flush=True)
        a, i, names = load()
        self.sole = a[a[:, 11] == 6, :3]
        refs = {
            "STONE": "Foam Stone",
            "CHALK": "Foam Chalk",
            "MESH": "Mesh Ecru",
            "LINING": "Lining Graphite",
            "RUBBER": "Rubber Obsidian",
            "EMBER": "Rubber Ember",
            "LACE": "Lace Cotton",
            "CARBON": "Plate Carbon",
        }
        defs = "".join(f"#define {k} {names.index(v)}\n" for k, v in refs.items())

        def program(vert, frag):
            def shader(name):
                return (
                    (root / name)
                    .read_text()
                    .replace("#version 330\n", "#version 330\n" + defs)
                )

            return ctx.program(
                vertex_shader=shader(vert + ".vert"),
                fragment_shader=shader(frag + ".frag"),
            )

        self.shoe = program("shoe", "shoe")
        self.obj = ctx.vertex_array(
            self.shoe,
            [
                (
                    ctx.buffer(a.tobytes()),
                    "3f 3f 2f 3f 4f 2f",
                    "pos",
                    "normal",
                    "uv",
                    "base",
                    "info",
                    "ao",
                )
            ],
            ctx.buffer(i.tobytes()),
        )
        self.studio = program("full", "studio")
        self.env = ctx.vertex_array(self.studio, [])
        self.post = program("full", "finish")
        self.fx = ctx.vertex_array(self.post, [])
        self.dust = program("dust", "dust")
        rng = np.random.default_rng(128)
        self.cloud = ctx.vertex_array(
            self.dust,
            [(ctx.buffer(rng.random((5500, 4), dtype="f4").tobytes()), "4f", "seed")],
        )
        self.noise = ctx.texture(
            (512, 512), 3, rng.integers(0, 256, (512, 512, 3), "u1").tobytes()
        )
        self.noise.build_mipmaps()
        self.rgb = ctx.texture(self.size, 4, dtype="f2")
        self.rgb.repeat_x = self.rgb.repeat_y = False
        self.scene = ctx.framebuffer([self.rgb], ctx.depth_renderbuffer(self.size))
        self.output = ctx.framebuffer([ctx.texture(self.size, 4)])

    def frame(self, t, mode="film", samples=1, fps=FILM_FPS):
        ctx = self.ctx
        for s in range(samples):
            # One-sided shutter never samples across a cut.
            state = view(t + 0.42 * s / samples / fps, self.sole, mode)
            vp = state["vp"]
            if samples > 1:
                vp[:2] += np.outer(
                    2
                    * (np.array([(s + 0.5) / samples, ((s * 0.618) % 1)]) - 0.5)
                    / self.size,
                    vp[3],
                )
            state.update(
                poster=int(mode == "hero"),
                inv=np.linalg.inv(vp),
                scale=self.size[0] / 1920,
                rnd=0,
                hdr=1,
                wire=int(mode == "wire"),
                mixWeight=1 / (s + 1),
            )
            for program in (self.shoe, self.studio, self.post, self.dust):
                for k, v in state.items():
                    if k in program:
                        if k in ["vp", "inv"]:
                            program[k].write(v.T.astype("f4").tobytes())
                        else:
                            program[k].value = (
                                tuple(v) if isinstance(v, np.ndarray) else v
                            )
            self.scene.use()
            self.scene.clear(depth=1)
            ctx.enable_only(gl.DEPTH_TEST)
            self.noise.use(0)
            self.env.render(vertices=3)
            self.obj.render()
            if mode == "wire":
                ctx.wireframe = True
                ctx.depth_func = "<="
                self.shoe["wire"].value = 2
                self.obj.render()
                ctx.wireframe = False
                ctx.depth_func = "<"
            if 0 <= state["age"] < 1:
                ctx.enable(gl.PROGRAM_POINT_SIZE | gl.BLEND)
                ctx.blend_func = gl.ONE, gl.ONE
                self.cloud.render(mode=gl.POINTS)
            self.output.use()
            ctx.enable_only(gl.BLEND)
            ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
            self.rgb.use(1)
            self.fx.render(vertices=3)
        return self.output.read(components=4)

    def still(self, t, path, mode="film", samples=1):
        im = (
            Image.frombytes("RGBA", self.size, self.frame(t, mode, samples, fps=24))
            .convert("RGB")
            .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        )
        im.save(path, quality=96, subsampling=0)

    def video(self, path, start, stop, mode, samples, crf, fps=FILM_FPS):
        cmd = [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-s",
            "%dx%d" % self.size,
            "-pix_fmt",
            "rgba",
            "-r",
            str(fps),
            "-i",
            "-",
            "-vf",
            "vflip,scale=out_color_matrix=bt709,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            str(crf),
            "-g",
            str(fps),
            "-movflags",
            "+faststart",
            path,
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        clock = time.monotonic()
        for f in range(round(fps * start), round(fps * stop)):
            proc.stdin.write(self.frame(f / fps, mode, samples, fps))
            if f % fps == 0:
                print(
                    f, round(time.monotonic() - clock, 2), "seconds elapsed", flush=True
                )
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("ffmpeg")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("-w", type=int, default=1280)
    p.add_argument("-s", type=int, default=1)
    p.add_argument("-m", default="film")
    p.add_argument("-o", default=".work/preview.mp4")
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--end", type=float, default=40)
    p.add_argument("--crf", type=int, default=13)
    p.add_argument("--frames", type=float, nargs="+")
    opts = p.parse_args()
    stage = Stage(opts.w)
    if opts.frames:
        for t in opts.frames:
            stage.still(t, f".work/{opts.m}-{t:g}.jpg", opts.m, opts.s)
    else:
        stage.video(opts.o, opts.start, opts.end, opts.m, opts.s, opts.crf)
