# Film edit

The Stride composition runs from frame 0 through frame 959 at 24 fps. Its six video items share one continuous UHD photography pass. The model identifier, impact caption and final wordmark have separate timing boundaries. The mix starts at frame zero.

Run `npm ci` here. To edit without rebuilding the 3D pass, download `picture.mp4` and `stride.wav` from the [release](https://github.com/yoonmax/stride-commercial/releases/tag/v1.0.0) into `film/public/`. Open the timeline with `npm run dev`. For the complete source build see the [project instructions](../README.md).

```sh
npx remotion still Stride out/assembly.png --frame=314 --timeout=150000
npx remotion render Stride out/STRIDE-4K.mp4 --concurrency=4 --jpeg-quality=99 --crf=14 --audio-bitrate=320k --timeout=150000 --x264-preset=fast
```

The long timeout accommodates the first launch of the bundled browser on a busy GPU. The type uses the locally bundled Archivo variable font. The renderer bakes the camera path, material response, deformation and particles into picture.mp4. Edit those curves in `render/motion.py` and their effects in the GLSL files. The music and effects edit lives in `sound/mix.py`.
