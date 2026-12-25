// node farm.js W H SUBS worker workers [first last]  ->  frames/00000.jpg ...
// Frames are dealt out in short runs. Finished ones are skipped, so a run can be stopped and resumed. SHOTS=0,1 draws only those shots. CUT=ninja draws the ninja's clip into frames-ninja. GPU=1 draws on the graphics card, through Vulkan, or Metal on a Mac.
const http=require('http'),fs=require('fs'),path=require('path');
globalThis.CUT=process.env.CUT;const [W,H,N,me,all,first=0,last=1e9]=process.argv.slice(2).map(Number),dir=__dirname+'/web',out=__dirname+'/'+(process.env.OUT||(process.env.CUT?'frames-'+process.env.CUT:'frames'))+'/',EVERY=+(process.env.EVERY||1),FPS=24,{pick,length}=new Function(fs.readFileSync(dir+'/edit.js','utf8').replace(/export /g,'')+';return {pick,length}')(),END=Math.round(length*FPS),RUN=12*EVERY;
fs.mkdirSync(out,{recursive:true});const name=k=>out+String(k).padStart(5,'0')+'.jpg',todo=[];
// node farm.js long: how many seconds the cut lasts.
if(process.argv[2]==='long'){console.log(END/24);process.exit(0)}
// node farm.js check: says which frames are missing, and fails if any are.
if(process.argv[2]==='check'){const gone=[];for(let k=0;k<END;k++)if(!fs.existsSync(name(k))||fs.statSync(name(k)).size<1000)gone.push(k);if(gone.length)console.log(`${gone.length} of ${END} frames missing, first: ${gone.slice(0,8).join(' ')}`);process.exit(gone.length?1:0)}
// SHOTS=30,33 node farm.js clear: removes the finished frames of those shots, and no others, so they are drawn again.
if(process.argv[2]==='clear'){const want=(process.env.SHOTS||'').split(',').filter(Boolean).map(Number);if(!want.length){console.log('name the shots, as in SHOTS=30,33');process.exit(1)}let n=0;for(let k=0;k<END;k++)if(want.includes(pick(k/24+1e-3)[0])&&fs.existsSync(name(k))){fs.rmSync(name(k));n++}console.log(n+' frames of shots '+want.join(', ')+' removed');process.exit(0)}
const {chromium}=require('playwright');const only=process.env.SHOTS?.split(',').map(Number);for(let k=first;k<Math.min(END,last+1);k++)if(k%EVERY===0&&(!only||only.includes(pick(k/24+1e-3)[0]))&&!fs.existsSync(name(k)))todo.push(k);
// Its own runs first, then whatever the others have not reached. A claim is a file holding the worker's process id.
const mine=k=>Math.floor(k/RUN)%all===me;todo.sort((a,b)=>mine(b)-mine(a)||(mine(a)?a-b:b-a));
const alive=f=>{try{process.kill(+fs.readFileSync(f,'utf8'),0);return true}catch{return false}},claim=k=>{const f=name(k)+'.claim';if(fs.existsSync(name(k)))return false;for(let i=0;i<2;i++){try{fs.writeFileSync(f,String(process.pid),{flag:'wx'});return true}catch(e){if(e.code!=='EEXIST')throw e;if(alive(f))return false;fs.rmSync(f,{force:true})}}return false};
const s=http.createServer((q,r)=>{const f=path.join(dir,q.url.slice(1).split('?')[0]||'lab.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.js':'text/javascript','.html':'text/html','.wasm':'application/wasm'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const b=await chromium.launch({args:process.env.GPU?(process.platform==='darwin'?['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist','--enable-gpu']:['--use-gl=angle','--use-angle=vulkan','--enable-features=Vulkan','--disable-vulkan-surface','--ignore-gpu-blocklist','--enable-gpu']):['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message.slice(0,1500)));
 await p.goto(`http://localhost:${s.address().port}/lab.html?${process.env.CUT||''}`);await p.evaluate(()=>window.boot);await p.evaluate(([w,h])=>film.resize(w,h),[W,H]);let t0=Date.now();
 const card=await p.evaluate(()=>{const e=film.gl.getExtension('WEBGL_debug_renderer_info');return film.gl.getParameter(e?e.UNMASKED_RENDERER_WEBGL:film.gl.RENDERER)});if(me===0)console.log('drawing with',card);
 // Without the card it would take days; better to say so at once.
 if(process.env.GPU&&/swiftshader|llvmpipe|software/i.test(card)){console.log('GPU=1 was asked for, but the browser does not see the graphics card.');process.exit(4)}
 for(const k of todo){if(!claim(k))continue;const u=await p.evaluate(([k,n])=>{const [shot,t]=film.pick(k/24+1e-3);if(shot===6&&k>=(film.length-2.6)*24)n=1;for(let i=0;i<n;i++){film.sub(shot,t,k,i,n);film.gl.finish()}film.develop(shot,t,k);const e=film.gl.getError();return [e,film.gl.isContextLost()?null:document.getElementById('c').toDataURL('image/jpeg',.96)]},[k,N]);
  // A graphics card can drop its work. Whatever comes after that is black, so stop here; make.sh starts the worker again.
  if(!u[1]){console.log('GRAPHICS LOST at frame',k);fs.rmSync(name(k)+'.claim',{force:true});process.exit(3)}
  if(u[0])console.log('GL ERROR',k,u[0]);fs.writeFileSync(name(k)+'.part',Buffer.from(u[1].split(',')[1],'base64'));fs.renameSync(name(k)+'.part',name(k));fs.rmSync(name(k)+'.claim',{force:true});console.log(k,Date.now()-t0);t0=Date.now()}
 console.log('done',todo.length);await b.close();s.close()});
