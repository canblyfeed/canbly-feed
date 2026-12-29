if(!calm){const t0=performance.now(),mm=t=>{const k=Math.max(0,Math.min(1,(t-t0-2000)/1000));$('mm').textContent=Math.round(5820*(1-Math.pow(1-k,3))).toLocaleString('ko-KR');if(k<1)requestAnimationFrame(mm)};requestAnimationFrame(mm)}

const sl=$('sl'),N=W.slice(0,8);sl.innerHTML=N.map(w=>'<figure><img src="'+M[w[0]]+'" alt="'+w[1]+'" draggable="false"></figure>').join('');$('ct').textContent=two(N.length);
let cur=0,tm=0;const F=[...sl.children],show=n=>{const L=N.length;cur=(n+L)%L;F.forEach((f,i)=>{const d=(i-cur+L)%L;f.className=d===0?'c':d===1?'x':d===L-1?'p':d>L/2?'pp':'';f.setAttribute('aria-hidden',d!==0)});$('cn').textContent=two(cur+1);$('ck').textContent=T[N[cur][2]][0];$('cw').textContent=N[cur][1];$('pg').style.transform='translateX('+cur*100+'%)'};
const auto=()=>{clearInterval(tm);if(!calm)tm=setInterval(()=>show(cur+1),4500)},go=n=>{show(n);clearInterval(tm)};
$('pv').addEventListener('click',()=>go(cur-1));$('nx').addEventListener('click',()=>go(cur+1));
sl.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')go(cur-1);if(e.key==='ArrowRight')go(cur+1)});
let x0=null;sl.addEventListener('pointerdown',e=>x0=e.clientX);addEventListener('pointerup',e=>{if(x0===null)return;const d=e.clientX-x0;x0=null;if(Math.abs(d)>40)go(cur+(d<0?1:-1))});addEventListener('pointercancel',()=>x0=null);
show(0);auto();

const pick=k=>{const A=W.filter(w=>k<0||w[2]===k);Q('#jd-tabs button').forEach((b,i)=>b.setAttribute('aria-pressed',i-1===k));$('grid').innerHTML=A.slice(0,k<0?6:9).map(w=>'<figure><a href="'+L.space+w[0]+'"><div class="j-im"><img loading="lazy" src="'+M[w[0]]+'" alt=""></div><figcaption><small>'+T[w[2]][0]+'</small><h3>'+w[1]+'</h3></figcaption></a></figure>').join('')};
$('tabs').innerHTML=['전체',...T.map(t=>t[0])].map((t,i)=>'<button type="button">'+t+'<small>'+(i?W.filter(w=>w[2]===i-1).length:W.length)+'</small></button>').join('');
Q('#jd-tabs button').forEach((b,i)=>b.addEventListener('click',()=>pick(i-1)));pick(-1);
$('list').innerHTML=T.map((t,i)=>'<button type="button" aria-label="'+t[0]+' 사진 보기"><h3>'+t[0]+'</h3><p>'+t[1]+'</p>'+AR+'</button>').join('');
Q('#jd-list button').forEach((b,i)=>b.addEventListener('click',()=>{pick(i);$('work').scrollIntoView({behavior:calm?'auto':'smooth'})}));

const fig=h=>{const S=2.55,Y=y=>560-y*S,c=Math.round(h/2+5),k=h/160,X=x=>250+x*S,I='#1c3d2f';let t='';
for(let y=0;y<=200;y+=5){const b=y%50===0;t+='<path d="M0 '+Y(y)+'h'+(b?30:y%10===0?18:10)+'" stroke="'+I+'" stroke-width="'+(b?1.6:.8)+'"/>';if(b&&y)t+='<text x="38" y="'+(Y(y)+6)+'" font-size="17" fill="#56615b">'+y+'</text>'}
const P=(a,w,col)=>'<path d="M'+a.map(p=>X(p[0]*k)+' '+Y(p[1]*k)).join('L')+'" fill="none" stroke="'+col+'" stroke-width="'+w*S*k+'" stroke-linecap="round" stroke-linejoin="round"/>';
const D='#1c3d2f',ey=Math.min(c+9,h*.64);
t+='<path d="M0 560H640" stroke="'+I+'" stroke-width="1.100"/><g fill="#fff" stroke="'+I+'" stroke-width="1.100"><path d="M'+X(27)+' '+Y(c-4)+'H640V'+Y(8)+'H'+X(27)+'Z"/><path d="M'+X(32)+' '+Y(8)+'H640V560H'+X(32)+'Z"/><path d="M'+X(24)+' '+Y(c)+'H640V'+Y(c-4)+'H'+X(24)+'Z" fill="#c6d3cb"/><path d="M'+X(75)+' '+Y(c-4)+'V'+Y(8)+'M'+X(68)+' '+Y(c-14)+'v36M'+X(82)+' '+Y(c-14)+'v36" fill="none"/><path d="M'+X(98)+' '+Y(c)+'v-62q0-22 -22 -22t-22 22v8" fill="none" stroke-width="6"/></g>';
const man=(g,c)=>P([[-4,82],[-5,44],[-7,5]],12+g,c)+P([[2,82],[4,44],[2,5]],12+g,c)+P([[-7,3],[3,3]],6+g,c)+P([[2,3],[12,3]],6+g,c)+P([[-2,126],[-2,86]],24+g,c)+P([[0,136],[1,144]],9+g,c)+'<ellipse cx="'+X(2*k)+'" cy="'+Y(149.500*k)+'" rx="'+(9.5+g/2)*S*k+'" ry="'+(10.5+g/2)*S*k+'" fill="'+c+'"/><circle cx="'+X(-9*k)+'" cy="'+Y(153*k)+'" r="'+(5+g/2)*S*k+'" fill="'+c+'"/>',arm='M'+X(0)+' '+Y(130*k)+'L'+X(8*k)+' '+Y(ey)+'L'+X(36)+' '+Y(c+5),A=(w,col)=>'<path d="'+arm+'" fill="none" stroke="'+col+'" stroke-width="'+w*S*k+'" stroke-linecap="round" stroke-linejoin="round"/>';
t+=man(1.2,D)+man(0,'#dfe6e1')+A(9.2,D)+A(8,'#fff');
t+='<path d="M0 '+Y(h)+'H'+X(14*k)+'" stroke="'+I+'" stroke-dasharray="5 5"/><text x="84" y="'+(Y(h)-9)+'" font-size="21" font-weight="500" fill="'+I+'">키 '+h+'</text><path d="M560 '+Y(c)+'V560M551 '+Y(c)+'h18M551 559h18" stroke="'+I+'" stroke-width="1.100" fill="none"/><text x="574" y="'+(Y(c/2)+8)+'" font-size="28" font-weight="500" fill="'+I+'">'+c+'</text>';
$('fig').innerHTML=t;return c};
const R=[['철거와 치우기','주방, 바닥, 문 5개',280,1],['바닥','강마루, 24평 × 12만 원',288],['벽과 천장','실크 벽지, 방 3개와 거실',210],['주방 가구','',620],['현관 신발장','천장까지 2.3m, 신발 60켤레',140],['조명과 콘센트','조명 12개, 콘센트 6곳',190]];
$('rows').innerHTML=R.map((r,i)=>'<label class="j-r"><input type="checkbox" id="jd-k'+i+'" checked'+(r[3]?' disabled':'')+'><span><b>'+r[0]+'</b><em>'+r[1]+'</em></span><strong>'+r[2]+'만 원</strong></label>').join('');
const sum=()=>{let s=0;R.forEach((r,i)=>{const e=$('k'+i);e.closest('label').classList.toggle('off',!e.checked);if(e.checked)s+=r[2]});$('sum').textContent=s.toLocaleString('ko-KR')};$('rows').addEventListener('change',sum);sum();
const set=h=>{const c=fig(h);$('ho').textContent=h+'cm';$('c').textContent=c;$('rows').querySelectorAll('em')[3].textContent='길이 3.6m, 높이 '+c+'cm로 맞춤'};$('h').addEventListener('input',()=>set(+$('h').value));set(+$('h').value);
$('f').addEventListener('submit',e=>{e.preventDefault();const m=$('msg');if($('tel').value.replace(/\D/g,'').length<9){m.textContent='연락받을 전화번호를 적어 주세요.';$('tel').focus()}else m.textContent='예시 홈페이지라 실제로 접수되지는 않습니다. 진짜 홈페이지에서는 여기서 신청이 끝나요.'});
