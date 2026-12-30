"""나레이션이 이끄는 릴스(template/reel/talk.html): <폴더>/reel.json + voice.wav -> reel.mp4 + check.jpg
usage: python3 scripts/talk.py <폴더>

편마다 장면은 template/reel/talk*.html, 공통은 talk.js와 talk.css에 있다. 화면은 reel.json의 cues(나레이션에서 그 말이 나오는 초)에 맞춰 바뀐다. 목소리를 새로 만들면 cues도 다시 적는다.
화면 글자는 한 번에 한 줄만 두고 설명은 목소리에 맡긴다. 배경음과 효과음은 여기서 만든 소리다.
voice.wav는 scripts/narrate.py로 만든다. 일레븐랩스 무료 요금제로 만든 목소리는 상업용으로 쓸 수 없으니 발행할 영상에 쓰지 않는다
"""
import sys,os,json,subprocess,wave
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));FPS=60;SR=48000;N=4

def beat(reel,T,add,x,rng):
    """박자형 배경음: reel.json에 bpm이 있으면 쓴다. drop은 [드럼을 쉬는 초, 다시 터지는 초]. cues를 박자(60/bpm초)의 배수로 적어야 화면이 박자에 맞는다"""
    q=60/reel['bpm'];a,b=reel.get('drop',[T,T])
    # 휴대폰 스피커는 낮은 소리를 거의 못 낸다. 북에는 딱 소리를, 베이스에는 배음을 더하고 가락을 가운데 음역에 둔다
    def kick():t=x(.32);return np.sin(2*np.pi*(46*t+7*(1-np.exp(-t*28))))*np.exp(-t*11)+.45*np.sin(2*np.pi*(320*t+4*(1-np.exp(-t*90))))*np.exp(-t*45)
    def clap():t=x(.2);n=rng.normal(size=len(t));return np.diff(n,prepend=0)*(np.exp(-t*28)+.5*np.exp(-np.maximum(0,t-.012)*40)*(t>.012))*.5
    def hat():t=x(.06);return np.diff(np.diff(rng.normal(size=len(t)),prepend=0),prepend=0)*np.exp(-t*85)*.3
    def bass(f):t=x(q*.46);return np.tanh(2.6*np.sin(2*np.pi*f*t)+1.2*np.sin(4*np.pi*f*t)+.8*np.sin(6*np.pi*f*t))*np.minimum(1,t*300)*np.minimum(1,(q*.46-t)*60)
    def stab(f):t=x(.4);return sum(np.sin(2*np.pi*f*k*t)/k for k in (1,2,3,4))*np.exp(-t*9)*np.minimum(1,t*500)
    def lead(f):t=x(.34);return sum(np.sin(2*np.pi*f*k*t)/k**1.3 for k in (1,2,3,5))*np.exp(-t*8)*np.minimum(1,t*600)
    ch=[(220,261.63,329.63),(174.61,220,261.63),(130.81*2,329.63,392),(196,246.94,293.66)]
    for i in range(int(T/q+.01)):
        t=i*q;m=ch[i//4%4];quiet=a<=t<b;lv=1.15 if t>=b else min(1,.45+.55*t/max(a*.75,1))   # 작게 시작해 점점 키우고, 쉬었다가 크게 터진다
        if not quiet:
            add(t,kick(),.34*lv)
            if i%2 and t>=q*4:add(t,clap(),.1*lv,0,.3)
            if t>=q*8:add(t+q/2,hat(),.13*lv,.3)
            for k in (.5,.75):add(t+q*k,bass(m[0]/4),.12*lv)
        for k in ((0,) if quiet else (0,.75) if i%2==0 else (.5,)):
            for f in m:add(t+q*k,stab(f*2),.05 if quiet else .075,[-.35,.35][i%2],.6)
        for k,o in enumerate((0,2,1,2) if i%2==0 else (2,1,0,1)):   # 16분음표 가락
            if t>=q*4 or k%2==0:add(t+q*k/4,lead(m[o]*(4 if k==1 else 2)),(.05 if quiet else .085)*lv,[-.3,.3][k%2],.5)
    if b<T:
        n=x(b-a);r=rng.normal(size=len(n));add(a,np.diff(r,prepend=0)*(n/(b-a))**2.5*.5,.13)
        for k in range(8):add(b-q*2+k*q/4,clap(),.02+.01*k)
        t=x(1.6);add(b,np.diff(rng.normal(size=len(t)),prepend=0)*np.exp(-t*3.2)*.5,.16,0,.4)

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
    if reel.get('bpm'):beat(reel,T,add,x,rng)
    else:
        # 배경음: 말소리를 가리지 않게 느리고 작게 (100BPM)
        ch=[(220,261.63,329.63),(174.61,220,261.63),(196,261.63,329.63),(196,246.94,293.66)];q=.6
        for i in range(int(T/q)):
            t=i*q;b=i//4%4
            if i%4==0:
                for f in ch[b]:add(t,pad(f,2.7),.035,0,.4)
            if i%2==0:add(t,soft(),.16)
            add(t,pluck(ch[b][i%3]*2),.03,[-.4,.4][i%2],.5)
    # 효과음: 화면이 바뀌는 자리에만
    for k in reel['sfx']['sweep']:add(c[k],sweep(.5,1800),.16)
    for k in reel['sfx']['turn']:add(c[k]-.15,sweep(.45,900),.12)
    for k,late,f in reel['sfx']['ping']:add(c[k]+late,pluck(f,.9,4),.12,0,.5)
    # 효과음 파일: fx는 [초, assets/sfx 이름, 크기] 목록. 파일에서 가장 큰 순간을 그 초에 맞춘다(assets/sfx/README.md)
    for at,name,g in reel.get('fx',[]):
        raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f'{R}/assets/sfx/{name}.wav','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout
        w=np.frombuffer(raw,'<f4').astype(float);w=w/np.abs(w).max();i=int(np.abs(w).argmax()-at*SR);add(max(0,-i/SR),w[max(0,i):],g,0,.15)
    t=x(1.3);ir=rng.normal(size=(len(t),2))*np.exp(-t*4.5)[:,None];m=2**int(np.ceil(np.log2(n+len(t))))
    out=dry+np.fft.irfft(np.fft.rfft(wet,m,0)*np.fft.rfft(ir,m,0),m,0)[:n]*.035
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',voice,'-af','highpass=f=70,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2:LRA=9','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout
    v=np.zeros(n);r=np.frombuffer(raw,'<f4')[:n];v[:len(r)]=r
    # 말하는 동안 배경을 절반으로 낮춘다
    w=int(SR*.02);e=np.sqrt(np.convolve(v[:len(v)//w*w].reshape(-1,w).__pow__(2).mean(1),np.ones(15)/15,'same'));d=1-(.3 if reel.get('bpm') else .5)*np.clip(e/.03,0,1);out*=np.interp(np.arange(n),np.arange(len(d))*w,d)[:,None]
    db=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);print(f'목소리 {db(v[:int(SR*T)]):.1f}dB, 배경 {db(out[:int(SR*T)]):.1f}dB')
    hp=lambda a:np.fft.irfft(np.fft.rfft(a)*(np.fft.rfftfreq(len(a),1/SR)>300),len(a))   # 휴대폰 스피커로 들리는 만큼만
    print(f'휴대폰 스피커 기준: 목소리 {db(hp(v[:int(SR*T)])):.1f}dB, 배경 {db(hp(out[:int(SR*T)].mean(1))):.1f}dB')
    out=(out+v[:,None])[:int(SR*T)];f=int(SR*.8);out[-f:]*=np.linspace(1,0,f)[:,None];out=np.clip(out,-.98,.98)
    with wave.open(path,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes())

def main(d):
    js=f'{d}/reel.json';reel=json.load(open(js,encoding='utf-8'));T=reel['cues']['stop'];wav=f'{d}/sound.tmp.wav';sound(reel,f'{d}/voice.wav',wav)
    F=round(T*FPS);cut=[round(F*i/N) for i in range(N+1)];jobs=[]
    for i in range(N):
        a=subprocess.Popen(['node',f'{R}/template/reel/shot.js',js,str(FPS)],stdout=subprocess.PIPE,env={**os.environ,'SEG':f'{cut[i]}:{cut[i+1]}'})
        b=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-crf','16','-preset','veryfast','-tune','animation','-profile:v','high',f'{d}/seg{i}.tmp.mp4'],stdin=a.stdout);a.stdout.close();jobs+=[a,b]
    if any([j.wait() for j in jobs]):sys.exit('렌더링 실패')
    open(f'{d}/seg.tmp.txt','w').write(''.join(f"file 'seg{i}.tmp.mp4'\n" for i in range(N)))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-i',f'{d}/seg.tmp.txt','-i',wav,'-af','loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{d}/reel.mp4'],check=True)
    for f in ['sound.tmp.wav','seg.tmp.txt']+[f'seg{i}.tmp.mp4' for i in range(N)]:os.remove(f'{d}/{f}')
    c=reel['cues'];ends=[c[k]-.15 for k in reel['check']];sel='+'.join(f"eq(n,{int(e*FPS)})" for e in ends)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'{d}/reel.mp4','-vf',f"select='{sel}',scale=300:-1,tile=6x{-(-len(ends)//6)}",'-frames:v','1',f'{d}/check.jpg'],check=True)
    print(f'{d}/reel.mp4: {T:.1f}초')
if __name__=='__main__':main(os.path.abspath(sys.argv[1]))
