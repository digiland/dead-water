// crop.js OUT W H x y w h "call" : one picture, cut out
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const dir=__dirname+'/web',a=process.argv.slice(2),[W,H,x,y,w,h]=a.slice(1,7).map(Number);
const s=http.createServer((q,r)=>{const f=path.join(dir,q.url.slice(1));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.js':'text/javascript','.html':'text/html','.wasm':'application/wasm'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('pageerror',e=>console.log(e.message));
 await p.goto(`http://localhost:${s.address().port}/lab.html`);await p.evaluate(()=>window.boot);
 const u=await p.evaluate(([W,H,x,y,w,h,c])=>{film.resize(W,H);eval(c);const k=document.createElement('canvas');k.width=w;k.height=h;k.getContext('2d').drawImage(film.gl.canvas,x,y,w,h,0,0,w,h);return k.toDataURL('image/png')},[W,H,x,y,w,h,a[7]]);
 fs.writeFileSync(`out/${a[0]}.png`,Buffer.from(u.split(',')[1],'base64'));await b.close();s.close()});
