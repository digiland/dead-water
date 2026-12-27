# Props

Each file here is a thing for the films: a mug, a sofa, a toy car. It is made of simple shapes (boxes, cylinders, balls, turned and bent forms) that are joined and cut exactly, with rounded edges.

Build them all with `bash propcast.sh`. It writes `web/props.bin` and prints a report for each thing. Fix any line that says:

- `OPEN`: the surface has a hole.
- `LOOK`: a part hangs in the air, or two parts almost touch.
- `WRONG`: the file has a mistake.

In a film (`films/*.txt`) a thing is called by its file's name:

    thing b1 block ink=d8402f        a block, painted; `ink` works where the file says `made STUFF own`
    place b1 0 .727 .0342 .482       where its middle is
    weighs b1 .050                   50 grams: a toy car can knock it over
    hold kid rc remote -2 99         held by the grips in props/remote.txt

A toy car is driven by its sticks alone. Where it goes, how it leans and what it hits follow from them:

    toy car 1.20 gas=.85 steer=0 by=rc

After changing a `toy`, `weighs` or `place` row, run `node cast/film.js` and then `node cast/falls.js 10`.

The idea of props as short text files with a report comes from bob (MIT, (c) 2026 Andrew). The code here is our own.
