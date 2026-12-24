const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const dir=__dirname+'/web';
const s=http.createServer((q,r)=>{const f=path.join(dir,q.url.slice(1));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.js':'text/javascript','.html':'text/html','.wasm':'application/wasm'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('pageerror',e=>console.log(e.message));
 await p.goto(`http://localhost:${s.address().port}/lab.html`);await p.evaluate(()=>window.boot);
 const v=await p.evaluate(()=>{film.resize(64,64);film.sub(44,3.1,0,0,1);const a=film.scenes[2](),o=film.f32(a[2],a[3]);return Array.from(o.subarray(2200000,2200000+24034*6))});
 fs.writeFileSync('out/flow.json',JSON.stringify(v));await b.close();s.close()});
