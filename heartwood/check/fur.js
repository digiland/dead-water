// node check/fur.js : a coat must look the same from near and from afar. Hairs finer than a dot are drawn wider and fewer, and if that sum is wrong an animal grows darker, balder or
// puffier as it walks away. The same pictures are drawn large, half as large and a quarter as large, which is what twice and four times the distance is, and compared field by field.
const http = require('http'), fs = require('fs'), path = require('path'), web = path.join(__dirname, '../web'), { chromium } = require('playwright');
// What follows the time are fields that are no coat but eyes, whose glint does change with size: row and column.
const SHOTS = [[2010, .6], [2011, .4, [45]], [2021, .8, [34, 35]], [913, .4], [914, .4], [921, .4]], SIZE = 640, MOST = 9, type = { '.js': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm' };
const s = http.createServer((q, r) => { const f = path.join(web, q.url.slice(1).split('?')[0] || 'lab.html'); if (!f.startsWith(web) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': type[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0, async () => {
  const mac = process.platform === 'darwin', gl = process.env.GPU ? (mac ? ['--use-gl=angle', '--use-angle=metal'] : ['--use-gl=angle', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--enable-gpu']) : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
  let bad = 0; await Promise.all([0, 1].map(async half => { const mine = SHOTS.filter((_, i) => i % 2 === half);
  const b = await chromium.launch({ args: [...gl, '--ignore-gpu-blocklist'] }), p = await b.newPage(); p.on('pageerror', e => { console.log(e.message); bad++; });
  await p.goto(`http://localhost:${s.address().port}/lab.html`); await p.evaluate(() => window.boot);
  for (const [shot, t, eyes = []] of mine) {
    const f = []; // the average of each of ten by ten fields, for every size
    for (const k of [1, 2, 4]) f.push(await p.evaluate(async ([g, t, n]) => { film.resize(n, n); film.frame(g, t, 6); const m = new Image(); m.src = film.gl.canvas.toDataURL('image/png'); await m.decode(); const c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'); x.drawImage(m, 0, 0); const d = x.getImageData(0, 0, n, n).data, o = new Array(100).fill(0), q = n / 10;
      for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = (j * n + i) * 4; o[(j / q | 0) * 10 + (i / q | 0)] += (d[a] + d[a + 1] + d[a + 2]) / 3 / (q * q); } return o; }, [shot, t, SIZE / k]));
    for (const i of [1, 2]) { let worst = 0, at = 0, sum = 0; for (let k = 0; k < 100; k++) { if (eyes.includes(k)) continue; const d = f[i][k] - f[0][k]; sum += d / 100; if (Math.abs(d) > Math.abs(worst)) { worst = d; at = k; } }
      const no = Math.abs(worst) > MOST || Math.abs(sum) > MOST / 4; if (no) bad++; console.log(`${shot} at ${t}, ${i * 2} times as far: ${worst > 0 ? '+' : ''}${worst.toFixed(1)} of 255 at worst (row ${at / 10 | 0}, column ${at % 10}), ${sum.toFixed(1)} over all${no ? '   <- not the same coat' : ''}`); }
  }
  await b.close(); }));
  s.close(); console.log(bad ? `${bad} times a coat changes with the distance` : 'coats are the same at every distance'); process.exitCode = bad ? 1 : 0;
});
