// node check/touch.js SHOT FROM TO STEP : how deep hands go into things, in millimetres, before and after the engine keeps them out. Draws nothing.
const fs = require('fs'), d = __dirname + '/../web/', [shot, t0, t1, st] = process.argv.slice(2).map(Number);
(async () => {
  const mod = await WebAssembly.compile(fs.readFileSync(d + 'wood.wasm')), env = {}; for (const i of WebAssembly.Module.imports(mod)) env[i.name] = () => {};
  const ex = (await WebAssembly.instantiate(mod, { env })).exports; ex.__wasm_call_ctors?.(); const f = (p, n) => new Float32Array(ex.memory.buffer, p >>> 0, n);
  const room = n => [ex.blood_alloc(n * 4, 16) >>> 0, n], file = n => { const b = require(__dirname + "/../cast/files.js")(n), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), r = room(a.length); f(...r).set(a); return r; };
  const files = ['runner.bin', 'huntress.bin', 'moves.bin', 'ninja.bin', 'leaps.bin', 'folk.bin', 'takes.bin', 'falls.bin'].map(file).flat(), out = room(24), part = ['palm', 'thumb', 'first', 'middle', 'ring', 'little'];
  const most = new Float32Array(24), when = new Float32Array(24), often = new Float32Array(24); let n = 0;
  const start = Date.now();
  for (let t = t0; t <= t1 + 1e-6; t += st) { ex.wood_touch(shot, t, ...files, ...out); const o = f(...out); n++; for (let i = 0; i < 24; i++) { if (o[i] > .001) often[i]++; if (o[i] > most[i]) { most[i] = o[i]; when[i] = t; } } }
  for (let s = 0; s < 2; s++) for (let i = 0; i < 6; i++) { const a = s * 6 + i, b = a + 12; console.log(`${s ? 'right' : 'left '} ${part[i].padEnd(7)} before ${(most[a] * 1e3).toFixed(1).padStart(5)} mm at ${when[a].toFixed(2)} (${(often[a] / n * 100).toFixed(0)}% of frames)   after ${(most[b] * 1e3).toFixed(1).padStart(5)} mm at ${when[b].toFixed(2)} (${(often[b] / n * 100).toFixed(0)}%)`); }
  console.log(n, 'moments', ((Date.now() - start) / n).toFixed(1), 'ms each');
})();
