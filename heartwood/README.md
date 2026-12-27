# HEARTWOOD

A short rainforest film, a little under two minutes, written in [Blood](https://github.com/vincentkoc/blood-anything) and drawn with WebGL 2.
Watch [`heartwood.mp4`](heartwood.mp4). It is an earlier render; the code has moved on since.

A young tracker hears something. A storm comes over the ridge, and the old hunter runs to find her. When it has passed they walk on together,
until something ahead has them both reaching for an arrow.

Every frame and every sound is computed. There are no photographs, textures or sound recordings. The walks and runs of the scene with both
people come from motion capture (below).

## What comes from elsewhere

- **Heads**: the [ICT Face Model Light](https://github.com/USC-ICT/ict-facekit) by the USC Institute for Creative Technologies (MIT; the notice is
  in `data/LICENSE.ICT-FaceKit.txt`). It is an average head, a hundred ways a head can differ from it, and 53 facial movements. `cast/` blends
  those into two invented people. They are nobody in particular.
- **Bodies**: MakeHuman's base mesh, shape targets, skeleton and weights (CC0; see `data/LICENSE.ASSETS.md`).
- **Strides and moves**: 73 recordings from the Carnegie Mellon University Motion Capture Database, in Bruce Hahne's BVH conversion (`data/cmu`). `trailers/bout` cuts the fights of Nine Bells, the football match and everybody's walking from them.
  The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
- **How things break**: the cutting into pieces and the flight of the pieces are from [bloodshot](https://github.com/anomalyco/bloodshot) (MIT; `bloodshot/LICENSE`, and `bloodshot/README.md` says which files). It is a package of its own beside ours, in one workspace.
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
| `runcast/`, `src/runner.blood` | Both bodies with clothes, bows and quivers; the hunter's run, and the boot in the puddle |
| `movecast/` | Cuts one seamless stride out of each recording |
| `src/gait.blood` | Walking, breaking into a run, planted feet, and the arm that goes back for an arrow |
| `src/hands.blood` | Fingers that fold joint by joint |
| `src/pair.blood` | The two of them together, with the close-up heads and hair on moving bodies |
| `src/cloth.blood` | Shirts as cloth: threads, the body and thighs they lie on, and the straps that ride on top |
| `src/ninja.blood` | The ninja: strikes, kicks and leaps from recordings, the hood, and the cape as cloth in the wind |
| `web/edit.js` | The cut: which shot runs, and for how long |
| `soundtrack/` | The five-note theme, players, storm, forest and close-up effects, all synthesised |

JavaScript only passes WebGL calls through (`web/shell.js`) and saves frames (`farm.js`).

## Build

You need Blood 0.0.25, clang and lld 20, Node with Playwright, and ffmpeg. `runcast.sh`, `movecast.sh` and `build.sh` look for
Blood in `~/.blood/toolchains/v0.0.25` first and then on your `PATH`.

```
git clone https://github.com/USC-ICT/ict-facekit data/ict-facekit   # only needed for cast
./make.sh cast      # web/people.bin
bash runcast.sh     # web/runner.bin, web/huntress.bin, web/ninja.bin
bash movecast.sh    # web/moves.bin, web/leaps.bin
./make.sh film      # web/wood.wasm
./make.sh sound     # out/soundtrack.wav
./make.sh frames 2  # frames/, two workers; can be stopped and resumed
GPU=1 ./make.sh frames 4   # the same on a graphics card, through Vulkan (Metal on a Mac)
./make.sh video     # out/heartwood.mp4
```

A frame is six exposures averaged together, or twenty-four with `GPU=1` (`EXPOSURES=16` sets another number), which gives motion blur, depth of field and smooth hair. On a four-core machine without a graphics
card a frame takes about ten seconds.

The ninja has a clip of his own, fourteen seconds long, with the storm from the film's soundtrack behind it:

```
./make.sh sound                      # once, if you have not made the film's sound yet
CUT=ninja GPU=1 ./make.sh frames 4   # frames-ninja/
CUT=ninja ./make.sh video            # out/ninja.mp4
```

Lip sync has a test of its own, one line each. `speech/lines.json` names the recordings and their words; `speech/align.py` finds when each sound is made and writes `src/lines.blood`, and `src/speech.blood` turns the sounds into mouth shapes. After changing a line, run `align.py` and then `build.sh`:

```sh
CUT=talk GPU=1 ./make.sh frames 4    # frames-talk/
CUT=talk ./make.sh video             # out/talk.mp4
```

All five trailers, one after another, on a graphics card:

```sh
bash build.sh
GPU=1 ./make.sh trailers 4                       # out/city.mp4, desert.mp4, savannah.mp4, bells.mp4 (the ninja), stag.mp4 (the rainforest)
ONLY="city bells" GPU=1 ./make.sh trailers 4     # just these
EXPOSURES=8 GPU=1 ./make.sh trailers 4           # a quick, slightly grainy look
```

The sound of each is ready in `trailers/mix/`. Finished frames are kept in `frames-city/` and so on, so the same command goes on after a stop; empty those folders after pulling a change. With several machines, give each its own part (`ONLY=...`, or `CUT=city SHOTS=300,301 GPU=1 ./make.sh frames 4`), copy the frame folders together, and run `CUT=city ./make.sh video`.

Five trailers of two minutes each stand on the same people and tools: LAST LIGHT (a night drive through a city), SANDLIGHT (a rescue in the desert), MANGO SEASON (father and son on the savannah), NINE BELLS (the ninja) and HEARTWOOD (the rainforest). `trailers/scripts.py` holds their shots, lines and music notes, `trailers/record.py` records voices and music, `trailers/mix.py` lays them, with the sound effects, together into `trailers/mix/`. The effects are made by our own code, in `soundtrack/src/machines.blood` (the sounds) and `soundtrack/src/trailers.blood` (when they happen); `./make.sh effects` makes them and mixes again. `trailers/check.py` measures the scripts, and `.claude/skills/screenplay-craft` holds the story rules they are written to. The city, the desert and the savannah are drawn by `src/city.blood`, `src/desert.blood` and `src/savannah.blood`. Nine Bells and Heartwood by `src/bells.blood` and `src/stag.blood`; `src/hands.blood` closes a hand round a thing so that it touches and does not sink in. `folkcast/` tailors the clothes of the twelve people of the trailers into `web/folk.bin`. Voices and music were made with speech and music generators.

If the graphics card drops out, the worker stops and starts again rather than saving black frames, and `video` refuses to run while frames are missing.

Frames that already exist are skipped, so empty `frames/` after pulling a change. The first line each run prints names the device it draws with; if it says SwiftShader, the graphics
card is not being used. `WIDTH=1920 HEIGHT=804` makes larger frames, and `SHOTS=31,33` draws only those shots (numbers in `web/edit.js`); with `REDO=1` as well, their old frames are replaced.

## The engine

Parts that any film here can use, in `src/eng_*.blood`:

- **Hands** (`eng_take`, `eng_job`, `eng_touch`, `eng_hand`, `eng_type`): a hand is given jobs (reach, take, place, hand over, press, steady) and moves with the timing of recorded hands (`web/takes.bin`). Fingers close until they touch and are pushed out of whatever they would sink into; wrists and elbows keep within what a body can do.
- **Weight** (`eng_fall`): things that fall, slide, roll, pile up and knock each other over. `src/falls.blood` says what stands where and what sets it off; `node cast/falls.js` works it out once into `web/falls.bin`, so every machine draws the same fall.
- **A city by day and by night** (`streets.blood`, `cityshade.blood`): a scene sets `day` and a sun, and houses, balconies, trees, cars and people throw true shadows, sharp near by and soft far off. With `round` above 0, what lights a place is what the street round it sends back: sunlit walls by day, shop fronts and windows by night. Shots 391 and 392 (late sun) and 393 (the lamps have just come on).
- **Weight** goes further than crates: people fall as bodies do, from whatever pose they are in (`eng_body.blood`); cars roll on springs and tyres and their metal gives way (`eng_car.blood`); nets and ropes hang, catch and swing (`eng_net.blood`); a ball flies with spin and air, and `ball_sent` finds the kick that takes it to a place (`match.blood`).
- **Things that break** (`eng_break.blood`, with `bloodshot/`): glass and china are cut into real pieces, thrown, knocked together and laid to rest, once, with the other falls. In a film: `breaks 1.2 plate x y z`.
- **Recorded parts**: anybody in any world can play a recording. `trailers/bout` cuts and joins them, keeps feet where they stand, and writes them to `web/leaps.bin`; a person takes one with `part: Acted { .. }`.
- **People who stand and talk** (`eng_life.blood`): nobody stands still. `life` lays the recorded sway, turning and shifting of weight of a listener over any pose; `talk` gives somebody the arms of the one who explains, and `tells` says where in the recording they are. Hands that hold something stay where they are.
- **Hands that hold**: a fist turns round the bar it holds, and the elbow finds its place, before a wrist bends past what it bears; a hand on its way swings round the shoulder instead of going through it. This holds for everybody, without being asked for; `worked: true` leaves hands alone that something else has worked out.
- **Animals** (`eng_beast.blood`, `eng_beastlook.blood`): a body is a list of soft parts grown into one skin, with bones, twelve muscles in the face, lids, ears, jaw, tongue and tail. `leopard.blood` is the first, a young one; `wild.blood` has its faces and its shots. `ONLY="fur" GPU=1 ./make.sh clips`.
- **How animals get about** (`eng_gait.blood`): say how fast it goes and when, and the strides follow, from a walk to a gallop. A paw that is down stays on its spot, or slides if it is told to; the chest and the hips give way to a far paw, the neck keeps the eyes level, and pushes and slides throw up earth and leaves. `ONLY="leopard" GPU=1 ./make.sh clips`. Two-legged beasts go by the same rules: `ONLY="strider"`.
- **Another animal is another list**, not other code: body, teeth, claws, horns, scales or fur, feathers, markings (`crag.blood`, a two-legged beast of our own making, next to `leopard.blood`). Any of them can stand in any place: `m.beasts.push(beast_here(kind, plan, mood, own))`; it is lit by what lights the people there, and throws its shadow on them. One that has a `seat` can wear a saddle, and `mount_rider` puts somebody on its back, hands on the bar, feet in the stirrups (`ride_out.blood`). `ONLY="ride" GPU=1 ./make.sh clips`.
- **Fire, smoke, sparks, lava** (`eng_fire.blood`): `m.fires.push(Fire { at, wide, high, smoke })`, then `fire_light(mut m)` lets it light whoever stands near; `m.lava = Lava { on: true }` makes the ground black rock with a river of lava in it. Nothing is a picture: gas rises, cools and goes out, and the smoke is lit by sun and flame.
- **Swarms** (`eng_swarm.blood`): many-legged creatures by the hundred. Each body follows its own head's path, feet that are down stay down, and they climb over the round things they are told of.
- **Swinging on a rope** (`eng_swing.blood`): a real pendulum, however wide it goes, and somebody holding on.
- **Bicycles** (`eng_cycle.blood`): give it a speed, a way (`x` for every `z`) and the height of the ground, and `cycle_ride` rolls the bicycle over it: springs, wheels that leave the ground when it falls away, legs that take the landing. `cycle_put` draws it, `cycle_rider` seats somebody with hands closed round the grips, `cycle_wear` gives them helmet and pack, `cycle_dust` is what the wheels throw up. `eye` and `nod` in what it gives back are for a camera on the rider's head.
- **A coast** (`eng_coast.blood`, `coast_*.blood`): a ridge, cliffs with ledges, towers and arches, woods, meadow with flowers in the wind, a worn trail, sea with foam, mist and falling water. `m.coast = coast_ready(mut own)` puts it in place of the plain, and `coast_high(x, z)` is the height of its ground, the same to a millimetre as what is drawn (`node check/coast.js`).
- **Fur and hair**: a soft undercoat with guard hairs over it. No hair is drawn wider than about half a dot for want of size; every exposure draws its own share of them instead, and together they are all there (after Cook and others, *Stochastic Simplification of Aggregate Detail*, and Huang and others, *Real-time Level-of-detail Strand-based Rendering*). Light loses a little of each colour at every hair it passes (after Zinke and others, *Dual Scattering*), and an animal's hair scatters more evenly than a person's (after Yan and others, 2015 and 2017). Written from the papers, or from accounts of them; no code was taken over. The people of the engine have it too; those of HEARTWOOD keep theirs.
- **Props** (`props/`, `propcast/`, `eng_made.blood`): a thing is a short text file of simple shapes, joined and cut exactly, with rounded edges, parts that turn and places for hands to hold. `bash propcast.sh` makes them all and reports holes and loose parts; a film calls them by name (`props/README.md`).
- **Toy cars** (`toy_run` in `eng_made.blood`): only the two sticks are written down; the way, the lean and what gets knocked over follow. The thumbs of whoever holds the remote move with its sticks. `ONLY="toycar" GPU=1 ./make.sh clips`.
- **Ready-made figures** (`eng_doll.blood`, `dollcast/`): a finished model with one skin is made fit to act once (lids and lips that open, eyeballs, fingers, movements of the face), then it plays by the same words as everybody else: `doll kid x y z yaw=`, `look`, `feel`, `hold`. So far a toddler who sits (CC0, see `data/NOTICES.md`), in the set `home`.
- **A portrait** (`sit.blood`, `sit_hair.blood`, `sit_look.blood`): a woman's head and shoulders taken with a flash. Light goes under the skin, freckles, pores and lips are worked out and not painted, every eyelash and hair is a curve (107,000 of them). `GPU=1 ./make.sh portrait`.
- **A room by day** (`reel_home.blood`): the set `home`, with one big window that lights it as a window does.
- **Threads** (`eng_cord.blood`): nets, ropes and wires, `cord(mut m, a, b, radius, colour)`. One thinner than a dot is let through in proportion, so it never flickers.
- **Prints** on cloth come in eight palettes with a trim of their own, by the wearer's number.
- **Motorbikes** (`eng_bike.blood`): a cruiser and a scooter with working forks, springs, bars, lamps and lids. `Bike` says how one stands, and `bike_put` places it; with its lamp looking about, it is somebody. Umbrellas, lacquer with rain in beads, chrome and leather come with them. `bikes.blood` is a funeral among them (596 and 597).
- **People who find their own way** (`eng_way.blood`): somebody is told where to be, how fast and which way to look then, and the rest is worked out: the engine picks, seven times a second, the piece of recorded walking, running, turning or stepping back that leads there best, keeps each foot where it came down, and lets people make way for each other, walk side by side or follow somebody. Arms, holds, faces and clothes lie on top.
- **Played, then filmed** (`plays.blood`): a scene of such people is played once with `node cast/play.js` (all of them in about a second) and kept in `web/leaps.bin`, so that every machine, every exposure and every size of picture shows the same steps. `cast/play.js` also says how much feet slide, how hard hips are jerked and how near people come to each other. Shots 598 and 599 show such people; the market, the queue, the carts and the buyer of MANGO SEASON walk this way.
- **Films as text** (`reel.blood`, `films/`): a film is a text file: who stands where, who looks at whom, who says which line, what is held, where the camera is. EXTRA TIME, ten and a half minutes in 88 shots, is written this way, and `films/README.md` tells how. `./make.sh films` after a change, `GPU=1 ./make.sh extratime 4` to draw it. Things that weight moves, such as a van's skid, a fall over a crate or a cupboard full of balls, are worked out once (`node cast/falls.js`) and laid down wherever a film wants them.
- **Play and film** (`eng_live.blood`, `eng_eye.blood`, `alive.blood`): `node play.js` opens a street in the browser. W A S D walks or rides, E picks a crate up and puts it down, Tab changes between the shopkeeper and the scooter, the mouse looks round. Everybody else goes about their errands, makes way and brakes for you. There is one engine for both: playing writes the same recording a film reads, the camera too. F draws the moment you see at full quality, R plays it back, K keeps it; then `node cast/keep.js street.play` and `ONLY=played GPU=1 ./make.sh clips 2` film it. Shots 340 to 342 and 344 show the same play from other places. `node cast/play.js` brings back the run the scene has by itself; `node cast/live.js` proves that a scene stepped live and a recorded one are the same to the last digit.
- **Riding and carrying** (`eng_ride.blood`): a rider wants a speed and a way, and the machine leans before it turns, dips when it brakes and nods over the road. Things are gone for, bent down to, lifted, carried and stacked by whoever has the errand.
- **Traffic** (`eng_auto.blood`): drivers keep a lane and a distance, brake for whoever crosses and stop at red; signals and drivers read one clock. `node cast/play.js` says how hard they brake and how near they come.
- **Faces in every light**: whoever a shot is about gets as much soft light from the camera's side as the exposure lacks (`sav_faces`), and never more.
- **Checks**: `node check/watch.js savannah` (or `city`, `desert`, or any film written in `films/`) goes through a whole film in seconds, without drawing, and lists hands in things, jumps and impossible wrists. `node check/fall.js` does the same for falls.

To see what it can do, one short clip each, on a Linux machine with a graphics card or on a Mac (there it draws through Metal). Nothing needs to be built first; the program comes along as `web/ready.wasm`. Needed are Node, `npm install -g playwright`, `npx playwright install chromium` and ffmpeg.

```sh
GPU=1 ./make.sh clips 2                                          # out/typing.mp4, mug, crash, spill, trip, football, chat, day, evening, bikes, walkers, street
ONLY="bikes chat" WIDTH=960 HEIGHT=402 EXPOSURES=8 GPU=1 ./make.sh clips 2   # two of them, small and quick
```

If the browser does not see the card, it says so and stops.

Places to try them: shots 800 to 839 (typing, a mug), 590 (a crate goes over a table's edge), 591 (somebody runs into one), 390 (two cars at a crossing), 592 and 593 (a football match, from the pitch and from behind the net). After a change to a fall, `node cast/falls.js` works them out again. MANGO SEASON is the first film moved onto the engine; the others follow.

## Known limits

- The people are stylised. In the very wide shots, and in reflections, he has a simpler head than in the others.
- Shirts are simulated as cloth and rest on the trousers and straps, but not on themselves; trousers only follow the legs. Hems can look a little ragged close up.
- In the trailers, a thumb or finger can sink a centimetre into what it takes for a frame or two while the hand closes. Long skirts and robes trail far back in a wide stride.
- Several people in a crowd share a face.
- In the middle of the splash the edge of the water can look like a drawn outline for a few frames.
- Small highlights on wet leaves can sparkle.
- Close-up hair is drawn as three or four fine strands for each one that is simulated, so nearby strands move alike.
