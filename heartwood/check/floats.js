// node check/floats.js : reads the written films and lists every thing that goes along with somebody (place … own=WHO) while no hand has hold of it (hold WHO THING …). Draws nothing.
// A remark lets one be: `# sat on WHAT`, `# stands before WHO` for what is on the floor, `# stands on DESK` for what is on a table, whose top must then really be there.
const fs = require('fs'), dir = __dirname + '/../films/'; TOPS = { table: .74, ctable: .75 }; let n = 0, made = {}, at = {};
for (const file of fs.readdirSync(dir).filter(f => f.endsWith('.txt'))) {
  let shot = '', own = {}, held = new Set(), parts = {}, part = '';
  const uses = [], tell = () => { for (const u of uses) { const p = parts[u]; if (p) { Object.assign(own, p.own); p.held.forEach(x => held.add(x)); } } for (const [k, who] of Object.entries(own)) if (!held.has(k)) { n++; console.log(`${file} ${shot}: ${k} goes with ${who}, and nobody holds it`); } own = {}; held = new Set(); uses.length = 0; };
  for (const l of fs.readFileSync(dir + file, 'utf8').split('\n')) {
    const a = l.trim().split(/\s+/), to = part ? parts[part] : { own, held };
    if (a[0] === 'thing') { const o = (k, d) => +((l.match(new RegExp('\\b' + k + '=(\\S+)')) || [])[1] ?? d); made[a[1]] = (TOPS[a[2]] || 0) * o('size', 1) * o('sy', 1); }
    if (a[0] === 'place') { const h = +(a[3] || '').split(',')[1], on = (l.match(/# stands on (\S+)/) || [])[1]; at[a[1]] = h; const gap = on ? h - at[on] - made[on] : /# stands/.test(l) ? h : 0; if (!(gap > -.08 && gap < .02)) { n++; console.log(`${file} ${shot}: ${a[1]} is ${(gap * 100).toFixed(0)} cm off what it stands on`); } }
    if (a[0] === 'shot') { tell(); shot = a[1]; } else if (a[0] === 'do') parts[part = a[1]] = { own: {}, held: new Set() }; else if (a[0] === 'done') part = '';
    else if (a[0] === 'use') uses.push(a[1]);
    else if (a[0] === 'place') { const m = l.match(/own=(\S+)/); if (m && m[1] !== 'nobody' && !/# (sat on|stands)/.test(l)) (part ? parts[part].own : own)[a[1]] = m[1]; }
    else if (a[0] === 'hold') (part ? parts[part].held : held).add(a[2]);
  }
  tell();
}
console.log(n ? n + ' things float' : 'nothing floats'); process.exitCode = n ? 1 : 0;
