"""인스타 연결과 토큰 발급일을 점검한다. 읽기만 하고 아무것도 올리지 않는다."""
import os,sys,json,datetime,urllib.request,urllib.parse,urllib.error
KST=datetime.timezone(datetime.timedelta(hours=9))
IG=os.environ.get('IG_USER_ID',''); TOKEN=os.environ.get('IG_ACCESS_TOKEN','')
if not (IG and TOKEN): print('IG_USER_ID 또는 IG_ACCESS_TOKEN 시크릿이 없습니다'); sys.exit(1)
BASE=f"https://{os.environ.get('GRAPH_HOST') or 'graph.facebook.com'}/{os.environ.get('GRAPH_VERSION') or 'v23.0'}"
def get(path,**params):
    params['access_token']=TOKEN
    try:
        with urllib.request.urlopen(f'{BASE}/{path}?'+urllib.parse.urlencode(params),timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: print('API 오류:',e.read().decode()); sys.exit(1)
print('계정 @'+get(IG,fields='username')['username'])
print('발행 권한 확인:',get(f'{IG}/content_publishing_limit',fields='quota_usage').get('data'))
issued=datetime.date.fromisoformat(open('.github/ig-token-issued.txt').read().strip())
age=(datetime.datetime.now(KST).date()-issued).days
print(f'토큰 발급 {issued}, {age}일 지남 (60일이면 만료)')
if age>=50: print('새 토큰을 만들어 IG_ACCESS_TOKEN을 바꾸고 .github/ig-token-issued.txt 날짜를 고쳐 주세요'); sys.exit(1)
