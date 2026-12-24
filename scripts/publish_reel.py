"""오늘(한국 시간) reels/<날짜>/reel.mp4 를 인스타 릴스로 발행한다. GitHub Actions에서 실행.
필요한 Secrets: IG_USER_ID, IG_ACCESS_TOKEN / 선택 Variables: GRAPH_HOST, GRAPH_VERSION
"""
import os,sys,json,time,datetime,subprocess,urllib.request,urllib.parse
KST=datetime.timezone(datetime.timedelta(hours=9))
START='2026-12-28'  # 새 형식 릴스 시작일. 이보다 앞선 날짜의 예전 릴스는 발행하지 않는다
WINDOW=(datetime.time(20,0),datetime.time(23,30))  # 예약 실행이 실제로 올리는 시간 (한국 시간)
now=datetime.datetime.now(KST); today=now.date()
dry=os.environ.get('DRY_RUN','false').lower()=='true'
date=os.environ.get('POST_DATE') or today.isoformat()
if os.environ.get('EVENT_NAME')=='schedule':
    # 예약은 자주 밀리거나 빠지므로 하루에 여러 번 실행된다. 시간대 밖이면 그냥 끝내고, 어제 못 올린 편이 있으면 먼저 올린다
    if not WINDOW[0]<=now.time()<=WINDOW[1]: print(f'발행 시간대가 아닙니다 ({now:%H:%M})'); sys.exit(0)
    yesterday=(today-datetime.timedelta(days=1)).isoformat()
    if yesterday>=START and os.path.exists(f'reels/{yesterday}/reel.mp4') and not os.path.exists(f'reels/{yesterday}/published.json'): date=yesterday
if date<START and not dry: print(f'{date}: {START} 이전 릴스는 발행하지 않습니다'); sys.exit(0)
folder=f'reels/{date}'
if not os.path.exists(f'{folder}/reel.mp4'): print(f'{folder}/reel.mp4 없음: 오늘 발행할 릴스가 없습니다'); sys.exit(0)
if os.path.exists(f'{folder}/published.json') and not dry: print(f'{folder} 이미 발행됨'); sys.exit(0)
# 캔블리님 허락(approved.txt)이 있는 편만 발행한다. 허락은 22시 확인 알림 대화에서 받는다
AUTO=os.path.exists('.github/auto-publish.txt')  # 이 파일이 있으면 허락 없이 자동 발행 (2026-12-06 마케팅 도서관 전환)
if not dry and not AUTO and not os.path.exists(f'{folder}/approved.txt'): print(f'{folder}: 허락(approved.txt)이 없어 발행하지 않습니다'); sys.exit(0)
# 허락이 23시 전에 들어오면(push) 기다렸다가 23시 예약 실행에서 올린다. 23시가 지나서 허락하면 바로 올린다
if os.environ.get('EVENT')=='approved_push' and datetime.datetime.now(KST).time()<datetime.time(22,55): print('발행 시간(23:00) 전이라 예약 실행을 기다립니다'); sys.exit(0)
caption=open(f'{folder}/caption.txt',encoding='utf-8').read().strip()
assert len(caption)<=2200,'캡션이 2200자를 넘습니다'
repo=os.environ['GITHUB_REPOSITORY']; sha=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()  # 실제로 받은 커밋 (예약이 밀리면 GITHUB_SHA는 옛 커밋일 수 있다)
# 영상 주소 후보: GitHub raw(application/octet-stream) → 실패하면 jsDelivr(video/mp4)
urls=[f'https://raw.githubusercontent.com/{repo}/{sha}/{folder}/reel.mp4',f'https://cdn.jsdelivr.net/gh/{repo}@{sha}/{folder}/reel.mp4']
print(f'{date}: {folder}/reel.mp4')
IG=os.environ.get('IG_USER_ID',''); TOKEN=os.environ.get('IG_ACCESS_TOKEN','')
if not (IG and TOKEN): print('IG_USER_ID 또는 IG_ACCESS_TOKEN 시크릿이 없습니다'); sys.exit(1)
BASE=f"https://{os.environ.get('GRAPH_HOST') or 'graph.facebook.com'}/{os.environ.get('GRAPH_VERSION') or 'v23.0'}"
def call(method,path,**params):
    params['access_token']=TOKEN; data=urllib.parse.urlencode(params).encode(); u=f'{BASE}/{path}'
    req=urllib.request.Request(u,data=data,method='POST') if method=='POST' else urllib.request.Request(u+'?'+data.decode())
    try:
        with urllib.request.urlopen(req,timeout=90) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        print('API 오류:',e.read().decode()); raise
def wait(cid):
    for _ in range(60):  # 영상 처리: 최대 10분
        s=call('GET',cid,fields='status_code,status')
        if s.get('status_code')=='FINISHED': return
        if s.get('status_code') in ('ERROR','EXPIRED'): raise RuntimeError(f"{cid} 상태 {s}")
        time.sleep(10)
    raise RuntimeError(f'{cid} 처리 시간 초과')
me=call('GET',IG,fields='username'); print(f"계정 @{me.get('username')}")
def record(mid,link):
    json.dump({'media_id':mid,'permalink':link,'published_at':datetime.datetime.now(KST).isoformat()},open(f'{folder}/published.json','w'),ensure_ascii=False,indent=1)
if not dry:  # 올라갔는데 기록만 실패한 경우, 다음 예약 실행이 같은 릴스를 또 올리지 않게 막는다
    for m in call('GET',f'{IG}/media',fields='id,caption,permalink',limit='10').get('data',[]):
        if (m.get('caption') or '').strip()==caption: record(m['id'],m.get('permalink')); print('이미 올라간 릴스라 기록만 남깁니다:',m.get('permalink')); sys.exit(0)
cid=None
for i,url in enumerate(urls):
    print('업로드 시도:',url)
    try:
        cid=call('POST',f'{IG}/media',media_type='REELS',video_url=url,caption=caption,share_to_feed='true')['id']; wait(cid); break
    except Exception as e:
        print('실패:',e); cid=None
        if i==len(urls)-1: raise
if dry: print('DRY_RUN: 영상 업로드·처리까지 정상 (실제 발행은 하지 않음)'); sys.exit(0)
mid=call('POST',f'{IG}/media_publish',creation_id=cid)['id']
record(mid,None)  # 주소 조회가 실패해도 발행 기록은 남긴다
link=call('GET',mid,fields='permalink').get('permalink'); record(mid,link)
print('발행 완료:',link)
