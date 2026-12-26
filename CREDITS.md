# Asset and license notes

## Campaign

STRIDE S–01 is an original fictional running shoe. The geometry, panel patterns, textures, custom heel lettering, split accent, studio environment, track, animations, stills, website and campaign graphics were made for this production. The Blender scene and glTF package contain generated assets. No manufacturer files, scanned footwear, stock photographs, HDR panoramas or commercial recordings were imported. The product and force response are visual concepts. No physical test result or trademark clearance is implied.

The original instrumental, effects and air recordings were created for this campaign with the Sound tool. The lossless sources and edit notes are in [sound](sound/README.md). No third-party tracks or external music samples were supplied.

No general license to reuse the campaign, its custom code or its assets is granted by publication. The rights holder retains applicable rights. The following independent licenses continue to apply to third-party material.

## Typography

Archivo variable, copyright 2020 The Archivo Project Authors, is distributed through Fontsource under the [SIL Open Font License 1.1](web/public/archivo-license.txt). The film and site use the unmodified Latin face. The site serves this notice as `/archivo-license.txt`.

## Software

- Blender and its Python API generate the geometry and Cycles studio scene. Blender itself is distributed under the [GNU GPL](https://www.blender.org/about/license/).
- React, React DOM, Three.js and React Three Fiber ship with the viewer. Vite emits the dependency notices at `/dependencies.txt` during the production build. The [React Three Fiber notice](web/public/fiber-license.txt) is also supplied separately.
- Remotion and its media components are build tools covered by the [Remotion license](https://www.remotion.dev/docs/license). Check eligibility for the applicable license before rendering. No Remotion runtime is required to play the exported MP4s.
- FFmpeg, ModernGL, glcontext, NumPy, Pillow, pygltflib, Embreex, SciPy and SoundFile are external production dependencies. Install them from their original distributions under their respective licenses. The dependency lockfiles and script metadata pin project dependencies. No system tools are vendored.
