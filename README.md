# STRIDE S–01

**Motion, engineered.** An original running shoe, a 40-second CGI launch film at 60 fps and an interactive study of its construction.

[Interactive showcase](https://stride-commercial.vercel.app) · [Film and production files](https://github.com/yoonmax/stride-commercial/releases/tag/v1.1.0) · [4K60 master](https://github.com/yoonmax/stride-commercial/releases/download/v1.1.0/STRIDE-4K.mp4) · [1080p60 film](https://github.com/yoonmax/stride-commercial/releases/download/v1.1.0/stride.mp4)

![Three-quarter view of the S–01 in the dark studio](web/public/media/thumbnail.jpg)

The same seven-part Blender model appears in the film and the viewer. The shoe carries two tapered slashes, a chalk upper, an orange footbed, a dark reinforcement plate and individually formed tread blocks. Its compression is an artistic illustration of load and recovery. No measured performance is claimed.

| Time | Picture |
| --- | --- |
| 00–04 | A narrow light passes under the tread and opens to a side profile. |
| 04–10 | Macro passes move over the knit, lacing, heel stamp and rubber. |
| 10–18 | The shell, lining, support, insole, foam, plate and outsole separate. |
| 18–25 | A pullback from the foam leads into two pressure waves. |
| 25–33 | Eight footfalls carry the camera from the side to the heel and overhead. |
| 33–40 | The shoe settles into a light studio before the wordmark appears. |

## Run the showcase

Use Node.js 24 or 26 and npm. From the repository root, restore the three videos from the release. They are intentionally kept outside Git.

```sh
gh release download v1.1.0 -R yoonmax/stride-commercial -D web/public/media -p stride.mp4 -p hero.mp4 -p layers.mp4
cd web
npm ci
npm run dev
```

Drag the model or use arrow keys to orbit. Switch to Exploded and select a component for an isolated view. The cushioning control applies and releases load. The site defers WebGL until the inspector approaches the viewport and provides stills and an illustration when WebGL is unavailable. Use `npm run build` for `web/dist`. Deploy from `web/` with all three local MP4s present.

## Recreate the film

The reference build uses Blender 5.3, Python 3.12, uv, FFmpeg with libx264, Node and npm on Apple silicon. The offline stage needs an OpenGL 3.3 context. On headless Linux supply a display or configure an EGL context. Allow room for the UHD plate, final encodes and the Remotion browser cache. Work from a clean checkout because the build replaces generated assets.

```sh
uv venv --python 3.12 .venv
uv pip install -r render/requirements.txt
npm ci --prefix film
npm ci --prefix web
mkdir -p .work/60
gh release download v1.1.0 -R yoonmax/stride-commercial -D .work/60 -p soundtrack.m4a
STRIDE_AUDIO=.work/60/soundtrack.m4a sh render/build.sh
```

The supplied AAC stream preserves the signed-off soundtrack byte for byte. To use a changed mix instead, run `sh render/build.sh` without `STRIDE_AUDIO`. The [previous 24 fps release](https://github.com/yoonmax/stride-commercial/releases/tag/v1.0.0) is archived separately.

1. [Blender geometry](model/build.py) constructs a continuous last, shaped perimeter rings, eyelets, laces, support panels, split foam, plate and tread. It exports [the editable scene](model/stride.blend) and [the web model](web/public/shoe.glb). The scene contains a Cycles look-development rig.
2. [Geometry preparation](render/geometry.py) bakes ambient visibility by ray tracing each vertex twice, assembled and isolated. The [Python stage](render/shoot.py) draws the Blender geometry with GLSL materials, a GGX lighting model, a seeded particle burst, focus blur and subframe shutter sampling. The camera and impact curves live in [motion.py](render/motion.py). Every frame starts at its own time in seconds, with four samples across a 42% shutter interval at 60 fps.
3. [Sound editing](sound/README.md) creates a 48 kHz stereo mix. [Remotion](film/README.md) sequences the photography, titles and audio at 60 fps. For delivery, FFmpeg composites the transparent title passes onto the UHD render, muxes the stereo stream into `out/STRIDE-4K.mp4` and downsamples the picture to `web/public/media/stride.mp4`. Both files retain the same 60 fps presentation timestamps.
4. [Asset rendering](render/assets.py) also generates the [hero](web/public/media/hero.jpg), [layer study](web/public/media/layers.jpg), [wireframe](web/public/media/wire.jpg), [mesh](web/public/media/mesh.jpg), [lace](web/public/media/lace.jpg), [sole](web/public/media/sole.jpg), [tread](web/public/media/tread.jpg) and two six-second silent loops. Those separate background loops stay at 24 fps.

### Review a change

```sh
blender -b model/stride.blend --python-exit-code 1 -P model/check.py
.venv/bin/python render/check.py
.venv/bin/python render/shoot.py -w 1280 --frames 2.7 4.9 6.1 8.3 13 20.65 27.5 35
.venv/bin/python render/shoot.py -w 1280 -s 2 --start 18 --end 25 -o .work/impact.mp4
npm run lint --prefix film
.venv/bin/python render/verify.py
```

The Blender check reviews topology and writes seven camera studies. The projection check measures screen clearance and outsole contact from the exported vertices. Intermediate previews and visibility caches live in `.work/`.

[Asset credits and licensing](CREDITS.md)

## Release checks

The reference 4K and 1080p files contain 2,400 frames each and 40 seconds of 48 kHz stereo audio. The media check verifies each presentation timestamp with FFprobe, checks consecutive pictures during motion, decodes both exports, compares every untitled frame to the native photography, checks the mix against the uncompressed WAV and measures the joins of the two loops. Run it after the full build. The last two shots were reviewed across the logo wipe as well as at the final fade.

Desktop browser checks covered Chrome and Firefox. Phone layouts were tested with mobile browser emulation, including touch input in WebKit. The deployed player can seek and load an optional English caption track. Desktop orbit controls support pointer and keyboard input.
