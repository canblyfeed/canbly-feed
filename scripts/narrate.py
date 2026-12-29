"""릴스 나레이션 만들기: <폴더>/reel.json의 narration -> <폴더>/voice.wav
usage: pip install supertonic 후 python3 scripts/narrate.py <폴더>

narration은 [시작 초, 끝 초, 문장] 목록이다. 네 번째 값이 있으면 소리로는 그 글을 읽는다(영문 약자, 숫자). ' / '는 자막을 끊는 자리이고 읽지 않는다.
말의 길이를 정한 시간에 가깝게 맞춘 뒤 제자리에 놓는다. 끝나면 talk.py의 cues와 맞는지 확인한다.
목소리는 수퍼톤 Supertonic 3(무료, OpenRAIL-M). 발행할 때 캡션에 AI 음성이라고 꼭 적는다(이용 조건)
"""
import sys,json,os
import numpy as np,soundfile as sf
from supertonic import TTS
SR=44100
def trim(w):
    w=np.squeeze(w);k=441;e=np.sqrt((w[:len(w)//k*k].reshape(-1,k)**2).mean(1));i=np.where(e>.012)[0];return w[max(0,i[0]-3)*k:(i[-1]+6)*k].copy()
def main(d):
    r=json.load(open(f'{d}/reel.json',encoding='utf-8'));tts=TTS();style=tts.get_voice_style(voice_name=r.get('voice','F2'));out=np.zeros(int(SR*r['cues']['stop']))
    for k,(a,b,*s) in enumerate(r['narration']):
        def say(v):np.random.seed(k);return trim(tts.synthesize(s[-1].replace(' / ',' '),voice_style=style,lang='ko',total_steps=10,speed=v)[0])
        w=say(float(np.clip(len(say(1.0))/SR/(b-a),.88,1.2)));f=int(.008*SR);w[:f]*=np.linspace(0,1,f);w[-f:]*=np.linspace(1,0,f);i=int(a*SR);out[i:i+len(w)]+=w[:len(out)-i]
        print(f'{a:5.2f}~{a+len(w)/SR:5.2f} {s[0]}')
    sf.write(f'{d}/voice.wav',out,SR)
if __name__=='__main__':main(os.path.abspath(sys.argv[1]))
