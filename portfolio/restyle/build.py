# 원래 홈페이지의 순서·배치·문구·사진·기능은 두고 디자인만 바꾼 시안 4개를 만든다. python3 build.py
import re,io,os,base64,glob
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));P=H+'/photos/'
def pic(k):
    side=k[-1] if k.startswith('c_ba') else ''
    im=Image.open(glob.glob(P+(k[:-1] if side else k)+'.*')[0]);al=im.mode in('RGBA','LA','P') and k in('c_l1','c_l2','t_l1','t_l2','t_l3','t_p','v_r','m_l','m_r')
    im=im.convert('RGBA' if al else 'RGB');w,h=im.size
    if side:im=im.crop((0,0,w//2-4,h) if side=='l' else (w//2+4,0,w,h))
    if k in('c_hero','t_h1','t_h2','t_h3','t_f','m_h1','m_h2','m_i') or k.startswith('v_') and k!='v_r':mx=1800
    elif al:mx=600
    else:mx=1000
    im.thumbnail((mx,4000),Image.LANCZOS);f=io.BytesIO();im.save(f,'WEBP',quality=88 if al else 78,method=6);return 'data:image/webp;base64,'+base64.b64encode(f.getvalue()).decode()
os.makedirs(H+'/out',exist_ok=True)
for n,d in {'clean':'청소업체 온결클린 홈페이지 시안. 작업 전후 사진을 밀어 비교하고, 네 가지 약속과 순서를 본 뒤 견적을 신청하는 화면.','tax':'새온세무회계 홈페이지 시안. 바뀌는 첫 화면, 일하는 방식, 서비스 여섯 가지, 세금 일정, 상담 신청이 있는 화면.','villa':'헤븐 풀빌라 홈페이지 시안. 화면 가득한 사진 다섯 장을 한 장씩 넘겨 보는 예약 안내 화면.','clinic':'도해울 의원 홈페이지 시안. 의료진 소개, 진료과목, 진료 시간이 있는 화면.'}.items():
    s=open(f'{H}/{n}.html').read();i=s.index('<style>')
    s=s[:i]+'<meta name="description" content="'+d+'"><link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css"><style>'+open(H+'/base.css').read()+open(H+'/motion.css').read()+s[i+7:]
    s=s.replace('</style>\n','</style></head><body>\n',1)
    s=s.replace('<script>','<script>'+open(H+'/motion.js').read()+'</script>\n<script>',1)
    s=re.sub(r'\{\{(\w+)\}\}',lambda m:pic(m[1]),s)
    s='<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+s+'<script>'+open(H+'/base.js').read()+'</script></body></html>'
    os.makedirs(f'{H}/out/{n}',exist_ok=True);open(f'{H}/out/{n}/index.html','w').write(s);print(n,len(s)//1024,'KB')
