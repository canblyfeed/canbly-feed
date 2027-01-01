# 원래 홈페이지(../v3/index.html)는 그대로 읽고, 색·글자·선·여백·버튼만 덧입힌 파일을 새로 만든다.
# 문구, 사진, 순서, 배치, 기능은 원본과 같다. 그림 속 색과 선 굵기만 바꾼다.
import os,re
H=os.path.dirname(os.path.abspath(__file__));s=open(H+'/../v3/index.html').read()
body=lambda t:re.sub(r'\s+','',re.sub(r'<[^>]+>','',t[t.index('<div id="hk"'):t.index('<script>')]))
new=s.replace('</style>\n<div id="hk"','\n'+open(H+'/clean.css').read()+open(H+'/motion.css').read()+'</style>\n<div id="hk"',1);assert new!=s
i=new.index("const man=");j=new.index("const won=");d=new[i:j]
for a,b in [('#00805e','#2f5a4b'),('#00664b','#1f4437'),('#c5e6da','#e4eae7'),('#8ccab4','#c4cfca'),('#f2f7f5','#f5f7f6'),('#b9ccc5','#cdd5d1'),('#13231e','#17201d'),('(x-7)','(x-2)'),('(y-7)','(y-2)'),('(pw+14)','(pw+4)'),('(ph+14)','(ph+4)'),('rx="6"','rx="0"'),('rx="4"','rx="0"'),('rx="3"','rx="0"'),('stroke-width="3"','stroke-width="1.5"')]:d=d.replace(a,b)
new=new[:i]+d+new[j:]
assert body(new)==body(s)
new=new.replace('움직이는 아이콘으로','흰 바탕과 가는 선으로 정리한 화면. 움직이는 아이콘으로').replace('들어 있는 초록색 화면.','들어 있다.')
# 움직임: 흐르는 물, 타일처럼 맞춰지는 사진, 굴러가는 금액
k=new.rindex('})();');new=new[:k]+open(H+'/motion.js').read()+new[k:]
a="$('sum').textContent=total||'고칠 곳을 골라 주세요';";assert new.count(a)==1
new=new.replace(a,"count(sum,total);",1).replace("const calc=()=>{","let was=0,ct=0;const count=(n,t)=>{const e=$('sum'),a=was,s=performance.now();was=n;cancelAnimationFrame(ct);if(!t||!a||calm||a===n){e.textContent=t||'고칠 곳을 골라 주세요';return}e.setAttribute('aria-live','off');const f=q=>{const k=Math.min(1,(q-s)/500);if(k<1){e.textContent='약 '+won(Math.round(a+(n-a)*(1-(1-k)**3)));ct=requestAnimationFrame(f)}else{e.setAttribute('aria-live','polite');e.textContent=t}};ct=requestAnimationFrame(f)};\nconst calc=()=>{",1)
open(H+'/index.html','w').write(new);print(len(new))

# 2027-01-01: 첫 화면을 밝은 욕실 사진 한 장으로. 낡은 변기 사진은 아래 "전후 보기"에서만 보여 준다
import base64,io
from PIL import Image
new=open(H+'/index.html').read()
im=Image.open(H+'/../photos/hero.jpg').convert('RGB');im.thumbnail((2200,2200));b=io.BytesIO();im.save(b,'WEBP',quality=80)
def one(a,z):
    global new
    assert new.count(a)==1,(new.count(a),a[:60]);new=new.replace(a,z)
def cut(a,z):
    global new
    i=new.index(a);j=new.index(z,i)+len(z);t=new[i:j];new=new[:i]+new[j:];return t
ask=cut('<form class="h-ask"','</form>');rep=cut('<div class="h-rep" id="hk-rep"','이대로 문의하기</button><a href="#hk-find">다른 곳도 보기</a></div></div>')
pin=cut('<div class="h-pin" id="hk-pin">','<div class="h-can">')[:-len('<div class="h-can">')]
one('<ul><li><a href="#hk-find"><b>','<ul><li><a href="#hk-find"><b>');i=new.index('<div class="h-w"><ul><li><a href="#hk-find"><b>')
new=new[:i]+'<div class="h-can">'+new[i:]
one('<section class="h-hero">','<section class="h-hero h-big"><img class="h-bg" alt="하얀 욕조와 세면대, 초록 화분이 있는 밝은 욕실 사진" src="data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()+'"><div class="h-w h-copy">')
one('id="hk-first">','id="hk-first">');i=new.index('</div>',new.index('id="hk-first">'))+6;new=new[:i]+'</div>'+new[i:]
new=new.replace('<div class="h-can">','<div hidden>'+pin+'</div><div class="h-can">',1)
one('<h2>어디가 고장 났나요?</h2></div>','<h2>어디가 고장 났나요?</h2></div><div class="h-askw">'+ask+rep+'</div>')
one('if(calm)fl.remove();else Promise','if(1)fl.remove();else Promise')
one('</style>\n<div id="hk"','''
#hk .h-big{position:relative;padding:80px 0 0;text-align:left;background:#fff}
#hk .h-bg{display:block;width:calc(54% + 0px);margin-left:46%;height:min(740px,100vh - 80px);min-height:560px;object-fit:cover;object-position:30% 50%}
#hk .h-big .h-copy{position:absolute;left:50%;transform:translateX(-50%);top:80px;height:min(740px,100vh - 80px);min-height:560px;display:flex;flex-direction:column;justify-content:center;pointer-events:none}#hk .h-copy a{pointer-events:auto}
#hk .h-big h1{font-size:min(5.6vw,80px)}#hk .h-big h1 span{display:block}#hk .h-big h1 span+span{font-weight:600;color:var(--ink)}
#hk .h-big .h-lead{margin:24px 0 0!important;padding:0!important;max-width:38vw}#hk .h-big .h-two-btn{justify-content:flex-start;margin-top:36px;padding:0}
#hk .h-big .h-can{margin-top:0}
#hk .h-askw{margin-bottom:40px}#hk .h-askw .h-ask{position:static;transform:none;width:min(620px,100%)}#hk .h-askw .h-ask p{padding-left:0}#hk .h-askw .h-rep{max-width:900px}
@media(max-width:991px){#hk .h-big{padding-top:0}#hk .h-big .h-copy{position:static;transform:none;height:auto;min-height:0;display:block;padding:104px 0 28px}#hk .h-big .h-lead{max-width:none}#hk .h-big{display:flex;flex-direction:column;background:#fff}#hk .h-copy{order:1}#hk .h-bg{order:2;width:100%;margin:0;min-height:0;height:auto;aspect-ratio:1/1;object-position:46% 100%}#hk .h-big .h-can{order:3}#hk .h-big h1{font-size:min(13vw,56px)}}
</style>
<div id="hk"''')
one('>어디가 불편하세요?</label>','>직접 적어도 돼요</label>')
open(H+'/index.html','w').write(new);print(len(new))

# 2027-01-01 (2): 배치는 그대로 두고, 첫 화면 사진만 스크롤하면 타일이 뒤집히며 고치기 전 → 고친 뒤로 바뀐다
i=new.index('<div hidden><div class="h-pin"');j=new.index('<div class="h-can">',i)
new=new[:i]+re.sub(r' id="hk-(pin|stage|flip|cap|down)"','',new[i:j])+new[j:]
old=re.search(r'"old": "([^"]+)"',new)[1]
a=new.index('<img class="h-bg"');b=new.index('>',a)+1
new=new[:a]+'<div class="h-pin" id="hk-pin"><div class="h-stg" id="hk-stage"><div class="h-bgw" id="hk-bgw">'+new[a:b].replace('class="h-bg"','class="h-bg" id="hk-bgn"')+'<img class="h-bg h-bgo" id="hk-bgo" alt="" src="'+old+'"><canvas id="hk-flip" aria-hidden="true"></canvas><span class="h-cap" id="hk-cap">고치기 전 (예시)</span><span class="h-cap h-down" id="hk-down">아래로 내려 보세요</span></div>'+new[b:]
i=new.index('</section>',new.index('id="hk-stage"'));new=new[:i]+'</div></div>'+new[i:]
i=new.index("const fl=$('flip')");j=new.index("if(!calm){R.classList.add('mv')",i)
new=new[:i]+r'''{const fl=$('flip'),fx=fl.getContext('2d'),cap=$('cap'),box=$('bgw'),A=$('bgo'),B=$('bgn'),N=6,Q=6,pin=$('pin'),stage=$('stage');
let W=0,H=0,zn=-1,zr=0,pt=0,pe=0,ow=0,vh=innerHeight,ca,cb;
const crop=m=>{const p=getComputedStyle(m).objectPosition.split(' ').map(x=>parseFloat(x)/100),iw=m.naturalWidth,ih=m.naturalHeight,s=Math.min(iw/W,ih/H),w=W*s,h=H*s;return[(iw-w)*p[0],(ih-h)*p[1],w,h]};
const draw=(m,q,c,r,k)=>{const X=W/N,Y=H/Q,u=q[2]/N,v=q[3]/Q;fx.drawImage(m,q[0]+c*u,q[1]+r*v,u,v,c*X+X*(1-k)/2,r*Y,X*k,Y)};
const flip=z=>{cap.textContent=z>.5?'고친 뒤 (예시)':'고치기 전 (예시)';cap.classList.toggle('on',z>.5);$('down').style.opacity=z>.03?0:1;if(z<=0||z>=1){const q=z>=1?cb:ca;return fx.drawImage(z>=1?B:A,...q,0,0,W,H)}
const X=W/N,Y=H/Q,e=z*1290;for(let r=0;r<Q;r++)for(let c=0;c<N;c++){const p=Math.min(1,Math.max(0,(e-c*75-(Q-1-r)*60-((c*5+r*3)%4)*30)/520)),k=Math.abs(Math.cos(p*Math.PI));if(k<1){fx.fillStyle='#c9d3cf';fx.fillRect(c*X,r*Y,X,Y)}draw(p<.5?A:B,p<.5?ca:cb,c,r,k);if(k<1){fx.fillStyle='rgba(10,30,24,'+(1-k)*.45+')';fx.fillRect(c*X+X*(1-k)/2,r*Y,X*k,Y)}}};
const fitPin=()=>{if(innerWidth!==ow||innerWidth>991){ow=innerWidth;vh=innerHeight}const top=innerWidth>991?nav.offsetHeight:0,b=parseFloat(getComputedStyle(R).getPropertyValue('--b'))||0,d=Math.min(2,devicePixelRatio||1),w=Math.round(box.offsetWidth*d),h=Math.round(box.offsetHeight*d);pt=Math.round(Math.min(top,vh-b-box.offsetTop-box.offsetHeight-12));pe=Math.round(vh*.9);pin.style.setProperty('--pt',pt+'px');pin.style.setProperty('--pe',pe+'px');if(w!==W||h!==H){W=fl.width=w;H=fl.height=h;ca=crop(A);cb=crop(B);zn=-1}};
const aim=()=>Math.min(1,Math.max(0,((pt-pin.getBoundingClientRect().top)/pe-.08)/.74));
const roll=()=>{const g=aim();zn=zn<0||Math.abs(g-zn)<.004?g:zn+(g-zn)*.22;flip(zn);zr=zn===g?0:requestAnimationFrame(roll)},kick=()=>{if(!zr)zr=requestAnimationFrame(roll)};
const still=()=>{fl.remove();A.remove();cap.remove();$('down').remove();pin.style.setProperty('--pe','0px')};
if(calm)still();else Promise.all([A.decode(),B.decode()]).then(()=>{const f=()=>{fitPin();kick()};f();new ResizeObserver(f).observe(stage);addEventListener('scroll',kick,{passive:true});addEventListener('resize',f)}).catch(still)}

'''+new[j:]
one('</style>\n<div id="hk"','''
#hk .h-stg{position:sticky;top:var(--pt,0)}#hk .h-bgw{position:relative;width:54%;margin-left:46%;height:min(740px,100vh - 80px);min-height:560px;overflow:hidden}
#hk .h-big .h-bg{position:absolute;inset:0;width:100%;height:100%;min-height:0;margin:0;aspect-ratio:auto}#hk .h-big .h-bgo{object-position:38% 50%}#hk .h-bgw canvas{position:absolute;inset:0;width:100%;height:100%}#hk .h-big .h-copy{top:0}#hk .h-big .h-can{background:#fff}
@media(prefers-reduced-motion:reduce){#hk .h-bgo,#hk .h-bgw .h-cap{display:none}}
@media(max-width:991px){#hk .h-big{display:block}#hk .h-stg{display:flex;flex-direction:column}#hk .h-bgw{order:2;width:100%;margin:0;min-height:0;height:auto;aspect-ratio:1/1}}
</style>
<div id="hk"''')
open(H+'/index.html','w').write(new);print(len(new))
