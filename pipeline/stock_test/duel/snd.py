"""合成打擊聲（不用任何素材）：悶的低音＋皮肉的脆聲＋出拳風聲＋踩地＋場館底噪"""
import numpy as np, wave, base64, json, subprocess, sys
from scipy.signal import butter, sosfilt
R=44100; rg=np.random.default_rng(5)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=R,output='sos'),x)
def lp(x,a,o=2): return sosfilt(butter(o,a,'low',fs=R,output='sos'),x)
def t(d): return np.arange(int(R*d))/R
def thump(f0,f1,d,dec): x=t(d); f=f1+(f0-f1)*np.exp(-x*38); return np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-x*dec)
def hit(hard,body):
    x=t(.42); n=rg.standard_normal(len(x))
    y=thump(170 if not body else 125,48,.42,15 if hard else 21)*1.0
    y+=bp(n,900,4200)*np.exp(-x*(95 if not body else 150))*(1.5 if not body else .5)
    y+=bp(rg.standard_normal(len(x)),180,750)*np.exp(-x*42)*1.5
    if hard: y+=bp(rg.standard_normal(len(x)),2500,7500)*np.exp(-x*160)*1.3+np.roll(bp(n,400,1500)*np.exp(-x*70),int(.011*R))*.9
    y=np.tanh(y*(2.4 if hard else 1.7)); y[:40]*=np.linspace(0,1,40); y[-900:]*=np.linspace(1,0,900); return y/np.abs(y).max()
def whoosh():
    x=t(.24); e=np.sin(np.pi*(x/.24)**1.7)**2; return bp(rg.standard_normal(len(x)),350,1700)*e*.5
def step():
    x=t(.13); y=thump(95,55,.13,42)*.8+lp(rg.standard_normal(len(x)),900)*np.exp(-x*60)*.8; y[-300:]*=np.linspace(1,0,300); return y/np.abs(y).max()
def crowd(d=6.):
    n=int(R*(d+1)); x=bp(rg.standard_normal(n),180,1100)+.35*bp(rg.standard_normal(n),1100,3000); m=lp(rg.standard_normal(n),1.3,1); m=1+.35*m/np.abs(m).max(); x*=m; k=int(R); f=np.linspace(0,1,k); x[:k]=x[:k]*np.sqrt(f)+x[-k:]*np.sqrt(1-f); x=x[:-k]; return x/np.abs(x).max()
def cheer():
    x=t(2.2); e=np.clip(x/.35,0,1)*np.exp(-np.clip(x-.5,0,9)*1.5); y=(bp(rg.standard_normal(len(x)),400,1500)+.5*bp(rg.standard_normal(len(x)),1500,3500))*e; return y/np.abs(y).max()
B=dict(h1=hit(0,0),h2=hit(1,0),b1=hit(0,1),b2=hit(1,1)*.95,w=whoosh(),s=step(),c=crowd(),y=cheer())
def mp3(y):
    p=subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar','44100','-ac','1','-i','-','-b:a','96k','-f','mp3','-'],input=(np.clip(y,-1,1)*32000).astype('<i2').tobytes(),capture_output=True); return base64.b64encode(p.stdout).decode()
if __name__=='__main__':
    if sys.argv[1]=='bank': json.dump({k:mp3(v) for k,v in B.items()},open('site/snd.json','w'))
    else:
        E=json.load(open('ev.json')); n=int(R*E['len']); y=np.resize(B['c'],n)*.05
        def add(k,at,g):
            i=int(at*R); 
            if i<0: return
            v=B[k][:max(0,n-i)]; y[i:i+len(v)]+=v*g
        for at,k,b,big in E['ev']:
            add(('b' if b else 'h')+('2' if k>.72 else '1'),at,.45+.42*k); add('w',at-.17,.30)
            if big: add('y',at+.12,.30)
        for at in E['st']: add('s',at,.16)
        y=np.tanh(y*1.15); f=int(.3*R); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f)
        w=wave.open('out/mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((y*31000).astype('<i2').tobytes())
