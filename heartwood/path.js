// path.js SHOT T0 N : elbow and wrist of both, frame by frame, from the drawn bodies
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const dir=__dirname+'/web',a=process.argv.slice(2).map(Number);
const s=http.createServer((q,r)=>{const f=path.join(dir,q.url.slice(1));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.js':'text/javascript','.html':'text/html','.wasm':'application/wasm'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('pageerror',e=>console.log(e.message));
 await p.goto(`http://localhost:${s.address().port}/lab.html`);await p.evaluate(()=>window.boot);
 const bins=['huntress','runner'].map(n=>{const x=fs.readFileSync(dir+`/${n}.bin`);return new Float32Array(x.buffer.slice(x.byteOffset,x.byteOffset+x.length))});
 const pick=bins.map((d,w)=>{const side=w?0:1,J=i=>[d[8+i*3],d[9+i*3],d[10+i*3]],out=[];for(const j of [8,9,10]){const o=J(j+side*9);let best=9,at=0;for(let v=0;v<d[0];v++){const m=Math.floor(d[96+v*8]);if(m!=(j==10?0:1))continue;const e=Math.hypot(d[91+v*8]-o[0],d[92+v*8]-o[1],d[93+v*8]-o[2]);if(e<best){best=e;at=v}}out.push(at)}return out});
 const v=await p.evaluate(([S,t0,n,pick])=>{film.resize(48,32);const r=[];for(let i=0;i<n;i++){film.sub(S,t0+i/24,0,0,1);const q=film.scenes[2](),o=film.f32(q[2],q[3]);r.push(pick.map((w,k)=>w.map(x=>Array.from(o.subarray([1700000,2200000][k]+x*6,[1700000,2200000][k]+x*6+3)))))}return r},[a[0],a[1],a[2],pick]);
 const D=(x,y)=>Math.hypot(x[0]-y[0],x[1]-y[1],x[2]-y[2]);
 for(let i=1;i<v.length;i++)console.log((a[1]+i/24).toFixed(2),['her','him'].map((n,k)=>{const R=v[i][k],Q=v[i-1][k],f=j=>R[j].map((x,c)=>x-R[0][c]),g=j=>Q[j].map((x,c)=>x-Q[0][c]);return n+' elbow '+f(1).map(x=>x.toFixed(2)).join(' ')+' moved '+(D(f(1),g(1))*100).toFixed(0)+'cm | hand '+f(2).map(x=>x.toFixed(2)).join(' ')+' moved '+(D(f(2),g(2))*100).toFixed(0)+'cm'}).join('  ||  '));
 await b.close();s.close()});
