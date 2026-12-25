// node check/fall.js : looks through web/falls.bin for what weight never does: speed out of nothing, things under the ground, trembling at the end.
const b = require('fs').readFileSync(__dirname + '/../web/falls.bin'), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
for (let w = 0; w < a[0]; w++) {
  const [from, n, many, rate] = a.slice(1 + w * 4, 5 + w * 4), at = (f, i) => { const o = from + (f * n + i) * 7; return a.subarray(o, o + 7); }; let top = [0], fast = [0], low = [9], left = [0];
  for (let i = 0; i < n; i++) for (let f = 1; f < many; f++) { const p = at(f - 1, i), q = at(f, i), v = Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]) * rate; if (v < 1e-6) continue; if (q[1] > top[0]) top = [q[1], i, f / rate]; if (v > fast[0]) fast = [v, i, f / rate]; if (q[1] < low[0]) low = [q[1], i, f / rate]; if (f > many - rate / 2) { if (v > left[0]) left = [v, i, f / rate]; } }
  const say = x => `${x[0].toFixed(2)} (body ${x[1]} at ${(x[2] || 0).toFixed(2)} s)`; console.log(`fall ${w}: highest ${say(top)}, fastest ${say(fast)} m/s, lowest ${say(low)}, last half second up to ${say(left)} m/s`);
}
