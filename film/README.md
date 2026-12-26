# Film edit

The Stride composition runs from frame 0 through frame 2,399 at 60 fps. Its six video items share one continuous UHD photography pass. The model identifier, impact caption and final wordmark have separate timing boundaries. The mix starts at frame zero.

Run `npm ci` here. To edit without rebuilding the 3D pass, download `picture.mp4` and `stride.wav` from the [release](https://github.com/yoonmax/stride-commercial/releases/tag/v1.1.0) into `film/public/`. Open the timeline with `npm run dev`. For the complete source build see the [project instructions](../README.md).

```sh
npx remotion still Stride out/assembly.png --frame=785 --timeout=150000
npx remotion render Stride out/STRIDE-4K.mp4 --concurrency=4 --jpeg-quality=99 --crf=14 --audio-bitrate=320k --timeout=150000 --x264-preset=fast
```

The long timeout accommodates the first launch of the bundled browser on a busy GPU. The type uses the locally bundled Archivo variable font. The renderer bakes the camera path, material response, deformation and particles into picture.mp4. Edit those curves in `render/motion.py` and their effects in the GLSL files. The music and effects edit lives in `sound/mix.py`.

## Release pipeline

The animated labels retain the original easing curves. Their clock is continuous, so the 60 fps timeline can evaluate fractional positions between the original design keys. The assembly cue falls at 11.375 seconds. Its first visible frame is 683, and the interpolation accounts for the half-frame offset.

The full-composition command above is useful for previewing an edit. To reproduce the release, use the root build script. It renders three transparent Remotion sequences for frames 683–869, 1205–1344 and 2140–2399. The compositor uses their absolute frame indices, leaving the photography untouched outside those ranges. The 48 kHz soundtrack starts at time zero with 800 samples per frame per channel.
