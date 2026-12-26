# STRIDE soundtrack

The film starts on sample zero of `stride.wav`. Keep playback at unity gain. At 24 fps each picture frame occupies exactly 2,000 samples per channel.

## Build

From the repository root, run `uv run sound/mix.py`. The script declares its Python dependencies and reads the lossless sources in this directory. The mix takes 40 seconds at 48 kHz stereo, with 24-bit PCM output. The reference render measured −14.7 LUFS integrated and −1.3 dB true peak.

For a separate listening copy, run `ffmpeg -n -i sound/stride.wav -codec:a libmp3lame -q:a 2 sound/stride.mp3`. Both renders are excluded from Git.

## Cue sheet

| Seconds | Picture | Audio |
| --- | --- | --- |
| 0–4 | Light sweep | A passing air wave leads the first impact by 26 ms. The musical downbeat arrives at 2 s. |
| 4–10 | Material studies | Woven cloth, stretched cord and rubber alternate with short silences. |
| 10–18 | Exploded construction | Seven catches move across the stereo field before the assembly locks together. |
| 18–25 | Compression | Two pitched versions of the same impact land at 20.5 and 23 s. Reversed friction follows the foam's return. |
| 25–33 | Ground contacts | Eight different footfalls land one second apart from 25.5 s. A brief dip in score level exposes each attack. |
| 33–40 | Hero | A final chord at 36 s decays into silence. |

## Sources and rights

All three source recordings were generated specifically for this project using the Sound tool. No external commercial recordings, stock libraries, sample packs or reference tracks were supplied. The recordings are included as lossless FLAC files so the mix can be rebuilt offline once dependencies are installed.

- `score.flac` contains the original instrumental cue at 120 BPM.
- `foley.flac` contains isolated shoe contacts, textiles, rubber and latches.
- `air.flac` contains passing air, low impacts, mechanical motions and a riser.

The mix script selects and retimes regions, places transients, filters the effects, adds short studio reflections, rides the music level and limits linked stereo peaks. The source recordings and finished mix are campaign assets. Their inclusion here grants no separate stock-audio redistribution license.
