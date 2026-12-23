// node farm.js W H SUBS worker workers [first last]  ->  frames/00000.jpg ...
// Frames are dealt out in short runs. Finished ones are skipped, so a run can be stopped and resumed. SHOTS=0,1 draws only those shots.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [W,H,N,me,all,first=0,last=1e9]=process.argv.slice(2).map(Number),dir=__dirname+'/web',out=__dirname+'/'+(process.env.OUT||'frames')+'/',EVERY=+(process.env.EVERY||1),FPS=24,{pick,length}=new Function(fs.readFileSync(dir+'/edit.js','utf8').replace(/export /g,'')+';return {pick,length}')(),END=Math.round(length*FPS),RUN=12*EVERY;
fs.mkdirSync(out,{recursive:true});const name=k=>out+String(k).padStart(5,'0')+'.jpg',todo=[];const only=process.env.SHOTS?.split(',').map(Number);for(let k=first;k<Math.min(END,last+1);k++)if(k%EVERY===0&&(!only||only.includes(pick(k/24+1e-3)[0]))&&!fs.existsSync(name(k)))todo.push(k);
// Its own runs first, then whatever the others have not reached. A claim is a file holding the worker's process id.
const mine=k=>Math.floor(k/RUN)%all===me;todo.sort((a,b)=>mine(b)-mine(a)||(mine(a)?a-b:b-a));
const alive=f=>{try{process.kill(+fs.readFileSync(f,'utf8'),0);return true}catch{return false}},claim=k=>{const f=name(k)+'.claim';if(fs.existsSync(name(k))||fs.existsSync(f)&&alive(f))return false;fs.writeFileSync(f,String(process.pid));return true};
const s=http.createServer((q,r)=>{const f=path.join(dir,q.url.slice(1)||'lab.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.js':'text/javascript','.html':'text/html','.wasm':'application/wasm'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message.slice(0,1500)));
 await p.goto(`http://localhost:${s.address().port}/lab.html`);await p.evaluate(()=>window.boot);await p.evaluate(([w,h])=>film.resize(w,h),[W,H]);let t0=Date.now();
 for(const k of todo){if(!claim(k))continue;const u=await p.evaluate(([k,n])=>{const [shot,t]=film.pick(k/24+1e-3);if(k>=(film.length-2.6)*24)n=1;for(let i=0;i<n;i++){film.sub(shot,t,k,i,n);film.gl.finish()}film.develop(shot,t,k);const e=film.gl.getError();return [e,document.getElementById('c').toDataURL('image/jpeg',.96)]},[k,N]);
  if(u[0])console.log('GL ERROR',k,u[0]);fs.writeFileSync(name(k)+'.part',Buffer.from(u[1].split(',')[1],'base64'));fs.renameSync(name(k)+'.part',name(k));fs.rmSync(name(k)+'.claim',{force:true});console.log(k,Date.now()-t0);t0=Date.now()}
 console.log('done',todo.length);await b.close();s.close()});
