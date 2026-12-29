const hd=document.querySelector('.hd'),hs=()=>hd.classList.toggle('on',!hd.dataset.keep&&scrollY>40);addEventListener('scroll',hs,{passive:true});hs();
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
document.querySelectorAll('[data-p]').forEach((e,i,a)=>e.oninput=()=>{e.value=e.value.replace(/\D/g,'');if(e.value.length>=e.maxLength&&a[i+1])a[i+1].focus()});
document.querySelectorAll('form').forEach(f=>f.onsubmit=e=>{e.preventDefault();const er=f.querySelector('.er'),n=f.querySelector('input[type=text]'),p=[...f.querySelectorAll('[data-p]')],c=f.querySelector('[data-c]');er.classList.remove('ok');
if(!n.value.trim()){er.textContent=(f.querySelector('label').textContent)+'을 적어 주세요.';return n.focus()}
if(!/^0\d{8,10}$/.test(p.map(x=>x.value).join(''))){er.textContent='연락처를 확인해 주세요.';return p[0].focus()}
if(!c.checked){er.textContent='개인정보 수집 및 이용에 동의해 주세요.';return c.focus()}
er.classList.add('ok');er.textContent='예시 사이트라 실제로 보내지지 않았습니다.'});
