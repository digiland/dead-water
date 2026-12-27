// node farm.js W H SUBS worker workers [first last]  ->  frames/00000.jpg ...
// Frames are dealt out in short runs. Finished ones are skipped, so a run can be stopped and resumed.
// SHOTS=0,1 draws only those shots. CUT=ninja draws the ninja's clip into frames-ninja.
// GPU=1 draws on the graphics card (Metal on macOS, Vulkan on Linux).
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

globalThis.CUT = process.env.CUT;
const [W, H, N, me, all, first = 0, last = 1e9] = process.argv.slice(2).map(Number);
const dir = path.join(__dirname, 'web');
const rootDir = path.resolve(dir);
const out = path.join(__dirname, process.env.OUT || (process.env.CUT ? 'frames-' + process.env.CUT : 'frames')) + path.sep;
const EVERY = +(process.env.EVERY || 1);
const FPS = 24;
const RUN = 12 * EVERY;

fs.mkdirSync(out, { recursive: true });
const name = k => out + String(k).padStart(5, '0') + '.jpg';

const alive = f => {
  try {
    const text = fs.readFileSync(f, 'utf8').trim();
    if (!text) {
      // Another worker may have just opened the file with 'wx' and not yet written its PID.
      const st = fs.statSync(f);
      return Date.now() - st.mtimeMs < 2000;
    }
    const pid = parseInt(text, 10);
    if (!Number.isInteger(pid) || pid <= 0) return false;
    try {
      process.kill(pid, 0);
      return true;
    } catch (e) {
      return Boolean(e && e.code === 'EPERM');
    }
  } catch {
    return false;
  }
};

const claim = k => {
  const dst = name(k);
  const f = dst + '.claim';
  if (fs.existsSync(dst)) return false;
  for (let attempt = 0; attempt < 2; attempt++) {
    try {
      const fd = fs.openSync(f, 'wx');
      try {
        fs.writeSync(fd, String(process.pid));
      } finally {
        fs.closeSync(fd);
      }
      if (fs.existsSync(dst)) {
        fs.rmSync(f, { force: true });
        return false;
      }
      return true;
    } catch (e) {
      if (!e || e.code !== 'EEXIST') throw e;
      if (alive(f)) return false;
      try { fs.unlinkSync(f); } catch {}
    }
  }
  return false;
};

const mime = {
  '.js': 'text/javascript',
  '.html': 'text/html',
  '.wasm': 'application/wasm',
  '.woff2': 'font/woff2',
};

async function main() {
  const { pick, length } = await import(pathToFileURL(path.join(dir, 'edit.js')).href);
  const END = Math.round(length * FPS);
  const todo = [];
  const only = process.env.SHOTS?.split(',').map(Number);
  for (let k = first; k < Math.min(END, last + 1); k++) {
    if (k % EVERY === 0 && (!only || only.includes(pick(k / 24 + 1e-3)[0])) && !fs.existsSync(name(k))) {
      todo.push(k);
    }
  }
  // Own runs first, then steal remaining chunks in forward order so keep_up sims advance forward.
  const mine = k => Math.floor(k / RUN) % all === me;
  todo.sort((a, b) => mine(b) - mine(a) || a - b);

  const s = http.createServer((q, r) => {
    const raw = (q.url || '/').split('?')[0].split('#')[0];
    let rel;
    try { rel = decodeURIComponent(raw); } catch { r.writeHead(400); return r.end(); }
    rel = rel.replace(/^\/+/, '') || 'lab.html';
    if (rel.split(/[\\/]/).includes('..')) { r.writeHead(403); return r.end(); }
    const f = path.resolve(rootDir, rel);
    if (f !== rootDir && !f.startsWith(rootDir + path.sep)) { r.writeHead(403); return r.end(); }
    if (!fs.existsSync(f) || !fs.statSync(f).isFile()) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(r);
  });

  await new Promise((resolve, reject) => {
    s.once('error', reject);
    s.listen(0, '127.0.0.1', resolve);
  });

  let b;
  try {
    const gpuArgs = process.platform === 'darwin'
      ? ['--use-gl=angle', '--use-angle=metal', '--ignore-gpu-blocklist', '--enable-gpu']
      : ['--use-gl=angle', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--ignore-gpu-blocklist', '--enable-gpu'];
    const swArgs = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
    b = await chromium.launch({ args: process.env.GPU ? gpuArgs : swArgs });
    const p = await b.newPage();
    p.on('pageerror', e => console.error('ERR', e.message.slice(0, 1500)));

    await p.goto(`http://127.0.0.1:${s.address().port}/lab.html?${process.env.CUT || ''}`);
    await p.evaluate(() => window.boot);
    await p.evaluate(([w, h]) => film.resize(w, h), [W, H]);

    const renderer = await p.evaluate(() => {
      const e = film.gl.getExtension('WEBGL_debug_renderer_info');
      return film.gl.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : film.gl.RENDERER);
    });
    if (me === 0) console.log('drawing with', renderer);
    if (process.env.GPU && /swiftshader/i.test(String(renderer))) {
      console.error(`WARNING: GPU=1 requested but WebGL fell back to SwiftShader (${renderer}).`);
      if (!process.env.ALLOW_SWIFTSHADER) {
        throw new Error(`GPU=1 fell back to SwiftShader (${renderer}); set ALLOW_SWIFTSHADER=1 to override.`);
      }
    }

    let t0 = Date.now();
    for (const k of todo) {
      if (!claim(k)) continue;
      const claimFile = name(k) + '.claim';
      const partFile = name(k) + '.part.' + process.pid;
      try {
        let u;
        for (let attempt = 0; attempt < 2; attempt++) {
          u = await p.evaluate(([k, n]) => {
            while (film.gl.getError() !== 0) {}
            const [shot, t] = film.pick(k / 24 + 1e-3);
            if (shot === 6 && k >= (film.length - 2.3) * 24) n = 1;
            for (let i = 0; i < n; i++) {
              film.sub(shot, t, k, i, n);
              film.gl.finish();
            }
            film.develop(shot, t, k);
            const e = film.gl.getError();
            return [e, e ? null : document.getElementById('c').toDataURL('image/jpeg', 0.96)];
          }, [k, N]);
          if (!u[0]) break;
          console.error('GL ERROR', k, u[0], `attempt ${attempt + 1}`);
        }
        if (u[0]) {
          fs.rmSync(claimFile, { force: true });
          throw new Error(`GL ERROR ${u[0]} on frame ${k} after retry; refusing to save corrupted frame.`);
        }
        fs.writeFileSync(partFile, Buffer.from(u[1].split(',')[1], 'base64'));
        fs.renameSync(partFile, name(k));
        fs.rmSync(claimFile, { force: true });
        console.log(k, Date.now() - t0);
        t0 = Date.now();
      } catch (err) {
        fs.rmSync(partFile, { force: true });
        fs.rmSync(claimFile, { force: true });
        throw err;
      }
    }
    console.log('done', todo.length);
  } finally {
    if (b) await b.close();
    await new Promise(resolve => s.close(resolve));
  }
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
