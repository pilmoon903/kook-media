const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.cwd()+'/page_r.html');await p.waitForTimeout(800);
const only=process.argv[2];const total=+process.argv[3]||57;
fs.mkdirSync('fr',{recursive:true});
const times=only?only.split(',').map(Number):Array.from({length:Math.ceil(total*30)},(_,i)=>i/30);
for(let i=0;i<times.length;i++){await p.evaluate(t=>render(t),times[i]);
 await p.screenshot({path:only?`snap_${times[i]}.jpg`:`fr/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:only?80:92});}
await b.close()})();
