// node tools/farm.js W H SUBS STEPS SKY worker workers [first last]  ->  frames/00000.jpg ...
// Workers take whole shots, so each sky is painted once. Finished frames are skipped, so a run can resume.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [W,H,N,ST,SKY,me,all,first=0,last=1e9]=process.argv.slice(2).map(Number),dir=path.join(__dirname,'../web'),out=path.join(__dirname,'..',process.env.OUT||'frames')+'/',EVERY=+(process.env.EVERY||1);
const CUTS=[0,2.4,7.4,11,14.6,18.8,20.6,25.6,27.8,31.2,33,37.2,41.6,45.6,51.8,56.4,61],FPS=24;
const shots=CUTS.slice(0,-1).map((c,i)=>{const f=[];for(let k=Math.ceil(c*FPS-1e-6);k<CUTS[i+1]*FPS-1e-6;k++)if(k>=first&&k<=last&&k%EVERY===0)f.push(k);return f});
// Longest shot first to the least busy worker.
const load=Array(all).fill(0),mine=[];[...shots.keys()].sort((a,b)=>shots[b].length-shots[a].length).forEach(i=>{const w=load.indexOf(Math.min(...load));load[w]+=shots[i].length;if(w===me)mine.push(...shots[i])});
const todo=mine.filter(k=>!fs.existsSync(out+String(k).padStart(5,'0')+'.jpg'));
const s=http.createServer((q,r)=>{const f=path.join(dir,q.url.slice(1)||'lab.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.js':'text/javascript','.html':'text/html','.wasm':'application/wasm'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message.slice(0,1500)));
 await p.goto(`http://localhost:${s.address().port}/lab.html`);await p.evaluate(()=>window.boot);await p.evaluate(([w,h,s])=>film.resize(w,h,s),[W,H,SKY]);let t0=Date.now();
 for(const k of todo){const u=await p.evaluate(async([t,n,st])=>{for(let i=0;i<n;i++){film.sub(t,i,n,st);film.gl.finish()}film.develop(t);const e=film.gl.getError();return [e,document.getElementById('c').toDataURL('image/jpeg',.95)]},[(k+.02)/FPS,N,ST]);
  if(u[0])console.log('GL ERROR',k,u[0]);const name=out+String(k).padStart(5,'0')+'.jpg';fs.writeFileSync(name+'.part',Buffer.from(u[1].split(',')[1],'base64'));fs.renameSync(name+'.part',name);console.log(k,Date.now()-t0);t0=Date.now()}
 console.log('done',todo.length);await b.close();s.close()});
