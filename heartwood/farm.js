// node farm.js W H SUBS worker workers [first last]  ->  frames/00000.jpg ...
// Frames are dealt out in short runs. Finished ones are skipped, so a run can be stopped and resumed.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [W,H,N,me,all,first=0,last=1e9]=process.argv.slice(2).map(Number),dir=__dirname+'/web',out=__dirname+'/'+(process.env.OUT||'frames')+'/',EVERY=+(process.env.EVERY||1),FPS=24,END=+(process.env.END||2304),RUN=12*EVERY;
fs.mkdirSync(out,{recursive:true});const name=k=>out+String(k).padStart(5,'0')+'.jpg',todo=[];for(let k=first;k<Math.min(END,last+1);k++)if(k%EVERY===0&&Math.floor(k/RUN)%all===me&&!fs.existsSync(name(k)))todo.push(k);
const s=http.createServer((q,r)=>{const f=path.join(dir,q.url.slice(1)||'lab.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.js':'text/javascript','.html':'text/html','.wasm':'application/wasm'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message.slice(0,1500)));
 await p.goto(`http://localhost:${s.address().port}/lab.html`);await p.evaluate(()=>window.boot);await p.evaluate(([w,h])=>film.resize(w,h),[W,H]);let t0=Date.now();
 for(const k of todo){const u=await p.evaluate(([k,n])=>{const [shot,t]=film.pick(k/24+1e-3);if(k>=(film.length-2.6)*24)n=1;for(let i=0;i<n;i++){film.sub(shot,t,k,i,n);film.gl.finish()}film.develop(shot,t,k);const e=film.gl.getError();return [e,document.getElementById('c').toDataURL('image/jpeg',.96)]},[k,N]);
  if(u[0])console.log('GL ERROR',k,u[0]);fs.writeFileSync(name(k)+'.part',Buffer.from(u[1].split(',')[1],'base64'));fs.renameSync(name(k)+'.part',name(k));console.log(k,Date.now()-t0);t0=Date.now()}
 console.log('done',todo.length);await b.close();s.close()});
