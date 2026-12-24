"""새 형식 릴스: reels/<날짜>/reel.json -> reel.mp4 + check.jpg (2026-12-28부터)
usage: python3 scripts/reel_web.py reels/2026-12-28

장면(type): card(명함) chat(말풍선) rows(목록) url(주소창) site(휴대폰 화면) cta(댓글 유도). 모양과 움직임은 template/reel/reel.html
제목은 줄바꿈 \\n, 강조는 *글자*. 소리는 여기서 직접 만든 효과음과 배경음이라 저작권 걱정이 없다
"""
import sys,os,json,subprocess,wave
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));FPS=30;SR=44100

def sound(beats,path):
    T=sum(b['dur'] for b in beats);out=np.zeros(int(SR*T)+SR);rng=np.random.default_rng(7)
    def add(t,s,v):
        i=int(t*SR);n=min(len(s),len(out)-i)
        if n>0:out[i:i+n]+=s[:n]*v
    def tone(f,d,k):x=np.arange(int(SR*d))/SR;return np.sin(2*np.pi*f*x)*np.exp(-x*k)*np.minimum(1,x*400)
    def kick():x=np.arange(int(SR*.22))/SR;return np.sin(2*np.pi*(48*x+9*(1-np.exp(-x*32))))*np.exp(-x*17)
    def noise(d,k):x=np.arange(int(SR*d))/SR;return np.diff(rng.normal(size=len(x)),prepend=0)*np.exp(-x*k)
    step=.5  # 120BPM
    chords=[(220,261.6,329.6),(174.6,220,261.6),(130.8,196,261.6),(196,246.9,293.7)]
    for i in range(int(T/step)):
        t=i*step;add(t,kick(),.30);add(t+step/2,noise(.05,90),.035)
        if i%4==0:
            for f in chords[i//4%4]:add(t,tone(f,1.9,1.6),.05)
        add(t+step/2,tone(chords[i//4%4][i%3]*2,.4,9),.05)
    t=0
    for n,b in enumerate(beats):
        if n:add(t,noise(.09,45),.10)
        if b['type']=='chat':
            for m in b['msgs']:add(t+m['at'],tone(880 if m.get('me') else 1175,.16,26),.22)
        if b['type']=='rows':
            for i in range(len(b['rows'])):add(t+.15+i*.3,tone(520,.12,32),.2)
        typed={'url':(b.get('url',''),.1,32),'cta':(b.get('type_text',''),.5,9),'card':(b.get('url',''),.15,45)}.get(b['type'])
        if typed:
            for i in range(0,len(typed[0]),2):add(t+typed[1]+i/typed[2],noise(.02,260),.16)
        if b.get('ring'):add(t+.3,tone(1568,.3,14),.16)
        t+=b['dur']
    out=out[:int(SR*T)];f=int(SR*.5);out[-f:]*=np.linspace(1,0,f);out=np.tanh(out*1.3);out*=.7/np.abs(out).max()
    with wave.open(path,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes())

def main(folder):
    js=os.path.join(folder,'reel.json');beats=json.load(open(js,encoding='utf-8'))['beats'];wav=os.path.join(folder,'sound.tmp.wav');tmp=os.path.join(folder,'reel.tmp.mp4')
    sound(beats,wav)
    shot=subprocess.Popen(['node',os.path.join(R,'template/reel/shot.js'),js,str(FPS)],stdout=subprocess.PIPE)
    enc=subprocess.run(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-','-i',wav,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-c:v','libx264','-crf','18','-preset','medium','-profile:v','high','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',tmp],stdin=shot.stdout)
    shot.stdout.close()
    if shot.wait() or enc.returncode:sys.exit('렌더링 실패')
    os.replace(tmp,os.path.join(folder,'reel.mp4'));os.remove(wav)
    ends=np.cumsum([b['dur'] for b in beats]);sel='+'.join(f"eq(n,{int(e*FPS)-3})" for e in ends)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',os.path.join(folder,'reel.mp4'),'-vf',f"select='{sel}',scale=360:-1,tile={(len(ends)+1)//2}x2",'-frames:v','1',os.path.join(folder,'check.jpg')],check=True)
    print(f'{folder}/reel.mp4: {ends[-1]:.1f}초, 장면 {len(beats)}개')
if __name__=='__main__':main(os.path.abspath(sys.argv[1]))
