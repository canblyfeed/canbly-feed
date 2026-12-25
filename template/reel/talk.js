// 나레이션 릴스 공통: 움직임 계산, 한 줄 제목, 휴대폰 화면 카드, 마지막 저장 장면. 편마다 FILM(t)만 새로 쓴다

const C=x=>Math.max(0,Math.min(1,x)),E=(x,p=4)=>1-Math.pow(1-C(x),p),M=x=>{x=C(x);return x*x*(3-2*x)},L=(a,b,p)=>a+(b-a)*p,P=(t,a,d)=>C((t-a)/d);
const K='#17191d',Y='#ffd338',W='#ffffff',F=document.getElementById('F');let R,S,c,FILM;
const line=(t,at,s,col=K)=>t<at?'':`<div class="ln" style="color:${col};opacity:${E(P(t,at,.25),2)};transform:translateY(${(1-E(P(t,at,.4)))*30}px)">${s}</div>`;
const bg=(col,st='')=>`<div class="f" style="background:${col};${st}"></div>`;
const box=(cls,[x,y,w,h],st,html)=>`<div class="${cls}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;${st}">${html}</div>`;
const imgs=(s,w)=>s.photos.map((q,j,a)=>{const g=a.length>1?16:0,z=(w-g*(a.length-1))/a.length;return `<img src="../../${q}" style="left:${j*(z+g)}px;width:${z}px">`}).join('');
const card=(html,st)=>`<div class="pg" style="left:150px;top:450px;${st}">${html}</div>`;
const BOX={t:[60,70,660,200],b:[60,310,320,108],i:[60,480,660,400]};
// 마지막 장면: 저장
const Z=t=>{const p=E(P(t,c.end,.6)),g=E(P(t,c.save,.5)),k=1+.07*Math.sin(Math.PI*P(t,c.save,.45));
 return bg(Y)+line(t,c.end,t<c.save?(R.end_line||'문장은 캡션에'):'저장해 두세요')+`<svg style="left:350px;top:560px;transform:scale(${L(.8,1,p)*k});opacity:${p}" width="380" height="500" viewBox="0 0 38 50"><path d="M4 3h30v43L19 34 4 46z" fill="${K}" fill-opacity="${g}" stroke="${K}" stroke-width="3.4" stroke-linejoin="round"/></svg><div style="left:0;width:1080px;top:1180px;text-align:center;font-size:44px;font-weight:600;color:${K};opacity:${p}">@mktlib_official</div>`};
window.init=async r=>{R=r;S=r.sites;c=r.cues;await Promise.all((S||[]).flatMap(s=>s.photos).map(q=>{const i=new Image;i.src='../../'+q;(window.keep=window.keep||[]).push(i);return i.decode()}));
 for(const w of [500,600,700,800])await document.fonts.load(`${w} 90px P`,'가');await document.fonts.ready;return c.stop};
window.seek=async t=>{F.innerHTML=t<c.end?FILM(t):Z(t);await Promise.all([...document.images].map(i=>i.decode()))};
