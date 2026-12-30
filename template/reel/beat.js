// 박자에 맞춘 릴스 공통(talk.js 다음에 불러온다): 박자 튕김, 말과 똑같은 자막, 표시, 저장 그림. 편마다 FILM(t)만 새로 쓴다
const O='#c2552d',V='#0B7A68';
// 한 박자의 길이(초). reel.json의 bpm을 따른다
let Q=.5;const init0=window.init;window.init=r=>{Q=60/(r.bpm||120);return init0(r)};
const hit=t=>Math.exp(-(t%Q)/Q*5),pop=(t,at,a=.28)=>{const p=P(t,at,.24);return t<at?'opacity:0':`transform:scale(${1+a*Math.pow(1-p,3)-.05*Math.sin(Math.PI*p)*(1-p)})`};
// 자막: 나레이션 글자를 그대로, 그 단어를 말하는 순간에 하나씩(reel.json의 words). 화면에 말과 다른 제목은 두지 않는다
const say=(t,col=K)=>{const N=R.narration,k=N.findLastIndex(n=>t>=n[0]-.04),g=R.words.filter(w=>w[0]==k),on=g.filter(w=>t>=w[2]).pop();if(!on)return '';
 return `<div class="ln" style="font-size:88px;top:272px;color:${col}">${g.filter(w=>w[1]==on[1]).map(([,,a,q])=>`<span style="display:inline-block;${pop(t,a,.16)}">${q.replace(/[.,]$/,'')}</span>`).join(' ')}</div>`};
const at=(q,from=0)=>R.words.find(w=>w[3].startsWith(q)&&w[2]>=from)[2];
const wrap=(t,html)=>`<div class="f" style="transform-origin:540px 860px;transform:scale(${1+.014*hit(t)})">${html}</div>`;
const X=(t,at)=>`<svg style="left:820px;top:420px;${pop(t,at,.8)}" width="150" height="150" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="${O}"/><path d="M8 8l8 8M16 8l-8 8" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/></svg>`;
const OK=(t,at)=>`<svg style="left:820px;top:420px;${pop(t,at,.8)}" width="150" height="150" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="${V}"/><path d="M7 12.5l3.5 3.5L17 9" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>`;
const mark=(h,col)=>`<svg style="left:350px;top:560px;${h}" width="380" height="500" viewBox="0 0 38 50"><path d="M4 3h30v43L19 34 4 46z" fill="${K}" fill-opacity="${col}" stroke="${K}" stroke-width="3.4" stroke-linejoin="round"/></svg>`;
// AI에게 보내는 문장(나레이션 n번째). 말하는 순간에 한 단어씩 나타난다
const ask=(t,a0,n,size=78)=>{const g=R.words.filter(w=>w[0]==n);return `<div class="pg" style="left:90px;top:520px;width:900px;height:520px;border-radius:48px 48px 12px 48px;background:${Y};${pop(t,a0,.14)}"><div style="left:60px;top:76px;width:800px;font-size:${size}px;font-weight:700;line-height:1.55;color:${K}">${[0,1,2].map(j=>g.filter(w=>w[1]==j).map(([,,a,q])=>`<span style="opacity:${t>=a?1:0}">${q}</span>`).join(' ')).join('<br>')}</div></div>`};
