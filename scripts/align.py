"""자막 맞추기: <폴더>/voice.wav에서 단어마다 말이 시작되는 초를 찾아 reel.json의 words에 적는다
usage: python3 scripts/align.py <폴더> <모델 폴더>   (torch, transformers, soundfile 필요)

narrate.py 다음, talk.py 전에 돌린다. 화면 자막은 narration의 글자를 그대로 쓰고 words의 시각에 나온다.
자막을 끊을 자리는 narration 문장 안에 ' / '로 적는다. 모델은 huggingface의 Kkonjeong/wav2vec2-base-korean
words: [문장 번호, 자막 묶음 번호, 초, 단어] 목록
"""
import sys,json
import numpy as np,soundfile as sf,torch
from transformers import Wav2Vec2ForCTC
A='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';B='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ';D=' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
def jamo(w):
    o=[]
    for ch in w:
        n=ord(ch)-0xAC00
        if 0<=n<11172:o+=[A[n//588],B[n%588//28]]+([D[n%28]] if n%28 else [])
    return o
def starts(lp,groups,blank):
    """CTC 비터비: 단어마다 첫 자모가 나오는 프레임"""
    ids=[i for g in groups for i in g];S=[blank]+[v for i in ids for v in (i,blank)];T,N=len(lp),len(S);dp=np.full((T,N),-1e9);bk=np.zeros((T,N),int);dp[0,:2]=lp[0,S[:2]]
    for t in range(1,T):
        for n in range(N):
            c=[(dp[t-1,n],n)]+([(dp[t-1,n-1],n-1)] if n else [])+([(dp[t-1,n-2],n-2)] if n>1 and S[n]!=blank and S[n]!=S[n-2] else []);b=max(c);dp[t,n]=b[0]+lp[t,S[n]];bk[t,n]=b[1]
    n=N-1 if dp[-1,-1]>dp[-1,-2] else N-2;path=[n]
    for t in range(T-1,0,-1):n=bk[t,n];path.append(n)
    path=path[::-1];out=[];k=0
    for g in groups:out.append(path.index(2*k+1));k+=len(g)
    return out,dp[-1].max()/T
def main(d,model):
    r=json.load(open(f'{d}/reel.json',encoding='utf-8'));V=json.load(open(f'{model}/vocab.json',encoding='utf-8'));m=Wav2Vec2ForCTC.from_pretrained(model).eval();w,sr=sf.read(f'{d}/voice.wav');words=[];N=r['narration']
    for k,(a,b,*s) in enumerate(N):
        x=w[int(a*sr):int((N[k+1][0] if k+1<len(N) else r['cues']['stop'])*sr)];e=np.where(np.abs(x)>.01)[0];x=x[:e[-1]+int(.1*sr)];x=np.interp(np.arange(0,len(x),sr/16000),np.arange(len(x)),x);x=(x-x.mean())/(x.std()+1e-7)
        with torch.no_grad():lp=torch.log_softmax(m(torch.tensor(x[None],dtype=torch.float32)).logits[0],-1).numpy()
        shown=[(j,q) for j,p in enumerate(s[0].split(' / ')) for q in p.split()];said=s[-1].replace(' / ',' ').split();assert len(shown)==len(said),f'자막과 말의 단어 수가 다르다: {s}'
        f,score=starts(lp,[[V[j] for j in jamo(q)] for q in said],V['[PAD]'])
        # CTC는 소리가 난 뒤에 글자를 내므로 0.04초 당긴다. 첫 단어는 소리가 시작되는 곳
        ts=[a+max(0,i*.02-.04) for i in f];ts[0]=a+e[0]/sr
        words+=[[k,j,round(float(t),2),q] for (j,q),t in zip(shown,ts)];print(f'{score:6.2f}',' '.join(f'{q}@{t:.2f}' for (_,q),t in zip(shown,ts)))
    r['words']=words;json.dump(r,open(f'{d}/reel.json','w',encoding='utf-8'),ensure_ascii=False)
if __name__=='__main__':main(*sys.argv[1:3])
