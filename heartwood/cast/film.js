// node cast/film.js : reads the films written in films/*.txt and packs them into web/films.bin, where src/reel.blood finds them. Run it after changing a film; the program itself need not be built again.
// How a film is written is told at the head of films/README.md. Every row becomes sixteen numbers: kind, whose, when, and thirteen of its own.
const fs = require('fs'), path = require('path'), dir = __dirname + '/../films/', MAGIC = 777001;
const K = { cam: 1, who: 2, at: 3, go: 4, look: 5, feel: 6, says: 7, does: 8, hand: 9, hold: 10, thing: 11, place: 12, ball: 13, car: 14, drive: 15, lamp: 16, part: 17, crowd: 18, key: 19, fall: 20, text: 21, air: 22, post: 23, rolls: 24, leans: 25, spill: 26, beast: 32, pace: 33, mood: 34, fire: 35, swarm: 36, swing: 37, lava: 38, toy: 39, weighs: 40, doll: 41, sparks: 27, steam: 28, pour: 29, types: 30, breaks: 31 };
const words = {
  face: { driver: 2, captain: 3, rookie: 4, doctor: 5, father: 6, son: 7, customer: 8, seller: 9, rival: 10, master: 11, officer: 12, explorer: 13, player: 14, playerher: 15, baby: 16 },
  hat: { bare: 0, wrap: 1, helmet: 2, cap: 3, peaked: 4, combed: 6, loose: 7 },
  arms: { free: 0, push: 1, carry: 2, give: 3, point: 4, talk: 5, table: 6, hips: 7, fists: 8, wave: 9, spread: 10, grab: 11, shove: 12, clasp: 14 },
  does: { stand: 0, walk: 1, run: 2, sit: 3, drive: 4, lift: 5, jump: 6, crouch: 8, guard: 9, kneel: 10, bow: 13, leap: 15, gone: 99 },
  set: { street: 0, pitch: 1, door: 2, room: 3, cafe: 4, van: 5, blank: 6, lava: 7, home: 8 },
  hour: { gold: 0, dusk: 1, evening: 2, rain: 3, dark: 4, wet: 5, dawn: 6 },
  body: { head: 40, chest: 41, knees: 42, floor: 43, back: 44, shoulder: 45, shins: 46, edge: 47, hips: 48, brim: 49 },
  prop: { rail: 0, pole: 1, mug: 2, 'mug-ear': 3, bottle: 4, fruit: 5, ball: 6, crate: 7, typing: 8, ear: 9, phone: 10, bag: 11, note: 12, wheel: 13, dish: 14, horn: 15, pick: 16, roll: 17, knob: 18, 'knob-small': 19, box: 20 },
  mesh: { mango: 0, bananas: 2, tomato: 3, orange: 4, avocado: 5, pine: 6, melon: 7, crate: 8, basket: 9, sack: 10, table: 11, pole: 12, cloth: 13, stool: 29, limb: 31, bird: 38, football: 52, umbrella: 63, scooter: 60,
    funnel: 100, notice: 101, mug: 102, phone: 103, torch: 104, oldball: 105, namedball: 125, flatball: 106, coat: 107, box: 108, goodcrate: 109, ctable: 110, flower: 111, roll: 112, door: 113, cupboard: 114, chair: 115, typewriter: 116, stall: 120, goal: 121, cart: 122, fruit: 123, stairs: 124 },
  car: { saloon: 0, hatch: 1, estate: 2, van: 3, bus: 4 }, sits: { up: 0, slack: 1, back: 2, on: 3, astride: 4 }, which: { spill: 0, trip: 1, crash: 2, match: 3, keeper: 4, skid: 5 }, how: { roll: 0, fly: 1, still: 2, match: 3 }, beast: { leopard: 0, strider: 1 }, face_: {},
};
const N = Object.assign({}, ...Object.values(words)); // any of these words is its number
// A word that means one thing for an arm and another for a table is only taken where it is clear which is meant; anywhere else it is refused.
const twice = new Set(Object.keys(N).filter(k => new Set(Object.values(words).filter(o => k in o).map(o => o[k])).size > 1));
// Where things are, in their holder's own space, while they are held the usual way: x y z, yaw pitch roll.
const poses = { typing: [0, 1.20, .30, 0, .55, 0], ear: [-.094, 1.500, .066, -1.346, -.212, .349], reading: [-.10, 1.22, .29, 0, .55, 0], sip: [-.007, 1.486, .177, 3.3, -.28, -.58], cradle: [0, 1.12, .34, 0, 0, 0], carried: [0, .98, .33, 0, 0, 0] };
// Things made by the prop maker, by the name of their file in props/: the same sum as `name_number` in propcast/src/propcast.blood.
const made = n => { if (!fs.existsSync(`${__dirname}/../props/${n}.txt`)) return; let h = 7; for (const c of Buffer.from(n)) h = (h * 131 + c) % 4194301; return h + 1000; };
const ink = s => s === undefined ? 0 : parseInt(s, 16);
const T = 16, films = [];
function num(x, names, line) { if (x in names) return names[x]; if (twice.has(x)) throw new Error(`${line}: "${x}" means more than one thing here`); if (x in N) return N[x]; const v = Number(x); if (!Number.isFinite(v)) throw new Error(`${line}: what is "${x}"?`); return v; }
function read(file) {
  const names = {}, casts = {}, macros = {}; let shots = [], now = null, n = 0, id = 0, recording = null;
  const lines = fs.readFileSync(file, 'utf8').split('\n');
  const one = (raw, where) => {
    const s = raw.replace(/#.*/, '').trim(); if (!s) return; const [head, ...rest] = s.split(/\s+/), opt = {}, a = [];
    for (const r of rest) { const m = /^([a-z_0-9]+)=(.+)$/.exec(r); if (m) opt[m[1]] = m[2]; else a.push(...r.split(',')); }
    const v = (k, d = 0) => k in opt ? words[k] && opt[k] in words[k] ? words[k][opt[k]] : num(opt[k], names, where) : d, A = (i, d = 0) => i < a.length ? num(a[i], names, where) : d;
    if (head === 'cast') { casts[a[0]] = opt; return; }                       // cast NAME face= body= dye= hat= tall=
    if (head === 'let') { names[a[0]] = num(a[1], names, where); return; }
    if (head === 'shot') { now = { n: A(0), long: A(1), from: v('from'), set: A(2), hour: A(3), rows: [], opt: ['wet', 'rain', 'lit', 'wide', 'seed', 'exposure', 'slow', 'litgo', 'shake', 'open', 'fade', 'title', 'layer'].map((k, i) => v(k, [-1, -1, 99999, 0, 0, 1, 1, 0, .35, .004, 0, 0, 0][i])) }; shots.push(now); return; }
    if (head === 'cut') { now = null; shots.push({ n: A(0), long: A(1), from: v('from'), rows: [], other: true }); return; }   // cut N seconds from=: here a shot comes in, of this film or of another
    if (head === 'use') { const m = macros[a[0]]; if (!m) throw new Error(`${where}: no ${a[0]}`); const b = a.slice(1); for (const [l, w] of m) one(l.replace(/\$(\d)/g, (_, i) => b[i - 1] ?? '0').replace(/\$([a-z]+)/g, (_, i) => opt[i] ?? '0'), where + ' < ' + w); return; }
    if (!(head in K) && head !== 'claps' && head !== 'rests') throw new Error(`${where}: "${head}" is nothing`); if (!now) throw new Error(where + ': before the first shot');
    const row = (kind, who, t, ...x) => { while (x.length < 13) x.push(0); if (x.length > 13) throw new Error(where + ': too much'); now.rows.push([K[kind], who, t, ...x]); };
    switch (head) {
      case 'cam': return row('cam', 0, A(0), A(1), A(2), A(3), A(4), A(5), A(6), A(7, 40), v('focus'), v('lens', -1), v('roll'), v('on'), v('turn'), v('line')); // aim relative to somebody: on=
      case 'who': { const c = { ...casts[a[0]], ...opt }, w = (k, d = 0) => k in c ? c[k] in (words[k === 'body' ? 'face' : k] || {}) ? words[k === 'body' ? 'face' : k][c[k]] : num(c[k], names, where) : d;   // face=rival is a face, even if somebody is called rival
        return row('who', A(0), 0, A(1), A(2), A(3), w('face', 6), w('body'), w('dye'), w('hat'), w('tall', 1.7), v('y'), v('ease', 1), Math.floor(w('detail')) + Math.min(Math.max(w('build'), 0), 1.9) / 2, v('seed', A(0)), v('stage')); }
      case 'at': return row('at', A(0), A(1), A(2), A(3), A(4), v('y'), v('walks'), 0, 0, 0, 0, 0, 0, 0, v('line'));
      case 'go': return row('go', A(0), now.rows.length, A(1), A(2), v('fast', 1.3), v('wait'), v('face', 99), v('from'), v('near', .24), v('before', 0));
      case 'look': return row('look', A(0), A(1), a.length > 3 ? 0 : a[2] === '0' || a[2] === 'ball' ? -1 : a[2] === 'lens' ? -2 : A(2), a.length > 3 ? A(2) : 0, A(3), A(4), v('eyes'), v('high', .93));
      case 'feel': return row('feel', A(0), A(1), v('smile'), v('laugh'), v('brows'), v('shut'), v('nod'), v('tip'), v('fear'), v('grief'), v('will'), v('relief'), v('strain'), v('dread'), v('open'));
      case 'says': return row('says', A(0), A(1), A(2), v('talk', .5), v('tells', -1));
      case 'does': return row('does', A(0), A(1), A(2), v('amount'), v('arms'), v('arms_in', 1), v('lean'), v('hip', .53), v('front', 9), v('side'), v('twist'), v('sits'), v('deep'));   // deep= how thick the seat is; a crate goes down to the ground
      case 'hand': return row('hand', A(0) * 2 + (a[1] === 'right' ? 1 : 0), A(2), A(3), A(4), A(5), v('on', 1), v('curl', .35), v('point', .1), v('ax'), v('ay'), v('az', 1), v('px', 9), v('py'), v('pz'), v('of'));   // of=THING: in that thing's space, and along with it
      // claps WHO from to pace= tall= : both hands, never quite as fast or as wide twice
      case 'claps': { const who = A(0), end = A(2), pace = v('pace', .36), k = v('tall', 1); let t = A(1), n = 0; const rnd = i => { const x = Math.sin((who * 7.1 + i) * 12.9898) * 43758.5453; return x - Math.floor(x); };
        const both = (t, wide) => { for (const g of [1, -1]) row('hand', who * 2 + (g < 0 ? 1 : 0), t, g * wide * k, (1.31 + .02 * rnd(n + 40)) * k, (.40 - .10 * wide) * k, 1, .14, .1, -g * .42, .64, .64, g * .10, .70, -.70); };
        while (t < end) { both(t, .115 + .05 * rnd(n)); both(t + pace * .42, .024); both(t + pace * .52, .024); t += pace * (.92 + .2 * rnd(n + 20)); n++; } return; }
      case 'types': return row('types', A(0), A(2), A(1), A(3, 999), v('speed', 1), v('text'));   // types WHO TYPEWRITER from to text= speed=: ten fingers, from the words (TYPE_WORDS in reel.blood)
      case 'hold': return row('hold', A(0), A(3), A(1), words.prop[a[2]] ?? made(a[2]) ?? A(2), A(4, 999), v('hands', 3), v('flat'), v('ease', .7));   // hold WHO THING PROP from to
      case 'rests': return row('hold', A(0), A(2), v('on', A(0)), words.body[a[1]], A(3, 999), v('hands', 3), 0, v('ease', .7));   // rests WHO PLACE from to on=OTHER : a hand on a body
      case 'thing': { if (!(a[0] in names)) names[a[0]] = ++id; return row('thing', names[a[0]], 0, words.mesh[a[1]] ?? made(a[1].replace(/^made:/, '')) ?? A(1), v('size', 1), opt.ink ? ink(opt.ink) : v('a'), v('b'), v('c'), v('in', 0), v('sx', 1), v('sy', 1), v('sz', 1)); }
      case 'place': if (poses[a[2]]) { const q = poses[a[2]], k = v('tall', 1); return row('place', A(0), A(1), q[0] * k, q[1] * k, q[2] * k, q[3], q[4], q[5], v('own')); }  // place PHONE t ear own=WHO: where such a thing is held; tall= for a child
        return row('place', A(0), A(1), A(2), A(3), A(4), v('yaw'), v('pitch'), v('roll'), v('own'), v('spin'), 0, 0, 0, 0, v('line'));  // own=WHO: in that person's own space
      case 'ball': return row('ball', v('id', 0), A(0), A(1), A(2), A(3), words.how[a[4]] ?? A(4), v('spin', 1), v('own'), v('flat'), v('late'));
      case 'car': { if (!(a[0] in names)) names[a[0]] = ++id; return row('car', names[a[0]], 0, words.car[a[1]] ?? A(1), v('ink', 3), v('head', 1), v('tail', 1), v('r', -1), v('g'), v('b'), v('side', 1), v('blink'), v('door'), v('who')); }
      case 'drive': return row('drive', A(0), A(1), A(2), A(3), v('yaw', 0), v('steer'), v('pitch'), v('roll'), v('y'), v('head', 1), v('line'));
      case 'lamp': return row('lamp', v('from'), A(0), A(1), A(2), A(3), v('r', 1), v('g', .7), v('b', .42), v('reach', 20), v('size', .1), v('dx'), v('dy', -1), v('dz'), v('cone', -2), v('on'));   // lamp ON-UNTIL x y z
      case 'key': return row('key', v('from'), v('until', 999), A(0), A(1), A(2), v('r', 1), v('g', .8), v('b', .6), v('much', 200), v('reach', 60), A(3), A(4), A(5), v('cone', .2)); // a lamp that throws shadows: from, to
      case 'part': return row('part', A(0), v('from'), A(1), A(2), v('x'), v('z'), v('yaw'), v('speed', 1), v('late'), v('until', 999), v('flip'));
      case 'crowd': return row('crowd', v('seed', 1), 0, A(0), A(1), A(2), A(3), A(4), A(5), v('does'), v('rain'), v('cheer', 999), v('look'), v('kids'), v('still'));
      case 'fall': { const w = words.which[a[5]] ?? A(5, 4); return row('fall', A(0), A(1), A(2), A(3), A(4), w, v('first', w === 1 ? 72 : 3)); }
      // rolls CAR t x z KIND yaw= which=skid body= dents= from= : at t the car is where the worked-out run has it after `from` seconds
      case 'rolls': { if (!(a[0] in names)) names[a[0]] = ++id; return row('rolls', names[a[0]], A(1), A(2), A(3), v('yaw'), words.which[opt.which] ?? 5, v('body', 1), v('dents', 4), v('from'), words.car[a[4]] ?? A(4), v('ink', 3), v('head', 1), v('tail', 1), v('who')); }
      case 'leans': return row('leans', 0, A(0), A(1), A(2), v('yaw'), words.which[opt.which] ?? 5, v('body', 3), v('out', 999), v('from'));   // a street lamp somebody has driven into
      case 'spill': return row('spill', 0, A(0), A(1), A(2), v('yaw'), v('from', -99));      // the crate somebody trips over at t; from= not there before
      case 'sparks': return row('sparks', 0, A(0), A(1), A(2), A(3), A(4), A(5), A(6), v('many', 70));
      case 'breaks': return row('breaks', 0, A(0), A(2), A(3), A(4), v('yaw'), v('from'), ({ lamp: 0, globe: 1, plate: 2 })[a[1]]);      // glass or china, cut into pieces and thrown; from= seconds that have gone already
      case 'pour': return row('pour', 0, A(0), A(1), A(2), v('yaw'), v('from'));             // a cupboard full of balls, out of a door at x z
      // An animal: where it is and which way it looks at the first of its paces; size= times a cub's; rider= who sits on it.
      case 'beast': return row('beast', A(0), 0, words.beast[a[1]] ?? A(1), A(2), A(3), v('yaw'), v('size'), v('seed'), v('rider'), v('saddle'), v('wet', -1), v('mud'));
      case 'pace': return row('pace', A(0), A(1), A(2));                                    // metres a second at t; its strides follow from that
      case 'mood': return row('mood', A(0), A(1), v('glad'), v('afraid'), v('cross'), v('sad'), v('asleep'), v('yawn'), v('doubt'), v('turn'), v('up'), v('tilt'), v('puff'), v('jaw'));
      case 'fire': return row('fire', 0, A(0), A(1), A(2), A(3), v('wide', .45), v('high', 1.6), v('smoke', 6), v('dark', .7), v('until', 999));   // fire t x,y,z
      case 'swarm': return row('swarm', 0, A(0), A(1), A(2), v('yaw'), v('wide', 1), v('deep', 5), v('many', 200), v('long', .25), v('fast', .5), v('seed'));   // swarm t x z: the front is there at t
      case 'swing': return row('swing', A(0), A(1), A(2), A(3), A(4), v('long', 6), v('yaw'), v('from', -.75));   // swing WHO t x,y,z: lets go at t, on a rope tied at x,y,z
      case 'lava': return row('lava', 0, 0, A(0), v('wide', 3.2), v('fast', .5), v('open', .5), v('bank', .55), v('swing', 1.2), v('shelf', 3));   // lava x: a river of it along z, in the set lava
      case 'toy': return row('toy', A(0), A(1), v('gas'), v('steer'), v('by'));   // toy CAR t gas= steer= by=REMOTE: how far its sticks are pushed, -1 to 1, + ahead and to its left; where it goes follows from that
      case 'weighs': { const n = v('in'), k = now.rows.filter(r => r[0] === K.weighs && r[2] === n).length; return row('weighs', A(0), n, A(1), 2 + k, v('round')); }   // weighs THING kilograms in=HEAP round=1: the toy can run into it; after a change node cast/falls.js
      case 'doll': return row('doll', A(0), 0, A(1), A(2), A(3), v('yaw'));   // doll WHO x y z yaw= : the ready-made toddler, sitting; it knows look, feel and hold
      case 'steam': return row('steam', 0, A(0), A(1), A(2), A(3), v('much', 1));
      case 'text': return row('text', 0, A(0), A(1));
      case 'air': return row('air', 0, A(0), v('dark'), v('haze'), v('flash'));
      case 'post': return row('post', 0, A(0), A(1), A(2), A(3));
    }
  };
  // Things and cars may be spoken of before the line that brings them; people come first.
  for (const l of lines) { const m = /^\s*(?:cast)\s+(\S+)/.exec(l); if (m) names[m[1]] = ++id; }
  for (const l of lines) { const m = /^\s*(?:thing|car|rolls|beast)\s+([a-z_]\w*)/.exec(l); if (m && !(m[1] in names)) names[m[1]] = ++id; }
  lines.forEach((l, i) => {
    const m = /^\s*do\s+(\S+)/.exec(l); if (m) { recording = macros[m[1]] = []; return; }
    if (/^\s*done\b/.test(l)) { recording = null; return; }
    if (recording) recording.push([l, i + 1]); else one(l, `${path.basename(file)}:${i + 1}`);
  });
  return shots;
}
// A ball that flies from one row to the next for longer than any kick lasts would leave the picture through the sky.
function tooLong(s) {
  const balls = s.rows.filter(r => r[0] === K.ball);
  balls.forEach((r, i) => { const n = balls[i + 1]; if (n && n[1] === r[1] && r[6] === 1 && !r[8] && n[2] - r[2] > 3.7) console.log(`shot ${s.n}: the ball flies for ${(n[2] - r[2]).toFixed(1)} s from ${r[2]}; should that be "roll"?`); });
}
const byFile = [];
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.txt')).sort()) { const list = read(dir + f); byFile.push([f.slice(0, -4), list]); films.push(...list.filter(s => !s.other)); }
films.sort((a, b) => a.n - b.n); const H = 20, head = [films.length], body = []; let at = 1 + films.length * H;
for (const s of films) { s.rows.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]); tooLong(s); head.push(s.n, at + body.length, s.rows.length, s.from + s.long, s.set, s.hour, ...s.opt, 0); for (const r of s.rows) body.push(...r); }
const out = Float32Array.from([...head, ...body]), all = new Float32Array(out.length + 2); all.set(out); all[out.length] = out.length; all[out.length + 1] = MAGIC;
fs.writeFileSync(__dirname + '/../web/films.bin', Buffer.from(all.buffer)); console.log(`${films.length} shots, ${films.reduce((a, s) => a + s.long, 0)} s, ${(all.byteLength / 1e3).toFixed(1)} kB`);
// A cut to a film's shot that no film has would come out black, or end before its time.
{ const made = new Map(byFile.flatMap(f => f[1]).filter(s => !s.other).map(s => [s.n, s])); for (const [name, list] of byFile) for (const s of list) if (s.other && s.n >= 1000) { const m = made.get(s.n); if (!m) throw Error(`${name}: cut ${s.n}: there is no such shot`); if ((s.from || 0) + s.long > Math.max((m.from || 0) + m.long, ...m.rows.filter(r => r[0] === K.cam).map(r => r[2])) + .001) throw Error(`${name}: cut ${s.n} goes on past the end of that shot (its last camera row)`); } }
// The cuts, for the drawing: one for every film, by the name of its file, its shots in order.
const cuts = byFile.map(([name, list]) => `${name}: [${list.map(s => `[${s.n}, ${s.long}${s.from ? ', ' + s.from : ''}]`).join(', ')}],`).join('\n'), ed = __dirname + '/../web/edit.js', now = fs.readFileSync(ed, 'utf8'), then = now.replace(/(\/\/ films begin\n)[\s\S]*?(\/\/ films end)/, (_, a, b) => `${a}${cuts}\n${b}`);
if (then !== now) fs.writeFileSync(ed, then);
module.exports = films;

