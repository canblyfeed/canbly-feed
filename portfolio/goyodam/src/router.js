const PG=[...Q('.j-pg')],go=first=>{const h=location.hash.slice(1);let p='home',el=null;if(/^(space|kind)-/.test(h))p='project';else if(PG.some(g=>g.dataset.p===h))p=h;else if(h&&(el=document.getElementById(h)))p=el.closest('.j-pg')?.dataset.p||'home';
const old=PG.find(g=>!g.hidden)?.dataset.p;PG.forEach(g=>g.hidden=g.dataset.p!==p);Q('#jd-menu a').forEach(a=>a.dataset.m===p?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
if(el)el.scrollIntoView();else if(first!==true&&(old!==p||h===p))scrollTo(0,0);paint()};
addEventListener('hashchange',go);go(true);
