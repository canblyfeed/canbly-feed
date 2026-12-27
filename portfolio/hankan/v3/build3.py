# 사진과 아이콘을 줄여 넣고 아임웹 코드와 미리보기 파일을 만든다.
# 사용: python3 build3.py <tint.py로 만든 폴더> <icons_anim.py로 그린 장면 폴더(이름별 24장)>
import sys,io,re,json,base64,os
from PIL import Image,ImageEnhance
T,A=sys.argv[1:3];H=os.path.dirname(os.path.abspath(__file__));B=os.path.dirname(H);P=B+'/photos/';out=B+'/v3';os.makedirs(out+'/img',exist_ok=True);M={}
def put(k,im,w,q):
    im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS) if w else im;f=io.BytesIO();im.save(f,'WEBP',quality=q,method=6);b=f.getvalue();open(f'{out}/img/{k}.webp','wb').write(b);M[k]='data:image/webp;base64,'+re.sub('//','/%2F',base64.b64encode(b).decode())
op=lambda p:Image.open(p).convert('RGB')
put('hero',op(P+'hero.jpg'),1480,80);put('old',op(P+'old.png'),1600,72);put('new',op(P+'new.jpg'),1600,76);put('drip',op(P+'drip.jpg'),1300,78)
put('basin',op(P+'basin.jpg'),480,78);put('kitchen',op(P+'kitchen.jpg'),480,78);put('base',op(P+'tile.jpg'),1500,78)
for n in 'w_green w_blue w_pink w_gray f_light'.split():put(n,Image.open(f'{T}/{n}.png'),1500,68)
for n in 'tile drain fan toilet tub faucet sink shelf'.split():
    c=Image.new('RGBA',(24*220,220))
    for i in range(24):
        im=Image.open(f'{A}/{n}/{i:02d}.png').convert('RGBA');im=ImageEnhance.Color(im).enhance(1.35);c.paste(im.resize((220,220),Image.LANCZOS),(i*220,0))
    put('i_'+n,c,0,60)
s=open(H+'/page3.html').read().replace('__IMG__',json.dumps(M))
code='<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css">\n'+s
assert '/*' not in code and '<!--' not in code
open(out+'/아임웹_코드.txt','w').write(code)
open(out+'/index.html','w').write('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>욕실주방 고치는집</title><meta name="claude:search" content="욕실과 주방을 고치는 가게의 예시 홈페이지. 움직이는 아이콘으로 불편한 곳 찾기, 고치기 전과 후 사진 밀어 보기, 타일 색 고르기, 예상 금액 계산과 문의하기가 들어 있는 초록색 화면."><style>body{margin:0}</style></head><body>\n'+code+'</body></html>')
print(len(code),{k:len(v)//1000 for k,v in M.items()})
