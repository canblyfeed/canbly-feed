"""글자와 화면이 크게 움직이는 릴스(template/reel/film.html): <폴더>/reel.json -> reel.mp4 + check.jpg
usage: python3 scripts/film.py <폴더>

연출은 cinetic-studio 지침(https://github.com/Leonxlnx/cinetic, MIT)을 따른다. 60fps, 네 구간을 동시에 만든다.
음악과 효과음은 여기서 만든 소리라 저작권 걱정이 없다. 소리가 나는 때는 film.html의 움직임과 맞춘 것이므로 함께 고친다
"""
import sys,os,json,subprocess,wave
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));FPS=60;SR=48000;N=4

def sound(reel,path):
    beats=reel['beats'];at=dict(zip([b['show'] for b in beats],np.cumsum([0]+[b['dur'] for b in beats])));T=sum(b['dur'] for b in beats)
    n=int(SR*(T+1));dry=np.zeros((n,2));wet=np.zeros((n,2));rng=np.random.default_rng(5)
    def add(t,s,v,pan=0,send=0):
        i=int(t*SR);m=min(len(s),n-i)
        if m<=0:return
        a=s[:m,None]*v*np.array([np.sqrt((1-pan)/2),np.sqrt((1+pan)/2)])*1.414;dry[i:i+m]+=a;wet[i:i+m]+=a*send
    x=lambda d:np.arange(int(SR*d))/SR
    def pluck(f,d=.5,b=6):t=x(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(b+k*4))/k for k in (1,2,3,4))*np.minimum(1,t*600)
    def pad(f,d):t=x(d);return sum(np.sin(2*np.pi*f*c*t+p) for c,p in ((1,0),(1.004,1),(.996,2),(2,.5)))/4*np.minimum(1,t*5)*np.minimum(1,(d-t)*4)
    def bass(f,d=.24):t=x(d);return np.tanh(2.2*np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t*300)*np.minimum(1,(d-t)*80)
    def kick(k=1):t=x(.34);return np.sin(2*np.pi*(46*t+k*8*(1-np.exp(-t*34))))*np.exp(-t*11)+.25*rng.normal(size=len(t))*np.exp(-t*260)
    def hiss(d,k,hp=1):
        s=rng.normal(size=int(SR*d))
        for _ in range(hp):s=np.diff(s,prepend=0)*.7
        return s*np.exp(-x(d)*k)
    def sweep(d,lo,hi):  # 지나가는 바람 소리: 끝에서 가장 크다
        m=int(SR*d);f=np.fft.rfftfreq(m,1/SR);s=np.fft.irfft(np.fft.rfft(rng.normal(size=m))*np.exp(-((np.log(f+1)-np.log((lo+hi)/2))/.55)**2),m);p=np.linspace(0,1,m);s/=np.abs(s).max();return s*p**2.2*np.minimum(1,(1-p)*14)
    def tick(f=2600):t=x(.03);return np.sin(2*np.pi*f*t)*np.exp(-t*170)+.3*hiss(.03,220)
    def slam():t=x(.5);return np.sin(2*np.pi*(40*t+12*(1-np.exp(-t*26))))*np.exp(-t*7)+.35*rng.normal(size=len(t))*np.exp(-t*60)
    # 음악: 120BPM, Am F C G. 틀이 내려앉는 1초에 박자가 들어오고, 완성 직전 반 박 비운다
    A,O,V,S,M,Q=(at[k] for k in ('open','score','values','slots','make','prompts'))
    ch=[(220,261.63,329.63),(174.61,261.63,349.23),(196,261.63,329.63),(196,246.94,293.66)];lo=[55,43.65,65.41,49]
    start=1.0;stop=Q+2;rest=(M-.5,M)
    for i in range(int((T-start)/.25)):
        t=start+i*.25;b=int((t-start)//2)%4
        if rest[0]<=t<rest[1]:continue
        if t<stop:
            if i%2==0:add(t,kick(),.5)
            if i%4==2:add(t,hiss(.16,26),.2,.1,.25)
            if i%2==1:add(t,hiss(.05,90,2),.13,-.25)
            if i%4!=0 or t<Q:add(t,bass(lo[b]*(2 if i%8==7 else 1)),.2)
            add(t,pluck(ch[b][[0,2,1,2,0,1,2,1][i%8]]*2,.45,8),.055,[-.4,.4][i%2],.5)
        if i%8==0:
            for f in ch[b]:add(t,pad(f,min(2.3,T-t)),.05,0,.4)
    for i in range(4):add(i*.25,tick(1500+300*(i%2)),.12,[-.5,.5][i%2],.3)   # 흩어진 조각
    for f in (110,220,277.18,329.63,440):add(stop,pluck(f*2 if f<200 else f,2.6,1.4),.1,0,.6)
    # 효과음
    add(.62,sweep(.38,900,4000),.35);add(1,slam(),.75,0,.2);add(1.02,tick(900),.3)
    add(O-.16,sweep(.2,600,3000),.22)
    for t,f in ((O+.04,220),(O+1,261.63),(O+2,440)):
        d=.34;g=x(d);add(t,np.sin(2*np.pi*np.cumsum(f*(1+g/d))/SR)*np.exp(-g*5)*np.minimum(1,g*200),.17 if f<400 else .26,0,.3)
    add(O+2.3,pluck(880,.9,4),.16,.2,.6);add(O+3.12,sweep(.38,300,1800),.4);add(V,slam(),.5)
    for i,(t,f) in enumerate(((0,329.63),(.12,440),(.24,659.26))):add(V+t+.05,pluck(f,.5,7),.15,(-.3,.3,0)[i],.4)
    for i,f in enumerate((440,523.25,659.26,880)):add(V+1.29+i*.13,pluck(f,.4,9),.14,-.45+i*.3,.4)
    k=reel['sites'][0]
    for key,a,cps in (('t',0,44),('d',.62,62),('b',1.02,44)):
        add(S+a,tick(1200),.2,0,.2)
        for j in range(0,len(k[key]),2):add(S+a+.16+j/cps,tick(2300+rng.integers(0,900)),.07,rng.uniform(-.3,.3))
    add(S+1.3,tick(1200),.2);add(M-.42,sweep(.44,800,5000),.4);add(M+.02,slam(),.65,0,.25)
    for f in (523.25,659.26,783.99):add(M+.1,pluck(f,1.2,3),.09,0,.6)
    for t in (1.5,2.5):add(M+t-.12,sweep(.2,900,4500),.3);add(M+t+.05,tick(1000),.3,0,.3)
    add(Q-.1,sweep(.16,600,3000),.22)
    for i in range(3):add(Q+.22+i*.3,pluck((523.25,659.26,783.99)[i],.5,7),.15,(-.3,0,.3)[i],.4);add(Q+.22+i*.3,tick(1500),.2)
    t=x(1.3);ir=rng.normal(size=(len(t),2))*np.exp(-t*4.5)[:,None];m=2**int(np.ceil(np.log2(n+len(t))))
    rev=np.fft.irfft(np.fft.rfft(wet,m,0)*np.fft.rfft(ir,m,0),m,0)[:n];out=dry+rev*.035
    out=out[:int(SR*T)];f=int(SR*.6);out[-f:]*=np.linspace(1,0,f)[:,None];out=np.tanh(out*1.1);out*=.85/np.abs(out).max()
    with wave.open(path,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes())

def main(d):
    js=f'{d}/reel.json';reel=json.load(open(js,encoding='utf-8'));T=sum(b['dur'] for b in reel['beats']);wav=f'{d}/sound.tmp.wav';sound(reel,wav)
    F=round(T*FPS);cut=[round(F*i/N) for i in range(N+1)];jobs=[]
    for i in range(N):
        a=subprocess.Popen(['node',f'{R}/template/reel/shot.js',js,str(FPS)],stdout=subprocess.PIPE,env={**os.environ,'SEG':f'{cut[i]}:{cut[i+1]}'})
        b=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-crf','16','-preset','veryfast','-tune','animation','-profile:v','high',f'{d}/seg{i}.tmp.mp4'],stdin=a.stdout);a.stdout.close();jobs+=[a,b]
    if any([j.wait() for j in jobs]):sys.exit('렌더링 실패')
    open(f'{d}/seg.tmp.txt','w').write(''.join(f"file 'seg{i}.tmp.mp4'\n" for i in range(N)))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-i',f'{d}/seg.tmp.txt','-i',wav,'-af','loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{d}/reel.mp4'],check=True)
    for f in ['sound.tmp.wav','seg.tmp.txt']+[f'seg{i}.tmp.mp4' for i in range(N)]:os.remove(f'{d}/{f}')
    ends=np.cumsum([b['dur'] for b in reel['beats']]);sel='+'.join(f"eq(n,{int(e*FPS)-24})" for e in ends)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'{d}/reel.mp4','-vf',f"select='{sel}',scale=360:-1,tile={(len(ends)+1)//2}x2",'-frames:v','1',f'{d}/check.jpg'],check=True)
    print(f'{d}/reel.mp4: {T:.1f}초, 장면 {len(ends)}개')
if __name__=='__main__':main(os.path.abspath(sys.argv[1]))
