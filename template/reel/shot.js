// node shot.js <reel.json> <fps> : 프레임(JPEG)을 표준 출력으로 내보낸다. ffmpeg image2pipe로 받는다. SEG=0:400이면 그 구간만 (나눠서 동시에 만들 때)
// node shot.js <reel.json> still <초,초,...> <폴더> : 확인용 정지 화면만 저장한다
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const [,,json,fps,times,out]=process.argv,reel=JSON.parse(fs.readFileSync(json));
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});
await p.goto('file://'+path.join(__dirname,(reel.template||'reel')+'.html'));const T=await p.evaluate(x=>init(x),reel);
if(fps=='still')for(const t of times.split(',')){await p.evaluate(t=>seek(t),+t);await p.screenshot({type:'jpeg',quality:92,path:path.join(out,t+'.jpg')})}
else for(let [n,to]=(process.env.SEG||`0:${Math.round(T*fps)}`).split(':').map(Number);n<to;n++){await p.evaluate(t=>seek(t),n/fps);const f=await p.screenshot({type:'jpeg',quality:95});if(!process.stdout.write(f))await new Promise(r=>process.stdout.once('drain',r))}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
