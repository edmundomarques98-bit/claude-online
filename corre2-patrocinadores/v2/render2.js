const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file:///tmp/sp/build/index.html');await p.waitForTimeout(1000);
const PL=require('/tmp/sp/v2/plan.json');const AN=PL.anchors;const f=t=>{for(let i=1;i<AN.length;i++){if(t<=AN[i][0]){const [a0,b0]=AN[i-1],[a1,b1]=AN[i];return b0+(t-a0)*(b1-b0)/(a1-a0)}}return 43.4};const fps=30,dur=PL.end,N=Math.round(fps*dur);const a=+process.argv[2]||0,z=+process.argv[3]||N;
for(let i=a;i<z;i++){await p.evaluate(t=>render(t),f(i/fps));await p.screenshot({path:`/tmp/sp/v2/frames/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:93});}
await b.close();console.log('done',a,z)})();
