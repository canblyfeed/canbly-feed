# 사용: python3 build.py  →  ../out/<이름>/index.html + img/
import os,re,json,base64,sys
from PIL import Image,ImageFilter,ImageEnhance,ImageChops
H=os.path.dirname(os.path.abspath(__file__));B=os.path.dirname(H);P=B+'/photos/';BATH=os.path.dirname(B)+'/bath/'
rd=lambda n:open(H+'/'+n).read()
def crop(im,r,cy=.5,cx=.5):
    w,h=im.size
    if w/h>r: n=round(h*r);x=round((w-n)*cx);return im.crop((x,0,x+n,h))
    n=round(w/r);y=round((h-n)*cy);return im.crop((0,y,w,y+n))
AR='<svg viewBox="0 0 22 22" aria-hidden="true"><path d="M2 11h18M14.500 5.500 20 11l-5.500 5.500"/></svg>'
S=json.loads(rd('sites.json'))
for k,s in S.items():
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
    O=f'{B}/out/{k}';os.makedirs(O+'/img',exist_ok=True)
    for n,(src,r,cy,w) in s['img'].items():
        f=f'{O}/img/{n}.webp'
        if os.path.exists(f): continue
        im=Image.open(BATH+src[5:] if src.startswith('bath:') else P+src)
        if r:
            im=im.convert('RGB');im=crop(im,r,cy);w=min(w,im.width);im=im.resize((w,round(w/r)),Image.LANCZOS)
        im.save(f,'WEBP',quality=74,method=6)
    if k=='ongyeol' and not os.path.exists(O+'/img/dust.webp'):
        im=Image.open(O+'/img/room.webp').convert('RGB');g=ImageEnhance.Color(im).enhance(.25).filter(ImageFilter.GaussianBlur(5))
        g=Image.blend(g,Image.new('RGB',g.size,'#aaa79f'),.46)
        n=Image.effect_noise((g.width//6,g.height//6),90).resize(g.size,Image.BICUBIC).filter(ImageFilter.GaussianBlur(7)).convert('RGB')
        g=ImageChops.overlay(g,Image.blend(Image.new('RGB',g.size,'#808080'),n,.16));f=Image.effect_noise(g.size,34).convert('RGB');g=Image.blend(g,ImageChops.overlay(g,f),.5);g=g.resize((1400,round(1400*g.height/g.width)));g.save(O+'/img/dust.webp',quality=50,method=6)
    h=rd(k+'.html');css,body,js=re.match(r'(?s)<style>(.*?)</style>(.*)<script>(.*?)</script>',h).groups()
    v=';'.join(f'--{a}:{b}' for a,b in s['c'].items())
    paths=''.join(f'<path d="{p}"/>' for p in s['mark']);vb=s['vb']
    logo=f'<svg viewBox="{vb}" aria-hidden="true"><g class="mk">{paths}</g></svg>'
    nav=f'<header class="nav"><div class="w"><a class="logo" href="#top" aria-label="{s["name"]} 처음으로">{logo}</a><nav class="menu">'+''.join(f'<a href="#{a}">{b}</a>' for a,b in s['menu'])+'</nav><button class="bg" aria-label="메뉴" aria-expanded="false"><i></i><i></i></button></div></header>'
    foot=f'<div class="ft">{logo}<p>{s["name"]}은 포트폴리오로 만든 예시 홈페이지입니다. {s["foot"]}</p></div>'
    form=f'''<div class="r"><form class="fm" novalidate><label><span>이름</span><input id="f-n" name="n" autocomplete="name" maxlength="20" placeholder="홍길동"></label><label><span>전화번호</span><input id="f-t" name="t" type="tel" inputmode="tel" autocomplete="tel" maxlength="14" placeholder="010-0000-0000"></label><label><span>{s['ask'][0]}</span><textarea id="f-m" name="m" maxlength="300" placeholder="{s['ask'][1]}"></textarea></label><p class="er" role="alert"></p><button class="bt" type="submit" style="margin-top:0"><span>{s['ask'][2]}</span>{AR}</button></form><div class="ok" tabindex="-1" hidden><h3>이렇게 전달됩니다</h3><p class="m"></p><p class="s">예시 홈페이지라서 실제로 보내지 않았고, 저장하지도 않았습니다.</p><button class="bt" type="button"><span>다시 적기</span>{AR}</button></div></div>'''
    for a,b in (('{{AR}}',AR),('{{FORM}}',form),('{{FOOT}}',foot),('{{MARK}}',f'<g class="mk">{paths}</g>'),('{{VB}}',vb)): body=body.replace(a,b)
    body=re.sub(r'\[\[(\w+)\]\]',r'img/\1.webp',body);js=re.sub(r'\[\[(dust|shade)\]\]',lambda m:'data:image/webp;base64,'+base64.b64encode(open(O+'/img/'+m[1]+'.webp','rb').read()).decode(),js);js=re.sub(r'\[\[(\w+)\]\]',r'img/\1.webp',js)
    c=f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{s["title"]}</title><meta name="claude:search" content="{s["about"]}"><link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css"><style>:root{{color-scheme:light}}body{{margin:0;background:#fff}}#pf{{{v}}}\n{rd("base.css")}{css}</style></head><body><div id="pf"><span id="top"></span>{nav}{body}</div><script>(()=>{{{rd("base.js")}{js}}})()</script>{rd("hot.html")}</body></html>'
    c=c.replace('{{{v}}}',v)
    open(O+'/index.html','w').write(c);print(k,len(c),sum(os.path.getsize(f'{O}/img/{x}') for x in os.listdir(O+'/img'))//1000,'KB')
