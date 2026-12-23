"""打擊聲第二版：脆響＋皮革聲＋手機喇叭聽得到的中低頻＋場館殘響。python3 snd2.py → site5/snd.json"""
from snd import *
from scipy.signal import fftconvolve
def nz(x): return rg.standard_normal(len(x))
IRx=t(.55); IR=bp(rg.standard_normal(len(IRx)),260,3800)*np.exp(-IRx*11); IR[:int(.012*R)]=0; IR/=np.sqrt((IR**2).sum())
def punch(k,body,seed):
    global rg; import snd; snd.rg=np.random.default_rng(seed); rng=snd.rg; x=t(.75); N=lambda:rng.standard_normal(len(x)); f0=(230,205,185)[k]*(.8 if body else 1)*rng.uniform(.95,1.05); f1=(105,88,70)[k]; ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-x*34))/R
    y=np.sin(ph)*np.exp(-x*(26,20,14)[k])*(.9,1.15,1.5)[k]                          # 中低頻的「咚」
    y+=bp(N(),1800,6500)*np.exp(-x*(420,330,260)[k])*(2.2,2.8,3.4)[k]*(.35 if body else 1)  # 接觸瞬間的脆響
    y+=bp(N(),450,1700)*np.exp(-x*(75,58,44)[k])*(1.7,2.1,2.4)[k]*(.6 if body else 1)        # 皮革拍肉
    y+=bp(N(),150,520)*np.exp(-x*(48,36,26)[k])*(1.4,2.0,2.8)[k]*(1.5 if body else 1)        # 肉的悶聲
    if k==2: d=int(.016*R); y[d:]+=(bp(N(),700,2600)*np.exp(-x*95)*2.2)[:-d]; y+=thump(82,42,.75,8)*.9
    y=np.tanh(y*(1.3,1.7,2.3)[k]); w=fftconvolve(y,IR)[:len(y)]; y=y+w*(.16,.24,.36)[k]; y[-2500:]*=np.linspace(1,0,2500); return y/np.abs(y).max()
def swing(k):
    x=t(.22); c=np.sin(np.pi*np.clip(x/.20,0,1)**2.2)**2; n=rg.standard_normal(len(x)); return (bp(n,500,2200)*c+bp(n,2200,5200)*c**2*.6)*(.5+.2*k)
def breath():   # 出拳時的吐氣「嘶」
    x=t(.15); e=np.clip(x/.012,0,1)*np.exp(-x*24); return bp(rg.standard_normal(len(x)),2600,7500)*e*.8
def ooh():      # 重拳時觀眾的驚呼
    x=t(1.5); y=np.zeros(len(x))
    for i in range(42):
        f=rg.uniform(170,430)*(1+.10*np.sin(np.pi*np.clip(x/1.0,0,1))); ph=2*np.pi*np.cumsum(f)/R+rg.uniform(0,6); s=sum(np.sin(ph*h)/h for h in range(1,7)); o=rg.uniform(0,.16); y+=s*np.clip((x-o)/.14,0,1)*np.exp(-np.clip(x-o-.35,0,9)*rg.uniform(2.6,4))
    y=bp(y,300,1300)+.5*bp(rg.standard_normal(len(x)),500,2400)*np.clip(x/.2,0,1)*np.exp(-np.clip(x-.4,0,9)*3)*np.std(y)*2; y[-3000:]*=np.linspace(1,0,3000); return y/np.abs(y).max()
D={f'{"b" if b else "h"}{k}{v}':punch(k,b,10*k+3*b+v+20) for b in(0,1) for k in range(3) for v in range(2)}
D.update(w0=swing(0),w1=swing(1),e=breath(),o=ooh(),s=B['s'],c=B['c'])
for k in('h00','h10','h20','b10'):
    S=np.abs(np.fft.rfft(D[k][:8192]))**2; f=np.fft.rfftfreq(8192,1/R); print(k,'能量比 <150Hz %.2f 150-600 %.2f 600-2k %.2f >2k %.2f'%tuple(S[(f>=a)&(f<b)].sum()/S.sum() for a,b in((0,150),(150,600),(600,2000),(2000,20000))))
json.dump({k:mp3(v*.95) for k,v in D.items()},open('site5/snd.json','w')); import os; print(os.path.getsize('site5/snd.json')//1000,'KB')
