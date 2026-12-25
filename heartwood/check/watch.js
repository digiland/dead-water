// node check/watch.js savannah|city|desert [SHOT …] : looks at everybody in every shot of a film, frame by frame, and lists what no body does. Draws nothing.
// leg through: a shin in something solid. jump: a hand or elbow that changes its speed faster than muscles can; deep: a hand in something solid; short: a hand that does not get to where it was sent; bent: a wrist past what it bears.
const fs = require('fs'), d = __dirname + '/../web/', film = process.argv[2], shots = process.argv.slice(3).map(Number), ONE = 36, FPS = 24;
const FILMS = { savannah: { from: 500, to: 520, who: ['father', 'son', 'seller', 'customer', 'driver'],
  // Out of sight: behind the bus they go from sitting on its step to walking.
  unseen: { 510: [2.2, 2.72] } },
  city: { from: 300, to: 320, who: ['driver', 'chief', 'police', 'doctor', 'nurse'] }, desert: { from: 400, to: 420, who: [],
  // A cut inside the shot.
  unseen: { 418: [3.84, 3.96] } } }, LIMIT = { 'leg through': 4, jump: 110, deep: 3, short: 15, bent: 1.25 };
(async () => {
  const mod = await WebAssembly.compile(fs.readFileSync(d + 'wood.wasm')), env = {}; for (const i of WebAssembly.Module.imports(mod)) env[i.name] = () => {};
  const ex = (await WebAssembly.instantiate(mod, { env })).exports; ex.__wasm_call_ctors?.(); const f = (p, n) => new Float32Array(ex.memory.buffer, p >>> 0, n);
  const room = n => [ex.blood_alloc(n * 4, 16) >>> 0, n], file = n => { const b = fs.readFileSync(d + n), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), r = room(a.length); f(...r).set(a); return r; };
  const files = ['runner.bin', 'huntress.bin', 'moves.bin', 'ninja.bin', 'leaps.bin', 'folk.bin', 'takes.bin', 'falls.bin'].map(file).flat(), out = room(1 + 48 * ONE), F = FILMS[film]; let bad = 0;
  const list = shots.length ? shots : Array.from({ length: F.to - F.from + 1 }, (_, i) => F.from + i);
  for (const s of list) {
    const [u0, u1] = (F.unseen || {})[s] || [9, 0];
    const long = LONG(s), runs = {}, note = (who, what, side, t, v) => { if (t >= u0 && t <= u1) return; const k = `${who} ${side} ${what}`; (runs[k] = runs[k] || []).push([t, v]); }; let a = null, b = null;
    for (let i = 0; i < long * FPS; i++) {
      const t = i / FPS; ex['wood_watch_' + film](s, t, ...files, ...out); const o = Float32Array.from(f(...out)), n = o[0];
      for (let p = 0; p < n; p++) {
        const at = 1 + p * ONE, who = F.who[o[at + 31]] || 'person ' + o[at + 31], same = a && b && a[0] === n && b[0] === n && a[at + 31] === o[at + 31];
        for (let h = 0; h < 2; h++) {
          const side = h ? 'right' : 'left';
          if (same) for (const [what, k] of [['hand jump', 0], ['elbow jump', 6]]) { let e = 0; for (let x = 0; x < 3; x++) { const q = at + k + h * 3 + x, r = at + 12 + x; e += ((o[q] - o[r]) - 2 * (b[q] - b[r]) + (a[q] - a[r])) ** 2; } e = Math.sqrt(e) * FPS * FPS; if (e > LIMIT.jump) note(who, what, side, t, e); }
          const v = [['deep', o[at + 24 + h] * 1e3], ['short', o[at + 26 + h] * 1e3], ['bent', o[at + 28 + h]], ['leg through', o[at + 32 + h] * 1e3]]; for (const [w, x] of v) if (x > LIMIT[w]) note(who, w, side, t, x);
        }
      }
      a = b; b = o;
    }
    const unit = { through: 'mm', deep: 'mm', short: 'mm', bent: 'x', jump: 'm/s2' };
    for (const [k, v] of Object.entries(runs)) { const m = v.reduce((x, y) => y[1] > x[1] ? y : x), u = unit[k.split(' ').pop()]; bad++; console.log(`${s}  ${k.padEnd(24)} ${String(v.length).padStart(3)} frames  worst ${m[1].toFixed(u === 'x' ? 2 : 0)} ${u} at ${m[0].toFixed(2)}   (${v[0][0].toFixed(2)}..${v[v.length - 1][0].toFixed(2)})`); }
  }
  console.log(bad ? bad + ' things to look at' : 'nothing found');
})();
// How long each shot is, out of the film's own list.
function LONG(s) { const m = fs.readFileSync(d + 'edit.js', 'utf8').match(new RegExp(`\\[${s}, *([0-9.]+)`)); return m ? +m[1] : 6; }
