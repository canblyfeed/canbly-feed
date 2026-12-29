# 사용: python3 build.py
#  out/index.html + out/img : 미리보기 (다섯 페이지를 #about 같은 주소로 오간다)
#  out/아임웹_코드/*.txt    : 아임웹 페이지마다 코드 위젯 하나에 붙여 넣을 코드 (사진 포함)
import io,os,re,json,base64
from PIL import Image,ImageOps
H=os.path.dirname(os.path.abspath(__file__));B=os.path.dirname(H);O=B+'/out';P=B+'/photos/v2/'
rd=lambda n:open(f'{H}/{n}').read()
def op(n):
    im=Image.open(P+n).convert('RGB')
    if n=='sofa.png': im.paste(im.crop((560,470,600,528)).resize((1,1)).resize((190,274)),(558,258))
    return im
def crop(im,r,cy=.5):
    w,h=im.size
    if w/h>r: n=round(h*r);x=(w-n)//2;return im.crop((x,0,x+n,h))
    n=round(w/r);y=round((h-n)*cy);return im.crop((0,y,w,y+n))
S=[('lobby1','lobby1.jpg',1.5,.5),('living','living.jpg',1.5,.6),('office','office.jpg',1.5,.5),('hotel','hotel.jpg',1.5,.5),('sofa','sofa.png',1.5,.5),('lobby2','lobby2.jpg',1.5,.5),('bed','bed.jpg',1.5,.75),('desk','desk.jpg',1.5,.5),('kitchen','kitchen.jpg',1.5,.62),('cafe','cafe.jpg',1.5,.72),('shop','shop.jpg',1.5,.8),('tape','tape.jpg',1.5,.5),('gray','gray.jpg',1.2,.7),('dark','dark.jpg',1.6,.7)]
F={};D={}
os.makedirs(O+'/아임웹_코드',exist_ok=True)
def enc(im,w,q):
    im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS);f=io.BytesIO();im.save(f,'WEBP',quality=q,method=6);return f.getvalue()
for k,n,r,c in S:
    im=crop(op(n),r,c)
    if k in('gray','dark'): im=ImageOps.colorize(im.convert('L'),'#0f1512','#f5f6f5',mid='#8a908c')
    open(f'{O}/img/{k}.webp','wb').write(enc(im,min(1700,im.width),80));F[k]=f'img/{k}.webp'
    D[k]='data:image/webp;base64,'+base64.b64encode(enc(im,760 if k=='dark' else 980,60)).decode().replace('//','/%2F')
FONT='<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css">\n'
PG=['home','about','service','project','contact'];KO=dict(home='메인',about='회사소개',service='하는일',project='만든공간',contact='문의하기')
WORK=['lobby1','living','office','hotel','sofa','lobby2','bed','desk','kitchen','cafe','shop']
USE=dict(home=WORK+['gray','dark'],about=['tape'],service=['sofa','office','lobby2','shop'],project=WORK,contact=[])
foot=rd('foot.html')
def body(p):
    s=rd(f'pages/{p}.html')
    if p=='contact': s+='<section class="j-cta j-bare"><div class="j-w">'+foot+'</div></section>'
    elif p!='home': s+=rd('cta.html').replace('{{foot}}',foot)
    return s
def link(s,web):
    s=re.sub(r'~home/([\w-]+)',(r'/#\1' if web else r'#\1'),s)
    return re.sub(r'~(home|about|service|project|contact)\b',lambda m:('/' if m[1]=='home' else '/'+m[1]) if web else '#'+m[1],s)
def make(ps,img,web):
    base='/project' if web else ''
    L=dict(space=base+'#space-',kind=base+'#kind-',project='/project' if web else '#project')
    h='<style>\n'+rd('style.css')+'</style>\n<div id="jd">\n'+rd('head.html')
    h+=''.join(f'<div class="j-pg" data-p="{p}"'+('' if web or p=='home' else ' hidden')+f'>{body(p)}</div>\n' for p in ps)+'</div>\n<script>\n{\n'
    js=rd('common.js').replace('__IMG__',json.dumps(img)).replace('__LINK__',json.dumps(L))
    js+=''.join((rd(f'pages/{p}.js') if rd(f'pages/{p}.js').startswith('{') else '{'+rd(f'pages/{p}.js')+'}')+'\n' for p in ps)
    js+=(f"nav.querySelector('[data-m={ps[0]}]')?.setAttribute('aria-current','page');paint();\n" if web else rd('router.js'))
    return FONT+link(h,web)+js+'}\n</script>\n'
for p in PG:
    c=make([p],{k:D[k] for k in USE[p]},True)
    assert len(c)<950000 and '/*' not in c and '<!--' not in c,(p,len(c))
    open(f'{O}/아임웹_코드/{KO[p]}.txt','w').write(c);print(p,len(c))
open(O+'/index.html','w').write('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>고요담 인테리어</title><meta name="claude:search" content="인테리어 업체의 예시 홈페이지. 메인, 회사 소개, 하는 일, 만든 공간, 문의하기 다섯 페이지로 되어 있다. 연한 초록 첫 화면에 굵은 선 로고가 그려지고, 큰 공간 사진, 공간별 자세히 보기, 싱크대 높이 재 보기, 견적서, 공사 일정, 상담 신청이 들어 있다."><style>:root{color-scheme:light}body{margin:0;background:#fff}</style></head><body>\n'+make(PG,F,False)+rd('hot.html')+'</body></html>')
