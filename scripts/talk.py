"""나레이션이 이끄는 릴스(template/reel/talk.html): <폴더>/reel.json + voice.mp3 -> reel.mp4 + check.jpg
usage: python3 scripts/talk.py <폴더>

화면은 reel.json의 cues(나레이션에서 그 말이 나오는 초)에 맞춰 바뀐다. 목소리를 새로 만들면 cues도 다시 적는다.
화면 글자는 한 번에 한 줄만 두고 설명은 목소리에 맡긴다. 배경음과 효과음은 여기서 만든 소리다.
voice.mp3는 저장소에 올리지 않는다. 일레븐랩스 무료 요금제로 만든 목소리는 상업용으로 쓸 수 없으므로 발행할 영상에는 유료 요금제로 만든 것을 쓴다
"""
import sys,os,json,subprocess,wave
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));FPS=60;SR=48000;N=4

def sound(reel,voice,path):
    c=reel['cues'];T=c['stop'];n=int(SR*(T+1));dry=np.zeros((n,2));wet=np.zeros((n,2));rng=np.random.default_rng(5)
    def add(t,s,v,pan=0,send=0):
        i=int(t*SR);m=min(len(s),n-i)
        if m<=0:return
        a=s[:m,None]*v*np.array([np.sqrt((1-pan)/2),np.sqrt((1+pan)/2)])*1.414;dry[i:i+m]+=a;wet[i:i+m]+=a*send
    x=lambda d:np.arange(int(SR*d))/SR
    def pluck(f,d=.6,b=6):t=x(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(b+k*4))/k for k in (1,2,3))*np.minimum(1,t*400)
    def pad(f,d):t=x(d);return sum(np.sin(2*np.pi*f*k*t+p) for k,p in ((1,0),(1.004,1),(.996,2)))/3*np.minimum(1,t*2)*np.minimum(1,(d-t)*2)
    def soft():t=x(.3);return np.sin(2*np.pi*(48*t+5*(1-np.exp(-t*30))))*np.exp(-t*12)
    def sweep(d,f0):
        m=int(SR*d);f=np.fft.rfftfreq(m,1/SR);s=np.fft.irfft(np.fft.rfft(rng.normal(size=m))*np.exp(-((np.log(f+1)-np.log(f0))/.55)**2),m);p=np.linspace(0,1,m);return s/np.abs(s).max()*np.sin(np.pi*p)**2
    # 배경음: 말소리를 가리지 않게 느리고 작게 (100BPM)
    ch=[(220,261.63,329.63),(174.61,220,261.63),(196,261.63,329.63),(196,246.94,293.66)];q=.6
    for i in range(int(T/q)):
        t=i*q;b=i//4%4
        if i%4==0:
            for f in ch[b]:add(t,pad(f,2.7),.035,0,.4)
        if i%2==0:add(t,soft(),.16)
        add(t,pluck(ch[b][i%3]*2),.03,[-.4,.4][i%2],.5)
    # 효과음: 화면이 바뀌는 자리에만
    for k in ('make','design','fill','swap1','swap2'):add(c[k],sweep(.5,1800),.16)
    for k in ('study','how','only','end'):add(c[k]-.15,sweep(.45,900),.12)
    for k,f in (('n1',440),('n2',493.88),('n3',659.26)):add(c[k]+.35,pluck(f,.9,4),.13,0,.5)
    add(c['n3']+.5,pluck(880,1.2,3),.12,0,.6)
    for i in range(3):add(c['color']+i*.28,pluck((523.25,659.26,783.99)[i]),.1,(-.3,0,.3)[i],.4)
    for k,f in (('title',523.25),('button',659.26),('photo',783.99),('save',880)):add(c[k],pluck(f),.1,0,.4)
    t=x(1.3);ir=rng.normal(size=(len(t),2))*np.exp(-t*4.5)[:,None];m=2**int(np.ceil(np.log2(n+len(t))))
    out=dry+np.fft.irfft(np.fft.rfft(wet,m,0)*np.fft.rfft(ir,m,0),m,0)[:n]*.035
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',voice,'-af','highpass=f=70,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2:LRA=9','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout
    v=np.zeros(n);r=np.frombuffer(raw,'<f4')[:n];v[:len(r)]=r
    # 말하는 동안 배경을 절반으로 낮춘다
    w=int(SR*.02);e=np.sqrt(np.convolve(v[:len(v)//w*w].reshape(-1,w).__pow__(2).mean(1),np.ones(15)/15,'same'));d=1-.5*np.clip(e/.03,0,1);out*=np.interp(np.arange(n),np.arange(len(d))*w,d)[:,None]
    db=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);print(f'목소리 {db(v[:int(SR*T)]):.1f}dB, 배경 {db(out[:int(SR*T)]):.1f}dB')
    out=(out+v[:,None])[:int(SR*T)];f=int(SR*.8);out[-f:]*=np.linspace(1,0,f)[:,None];out=np.clip(out,-.98,.98)
    with wave.open(path,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes())

def main(d):
    js=f'{d}/reel.json';reel=json.load(open(js,encoding='utf-8'));T=reel['cues']['stop'];wav=f'{d}/sound.tmp.wav';sound(reel,f'{d}/voice.mp3',wav)
    F=round(T*FPS);cut=[round(F*i/N) for i in range(N+1)];jobs=[]
    for i in range(N):
        a=subprocess.Popen(['node',f'{R}/template/reel/shot.js',js,str(FPS)],stdout=subprocess.PIPE,env={**os.environ,'SEG':f'{cut[i]}:{cut[i+1]}'})
        b=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-crf','16','-preset','veryfast','-tune','animation','-profile:v','high',f'{d}/seg{i}.tmp.mp4'],stdin=a.stdout);a.stdout.close();jobs+=[a,b]
    if any([j.wait() for j in jobs]):sys.exit('렌더링 실패')
    open(f'{d}/seg.tmp.txt','w').write(''.join(f"file 'seg{i}.tmp.mp4'\n" for i in range(N)))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-i',f'{d}/seg.tmp.txt','-i',wav,'-af','loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{d}/reel.mp4'],check=True)
    for f in ['sound.tmp.wav','seg.tmp.txt']+[f'seg{i}.tmp.mp4' for i in range(N)]:os.remove(f'{d}/{f}')
    c=reel['cues'];ends=[c[k]-.15 for k in ('vary','study','way2','way3','how','first','slots','only','swap1','swap2','save','stop')];sel='+'.join(f"eq(n,{int(e*FPS)})" for e in ends)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'{d}/reel.mp4','-vf',f"select='{sel}',scale=300:-1,tile=6x2",'-frames:v','1',f'{d}/check.jpg'],check=True)
    print(f'{d}/reel.mp4: {T:.1f}초')
if __name__=='__main__':main(os.path.abspath(sys.argv[1]))
