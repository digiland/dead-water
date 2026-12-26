# What went wrong before, and what keeps it from coming back

`./make.sh check` runs everything here in about five minutes. `./make.sh trailers` runs the movement part first and stops before drawing if something new is wrong.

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
| A live scene that does not look the same when it is drawn again | `cast/live.js` |

`known.json` holds what the movement check found and we live with for now. A new finding, or one that got a quarter worse, stops the gate. After looking at a change and finding it good:

    node check/watch.js savannah --learn      # what is found now is what is known
    node check/bench.js --approve 871 872     # these pictures are now the good ones

`bench.js` lays everything that changed side by side in `out/bench.jpg`, the approved picture above the new one.
