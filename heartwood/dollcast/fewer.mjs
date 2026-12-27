// Second step: node fewer.mjs FACES, in the folder unpack.py has filled (see there).
import {MeshoptSimplifier as S} from './node_modules/meshoptimizer/meshopt_simplifier.js'; import fs from 'fs'; await S.ready;
const f=n=>{const b=fs.readFileSync(n);return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}, p=new Float32Array(f('p.f32')),a=new Float32Array(f('a.f32')),t=new Uint32Array(f('t.u32')),l=new Uint8Array(f('lock.u8'));
const [r,e]=S.simplifyWithAttributes(t,p,3,a,5,[.02,.02,.02,.02,.02],l,+process.argv[2]*3,.02,[]); fs.writeFileSync('ts.u32',Buffer.from(r.buffer,r.byteOffset,r.byteLength)); console.log(t.length/3,'->',r.length/3,'error',e,'points',new Set(r).size);
