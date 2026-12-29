const R=document.getElementById('pf'),$=s=>R.querySelector(s),$$=s=>[...R.querySelectorAll(s)],el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,go=(e,b)=>e.scrollIntoView({behavior:calm?'auto':'smooth',block:b||'start'}),won=n=>n.toLocaleString('ko-KR'),press=(L,b)=>L.forEach(x=>x.setAttribute('aria-pressed',x===b));
const nav=$('.nav'),bg=$('.bg'),shut=()=>{nav.classList.remove('open');bg.setAttribute('aria-expanded','false')};
bg.onclick=()=>bg.setAttribute('aria-expanded',nav.classList.toggle('open'));
const top_=()=>nav.classList.toggle('on',scrollY>($('.hero').offsetHeight-90));addEventListener('scroll',top_,{passive:true});top_();
R.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a)return;e.preventDefault();shut();go($(a.getAttribute('href'))||R)});
R.classList.add('js');$$('.hero .mk path').filter(p=>!p.closest('.ghost')).forEach((p,i)=>{p.setAttribute('pathLength',1);p.style.setProperty('--d',i)});$('.hero').classList.add('go');
if(!calm&&'IntersectionObserver'in window){const io=new IntersectionObserver(L=>L.forEach(x=>{if(x.isIntersecting){x.target.classList.remove('w8');io.unobserve(x.target)}}),{threshold:.12});$$('.cut').forEach(c=>{if(c.getBoundingClientRect().top>innerHeight){c.classList.add('w8');io.observe(c)}})}
const see=(e,f,t)=>new IntersectionObserver((L,o)=>{if(L.some(x=>x.isIntersecting)){f();o.disconnect()}},{threshold:t||.4}).observe(e);
const drag=box=>{let x=null,s=0,m=0;box.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse')return;x=e.clientX;s=box.scrollLeft;m=0});addEventListener('pointermove',e=>{if(x===null)return;m=Math.abs(e.clientX-x);box.scrollLeft=s-(e.clientX-x)});addEventListener('pointerup',()=>x=null)};
const fm=$('.fm');let extra=()=>'';
if(fm){const f=n=>fm.querySelector('[name='+n+']'),er=fm.querySelector('.er'),ok=$('.ok');
f('t').oninput=e=>{const d=e.target.value.replace(/\D/g,'').slice(0,11);e.target.value=d.length<4?d:d.length<8?d.slice(0,3)+'-'+d.slice(3):d.slice(0,3)+'-'+d.slice(3,d.length-4)+'-'+d.slice(-4)};
fm.onsubmit=e=>{e.preventDefault();if(!f('n').value.trim()){er.textContent='이름을 적어 주세요.';return f('n').focus()}if(!/^0\d{8,10}$/.test(f('t').value.replace(/\D/g,''))){er.textContent='전화번호를 다시 봐 주세요.';return f('t').focus()}er.textContent='';
ok.querySelector('.m').textContent=[f('n').value.trim()+' 님, '+f('t').value,extra(),f('m').value.trim()].filter(Boolean).join('\n');fm.hidden=true;ok.hidden=false;ok.focus({preventScroll:true})};
ok.querySelector('.bt').onclick=()=>{ok.hidden=true;fm.hidden=false}}
