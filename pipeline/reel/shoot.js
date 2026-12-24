// Frames are pure functions of time (render(t)), so several browsers shoot them in parallel.
const {chromium}=require('playwright');const fs=require('fs');
const WORKERS=3;
(async()=>{
const only=process.argv[2];const total=+process.argv[3]||57;
fs.mkdirSync('fr',{recursive:true});
const times=only?only.split(',').map(Number):Array.from({length:Math.ceil(total*30)},(_,i)=>i/30);
const n=only?1:WORKERS;
await Promise.all(Array.from({length:n},async(_,w)=>{
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+process.cwd()+'/page_r.html');await p.waitForTimeout(800);
 for(let i=w;i<times.length;i+=n){await p.evaluate(t=>render(t),times[i]);
  await p.screenshot({path:only?`snap_${times[i]}.jpg`:`fr/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:only?80:92});}
 await b.close()}));
})().catch(e=>{console.error(e);process.exit(1)});
