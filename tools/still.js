// node tools/still.js W H SUBS STEPS t1 t2 ...  ->  out/<t>.jpg
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [W, H, N, ST, ...ts] = process.argv.slice(2).map(Number);
if (![W, H, N, ST].every(Number.isFinite) || W <= 0 || H <= 0 || N <= 0 || ST <= 0 || ts.length === 0 || !ts.every(Number.isFinite)) {
  console.error('Usage: node tools/still.js W H SUBS STEPS t1 [t2 ...]');
  process.exit(2);
}
const dir = path.resolve(__dirname, '../web');
const out = path.resolve(__dirname, '../out');
fs.mkdirSync(out, { recursive: true });
const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.mp3': 'audio/mpeg', '.mp4': 'video/mp4' };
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
    p.on('console', m => console.log('page:', m.text().slice(0, 900)));
    p.on('pageerror', e => console.error('ERR', e.message.slice(0, 1500)));
    await p.goto(`http://127.0.0.1:${s.address().port}/lab.html`);
    let t0 = Date.now();
    console.log('length', await p.evaluate(() => window.boot), 'boot', Date.now() - t0);
    await p.evaluate(([w, h, sky]) => film.resize(w, h, +sky), [W, H, process.env.SKY || 1024]);
    for (const t of ts) {
      t0 = Date.now();
      if (process.env.WARM) {
        await p.evaluate(([t, st]) => { film.sub(t, 0, 1, 1); film.develop(t); film.gl.finish(); document.getElementById('c').toDataURL('image/jpeg', .1); }, [t, ST]);
        console.log('sky', Date.now() - t0);
        t0 = Date.now();
      }
      const u = await p.evaluate(([t, n, st]) => {
        film.frame(t, n, st);
        const e = film.gl.getError();
        return [e, e ? '' : document.getElementById('c').toDataURL('image/jpeg', .93)];
      }, [t, N, ST]);
      if (u[0]) throw new Error(`GL error ${u[0]} at t=${t}`);
      const name = path.join(out, `${t}.jpg`);
      const part = `${name}.${process.pid}.part`;
      fs.writeFileSync(part, Buffer.from(u[1].split(',')[1], 'base64'));
      fs.renameSync(part, name);
      console.log(t, 'gl', u[0], Date.now() - t0, 'ms');
    }
  } catch (err) {
    console.error(err);
    process.exitCode = 1;
  } finally {
    if (b) await b.close().catch(() => {});
    s.close();
  }
});
