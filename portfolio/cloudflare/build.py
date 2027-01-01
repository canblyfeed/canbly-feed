# 시안 5개를 클라우드플레어에 올릴 폴더로 바꾼다. 글 속에 든 사진을 파일로 꺼내 빨리 뜨게 한다. python3 build.py bath-kitchen 처럼 이름을 주면 그곳만 만든다
import re,os,base64,hashlib,json,shutil,urllib.parse,mimetypes
H=os.path.dirname(os.path.abspath(__file__));R=H+'/../restyle/out/'
S={'bath-kitchen':H+'/../bath/clean/index.html','ongyeol-clean':R+'clean/index.html','saeon-tax':R+'tax/index.html','heaven-villa':R+'villa/index.html','dohaeul-clinic':R+'clinic/index.html'}
import sys
for n,p in S.items():
    if sys.argv[1:] and n not in sys.argv[1:]:continue
    s=open(p).read();d=f'{H}/{n}';os.makedirs(d+'/i',exist_ok=True)
    def f(m):
        b=base64.b64decode(urllib.parse.unquote(m[2]));h=hashlib.sha256(b).hexdigest()[:12]+'.'+m[1].replace('jpeg','jpg');open(f'{d}/i/{h}','wb').write(b);return '/i/'+h
    s=re.sub(r'data:image/(webp|png|jpeg);base64,([A-Za-z0-9+/=%]+)',f,s);assert 'base64' not in s
    s=s.replace('</title>','</title><meta name="robots" content="noindex"><link rel="icon" href="data:,">',1)
    if n=='heaven-villa':
        a='</p></div></section></main>';assert s.count(a)==1;s=s.replace(a,'</p></div><p class="vx">포트폴리오용 가상 사이트입니다</p></section></main>').replace('.dt{position:fixed','.v .vx{position:absolute;z-index:2;left:0;right:0;bottom:22px;margin:0;font-size:13px}.dt{position:fixed',1)
    if n=='dohaeul-clinic':
        a='Icons by icon8</p>';assert s.count(a)==1;s=s.replace(a,a[:-4]+'<br>포트폴리오용 가상 사이트입니다</p>')
    open(d+'/index.html','w').write(s)
    man={}
    for r,_,F in os.walk(d):
        for x in F:
            q=r+'/'+x;b=open(q,'rb').read();man['/'+os.path.relpath(q,d)]={'hash':hashlib.sha256(b+n.encode()).hexdigest()[:32],'size':len(b)}
    json.dump(man,open(f'/tmp/cs/man_{n}.json','w'));print(n,len(man),sum(v['size'] for v in man.values())//1024,'KB',man['/index.html']['size']//1024)
