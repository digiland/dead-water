# HEARTWOOD

A 24-second character film set in a rainforest hunt, written in [Blood](https://github.com/vincentkoc/blood-anything) and drawn with WebGL 2.
A tracker hears something, sees it, and the storm breaks over her and the old hunter she works with.

Every frame and every sound is computed. There are no photographs, scans, textures or recordings.

## What comes from elsewhere

The faces start from **MakeHuman's base mesh and shape targets**, which its authors released into the public domain (CC0; see
`data/LICENSE.ASSETS.md`). `cast/` mixes those shapes into two invented people and packs 34 facial movements for each. No MakeHuman code is used.
The title is set in Anton (SIL Open Font Licence).

Everything after that is this project's own: acting, skin, eyes, hair, sweat, rain, forest, light and sound.

## How the people work

| File | What it does |
| --- | --- |
| `cast/src/cast.blood` | Chooses two faces from the public-domain shapes and packs them |
| `src/act.blood` | Feelings as sets of facial muscles, blinks, and how the head turns on the neck |
| `src/play.blood` | The film: what each person does, where the camera is and how it is lit, at any moment |
| `src/face.blood` | Smooths 6,000 faces to about 97,000 on every exposure |
| `src/hair.blood` | 460 guide hairs with weight and stiffness lead 30,000 drawn ones; water gathers them into locks |
| `src/fur.blood` | Brows, lashes, beard, cropped hair and the fine down on skin |
| `src/look.blood` | Light under the skin, pores, creases, sweat, running water, irises, wet hair, cloth, rain |
| `src/lens.blood` | The forest around them, the out-of-focus backdrop, and the film's grade |
| `src/stage.blood` | Runs the passes for each exposure |
| `soundtrack/` | Insects, breath, heartbeat, storm and music |

JavaScript only passes WebGL calls through (`web/shell.js`) and saves frames (`farm.js`).

## Build

You need Blood, clang and lld, Node with Playwright, and ffmpeg.

```
./make.sh cast      # web/people.bin
./make.sh film      # web/wood.wasm
./make.sh sound     # out/soundtrack.wav
./make.sh frames 2  # frames/, two workers; can be stopped and resumed
./make.sh video     # out/heartwood.mp4
```

A frame is five exposures averaged together, which gives motion blur, depth of field and smooth hair. On a four-core machine without a graphics
card a frame takes about ten seconds.

## Status

In progress. The film is being remade with new characters; the first cut is in this folder's history.
