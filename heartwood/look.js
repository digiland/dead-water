// node look.js SHOT FROM SECONDS OUT [W H EXPOSURES EVERY WORKER WORKERS]  ->  OUT/00000.jpg ... : any one shot by itself, for looking at while building.
const http=require('http'),fs=require('fs'),path=require('path'),[shot,from,secs]=process.argv.slice(2,5).map(Number),out=process.argv[5],[W=960,H=540,N=2,E=1,me=0,all=1]=process.argv.slice(6).map(Number),dir=__dirname+'/web';
const {chromium}=require('playwright');fs.mkdirSync(out,{recursive:true});
const s=http.createServer((q,r)=>{const f=path.join(dir,q.url.slice(1).split('?')[0]||'lab.html');if(!f.startsWith(dir)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.js':'text/javascript','.html':'text/html','.wasm':'application/wasm'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const mac=process.platform==='darwin',b=await chromium.launch({args:process.env.GPU?(mac?['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']:['--use-gl=angle','--use-angle=vulkan','--enable-features=Vulkan','--disable-vulkan-surface','--ignore-gpu-blocklist','--enable-gpu']):['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:W,height:H}});p.on('pageerror',e=>console.log('PAGE',e.message));
 await p.goto(`http://localhost:${s.address().port}/lab.html`);await p.evaluate(()=>window.boot);await p.evaluate(([w,h])=>film.resize(w,h),[W,H]);
 for(let k=0;k<Math.round(secs*24);k+=E){if(k/E%all!==me)continue;
  const u=await p.evaluate(([g,t,n])=>{film.frame(g,t,n);return [film.gl.getError(),film.gl.canvas.toDataURL('image/jpeg',.95)]},[shot,from+k/24,N]);
  if(u[0])console.log('GL ERROR',k,u[0]);fs.writeFileSync(path.join(out,String(k).padStart(5,'0')+'.jpg'),Buffer.from(u[1].split(',')[1],'base64'))}
 await b.close();s.close()});
