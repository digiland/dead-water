# Dead Water

A 61-second action-film trailer written in [Blood](https://github.com/vincentkoc/blood-anything). Watch [`dead-water.mp4`](dead-water.mp4), or build the page and have your own graphics card draw it live.

![A speedboat races away from an exploding oil rig](web/poster.jpg)

**The film contains bright explosion flashes.**

There is no footage, no model files and no samples. A Blood program compiled to WebAssembly directs the shots, simulates the ocean, builds the helicopters, boat and rig, and issues every WebGL 2 call. A second Blood program makes the soundtrack. The shaders are GLSL, which WebGL requires, and `web/shell.js` passes Blood's calls to the browser.

## Build

You need Blood 0.0.19, clang 20 and lld 20 (clang 18 fails on the WebAssembly build), and ffmpeg.

```bash
./make.sh film      # web/film.wasm
./make.sh sound     # out/soundtrack.wav
./make.sh page      # dist/, the web page
python3 -m http.server -d dist
```

To render the video again you also need Node.js and Playwright with Chromium:

```bash
./make.sh frames 2  # 1,464 frames with 2 workers; took about an hour on 4 CPU cores with no GPU
./make.sh video     # out/dead-water.mp4
node tools/still.js 640 268 2 20 43.6   # one frame, at 43.6 s, into out/
```

## Where things are

| File | What it does |
|---|---|
| `src/director.blood` | The cut: every shot, camera move and explosion |
| `src/film.blood` | Draws a frame, pass by pass |
| `src/ocean.blood` | Wave spectrum and Fourier transforms |
| `src/models.blood`, `src/mesh.blood` | Helicopter, boat, rig and wreckage |
| `src/shaders.blood` | GLSL: sky, sea, solids, fire, particles, lens and grade |
| `soundtrack/src/score.blood` | Music, engines, sea and blasts, timed from `director.blood` |
| `web/` | The page and its WebGL bridge |
| `tools/` | Offline rendering |

## Known limits

- Live mode has only been run on a software renderer, at its lowest detail. Its speed on a real graphics card is untested.
- The page switches to the recorded video when live drawing is too slow.

The title font is Anton, under the SIL Open Font License (`web/anton-LICENSE.txt`).

## Heartwood

[`heartwood/`](heartwood) is the second film: 96 seconds in a rainforest, with two hunters, a storm, a macaw and some frogs. Watch [`heartwood.mp4`](heartwood/heartwood.mp4).
