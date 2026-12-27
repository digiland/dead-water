// What the program reads from web/. The recordings travel with the written films (web/films.bin) behind them.
const fs = require('fs'), d = __dirname + '/../web/';
// Between the two lie the things made by the prop maker (web/props.bin, from props/*.txt), and before those the ready-made toddler (web/doll.bin, from dollcast/).
const more = n => fs.existsSync(d + n) ? fs.readFileSync(d + n) : Buffer.alloc(0);
module.exports = n => { const b = fs.readFileSync(d + n); return n === 'leaps.bin' ? Buffer.concat([b, more('doll.bin'), more('props.bin'), more('films.bin')]) : b; };
