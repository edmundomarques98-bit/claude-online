const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file:///tmp/sp/build/index.html');await p.waitForTimeout(1000);
const fps=30,dur=43.4,N=Math.round(fps*dur);const a=+process.argv[2]||0,z=+process.argv[3]||N;
for(let i=a;i<z;i++){await p.evaluate(t=>render(t),i/fps);await p.screenshot({path:`/tmp/sp/frames/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:93});}
await b.close();console.log('done',a,z)})();
