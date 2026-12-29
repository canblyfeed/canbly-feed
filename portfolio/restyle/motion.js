const mo=!matchMedia('(prefers-reduced-motion:reduce)').matches,$$=(q,r=document)=>[...r.querySelectorAll(q)];if(mo)document.documentElement.classList.add('mv');
const see=(q,f)=>$$(q).forEach(e=>{const o=new IntersectionObserver(x=>{if(!x[0].isIntersecting)return;o.disconnect();e.classList.add('sn');if(f)f(e)},{rootMargin:'0px 0px -14% 0px'});o.observe(e)});
const near=(e,f)=>new IntersectionObserver(x=>f(x[x.length-1].isIntersecting)).observe(e);
const lines=q=>$$(q).forEach(h=>{const g=[[]];[...h.childNodes].forEach(n=>{if(n.nodeName=='BR')return g.push([]);if(n.nodeType==1&&getComputedStyle(n).display=='block'){g.push([n]);g.push([]);return}g[g.length-1].push(n)});h.textContent='';g.filter(a=>a.some(n=>n.textContent.trim())).forEach((a,i)=>{const s=document.createElement('x-ln');s.className='ln';s.style.setProperty('--l',i);s.append(...a);h.append(s)})});
const ease=k=>k<.5?4*k*k*k:1-(-2*k+2)**3/2;
const play=(ms,f,end)=>{let s=0,on=1;const r=t=>{if(!on)return;s=s||t;const k=Math.min(1,(t-s)/ms);f(k);if(k<1)requestAnimationFrame(r);else if(end)end()};requestAnimationFrame(r);return()=>on=0};
const sc=[];let sq=0;const run=()=>{sq=0;sc.forEach(f=>f(innerHeight))},ask=()=>{if(!sq)sq=requestAnimationFrame(run)};const scrub=f=>{if(!mo)return;sc.push(f);ask()};addEventListener('scroll',ask,{passive:true});addEventListener('resize',ask);
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
if(mo){$$('svg.dw *,.dw svg *').forEach(p=>p.setAttribute('pathLength',1));$$('[data-px]').forEach(i=>scrub(h=>{const r=i.parentNode.getBoundingClientRect();if(r.bottom<0||r.top>h)return;i.style.transform='translateY('+((r.top+r.height/2-h/2)/(h+r.height)*-14).toFixed(2)+'%) scale(1.16)'}))}
