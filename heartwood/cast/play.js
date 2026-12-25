// node cast/play.js [WHICH …] : lets the scenes of src/plays.blood run and keeps where everybody was in web/leaps.bin. Run it after a change to src/plays.blood or src/eng_way.blood.
// node cast/play.js film [SHOT …] : the same for the shots of the written films (films/*.txt) in which people go somewhere by themselves; those that have not changed since are left alone (ALL=1 plays them again).
const fs = require('fs'), d = __dirname + '/../web/', FILM = process.argv[2] === 'film', only = process.argv.slice(FILM ? 3 : 2).map(Number);
const seen = __dirname + '/../films/played.json', was = FILM && fs.existsSync(seen) ? JSON.parse(fs.readFileSync(seen)) : {}, films = FILM ? require('./film.js') : [];
// What decides how they go: who is there, their errands, what stands in the way.
const what = s => require('crypto').createHash('sha1').update(JSON.stringify([s.long, s.set, s.opt[6], s.rows.filter(r => [2, 3, 4, 17, 18, 23].includes(r[0]))])).digest('hex').slice(0, 12), goes = s => s.rows.some(r => r[0] === 4 || (r[0] === 18 && r[9] === 1));
(async () => {
  const mod = await WebAssembly.compile(fs.readFileSync(d + 'wood.wasm')), env = {}; for (const i of WebAssembly.Module.imports(mod)) env[i.name] = () => {};
  const ex = (await WebAssembly.instantiate(mod, { env })).exports; ex.__wasm_call_ctors?.(); const f = (p, n) => new Float32Array(ex.memory.buffer, p >>> 0, n);
  const room = n => [ex.blood_alloc(n * 4, 16) >>> 0, n], file = n => { const b = require(__dirname + "/../cast/files.js")(n), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), r = room(a.length); f(...r).set(a); return r; };
  const files = ['runner.bin', 'huntress.bin', 'moves.bin', 'ninja.bin', 'leaps.bin', 'folk.bin', 'takes.bin'].map(file).flat(), out = room(8e6), list = FILM ? films.map((f, i) => [1000 + i, f]).filter(([, f]) => goes(f) && (only.length ? only.includes(f.n) : process.env.ALL || was[f.n] !== what(f))) : [...Array(ex.wood_plays()).keys()].filter(w => !only.length || only.includes(w)).map(w => [w]), made = {};
  if (!list.length) return console.log('nothing to play');
  for (const [w, f_] of list) {
    if (f_) was[f_.n] = what(f_);
    const s = Date.now(); ex.wood_play(w, ...files, ...out); const o = Float32Array.from(f(...out)), [n, rows, rate, shot, from] = o, one = rows * 101;
    if (o.subarray(5, 5 + n * one).some(x => !Number.isFinite(x))) throw new Error('scene ' + w + ': not a number');
    made[shot] = []; for (let i = 0; i < n; i++) made[shot].push([shot, i, from, rate, rows, o.slice(5 + i * one, 5 + (i + 1) * one)]);
    console.log(`scene ${shot}: ${n} in it, ${(rows / rate).toFixed(1)} s, worked out in ${((Date.now() - s) / 1e3).toFixed(2)} s`); tell(made[shot]);
  }
  const b = fs.readFileSync(d + 'leaps.bin'), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), E = a[3], all = [];
  for (let i = 0; i < a[E]; i++) { const [s, w, t, r, n, o] = a.subarray(E + 1 + i * 6, E + 7 + i * 6); if (!made[s]) all.push([s, w, t, r, n, a.slice(E + o, E + o + n * 101)]); }
  for (const m of Object.values(made)) all.push(...m); all.sort((x, y) => x[0] - y[0] || x[1] - y[1]);
  const head = [all.length]; let at = 1 + 6 * all.length; for (const [s, w, t, r, n, v] of all) { head.push(s, w, t, r, n, at); at += v.length; }
  const r = new Float32Array(E + at); r.set(a.subarray(0, E)); r.set(head, E); let k = E + head.length; for (const m of all) { r.set(m[5], k); k += m[5].length; }
  fs.writeFileSync(d + 'leaps.bin', Buffer.from(r.buffer)); console.log('web/leaps.bin', (r.byteLength / 1e6).toFixed(1), 'MB'); if (FILM) fs.writeFileSync(seen, JSON.stringify(was));
})();
// What nobody does: slide on a foot that stands, walk through another, jerk.
const spin = ([x, y, z, w], v) => { const t = [2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])]; return [v[0] + w * t[0] + y * t[2] - z * t[1], v[1] + w * t[1] + z * t[0] - x * t[2], v[2] + w * t[2] + x * t[1] - y * t[0]]; };
function tell(men) {
  const R = 101, rows = men[0][4], rate = men[0][3], t0 = men[0][2], turn = (v, y, k, p) => [p[0] + (v[0] * Math.cos(y) + v[2] * Math.sin(y)) * k, v[1] * k, p[1] + (v[2] * Math.cos(y) - v[0] * Math.sin(y)) * k];
  men.forEach(([, who, , , , a], i) => {
    if (a[100] < -1.5 && a[100] > -3.5) return; // a thing, or the camera
    if (a[100] === -4) return car(men, i);
    const say = process.env.SAY === who + '' ? (...x) => console.log(...x) : () => {};
    let slide = 0, down = 0, worst = 0, when = 0, jerk = 0, jt = 0, near = 9, nt = 0, nw = 0, gone = 0, top = 0, swaps = 0;
    const foot = (r, s, z) => { const o = r * R, A = a.subarray(o + 93 + s * 3), p = spin(a.subarray(o + 44 + s * 32, o + 48 + s * 32), [0, -.0974, z]); return turn([0, 1, 2].map(i => A[i] + p[i]), a[o + 89], a[o + 99], [a[o + 87], a[o + 88]]); }, hip = r => { const o = r * R; return turn(a.subarray(o + 84), a[o + 89], a[o + 99], [a[o + 87], a[o + 88]]); };
    for (let r = 1; r < rows; r++) {
      const o = r * R; gone += Math.hypot(a[o + 87] - a[o - R + 87], a[o + 88] - a[o - R + 88]); top = Math.max(top, a[o + 90]); if (a[o + 100] !== a[o - R + 100]) swaps++;
      for (const s of [0, 1]) { const z = foot(r, s, -.055)[1] < foot(r, s, .14)[1] ? -.055 : .14, p = foot(r, s, z), q = foot(r - 1, s, z); if (a[o + 91 + s] > .9 && a[o - R + 91 + s] > .9 && p[1] < .03) { const v = Math.hypot(p[0] - q[0], p[2] - q[2]) * rate; slide += v; down++; if (v > .5) say(`    ${(t0 + r / rate).toFixed(2)} foot ${s} slides ${v.toFixed(2)} m/s, piece ${a[o + 100]} after ${a[o - R + 100]}, high ${p[1].toFixed(3)}, stands ${a[o + 91 + s].toFixed(2)}`); if (v > worst) worst = v, when = t0 + r / rate; } }
      if (r > 1) { const p = hip(r), q = hip(r - 1), l = hip(r - 2), j = Math.hypot(...[0, 1, 2].map(k => p[k] - 2 * q[k] + l[k])) * rate * rate; if (j > jerk) jerk = j, jt = t0 + r / rate; }
      men.forEach((m, j) => { if (j !== i) { const n = Math.hypot(a[o + 87] - m[5][o + 87], a[o + 88] - m[5][o + 88]); if (n < near) near = n, nt = t0 + r / rate, nw = j; } });
    }
    console.log(`  ${who}: went ${gone.toFixed(1)} m, up to ${top.toFixed(2)} m/s, ${swaps} pieces; standing feet slide ${(100 * slide / Math.max(down, 1)).toFixed(1)} cm/s, at worst ${(100 * worst).toFixed(0)} at ${when.toFixed(2)}; hips at worst ${jerk.toFixed(0)} m/s2 at ${jt.toFixed(2)}; nearest ${near.toFixed(2)} m to ${nw} at ${nt.toFixed(1)}`);
  });
}
// Cars: how far, how hard they brake, how near they come to anybody in front of their nose.
function car(men, i) {
  const R = 101, [, who, t0, rate, rows, a] = men[i]; let gone = 0, brake = 0, bt = 0, near = 99, nt = 0, nw = 0, still = 0, v0 = a[90];
  for (let r = 1; r < rows; r++) {
    const o = r * R, step = Math.hypot(a[o + 87] - a[o - R + 87], a[o + 88] - a[o - R + 88]); if (step < 5) gone += step; const v = a[o + 90], b = (v0 - v) * rate; v0 = v; if (b > brake) brake = b, bt = t0 + r / rate; if (v < .05) still++;
    const c = Math.cos(a[o + 89]), s = Math.sin(a[o + 89]); men.forEach((m, j) => { const b = m[5]; if (j === i || (b[100] < -1.5 && b[100] !== -4)) return; const x = b[o + 87] - a[o + 87], z = b[o + 88] - a[o + 88], side = Math.abs(x * c - z * s), on = x * s + z * c, L = b[100] === -4 ? 4.6 : 2.7, W = b[100] === -4 ? 1.8 : 1.25; if (side < W && on > 0 && on - L < near) near = on - L, nt = t0 + r / rate, nw = j; });
  }
  console.log(`  ${who}: car, ${gone.toFixed(0)} m, brakes at most ${brake.toFixed(1)} m/s2 at ${bt.toFixed(1)}, stands ${(still / rate).toFixed(1)} s, nearest behind anybody ${near.toFixed(2)} m (${nw} at ${nt.toFixed(1)})`);
}
