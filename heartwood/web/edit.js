// The cuts: which shot runs, and for how many seconds. 0-9 faces, 10-19 frogs, 20-29 sky, 30-39 the runner, 40-49 the two of them, 50-59 the ninja.
const cuts = {
film: [
  [20, 8.0], // dawn: a bird crosses the canopy, seen from above
  [10, 7.0], // a tree frog wakes on its leaf, gathers itself and leaps
  [0, 4.4],  // she stops mid-step; something moved
  [1, 3.6],  // only her eyes
  [11, 4.0], // two frogs on a log go, one after the other
  [21, 8.0], // the dark cloud comes over the ridge and its shadow takes the forest; the bird runs before it
  [2, 4.4],  // the old hunter reads the sky as the first drops find him
  [30, 5.0], // the first big drops land in a puddle on the path
  [31, 6.0], // the hunter runs through the trees
  [32, 6.0], // his boot comes down in the puddle, slowed right down
  [3, 5.8],  // the sky opens on her
  [33, 5.0], // he comes through the last leaves into the clearing
  [4, 5.0],  // he has found her
  [5, 4.4],  // she has seen him
  [12, 5.0], // a frog in the rain hops off into the puddle
  [22, 8.0], // the storm breaks; sun through it, and the bird again
  [40, 4.0], // the storm behind them, they walk on together
  [41, 2.6], // something ahead: a hand goes back for an arrow
  [42, 3.65], // and they run
  [6, 6.4],  // she lets the breath go; the title
],
ninja: [
  [55, 2.2], // only his eyes; the cape in the wind
  [50, 3.0], // strikes, and a turn that throws the cape round
  [51, 2.9], // a high kick, slowed at its height
  [52, 2.7], // a leaping kick, at the camera, slowed in the air
  [53, 3.3], // a spinning kick, slowed in the air, and down into guard
],
};
// Another cut is asked for as lab.html?ninja, or CUT=ninja for farm.js.
const wanted = globalThis.CUT || (globalThis.location ? location.search.slice(1) : '');
export const edit = cuts[wanted] || cuts.film;
export const length = edit.reduce((a, [, d]) => a + d, 0);
export function pick(t) { let i = 0; while (i + 1 < edit.length && t >= edit[i][1] - 1e-4) t -= edit[i++][1]; return [edit[i][0], t]; }
