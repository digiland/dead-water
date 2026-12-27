// node check/bench.js [--approve] [SHOT …] [--size 360] : draws the test set (every hold, every seat, clothes in every pose, people at three distances) and compares it with the pictures
// that were looked at and found good, in check/approved. What differs is listed and laid side by side in out/bench.jpg: approved above, new below. --approve makes the new ones the good ones.
// GPU=1 draws on the graphics card; compare only with pictures approved on the same kind of machine.
const http = require('http'), fs = require('fs'), path = require('path'), root = path.join(__dirname, '..'), web = root + '/web', { chromium } = require('playwright');
const args = process.argv.slice(2), approve = args.includes('--approve'), only = args.filter(x => /^\d+$/.test(x)).map(Number), GOOD = __dirname + '/approved', W = 320, H = 320, LIMIT = 3.2, WORKERS = +(process.env.WORKERS || 3);
const all = [], add = (s, ...t) => { for (const x of t) all.push([s, x]); };
for (let i = 0; i < 14; i++) add(860, i + 0.5);
for (let i = 0; i < 5; i++) add(863, i + 0.5);
for (const s of [865, 867]) for (let i = 0; i < 12; i++) add(s, i + 0.3);
for (const s of [868, 869]) for (const i of [3, 5, 6, 11]) add(s, i + 0.5);
for (const s of [871, 872, 873, 874, 875, 876, 877]) add(s, 0.7, 1.7, 3.3);
add(592, 2.5); add(1120, 0.5, 1.7, 3.6); add(1121, 1.2, 1.8);
add(878, 0.6, 1.7); add(879, 0.3, 1.2, 2.5); add(884, 1); add(885, 1); add(886, 1);
// Animals and their coats, close and from afar; a rider, a rope, fire, lava and a swarm; and the same out of a film's own lines.
add(2010, 0.6); add(2011, 1.9); add(2012, 1.0); add(2021, 0.8); add(2031, 0.6, 1.9); add(2042, 0.5); add(2045, 0.5); add(2046, 0.5); add(2048, 0.9); add(2051, 0.5); add(2052, 0.5);
add(2060, 1.0, 6.6); add(2061, 3.0); add(2063, 3.0); add(2067, 3.0); add(2068, 1.5); add(2069, 6.6); add(2070, 0.5); add(2071, 1.5);
add(1130, 0.8, 3.4); add(1131, 0.8, 2.2); add(1132, 1.5); add(1133, 1.1); add(1134, 0.5, 2.6);
// Faces with their hair, close by: a hairline, a beard and brows are easily spoilt.
for (const w of [2, 3, 4, 5, 6, 9, 11, 13]) add(910 + w, 0.4);
add(927, 0.4);
const list = all.filter(([s]) => !only.length || only.includes(s)), name = ([s, t]) => `${s}_${t}.jpg`, type = { '.js': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm' };
fs.mkdirSync(GOOD, { recursive: true }); const now = root + '/out/bench'; fs.rmSync(now, { recursive: true, force: true }); fs.mkdirSync(now, { recursive: true });
const s = http.createServer((q, r) => { const f = path.join(web, q.url.slice(1).split('?')[0] || 'lab.html'); if (!f.startsWith(web) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': type[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0, async () => {
  const mac = process.platform === 'darwin', gl = process.env.GPU ? (mac ? ['--use-gl=angle', '--use-angle=metal'] : ['--use-gl=angle', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--enable-gpu']) : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
  const bad = []; let next = 0, seen = 0;
  const work = async () => {
    const b = await chromium.launch({ args: [...gl, '--ignore-gpu-blocklist'] }), p = await b.newPage(); p.on('pageerror', e => { console.log(e.message); process.exitCode = 1; }); p.on('console', m => { if (/two different things|refused a call/.test(m.text())) { console.log(m.text()); process.exitCode = 1; } });
    await p.goto(`http://localhost:${s.address().port}/lab.html`); await p.evaluate(() => window.boot); await p.evaluate(([w, h]) => film.resize(w, h), [W, H]);
    while (next < list.length) {
      const [g, t] = list[next++], n = name([g, t]), good = `${GOOD}/${n}`;
      const url = await p.evaluate(([g, t]) => { film.frame(g, t, 2); const bad = film.gl.getError(); if (bad) console.error(`shot ${g} at ${t}: the graphics card refused a call (${bad})`); return film.gl.canvas.toDataURL('image/jpeg', .92); }, [g, t]).catch(e => { console.log(`shot ${g} at ${t} fails, after others in the same page`); throw e; }); fs.writeFileSync(`${now}/${n}`, Buffer.from(url.split(',')[1], 'base64'));
      if (approve) { fs.copyFileSync(`${now}/${n}`, good); continue; }
      if (!fs.existsSync(good)) { bad.push([n, 'no approved picture']); continue; }
      seen++;
      // The worst of sixty-four fields, so that a hand counts as much as a wall.
      const off = await p.evaluate(async ([a, b]) => { const px = async u => { const m = new Image(); m.src = u; await m.decode(); const c = document.createElement('canvas'); c.width = m.width; c.height = m.height; const x = c.getContext('2d'); x.drawImage(m, 0, 0); return x.getImageData(0, 0, m.width, m.height); };
        const A = await px(a), B = await px(b), w = A.width, h = A.height, f = new Float64Array(64); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let k = 0; k < 3; k++) f[(y * 8 / h | 0) * 8 + (x * 8 / w | 0)] += Math.abs(A.data[(y * w + x) * 4 + k] - B.data[(y * w + x) * 4 + k]); return Math.max(...f) / (w * h / 64 * 3); }, [url, 'data:image/jpeg;base64,' + fs.readFileSync(good).toString('base64')]);
      if (off > LIMIT) bad.push([n, off.toFixed(1)]);
    }
    await b.close();
  };
  await Promise.all(Array.from({ length: Math.min(WORKERS, list.length) }, work));
  bad.sort((a, b) => b[1] - a[1]); for (const [n, v] of bad) console.log(n.padEnd(14), v);
  if (approve) console.log(`${list.length} pictures approved`); else console.log(bad.length ? `${bad.length} of ${list.length} pictures changed` : `${seen} pictures as they were`);
  const two = bad.filter(x => fs.existsSync(`${GOOD}/${x[0]}`)).slice(0, 24);
  if (two.length) { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: Math.min(two.length, 8) * W, height: 100 } }), pic = f => `<img width=${W} height=${H} src="data:image/jpeg;base64,${fs.readFileSync(f).toString('base64')}">`; await p.setContent(`<body style="margin:0;display:flex;flex-wrap:wrap;font:14px sans-serif">${two.map(([n]) => `<div style="width:${W}px">${n}<br>${pic(`${GOOD}/${n}`)}${pic(`${now}/${n}`)}</div>`).join('')}`); await p.screenshot({ path: root + '/out/bench.jpg', fullPage: true, type: 'jpeg', quality: 88 }); await b.close(); console.log('see out/bench.jpg'); }
  if (bad.length && !approve) process.exitCode = 1; s.close();
});
