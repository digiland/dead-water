// node check/order.js [SHOT:SECOND …] : a picture must not depend on what was drawn before it.
// Draws one shot of every world, all in one page, forwards and then backwards, and compares the two.
const http = require('http'), fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const web = path.resolve(process.env.WEB || __dirname + '/../web'), type = { '.js': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm' };
const list = (process.argv.length > 2 ? process.argv.slice(2) : ['0:1', '31:1', '11:2', '341:1.2', '308:2', '410:2', '505:.9', '606:.9', '612:1', '700:2', '595:2', '1086:3', '1064:1.75', '865:.3', '1134:.5', '1132:1.5', '2048:.9', '2021:.8', '2060:2']).map(s => s.split(':').map(Number));
const s = http.createServer((q, r) => { const f = path.join(web, q.url.slice(1).split('?')[0] || 'lab.html'); if (!f.startsWith(web) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': type[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0, async () => {
  const mac = process.platform === 'darwin', gl = process.env.GPU ? (mac ? ['--use-gl=angle', '--use-angle=metal'] : ['--use-gl=angle', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--enable-gpu']) : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
  // Two pages at once: the one goes forwards, the other backwards; so nobody has the same shots before it twice.
  const run = async order => {
    const b = await chromium.launch({ args: [...gl, '--ignore-gpu-blocklist'] }), p = await b.newPage(), out = {}; p.on('pageerror', e => { console.log(e.message); process.exitCode = 1; }); p.on('console', m => { if (/two different things|refused a call/.test(m.text())) { console.log(m.text()); process.exitCode = 1; } });
    await p.goto(`http://localhost:${s.address().port}/lab.html`); await p.evaluate(() => window.boot); await p.evaluate(() => film.resize(320, 134));
    for (const g of order) out[g] = await p.evaluate(g => { film.frame(...g, 1); const bad = film.gl.getError(); if (bad) console.error(`shot ${g}: the graphics card refused a call (${bad})`); const c = document.createElement('canvas'); c.width = 320; c.height = 134; const x = c.getContext('2d'); x.drawImage(film.gl.canvas, 0, 0); return [...x.getImageData(0, 0, 320, 134).data]; }, g);
    await b.close(); return out;
  };
  const [a, b] = await Promise.all([run(list), run([...list].reverse())]); let bad = 0;
  for (const g of list) { const A = a[g], B = b[g]; let many = 0; for (let i = 0; i < A.length; i += 4) if (Math.max(Math.abs(A[i] - B[i]), Math.abs(A[i + 1] - B[i + 1]), Math.abs(A[i + 2] - B[i + 2])) > 6) many++; if (many > 40) { bad++; console.log(`shot ${g[0]} at ${g[1]} s: ${many} dots differ, depending on what was drawn before`); } }
  s.close(); console.log(bad ? `${bad} of ${list.length} shots depend on what came before` : `${list.length} shots, the same whatever came before`); if (bad) process.exitCode = 1;
});
