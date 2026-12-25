// What the program reads from web/. The recordings travel with the written films (web/films.bin) behind them.
const fs = require('fs'), d = __dirname + '/../web/';
module.exports = n => { const b = fs.readFileSync(d + n); return n === 'leaps.bin' && fs.existsSync(d + 'films.bin') ? Buffer.concat([b, fs.readFileSync(d + 'films.bin')]) : b; };
