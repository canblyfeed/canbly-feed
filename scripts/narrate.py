"""릴스 나레이션 만들기: <폴더>/reel.json의 narration -> <폴더>/voice.wav
usage: pip install supertonic 후 python3 scripts/narrate.py <폴더>

narration은 [시작 초, 끝 초, 문장] 목록이다. 네 번째 값이 있으면 소리로는 그 글을 읽는다(영문 약자, 숫자). ' / '는 자막을 끊는 자리이고 읽지 않는다.
reel.json에 speed가 있으면(예: 1.3) 그 빠르기로 읽고, 앞 문장이 끝나자마자 다음 반 박자에 이어 붙인다. 이때 narration의 초는 새로 적힌다.
없으면 말의 길이를 정한 시간에 가깝게 맞춘 뒤 제자리에 놓는다. 끝나면 talk.py의 cues와 맞는지 확인한다.
목소리는 수퍼톤 Supertonic 3(무료, OpenRAIL-M). 발행할 때 캡션에 AI 음성이라고 꼭 적는다(이용 조건)
"""
import sys,json,os
import numpy as np,soundfile as sf
from supertonic import TTS
SR=44100
def trim(w):
    w=np.squeeze(w);k=441;e=np.sqrt((w[:len(w)//k*k].reshape(-1,k)**2).mean(1));i=np.where(e>.012)[0];return w[max(0,i[0]-3)*k:(i[-1]+6)*k].copy()
def main(d):
    r=json.load(open(f'{d}/reel.json',encoding='utf-8'));tts=TTS();style=tts.get_voice_style(voice_name=r.get('voice','F2'));out=np.zeros(int(SR*(r['cues']['stop']+60)));v0=r.get('speed');h=30/r.get('bpm',120);end=0
    for k,(a,b,*s) in enumerate(r['narration']):
        def say(v):np.random.seed(k);return trim(tts.synthesize(s[-1].replace(' / ',' '),voice_style=style,lang='ko',total_steps=10,speed=v)[0])
        w=say(v0) if v0 else say(float(np.clip(len(say(1.0))/SR/(b-a),.88,1.2)));f=int(.008*SR);w[:f]*=np.linspace(0,1,f);w[-f:]*=np.linspace(1,0,f);a=max(0,np.ceil((end+.02)/h))*h+.03 if v0 and k else a;i=int(a*SR);out[i:i+len(w)]+=w;end=a+len(w)/SR;r['narration'][k][:2]=[round(a,3),round(end,3)] if v0 else [r['narration'][k][0],b]
        print(f'{a:5.2f}~{a+len(w)/SR:5.2f} {s[0]}')
    if v0:r['cues']['stop']=round(end+1.2,2);json.dump(r,open(f'{d}/reel.json','w',encoding='utf-8'),ensure_ascii=False)
    sf.write(f'{d}/voice.wav',out[:int(SR*r['cues']['stop'])],SR)
if __name__=='__main__':main(os.path.abspath(sys.argv[1]))
