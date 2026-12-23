# HEARTWOOD

A short rainforest film, about a minute and a half, written in [Blood](https://github.com/vincentkoc/blood-anything) and drawn with WebGL 2.
Watch [`heartwood.mp4`](heartwood.mp4).

A young tracker hears something. A storm comes over the ridge, and the old hunter runs to find her.

Every frame and every sound is computed. There are no photographs, textures or recordings.

## What comes from elsewhere

- **Heads**: the [ICT Face Model Light](https://github.com/USC-ICT/ict-facekit) by the USC Institute for Creative Technologies (MIT; the notice is
  in `data/LICENSE.ICT-FaceKit.txt`). It is an average head, a hundred ways a head can differ from it, and 53 facial movements. `cast/` blends
  those into two invented people. They are nobody in particular.
- **Bodies**: MakeHuman's base mesh, shape targets, skeleton and weights (CC0; see `data/LICENSE.ASSETS.md`).
- **Title**: set in Anton (SIL Open Font Licence).

Everything after that is this project's own: acting, skin, eyes, hair, sweat, rain, forest, light and sound.

## How the people work

| File | What it does |
| --- | --- |
| `cast/src/cast.blood` | Blends two invented people from the head model and packs them |
| `src/act.blood` | Feelings as sets of facial muscles, blinks, and how the head turns on the neck |
| `src/play.blood` | The film: what each person does, where the camera is and how it is lit, at any moment |
| `src/face.blood` | Smooths 21,000 polygons to about 83,000 on every exposure |
| `src/hair.blood` | 460 guide hairs with weight and stiffness lead 15,000 drawn ones; water gathers them into locks |
| `src/fur.blood` | Brows, lashes, beard and cropped hair |
| `src/look.blood` | Light under the skin, pores, creases, sweat, running water, irises, wet hair, cloth, rain |
| `src/lens.blood` | The forest around them, the out-of-focus backdrop, and the film's grade |
| `src/stage.blood` | Runs the passes for each exposure |
| `src/frogs.blood` | Tree frogs: waking, scattering, and a leap that pushes off, flies and lands in the water |
| `src/sky.blood` | The forest from the air, a scarlet macaw on beating wings, and the storm with lightning inside it |
| `runcast/`, `src/runner.blood` | The hunter's body and clothes, his run, and the boot in the puddle |
| `web/edit.js` | The cut: which shot runs, and for how long |
| `soundtrack/` | The five-note theme, players, storm, forest and close-up effects, all synthesised |

JavaScript only passes WebGL calls through (`web/shell.js`) and saves frames (`farm.js`).

## Build

You need Blood, clang and lld, Node with Playwright, and ffmpeg.

```
git clone https://github.com/USC-ICT/ict-facekit data/ict-facekit   # only needed for cast
./make.sh cast      # web/people.bin
bash runcast.sh     # web/runner.bin
./make.sh film      # web/wood.wasm
./make.sh sound     # out/soundtrack.wav
./make.sh frames 2  # frames/, two workers; can be stopped and resumed
./make.sh video     # out/heartwood.mp4
```

A frame is six exposures averaged together, which gives motion blur, depth of field and smooth hair. On a four-core machine without a graphics
card a frame takes about ten seconds.

## Known limits

- The people are stylised, and the close-ups are head and shoulders only.
- In the middle of the splash the edge of the water can look like a drawn outline for a few frames.
- Small highlights on wet leaves can sparkle.
