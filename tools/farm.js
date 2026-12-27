// node tools/farm.js W H SUBS STEPS SKY worker workers [first last]  ->  frames/00000.jpg ...
// Workers take whole shots, so each sky is painted once. Finished frames are skipped, so a run can resume.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [W, H, N, ST, SKY, me, all, first = 0, last = 1e9] = process.argv.slice(2).map(Number);
if (![W, H, N, ST, SKY, me, all].every(Number.isFinite) || W <= 0 || H <= 0 || N <= 0 || ST <= 0 || SKY <= 0 || all <= 0 || me < 0 || me >= all) {
  console.error('Usage: node tools/farm.js W H SUBS STEPS SKY worker workers [first last]');
  process.exit(2);
}
const dir = path.resolve(__dirname, '../web');
const out = path.resolve(__dirname, '..', process.env.OUT || 'frames');
fs.mkdirSync(out, { recursive: true });
const EVERY = +(process.env.EVERY || 1);
const CUTS = [0, 2.4, 7.4, 11, 14.6, 18.8, 20.6, 25.6, 27.8, 31.2, 33, 37.2, 41.6, 45.6, 51.8, 56.4, 61], FPS = 24;
const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.mp3': 'audio/mpeg', '.mp4': 'video/mp4' };
const shots = CUTS.slice(0, -1).map((c, i) => {
  const f = [];
  for (let k = Math.ceil(c * FPS - 1e-6); k < CUTS[i + 1] * FPS - 1e-6; k++) if (k >= first && k <= last && k % EVERY === 0) f.push(k);
  return f;
});
// Longest shot first to the least busy worker.
const load = Array(all).fill(0), mine = [];
[...shots.keys()].sort((a, b) => shots[b].length - shots[a].length).forEach(i => {
  const w = load.indexOf(Math.min(...load));
  load[w] += shots[i].length;
  if (w === me) mine.push(...shots[i]);
});
const todo = mine.filter(k => !fs.existsSync(path.join(out, String(k).padStart(5, '0') + '.jpg')));
const s = http.createServer((q, r) => {
  let reqPath;
  try { reqPath = decodeURIComponent((q.url || '/').split('?')[0]); } catch { r.writeHead(400); return r.end(); }
  if (reqPath.includes('..')) { r.writeHead(403); return r.end(); }
  const rel = reqPath.replace(/^\/+/, '') || 'lab.html';
  const f = path.resolve(dir, rel);
  if (f !== dir && !f.startsWith(dir + path.sep)) { r.writeHead(403); return r.end(); }
  if (!fs.existsSync(f) || !fs.statSync(f).isFile()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(r);
});
s.listen(0, '127.0.0.1', async () => {
  let b;
  try {
    b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
    const p = await b.newPage();
    p.on('pageerror', e => console.error('ERR', e.message.slice(0, 1500)));
    await p.goto(`http://127.0.0.1:${s.address().port}/lab.html`);
    await p.evaluate(() => window.boot);
    await p.evaluate(([w, h, sky]) => film.resize(w, h, sky), [W, H, SKY]);
    let t0 = Date.now();
    for (const k of todo) {
      const u = await p.evaluate(async ([t, n, st]) => {
        for (let i = 0; i < n; i++) { film.sub(t, i, n, st); film.gl.finish(); }
        film.develop(t);
        const e = film.gl.getError();
        return [e, e ? '' : document.getElementById('c').toDataURL('image/jpeg', .95)];
      }, [(k + .02) / FPS, N, ST]);
      if (u[0]) throw new Error(`GL error ${u[0]} on frame ${k}`);
      const name = path.join(out, String(k).padStart(5, '0') + '.jpg');
      const part = `${name}.${process.pid}.part`;
      fs.writeFileSync(part, Buffer.from(u[1].split(',')[1], 'base64'));
      fs.renameSync(part, name);
      console.log(k, Date.now() - t0);
      t0 = Date.now();
    }
    console.log('done', todo.length);
  } catch (err) {
    console.error(err);
    process.exitCode = 1;
  } finally {
    if (b) await b.close().catch(() => {});
    s.close();
  }
});
