// node check/eyes.js FILM|video.mp4|folder [SHOT …] [--gate] [--learn] [--all], or --test : looks at finished frames one after another, for what only shows in motion.
// FILM (extratime, presentation, city, desert, savannah, bells, stag, or a clip's name) means its frames-FILM folder, as far as it is drawn, or else out/FILM.mp4. OUT=folder: the frames are there, as for farm.js.
// flash: more than three flashes a second over a good part of the picture, or in strong red; that can harm people who are sensitive to it (WCAG 2.3.1). small flash: the same in a small part.
// pop: a patch that is different for one frame only. jump: a patch that changes from one frame to the next and stays so. shimmer: small detail that trembles for a while. In all three the motion of the picture is taken out first.
// same: a picture that does not move for a second and a half. black: a dark stretch.
// --gate: only what is not in check/known_eyes.json, and an error if there is any. --learn: what is found now is what is known. --all: the lot, not only the worst of a shot. The worst are laid side by side in out/eyes.jpg.
const fs = require('fs'), os = require('os'), path = require('path'), { execFileSync, spawnSync } = require('child_process'), { Worker, isMainThread, workerData, parentPort } = require('worker_threads');
const FPS = 24, X = 32, Y = 18, CELLS = X * Y, ONE = 5, WIDE = 480, LEAD = 26, RUN = 120, SPANS = 64;

if (!isMainThread) (async () => {
  const { src, h, jobs, cuts } = workerData, mod = await WebAssembly.compile(fs.readFileSync(__dirname + '/../web/' + (fs.existsSync(__dirname + '/../web/wood.wasm') ? 'wood.wasm' : 'ready.wasm'))), env = {}; for (const i of WebAssembly.Module.imports(mod)) env[i.name] = () => {};
  const ex = (await WebAssembly.instantiate(mod, { env })).exports; ex.__wasm_call_ctors?.();
  const most = LEAD + RUN + 2, one = WIDE * h * 4, room = most * CELLS * ONE + 1 + SPANS * 8, pic = ex.blood_alloc(most * one, 16) >>> 0, cut = ex.blood_alloc(most * 4, 16) >>> 0, out = ex.blood_alloc(room * 4, 16) >>> 0;
  for (;;) {
    const j = Atomics.add(new Int32Array(workerData.next), 0, 1); if (j >= jobs.length) break;
    // `from` is where looking starts, `at` where telling starts: the flashes of the second before count.
    const { from, at, to, end } = jobs[j], n = end - from;
    const r = spawnSync('ffmpeg', [...src.video ? ['-ss', String(Math.max(0, (from - .4) / FPS)), '-i', src.video] : ['-start_number', String(from), '-framerate', String(FPS), '-i', src.dir + '/%05d.jpg'], '-frames:v', String(n), '-vf', `scale=${WIDE}:${h}:flags=area`, '-pix_fmt', 'rgba', '-f', 'rawvideo', '-loglevel', 'error', '-'], { maxBuffer: 1 << 30 });
    const got = Math.floor(r.stdout.length / one); if (got < n) { parentPort.postMessage({ lost: from + got, why: String(r.stderr).slice(0, 200) }); if (got < 3) continue; }
    const m = Math.min(got, n); new Uint8Array(ex.memory.buffer, pic, m * one).set(r.stdout.subarray(0, m * one)); const c = new Float32Array(ex.memory.buffer, cut, m); for (let k = 0; k < m; k++) c[k] = cuts.has(from + k) ? 1 : 0;
    // The mean of every frame, for finding cuts and still pictures.
    ex.wood_eyes(pic, m * one, WIDE, h, m, cut, m, out, room); const o = new Float32Array(ex.memory.buffer, out, room), q = m * CELLS * ONE, spans = [];
    for (let i = 0; i < o[q]; i++) { const s = [...o.subarray(q + 1 + i * 8, q + 9 + i * 8)]; s[2] += from; s[3] += from; if (s[3] >= at && s[2] < to) spans.push(s); }
    parentPort.postMessage({ from, m, at, to, cells: o.slice(0, q), spans });
  }
  parentPort.postMessage('done'); parentPort.close();
})();
else main();

async function main() {
  const args = process.argv.slice(2), what = args[0], flags = args.filter(a => a.startsWith('--')), only = args.slice(1).map(Number).filter(Boolean), root = __dirname + '/../', KNOWN = __dirname + '/known_eyes.json';
  const known = fs.existsSync(KNOWN) ? JSON.parse(fs.readFileSync(KNOWN, 'utf8')) : {};
  // --test: a calm piece of our own film with faults put in at known frames. Every one has to be found, and without them nothing.
  if (what === '--test') {
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'eyes-')), make = (name, vf) => execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-ss', '1', '-i', root + 'heartwood.mp4', '-frames:v', '150', '-an', '-vf', 'scale=960:-2' + vf, '-crf', '16', `${tmp}/${name}.mp4`]), look = name => spawnSync('node', [__filename, `${tmp}/${name}.mp4`, '--all'], { encoding: 'utf8' }).stdout.split('\n').map(l => l.match(/s  (flash|pop|jump|same) .*\(frame (\d+)/)).filter(Boolean).map(m => [m[1], +m[2]]);
    make('good', ''); make('bad', ",drawbox=300:120:180:140:gray:fill:enable='eq(n,24)',drawbox=600:200:200:120:white@0.3:fill:enable='gte(n,45)*lt(n,75)',drawbox=0:0:480:ih:white@0.5:fill:enable='gte(n,90)*lt(n,130)*mod(floor(n/2),2)'");
    const good = look('good'), bad = look('bad'), near = (what, k) => bad.some(f => f[0] === what && Math.abs(f[1] - k) <= 1), miss = [['pop', near('pop', 24)], ['jump', near('jump', 45)], ['flash', bad.some(f => f[0] === 'flash' && f[1] >= 90 && f[1] <= 130)]].filter(q => !q[1]).map(q => q[0]);
    fs.rmSync(tmp, { recursive: true }); console.log(miss.length || good.length ? `the eye is no good: ${miss.length ? 'missed ' + miss.join(', ') : ''} ${good.length ? 'false: ' + JSON.stringify(good) : ''}` : 'the eye finds what was put in, and nothing else'); process.exit(miss.length || good.length ? 1 : 0);
  }
  if (!what || what.startsWith('--')) { console.log('node check/eyes.js FILM|video.mp4|folder [SHOT …] [--gate] [--learn] [--all]'); process.exit(1); }
  if (spawnSync('ffmpeg', ['-version']).error) { console.log('ffmpeg is needed for this'); process.exit(1); }
  const ours = !fs.existsSync(what) || !/[\/.]/.test(what), film = ours ? what : path.basename(what).replace(/\.\w+$/, ''), dir = ours ? root + (process.env.OUT || (what === 'heartwood' ? 'frames' : 'frames-' + what)) : what, src = {}; let list = [];
  const count = f => Math.round(+execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0', f]).toString() * FPS);
  if (fs.existsSync(dir) && fs.statSync(dir).isDirectory() && fs.readdirSync(dir).some(f => /^\d{5}\.jpg$/.test(f))) { src.dir = dir; list = fs.readdirSync(dir).filter(f => /^\d{5}\.jpg$/.test(f)).map(f => parseInt(f, 10)).sort((a, b) => a - b); }
  else { src.video = ours ? root + 'out/' + what + '.mp4' : what; if (!fs.existsSync(src.video)) { console.log(`no frames of ${what} here: neither ${path.relative('.', dir)} nor ${path.relative('.', src.video)}`); process.exit(1); } list = Array.from({ length: count(src.video) }, (_, i) => i); }
  const first = src.video || path.join(src.dir, String(list[0]).padStart(5, '0') + '.jpg'), [w0, h0] = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', first]).toString().trim().split(',').map(Number), h = Math.round(WIDE * h0 / w0);
  // Which shot a frame is of. In a video that is not one of ours the cuts have to be found.
  const cuts = new Set(); let shot = k => [0, k / FPS];
  if (ours) { globalThis.CUT = what === 'heartwood' ? undefined : what; const { pick } = new Function(fs.readFileSync(root + 'web/edit.js', 'utf8').replace(/export /g, '') + ';return {pick}')(); shot = k => pick(k / FPS + 1e-3); let was = null; for (const k of list) { const s = shot(k)[0]; if (was !== null && s !== was) cuts.add(k); was = s; } }
  else {
    const S = 32 * 14 * 3, small = spawnSync('ffmpeg', [...src.video ? ['-i', src.video] : ['-start_number', String(list[0]), '-i', src.dir + '/%05d.jpg'], '-vf', 'scale=32:14:flags=area', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-loglevel', 'error', '-'], { maxBuffer: 1 << 30 }).stdout, far = (a, b) => { let s = 0; for (let i = 0; i < S; i++) s += Math.abs(small[a * S + i] - small[b * S + i]); return s / S / 255; }, n = small.length / S;
    // A cut changes the picture and the change stays; a flash goes back.
    for (let k = 1; k + 1 < n; k++) { const d = far(k, k - 1); if (d <= .045 || d < 3 * Math.max(far(k + 1, k), k > 1 ? far(k - 1, k - 2) : 0)) continue; let stays = true; for (let j = 1; j < 9 && k + j < n; j++) if (far(k + j, k - 1) < .6 * d) stays = false; if (stays) cuts.add(list[0] + k); }
    const at = [list[0], ...[...cuts].sort((a, b) => a - b)]; shot = k => { let i = 0; while (i + 1 < at.length && at[i + 1] <= k) i++; return [i + 1, (k - at[i]) / FPS]; };
  }
  if (only.length) list = list.filter(k => only.includes(shot(k)[0]));
  // Stretches without a gap, dealt out in runs.
  const jobs = []; for (let i = 0; i < list.length;) { let j = i; while (j + 1 < list.length && list[j + 1] === list[j] + 1) j++; const a = list[i], b = list[j] + 1; for (let at = a; at < b; at += RUN) jobs.push({ from: Math.max(a, at - LEAD), at, to: Math.min(b, at + RUN), end: Math.min(b, at + RUN + 2) }); i = j + 1; }
  if (!list.length) { console.log('no frames of these shots'); process.exit(1); }
  const t0 = Date.now(), next = new SharedArrayBuffer(4), F = new Map(), spans = []; let lost = 0;
  await Promise.all(Array.from({ length: Math.min(jobs.length, Math.max(1, Math.min(8, os.cpus().length))) }, () => new Promise((ok, no) => { const w = new Worker(__filename, { workerData: { src, h, jobs, cuts, next } }); w.on('error', no); w.on('exit', ok); w.on('message', m => {
    if (m === 'done') return; if (m.lost !== undefined) { lost++; console.log(`could not read frame ${m.lost} ${m.why}`); return; }
    for (let k = m.at; k < Math.min(m.to, m.from + m.m); k++) F.set(k, m.cells.subarray((k - m.from) * CELLS * ONE, (k - m.from + 1) * CELLS * ONE)); spans.push(...m.spans); }); })));
  if (process.env.DUMP) { const o = Buffer.alloc(list.length * CELLS * ONE * 4); list.forEach((k, i) => F.has(k) && Buffer.from(Float32Array.from(F.get(k)).buffer).copy(o, i * CELLS * ONE * 4)); fs.writeFileSync(process.env.DUMP, o); fs.writeFileSync(process.env.DUMP + '.json', JSON.stringify(list.map(k => [k, ...shot(k)]))); }

  const took = ((Date.now() - t0) / 1000).toFixed(0), found = [], cell = (k, c, i) => { const f = F.get(k); return f ? f[c * ONE + i] : 0; }, same = (k, j) => { for (let i = Math.min(k, j) + 1; i <= Math.max(k, j); i++) if (cuts.has(i) || !F.has(i)) return false; return F.has(j); };
  // What changed with the motion taken out: against both neighbours (it is only there for this frame), or against the one before (it has come and stays).
  const V = { pop: new Map(), jump: new Map() }; for (const k of list) { if (!F.has(k)) continue; const p = new Float32Array(CELLS), j = new Float32Array(CELLS); for (let c = 0; c < CELLS; c++) { const a = cell(k, c, 1), b = cell(k, c, 2); p[c] = a * b > 0 ? Math.min(Math.abs(a), Math.abs(b)) : 0; j[c] = Math.abs(a); } V.pop.set(k, p); V.jump.set(k, j); }
  const calm = (v, k, c, near = 1) => { const x = c % X, y = Math.floor(c / X); let m = 0; for (let j = -4; j <= 4; j++) { if (Math.abs(j) < near || !same(k, k + j)) continue; const o = v.get(k + j); for (let v = Math.max(0, y - 2); v <= Math.min(Y - 1, y + 2); v++) for (let u = Math.max(0, x - 2); u <= Math.min(X - 1, x + 2); u++) m = Math.max(m, o[v * X + u]); } return m; };
  const where = (x, y) => [y < .34 ? 'top' : y > .66 ? 'bottom' : '', x < .34 ? 'left' : x > .66 ? 'right' : ''].filter(Boolean).join(' ') || 'middle';
  const tell = (what, from, to, much, x, y, w, hh, text) => { const [s, t] = shot(from); found.push({ what, shot: s, t, from, to, much, x, y, w, h: hh, text }); };
  for (const k of list) for (const what of ['pop', 'jump']) {
    if (!F.has(k) || !same(k, k - 1) || !same(k, k + 1)) continue;
    const v = V[what].get(k), hit = new Uint8Array(CELLS); let any = 0, wide = false;
    for (let c = 0; c < CELLS; c++) { if (v[c] < .045 || cell(k, c, 4) || (what === 'pop' ? !cell(k, c, 0) : v[c] < 2.5 * Math.abs(cell(k, c, 2)))) continue; if (v[c] > 2 * calm(V[what], k, c)) { hit[c] = 1; any++; } }
    // With many exposures to a frame, something that springs up in the middle of one is half there in it and whole in the next.
    if (what === 'jump' && any < 6 && same(k, k - 2)) { let n = 0; const was = hit.slice(); for (let c = 0; c < CELLS; c++) { const a = cell(k, c, 1), b = cell(k - 1, c, 1); if (a * b > 0 && Math.abs(a + b) > .055 && Math.min(Math.abs(a), Math.abs(b)) > .012 && !cell(k, c, 4) && !cell(k - 1, c, 4) && Math.abs(a + b) > 2.2 * calm(V.jump, k, c, 2)) { hit[c] = 1; n++; } } if (n >= 6) any = wide = true; else hit.set(was); }
    if (!any) continue;
    // Patches side by side are one thing.
    for (let c = 0; c < CELLS; c++) { if (hit[c] !== 1) continue; const go = [c], all = []; hit[c] = 2; while (go.length) { const q = go.pop(); all.push(q); for (const [u, w] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = q % X + u, y = Math.floor(q / X) + w; if (x >= 0 && x < X && y >= 0 && y < Y && hit[y * X + x] === 1) { hit[y * X + x] = 2; go.push(y * X + x); } } }
      const much = Math.max(...all.map(q => v[q])); if (all.length < (wide ? 6 : 3)) continue; const xs = all.map(q => q % X), ys = all.map(q => Math.floor(q / X)), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) + 1 - x0, hh = Math.max(...ys) + 1 - y0;
      tell(what, k, k, much * Math.sqrt(all.length), (x0 + w / 2) / X, (y0 + hh / 2) / Y, w / X, hh / Y, `${all.length} patches, by ${(much * 100).toFixed(0)}%`); Object.assign(found[found.length - 1], { n: all.length, by: (much * 100).toFixed(0) }); }
  }
  // Several places in one frame are told as one.
  for (let i = 0; i < found.length; i++) for (let j = i + 1; j < found.length && found[j].from === found[i].from; j++) { const a = found[i], b = found[j]; if (a.gone || b.gone || a.what !== b.what) continue; const big = a.much >= b.much ? a : b, x0 = Math.min(a.x - a.w / 2, b.x - b.w / 2), x1 = Math.max(a.x + a.w / 2, b.x + b.w / 2), y0 = Math.min(a.y - a.h / 2, b.y - b.h / 2), y1 = Math.max(a.y + a.h / 2, b.y + b.h / 2), n = a.n + b.n; Object.assign(a, { much: Math.hypot(a.much, b.much), x: (x0 + x1) / 2, y: (y0 + y1) / 2, w: x1 - x0, h: y1 - y0, n, by: big.by, text: `${n} patches, by ${big.by}%` }); b.gone = true; }
  // The frame after a pop differs from it too; that is the same thing told twice.
  for (const p of found.filter(f => f.what === 'pop')) for (const j of found) if (!p.gone && j.what === 'jump' && j.from >= p.from && j.from <= p.from + 1 && Math.abs(j.x - p.x) < .3) j.gone = true;
  // Trembling: in three of four frames for half a second.
  const SHAKE = .019, T = 12; for (let i = 0; i + T <= list.length;) { const k = list[i]; if (!same(k, k + T - 1)) { i++; continue; } const hit = []; for (let c = 0; c < CELLS; c++) { const s = []; for (let j = 0; j < T; j++) s.push(cell(k + j, c, 3)); s.sort((a, b) => a - b); if (s[3] > SHAKE) hit.push([c, s[3]]); }
    if (hit.length >= 2) { const xs = hit.map(q => q[0] % X), ys = hit.map(q => Math.floor(q[0] / X)), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) + 1 - x0, hh = Math.max(...ys) + 1 - y0, m = Math.max(...hit.map(q => q[1])); tell('shimmer', k, k + T - 1, m * Math.sqrt(hit.length), (x0 + w / 2) / X, (y0 + hh / 2) / Y, w / X, hh / Y, `${hit.length} patches, by ${(m * 100).toFixed(1)}%`); i += T; } else i += 3; }
  // Runs overlap, so stretches do too: put them together.
  spans.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]); const long = []; for (const s of spans) { const l = long[long.length - 1]; if (l && l[0] === s[0] && l[1] === s[1] && s[2] <= l[3] + 3) { l[3] = Math.max(l[3], s[3]); if (s[5] > l[5]) { l[5] = s[5]; l[6] = s[6]; l[7] = s[7]; } l[4] = Math.max(l[4], s[4]); } else long.push([...s]); }
  // Bloodshot counts patch by patch, so trees that rush past in front of a bright sky count as well. A lamp or a lightning turns many patches brighter, or darker, in the same frame; how often, in the worst second?
  const lights = (a, b) => { let worst = 0; for (let y0 = 0; y0 <= Y - 6; y0 += 3) for (let x0 = 0; x0 <= X - 11; x0 += 3) { const turns = []; let was = 0; for (let k = a; k <= b; k++) { if (!F.has(k) || cuts.has(k)) continue; let up = 0, down = 0; for (let y = y0; y < y0 + 6; y++) for (let x = x0; x < x0 + 11; x++) { const v = cell(k, y * X + x, 1); if (v > .05) up++; if (v < -.05) down++; } const m = Math.max(up, down); if (m < 66 * .4 || Math.min(up, down) > m * .3) continue; const s = up > down ? 1 : -1; if (s !== was) { turns.push(k); was = s; } } for (let i = 0; i < turns.length; i++) { let n = 0; while (i + n < turns.length && turns[i + n] < turns[i] + FPS) n++; worst = Math.max(worst, Math.floor(n / 2)); } } return worst; };
  for (const [kind, wide, a, b, rate, share, x, y] of long) {
    if (kind >= 2) { if (b - a + 1 >= FPS * 1.5) tell(kind === 2 ? 'same' : 'black', a, b, (b - a) / FPS, .5, .5, 1, 1, `${((b - a + 1) / FPS).toFixed(1)} s`); continue; }
    if (wide === 2) { tell('small flash', a, b, share * rate, x, y, .1, .1, `${rate} a second${kind ? ', red' : ''}`); continue; }
    const n = lights(a - FPS, b); tell(kind || n > 3 ? 'flash' : 'passing', a, b, share * rate, x, y, .3, .3, `${rate} a second over ${(share * 100).toFixed(0)}% ${wide ? 'of a part' : 'of the picture'}${kind ? ', red' : ''}${n > 3 ? '' : ', but one patch after another: something rushes past in front of a bright background'}`);
  }
  // In the order of how much it matters, the worst first.
  const RANK = ['flash', 'pop', 'jump', 'same', 'black', 'shimmer', 'small flash', 'passing'], seen = {}, all = found.filter(f => !f.gone).sort((a, b) => RANK.indexOf(a.what) - RANK.indexOf(b.what) || b.much - a.much), show = flags.includes('--all') ? all : all.filter(f => (seen[f.shot + f.what] = (seen[f.shot + f.what] || 0) + 1) <= 3);
  const old = known[film] || [], isold = f => old.some(o => o[0] === f.shot && o[1] === f.what && Math.abs(o[2] - f.t) < .3), told = flags.includes('--gate') ? show.filter(f => !isold(f) && !['small flash', 'passing', 'shimmer'].includes(f.what)) : show;
  for (const [i, f] of told.entries()) console.log(`${String(i + 1).padStart(3)}  shot ${String(f.shot).padEnd(5)} ${f.t.toFixed(2).padStart(6)} s  ${f.what.padEnd(12)} ${where(f.x, f.y).padEnd(13)} ${f.text}   (frame ${f.from}${f.to > f.from ? ' to ' + f.to : ''}, ${Math.floor(f.from / FPS / 60)}:${(f.from / FPS % 60).toFixed(1).padStart(4, '0')})${isold(f) ? '  known' : ''}`);
  if (flags.includes('--learn')) { known[film] = all.map(f => [f.shot, f.what, +f.t.toFixed(2)]); fs.writeFileSync(KNOWN, JSON.stringify(known).replace(/\]\],/g, ']],\n') + '\n'); }
  // Five frames of each of the first ten, with a frame around the place.
  const best = told.slice(0, 10); if (best.length) { fs.mkdirSync(root + 'out', { recursive: true }); const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'eyes-')), H = Math.round(384 * h0 / w0); best.forEach((f, i) => { const step = f.to > f.from ? Math.max(1, Math.floor((f.to - f.from) / 4)) : 1, k0 = Math.max(list[0], step > 1 ? f.from : f.from - 2), bx = Math.max(0, (f.x - f.w / 2) * 384 - 3), by = Math.max(0, (f.y - f.h / 2) * H - 3); spawnSync('ffmpeg', ['-loglevel', 'error', '-y', ...src.video ? ['-ss', String(Math.max(0, (k0 - .4) / FPS)), '-i', src.video] : ['-start_number', String(k0), '-framerate', String(FPS), '-i', src.dir + '/%05d.jpg'], '-vf', `select=not(mod(n\\,${step})),scale=384:${H},drawbox=${bx.toFixed(0)}:${by.toFixed(0)}:${(f.w * 384 + 6).toFixed(0)}:${(f.h * H + 6).toFixed(0)}:yellow:1,tile=5x1`, '-frames:v', '1', '-update', '1', `${tmp}/${i}.png`]); });
    const got = best.map((_, i) => `${tmp}/${i}.png`).filter(f => fs.existsSync(f)); spawnSync('ffmpeg', ['-loglevel', 'error', '-y', ...got.flatMap(f => ['-i', f]), ...got.length > 1 ? ['-filter_complex', `vstack=inputs=${got.length}`] : [], '-frames:v', '1', '-update', '1', '-q:v', '3', root + 'out/eyes.jpg']); fs.rmSync(tmp, { recursive: true }); }
  const bad = told.filter(f => f.what === 'flash').length;
  console.log(`${film}: ${list.length} frames looked at in ${took} s, ${told.length ? told.length + ' things to look at; the first ten are in out/eyes.jpg, a row each' : flags.includes('--gate') ? 'nothing new' : 'nothing found'}${bad ? '. FLASHES: do not show it like this' : ''}${lost ? '. Some frames could not be read' : ''}`);
  process.exit(lost || flags.includes('--gate') && told.length ? 1 : 0);
}
