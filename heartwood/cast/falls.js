// node cast/falls.js : works out everything that falls in the films and keeps it in web/falls.bin. Run it after a change to src/falls.blood or src/eng_fall.blood, on any machine.
// node cast/falls.js WHICH … : only those; the others stay as they are in the file. 10 and 11 are what the films' toy cars run into.
const fs = require('fs'), d = __dirname + '/../web/', only = process.argv.slice(2).map(Number), had = fs.existsSync(d + 'falls.bin') ? (b => new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)))(fs.readFileSync(d + 'falls.bin')) : [0];
(async () => {
  const mod = await WebAssembly.compile(fs.readFileSync(d + 'wood.wasm')), env = {}; for (const i of WebAssembly.Module.imports(mod)) env[i.name] = () => {};
  const ex = (await WebAssembly.instantiate(mod, { env })).exports; ex.__wasm_call_ctors?.(); const f = (p, n) => new Float32Array(ex.memory.buffer, p >>> 0, n);
  const room = n => [ex.blood_alloc(n * 4, 16) >>> 0, n], file = n => { const b = require(__dirname + "/../cast/files.js")(n), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), r = room(a.length); f(...r).set(a); return r; };
  const none = room(4), files = ['runner.bin', 'huntress.bin', 'moves.bin', 'ninja.bin', 'leaps.bin', 'folk.bin', 'takes.bin'].map(file).flat(), out = room(6e6), many = ex.wood_falls(), head = [many], all = []; let at = 1 + many * 4;
  for (let w = 0; w < many; w++) {
    if (only.length && !only.includes(w) && w < had[0]) { const [from, n, m, r] = had.subarray(1 + w * 4, 5 + w * 4); head.push(at, n, m, r); all.push(had.slice(from, from + n * m * 7)); at += n * m * 7; continue; }
    const s = Date.now(); ex.wood_fall(w, ...files, ...none, ...out); const o = f(...out), n = o[0] * o[1] * 7;
    const bad = o.subarray(4, 4 + n).some(x => !Number.isFinite(x)); console.log(`fall ${w}: ${o[0]} bodies, ${(o[1] / o[2]).toFixed(1)} s, ${o[3]} knocks, ${Date.now() - s} ms${bad ? '  NOT A NUMBER' : ''}`);
    head.push(at, o[0], o[1], o[2]); all.push(Float32Array.from(o.subarray(4, 4 + n))); at += n;
  }
  const r = new Float32Array(at); r.set(head); let k = head.length; for (const a of all) { r.set(a, k); k += a.length; } fs.writeFileSync(d + 'falls.bin', Buffer.from(r.buffer)); console.log('web/falls.bin', (r.byteLength / 1e6).toFixed(2), 'MB');
})();
