# What went wrong before, and what keeps it from coming back

`./make.sh check` runs everything here in about five minutes. `./make.sh trailers`, `extratime` and `presentation` run the movement part first and stop before drawing if something new is wrong. When the frames are drawn, `eyes.js` looks at them one after another.

| What went wrong | What looks for it |
| --- | --- |
| A thing that goes along with somebody while no hand has hold of it | `floats.js` |
| A hand beside the thing it holds, or fingers in the air | `watch.js proof`: "loose", fewer than three fingers on it; "short", the hand does not get there |
| A hand or fingers inside a thing | `watch.js`: "deep" |
| A wrist bent further than it goes | `watch.js`: "bent" |
| Hands and elbows that jump from one frame to the next | `watch.js`: "jump" |
| Legs through a seat or a step | `watch.js`: "leg through" |
| Feet that slide while they stand | `watch.js`: "slide" |
| Things that hang in the air when they change hands | `touch.js` |
| Bodies that fall like boards, or sink into the ground | `fall.js`, `cast/falls.js` |
| Shirts torn at the hem, black seams, cloth through cloth when somebody sits, squats, runs, reaches | `bench.js`: twelve people in every pose, against approved pictures |
| Good close by, dummies from afar | `bench.js`: pictures 884 to 886, the same people at 6, 15 and 34 metres |
| Everybody standing to attention | the same; `ease` in `Folk` puts the weight on one leg |
| A picture spoilt by what was drawn before it: grass on the floor of a room, somebody else's skirt on an old man | `order.js`: a shot of every world, forwards and backwards in one page; and the drawing itself says when two worlds use one number for different things |
| Something in the picture for one frame only, or there all at once: a trunk that turned black for a 24th of a second, a tree that sprang up beside two runners | `eyes.js`: "pop", "jump" |
| Fine detail that trembles | `eyes.js`: "shimmer" |
| Flashes that can harm people who are sensitive to them | `eyes.js`: "flash" |
| A picture that stands still, or stays black | `eyes.js`: "same", "black" |
| A hand on hips that became a straight arm, because a word meant two things | `cast/film.js` refuses such a word |
| Things that float above the desk they stand on | `floats.js`, from the remark `# stands on DESK` in the film |
| A live scene that does not look the same when it is drawn again | `cast/live.js` |

`known.json` holds what the movement check found and we live with for now. A new finding, or one that got a quarter worse, stops the gate. After looking at a change and finding it good:

    node check/watch.js savannah --learn      # what is found now is what is known
    node check/bench.js --approve 871 872     # these pictures are now the good ones

## The finished frames

    ./make.sh eyes extratime            # as far as its frames are drawn, or out/extratime.mp4
    ./make.sh eyes extratime 1044 1045  # only these shots
    ./make.sh eyes out/any.mp4          # any video

It lists shot, second and place, the worst first, and lays five frames of each of the first ten in `out/eyes.jpg`, with a box around the place. About 60 frames a second on four cores, so four minutes for the ten-minute film. It takes the motion of the picture out first, and follows what moves, so that a person running past is no fault. What it cannot know is what was meant: lightning, a breaking lamp and a splash are listed too. Look at the picture, then `--learn`, and from then on `--gate` tells only what is new.

"passing" and "small flash" are remarks: trees rushing past in front of a bright sky count as flashes by the strict count, patch by patch, though no light goes on and off. A film that passes is not certified as safe. Few exposures (`EXPOSURES=2`) make everything tremble; "shimmer" says something only from about 8 on.

`node check/eyes.js --test` puts faults into a piece of our own film and wants every one found, and nothing without them. `./make.sh check` does that too.

`bench.js` lays everything that changed side by side in `out/bench.jpg`, the approved picture above the new one.

## Two builds of the program

    node check/same.js OLD.wasm NEW.wasm            # every shot of every film, twice
    node check/same.js OLD.wasm NEW.wasm 1/1 601    # one shot
    node check/same.js OLD.wasm NEW.wasm 1/3        # the first of three parts, to run side by side

For a new version of Blood, or after tidying code that should change nothing. Both builds get the same frames, and everything they hand to the graphics card is compared, number by number; nothing is drawn. Cloth and loose hair fall otherwise after the smallest rounding, so a third run shows how far chance alone moves them, and only what goes clearly beyond that is told.

From 0.0.23 to 0.0.25 (298 shots, 596 frames) every shader and every call stayed the same. What it told, and why it is harmless: four corners of the desert scarf (4247) on an edge that faces no clear way; a third bone with no weight in the deer (2500, 2550) and the leopard (4401); some folds of the ninja's cape and suits in the wind (1711, 1712, 1600), up to 3 cm; a bend of 0.2 thousandths in 2060; 0.8 mm in 407.
