// node cast/keep.js FILE : puts what was played in web/play.html (K) into web/leaps.bin, in place of that scene, so that its shots film it. `node cast/play.js` brings the scene's own run back.
const fs = require('fs'), d = __dirname + '/../web/leaps.bin', num = f => { const b = fs.readFileSync(f); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + (b.length & ~3))); }, p = num(process.argv[2]), [shot, many, rows, rate] = p, R = 101;
if (p.length !== 4 + many * rows * R || p.some(x => !Number.isFinite(x))) throw new Error('that is not a kept play');
const a = num(d), E = a[3], all = []; for (let i = 0; i < a[E]; i++) { const [s, w, t, r, n, o] = a.subarray(E + 1 + i * 6, E + 7 + i * 6); all.push(s === shot ? [s, w, t, rate, rows, p.subarray(4 + w * rows * R, 4 + (w + 1) * rows * R)] : [s, w, t, r, n, a.subarray(E + o, E + o + n * R)]); }
if (all.filter(x => x[0] === shot).length !== many) throw new Error('that play has other people in it than the scene: run `node cast/play.js`, play again');
const head = [all.length]; let at = 1 + 6 * all.length; for (const [s, w, t, r, n, v] of all) { head.push(s, w, t, r, n, at); at += v.length; }
const o = new Float32Array(E + at); o.set(a.subarray(0, E)); o.set(head, E); let k = E + head.length; for (const x of all) { o.set(x[5], k); k += x[5].length; }
const secs = Math.floor((rows - 1) / rate * 24) / 24, was = __dirname + '/../frames-played';
fs.writeFileSync(d, Buffer.from(o.buffer)); const cut = __dirname + '/../web/edit.js'; fs.writeFileSync(cut, fs.readFileSync(cut, 'utf8').replace(/^const played = [\d.]+/m, 'const played = ' + secs));
fs.rmSync(was, { recursive: true, force: true }); // the pictures of the play before
console.log(`${secs.toFixed(1)} s are ready to be filmed, as you saw them: ONLY=played GPU=1 ./make.sh clips 2   (out/played.mp4)`);
