// node shot.js <reel.json> <fps> : 프레임(JPEG)을 표준 출력으로 내보낸다. ffmpeg image2pipe로 받는다
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const [,,json,fps]=process.argv,beats=JSON.parse(fs.readFileSync(json)).beats;
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});
await p.goto('file://'+path.join(__dirname,'reel.html'));const T=await p.evaluate(x=>init(x),beats),N=Math.round(T*fps);
for(let n=0;n<N;n++){await p.evaluate(t=>seek(t),n/fps);const f=await p.screenshot({type:'jpeg',quality:95});if(!process.stdout.write(f))await new Promise(r=>process.stdout.once('drain',r))}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
