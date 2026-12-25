let n=0;
document.querySelectorAll('body *').forEach(b=>{
  const k=[...b.children].filter(e=>e.offsetWidth>80&&e.offsetHeight>80);
  if(k.length>2&&k.every(e=>e.tagName==k[0].tagName&&Math.abs(e.offsetTop-k[0].offsetTop)<8)){
    n++;k.forEach(e=>e.style.outline='6px solid #ff7a00')}
});
`반복된 상자 묶음 ${n}개`
