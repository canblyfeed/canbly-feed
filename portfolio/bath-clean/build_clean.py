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
