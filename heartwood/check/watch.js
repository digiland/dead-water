// node check/watch.js savannah|city|desert [SHOT …] : looks at everybody in every shot of a film, frame by frame, and lists what no body does. Draws nothing.
// slide: a foot that stands moves over the ground all the same (faster than a person runs, it is on something that drives or flies).
// --gate: only what is not in check/known.json yet, or has become clearly worse, and an error if there is any. --learn: what is found now is what is known.
// leg through: a shin in something solid. jump: a hand or elbow that changes its speed faster than muscles can; deep: a hand in something solid; short: a hand that does not get to where it was sent; bent: a wrist past what it bears.
const fs = require('fs'), d = __dirname + '/../web/', film = process.argv[2], args = process.argv.slice(3), gate = args.includes('--gate'), learn = args.includes('--learn'), shots = args.map(Number).filter(Boolean), ONE = 38, FPS = 24, KNOWN = __dirname + '/known.json', known = fs.existsSync(KNOWN) ? JSON.parse(fs.readFileSync(KNOWN)) : {};
const FILMS = { proof: { from: 860, to: 883, who: [], long: { 860: 14, 861: 14, 862: 5, 863: 5, 864: 12, 865: 12, 866: 12, 867: 12, 868: 12, 869: 12 } },
  savannah: { from: 500, to: 520, who: ['father', 'son', 'seller', 'customer', 'driver'],
  // Out of sight: behind the bus they go from sitting on its step to walking.
  unseen: { 510: [2.2, 2.72] } },
  city: { from: 300, to: 320, who: ['driver', 'chief', 'police', 'doctor', 'nurse'] }, desert: { from: 400, to: 420, who: [],
  // A cut inside the shot.
  unseen: { 418: [3.84, 3.96] } } }, LIMIT = { 'leg through': 4, jump: 110, deep: 3, short: 15, bent: 1.25, slide: 45 };
(async () => {
  const mod = await WebAssembly.compile(fs.readFileSync(d + 'wood.wasm')), env = {}; for (const i of WebAssembly.Module.imports(mod)) env[i.name] = () => {};
  const ex = (await WebAssembly.instantiate(mod, { env })).exports; ex.__wasm_call_ctors?.(); const f = (p, n) => new Float32Array(ex.memory.buffer, p >>> 0, n);
  const room = n => [ex.blood_alloc(n * 4, 16) >>> 0, n], file = n => { const b = require(__dirname + "/../cast/files.js")(n), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), r = room(a.length); f(...r).set(a); return r; };
  const files = ['runner.bin', 'huntress.bin', 'moves.bin', 'ninja.bin', 'leaps.bin', 'folk.bin', 'takes.bin', 'falls.bin'].map(file).flat(), out = room(1 + 48 * ONE), F = FILMS[film]; let bad = 0; const found = {};
  const list = shots.length ? shots : Array.from({ length: F.to - F.from + 1 }, (_, i) => F.from + i);
  for (const s of list) {
    const [u0, u1] = (F.unseen || {})[s] || [9, 0];
    const long = LONG(s), runs = {}, note = (who, what, side, t, v) => { if (t >= u0 && t <= u1) return; const k = `${who} ${side} ${what}`; (runs[k] = runs[k] || []).push([t, v]); }; let a = null, b = null; const feet = {};
    for (let i = 0; i < long * FPS; i++) {
      const t = i / FPS; ex['wood_watch_' + film](s, t, ...files, ...out); const o = Float32Array.from(f(...out)), n = o[0];
      for (let p = 0; p < n; p++) {
        const at = 1 + p * ONE, who = F.who[o[at + 31]] || 'person ' + o[at + 31], same = a && b && a[0] === n && b[0] === n && a[at + 31] === o[at + 31];
        for (let h = 0; h < 2; h++) {
          if (same) (feet[p + ' ' + h] = feet[p + ' ' + h] || { who, h, at: [] }).at.push([t, o[at + 19 + h * 3], Math.hypot(o[at + 18 + h * 3] - b[at + 18 + h * 3], o[at + 20 + h * 3] - b[at + 20 + h * 3]) * FPS * 100]);
          const side = h ? 'right' : 'left';
          if (same) for (const [what, k] of [['hand jump', 0], ['elbow jump', 6]]) { let e = 0; for (let x = 0; x < 3; x++) { const q = at + k + h * 3 + x, r = at + 12 + x; e += ((o[q] - o[r]) - 2 * (b[q] - b[r]) + (a[q] - a[r])) ** 2; } e = Math.sqrt(e) * FPS * FPS; if (e > LIMIT.jump) note(who, what, side, t, e); }
          const v = [['deep', o[at + 24 + h] * 1e3], ['short', o[at + 26 + h] * 1e3], ['bent', o[at + 28 + h]], ['leg through', o[at + 32 + h] * 1e3]]; for (const [w, x] of v) if (x > LIMIT[w]) note(who, w, side, t, x);
          // A hand that holds: at least the thumb and two fingers on it, or, with the thumb busy, three fingers.
          const n1 = o[at + 36 + h]; if (n1 >= 0 && film === 'proof' && (n1 >= 10 ? n1 - 9 : n1) < 3) note(who, 'loose', side, t, n1);
        }
      }
      a = b; b = o;
    }
    // A foot stands while its ankle is as low as it gets; three pictures on end, so that heel and toe may roll.
    for (const { who, h, at } of Object.values(feet)) { const low = Math.min(...at.map(x => x[1])); let run = []; for (const x of [...at, [0, 9, 0]]) { if (x[1] < low + 0.006 && x[2] > LIMIT.slide && x[2] < 300) run.push(x); else { if (run.length > 2) for (const r of run) note(who, 'slide', h ? 'right' : 'left', r[0], r[2]); run = []; } } }
    const unit = { through: 'mm', deep: 'mm', short: 'mm', bent: 'x', jump: 'm/s2', loose: 'fingers', slide: 'cm/s' };
    for (const [k, v] of Object.entries(runs)) { const m = v.reduce((x, y) => y[1] > x[1] ? y : x), u = unit[k.split(' ').pop()]; found[`${s} ${k}`] = [+m[1].toFixed(2), v.length]; const old = known[`${s} ${k}`]; if (gate && old && m[1] <= old[0] * 1.25 + 0.1 && v.length <= old[1] * 1.5 + 3) continue; bad++; console.log(`${s}  ${k.padEnd(24)} ${String(v.length).padStart(3)} frames  worst ${m[1].toFixed(u === 'x' ? 2 : 0)} ${u} at ${m[0].toFixed(2)}   (${v[0][0].toFixed(2)}..${v[v.length - 1][0].toFixed(2)})`); }
  }
  if (learn) { for (const k in known) if (list.includes(+k.split(' ')[0])) delete known[k]; fs.writeFileSync(KNOWN, JSON.stringify(Object.fromEntries(Object.entries({ ...known, ...found }).sort((x, y) => x[0].localeCompare(y[0]))), null, 0).replace(/\],/g, '],\n') + '\n'); }
  console.log(bad ? bad + (gate ? ' new things to look at' : ' things to look at') : gate ? film + ': nothing new' : 'nothing found'); if (gate && bad) process.exitCode = 1;
})();
// How long each shot is, out of the film's own list.
function LONG(s) { if (film === 'proof') return FILMS.proof.long[s] || 4; const m = fs.readFileSync(d + 'edit.js', 'utf8').match(new RegExp(`\\[${s}, *([0-9.]+)`)); return m ? +m[1] : 6; }
