# 그림을 줄여 넣고 아임웹 코드와 미리보기 파일을 만든다. 사용: python3 build2.py <all2.sh로 그린 폴더> <old.png가 있는 폴더>
import sys,io,re,json,base64,os
from PIL import Image,ImageEnhance
F,I=sys.argv[1:3];H=os.path.dirname(os.path.abspath(__file__));out=os.path.dirname(H)+'/v2';os.makedirs(out+'/img',exist_ok=True);M={}
def put(k,p,w,q,alpha=False):
    im=Image.open(p).convert('RGBA' if alpha else 'RGB');im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS);im=ImageEnhance.Color(im).enhance(1.35) if k[:2]=='i_' else ImageEnhance.Brightness(im).enhance(1.13) if k=='letters' else im;f=io.BytesIO();im.save(f,'WEBP',quality=q,method=6);b=f.getvalue();open(f'{out}/img/{k}.webp','wb').write(b);M[k]='data:image/webp;base64,'+re.sub('//','/%2F',base64.b64encode(b).decode())
def crop(p):
    im=Image.open(p).convert('RGBA');im=im.crop(im.getbbox());s=max(im.size);c=Image.new('RGBA',(s,s));c.paste(im,((s-im.width)//2,(s-im.height)//2));q='/tmp/_c.png';c.save(q);return q
put('wall',F+'/wall.png',2200,76);put('letters',F+'/letters.png',1000,78);put('broken',F+'/broken.png',400,82);put('bed',F+'/bed.png',400,82);put('old',I+'/old.png',1200,78);put('sink',F+'/sink.png',1100,80)
for w in 'white green blue pink gray'.split():
    for f in('light','dark'):put(w+'_'+f,F+f'/{w}_{f}.png',1200,78)
s=open(H+'/page2.html').read().replace('__IMG__',json.dumps(M))
code=''.join(f'<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/{p}.css">\n' for p in('do-hyeon@6.0.0/400','ibm-plex-sans-kr@6.0.0/400','ibm-plex-sans-kr@6.0.0/500','ibm-plex-sans-kr@6.0.0/600'))+s
assert '/*' not in code and '<!--' not in code
open(out+'/아임웹_코드.txt','w').write(code)
open(out+'/index.html','w').write('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>욕실주방 고치는집</title><meta name="claude:search" content="욕실과 주방을 고치는 가게의 예시 홈페이지. 불편한 곳 찾기, 고치기 전과 후 밀어 보기, 타일 색 고르기, 예상 금액 계산과 상담 신청이 들어 있는 초록색 화면."><style>body{margin:0}</style></head><body>\n'+code+'</body></html>')
print(len(code),{k:len(v)//1000 for k,v in M.items()})
