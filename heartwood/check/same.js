// node check/same.js OLD.wasm NEW.wasm [part of parts] [SHOT …] : two builds of the program, fed the same frames. Compares everything they hand to the graphics card, number by number. Draws nothing.
// Use it after a new Blood, or after tidying: what the card is given the same, it draws the same.
// Cloth folds and hairs fall otherwise after the smallest rounding. So a third program runs along: the old one, with the last binary digit of the bodies' numbers changed by chance.
// Only what the new one moves clearly further than that (three times, over all the points of a thing) is told.
const fs = require('fs'), dir = __dirname + '/../web/', [a, b, piece = '1/1', ...some] = process.argv.slice(2), [me, parts] = piece.split('/').map(Number), only = some.map(Number);
const bytes = f => { const x = fs.readFileSync(f); return x.buffer.slice(x.byteOffset, x.byteOffset + x.length); }, maybe = f => fs.existsSync(dir + f) ? bytes(dir + f) : null;
// A graphics card that takes everything and does nothing.
const card = () => new Proxy({}, { get: (_, k) => k === 'getExtension' ? () => ({}) : typeof k === 'string' && /^[A-Z0-9_]+$/.test(k) ? 1 : () => ({}) });
const src = fs.readFileSync(dir + 'shell.js', 'utf8').replace(/^import.*$/m, '').replace(/export /g, ''), edit = fs.readFileSync(dir + 'edit.js', 'utf8');
const open = new Function('pick', 'length', src + ';return open')(() => 0, 0);
// Which numbers of a call are places in memory: [place, count, kind], s words, f numbers, u whole numbers.
const HOLDS = { gl_program: [[1, 2, 's'], [3, 4, 's']], gl_uniform: [[0, 1, 's'], [2, 3, 'f']], gl_sampler: [[0, 1, 's']], gl_card: [[0, 1, 's']], gl_words: [[1, 2, 's']], gl_volume: [[2, 3, 'f']], gl_image: [[2, 3, 'f']], gl_mesh: [[1, 2, 'f'], [3, 4, 'u']], gl_draw: [[1, 2, 'f']], gl_body: [[1, 2, 'f'], [3, 4, 'u']], gl_flow: [[1, 2, 'f']], gl_lean: [[1, 2, 'u']], gl_table: [[3, 4, 'f']] };
let sink = null; const real = WebAssembly.instantiate;
WebAssembly.instantiate = async (w, { env }) => { let mem; const rec = {};
  for (const k of Object.keys(env)) rec[k] = (...v) => { const h = HOLDS[k] || [], got = h.map(([p, n, t]) => { const at = v[p] >>> 0, c = v[n]; return t === 's' ? Buffer.from(mem.buffer, at, c).toString() : new (t === 'f' ? Float32Array : Uint32Array)(mem.buffer.slice(at, at + c * 4)); }), gone = new Set(h.map(x => x[0])); sink?.(k, v.filter((_, i) => !gone.has(i)), got); };
  const r = await real(w, { env: rec }); mem = r.instance.exports.memory; return r; };
(async () => {
  const people = maybe('people.bin'), extra = ['frogs.bin', 'sky.bin', 'runner.bin', 'huntress.bin', 'moves.bin', 'ninja.bin', 'leaps.bin', 'folk.bin', 'takes.bin', 'falls.bin', 'films.bin', 'props.bin', 'doll.bin'].map(maybe), canvas = () => ({ width: 1, height: 1, getContext: card });
  let keep = [], at = 0, worst = {}, other = 0, first = '', most = 0, floats = 0, near = 0, chance = null;
  const write = (k, v, g) => keep.push([k, v, g]);
  const compare = (k, v, g) => { const o = keep[at++]; const bad = w => { other++; first ||= `${w} at call ${at} (${o?.[0]} / ${k} ${g.find(x => typeof x === 'string')?.slice(0, 20) ?? v[0]})`; }; if (!o || o[0] !== k || o[2].length !== g.length) return bad('another call'); if (o[1].some((x, i) => !(Math.abs(x - v[i]) < 1e-5))) bad('other numbers');
    const name = k + ' ' + (typeof g[0] === 'string' && k !== 'gl_program' ? g[0].slice(0, 24) : k === 'gl_program' ? '' : v[0]);
    g.forEach((x, i) => { const y = o[2][i]; if (typeof x === 'string') { if (x !== y) bad('other words'); return; } if (x.length !== y.length) return bad('another length'); if (x instanceof Uint32Array) { if (Buffer.compare(Buffer.from(x.buffer), Buffer.from(y.buffer))) bad('other corners'); return; }
      let e = 0; for (let j = 0; j < x.length; j++) { const p = x[j], q = y[j]; if (p === q || p !== p && q !== q) continue; near++; const d = Math.abs(p - q) / Math.max(1, Math.abs(p)); e += d === d ? d * d : Infinity; } e = Math.sqrt(e / Math.max(1, x.length));
      floats += x.length; if (e > (worst[name] || 0)) worst[name] = e; }); };
  const shake = q => { if (!q) return q; const c = q.slice(0), u = new Uint32Array(c), v = new Float32Array(c); let r = 1; for (let i = 0; i < u.length; i++) { r = (r * 1103515245 + 12345) >>> 0; const z = Math.abs(v[i]); if (z > 1e-3 && z < 100 && !Number.isInteger(v[i]) && r >>> 31) u[i] ^= 1; } return c; };
  const shaken = extra.map((q, i) => i >= 2 && i <= 5 || i === 7 ? shake(q) : q);
  sink = write; const A = await open(canvas(), bytes(a), people, extra); A.resize(640, 268);
  sink = compare; const C = await open(canvas(), bytes(a), shake(people), shaken); C.resize(640, 268); chance = worst; worst = {}; other = 0; first = ''; near = floats = at = 0;
  const B = await open(canvas(), bytes(b), people, extra); B.resize(640, 268); if (at !== keep.length) other++;
  const say = who => { const top = Object.entries(worst).filter(([k, e]) => !(e < 1e-4 || e < 3 * (chance[k] || 0))).sort((p, q) => q[1] - p[1]); most = Math.max(most, ...Object.values(worst)); if (other || top.length) { console.log(who, other ? `${other} calls differ, first: ${first};` : '', top.slice(0, 4).map(([k, e]) => `${k} ${e.toExponential(1)}, by chance ${(chance[k] || 0).toExponential(1)}`).join('; ')); odd++; } keep = []; at = 0; worst = {}; other = 0; first = ''; };
  let odd = 0, seen = [0, 0]; say('the beginning');
  const list = new Map(); for (const m of edit.matchAll(/\[(\d{1,4}), *([0-9.]+)(?:, *([0-9.]+))?\]/g)) if (!list.has(+m[1])) list.set(+m[1], [+m[2], +(m[3] || 0)]);
  for (const s of [860, 863, 865, 867, 868, 869, 871, 874, 877, 878, 879, 884, 592, 912, 921, 927, 2010, 2021, 2061, 2063, 2067, 2070]) if (!list.has(s)) list.set(s, [3, 0]);
  const mine = [...list].filter(([s]) => only.length ? only.includes(s) : true).filter((_, i) => i % parts === me - 1); let n = 0;
  for (const [s, [long, from]] of mine) for (const k of [.3, .8]) { const t = from + long * k, f = Math.round(t * 24), go = F => { F.sub(s, t, f, 0, 1); F.develop(s, t, f); }; let stop = '';
    sink = write; try { go(A); } catch (e) { stop += 'old: ' + e.message; } sink = compare; try { go(C); } catch (e) { stop += ' shaken: ' + e.message; } chance = worst; worst = {}; other = 0; first = ''; at = 0; near = floats = 0; try { go(B); } catch (e) { stop += ' new: ' + e.message; } if (stop) console.log(s, stop); near += seen[0]; floats += seen[1]; seen = [near, floats]; if (at !== keep.length) { other++; first ||= `${keep.length} calls, now ${at}`; } say(`${s} at ${t.toFixed(2)}`); n++; }
  console.log(`${mine.length} shots, ${n} frames: ${(floats / 1e6).toFixed(0)} million numbers compared, ${(near / 1e6).toFixed(2)} million not the same to the last bit, furthest apart ${most.toExponential(1)}; ${odd} to look at`); process.exitCode = odd ? 1 : 0;
})();
