import mocap,hlift,dbl,mnt
from comp import *
import os,json
# 抱起摔（第二版）：站架 → 踏進去抱住 → 真人的抱離地、甩下 → 順勢壓成側壓 → 轉騎乘 → 接定案的砸拳
R_=mocap.rigs(); O1=.30 # 真人段落從第幾秒開始算
ST0=ext(R_,dbl.K,.3); ST0=[{k:(v+([-.42,0,0] if i==0 else [.12,0,0]) if k in VEC else v) for k,v in e.items()} for i,e in enumerate(ST0)]
A=ext(R_,hlift.K,hlift.T); B0=B=mirror(ext(R_,mnt.K,mnt.T))
# 側壓段落擺到藍方落地的位置和方向
c=int(1.93*60); d=A[1]['C'][c][:,1]; d0=B[1]['C'][0][:,1]; a=np.degrees(np.arctan2(d0[2],d0[0])-np.arctan2(d[2],d[0])); B=move(B,a,np.zeros(3)); B=move(B,0,(A[1]['P'][c]-B[1]['P'][0])*[1,0,1])
g_=json.load(open(mocap.MOC+'/gnp.json')); g_=g_.get('takes',g_)['gnp_m']; TR=np.array([.06,0,0])@rot([0,1,0],a).T+(A[1]['P'][c]-move([B0[1]],a,np.zeros(3))[0]['P'][0])*[1,0,1]
D=move(extb(R_,g_),a,TR)
C0=O1+1.84; S0=C0+.40; M0=S0+1.12; G0=M0+.12 # 落地、側壓、騎上去、砸拳開始
T=G0+(g_['n']-1)/60; n=int(round(T*60))+1
u_=lambda v:v/np.linalg.norm(v); BX=u_(D[1]['C'][0][:,1]*[1,0,1]) # 藍方躺著時，從腳到頭的方向
def kick(F,z,t0,t1,back,up): # 躺著的人換腳踩、蹬一下再回來
    x=np.arange(len(F['P']))/60; w=np.sin(np.pi*np.clip((x-t0)/(t1-t0),0,1))**2; F['F'+z+'p']=F['F'+z+'p']+w[:,None]*(BX*back+np.array([0,up,0]))
for z,q in(('L',[(.80,1.30,.12,.07),(1.95,2.35,-.05,.10)]),('R',[(1.30,1.80,.12,.07),(2.10,2.60,-.06,.09)])):
    for x in q: kick(D[1],z,*x)
E=seq([(ST0,lambda t:.12*np.sin(min(t/.3,1)*np.pi)),(A,lambda t:t-O1 if t<C0 else hlift.T-(hlift.T-1.84)*np.exp(-(t-C0)/(hlift.T-1.84))),(B,lambda t:max(t-S0,0)+.34),(D,lambda t:t-G0)],
 [dict(b={0:(.16,.74),1:(.22,.74)},feet={(0,'L'):(.18,.44,.05),(0,'R'):(.40,.68,.05),(1,'L'):(.30,.52,.05),(1,'R'):(.48,.70,.05)}),
  dict(b={0:(C0-.02,C0+.48),1:(C0+.02,C0+.42)},feet={(0,'L'):(C0-.02,C0+.32,.08),(0,'R'):(C0+.11,C0+.45,.05),(1,'L'):(C0+.0,C0+.44,.09),(1,'R'):(C0+.06,C0+.50,.09)},knee={(0,'KR'):(C0-.04,C0+.22)},hands={(0,'R'):(C0+.32,C0+.58)}),
  dict(b={0:(M0-.02,M0+.42),1:(M0,M0+.40)},feet={(0,'L'):(M0+.05,M0+.30,.0),(0,'R'):(M0+.05,M0+.30,.0),(1,'L'):(M0+.02,M0+.30,.09),(1,'R'):(M0+.24,M0+.56,.09)})],n)
calm(E,1,'L',1.72,2.05,4); calm(E,0,'R',1.80,2.15,4); calm(E,1,'R',1.80,2.1,3)
posthand(E,0,'R',C0+.22,M0-.45); E[1]['WL']+=mocap.window(n,S0+.40,M0-.15,.25,.25)[:,None]*np.array([.10,0,.03]); gaze(E,1,.1,1.0); neck(E,1,32,.25); neck(E,0,40,.3); E[0]['KR']+=(gf(E[0]['KR'],5,axis=0)-E[0]['KR'])*mocap.window(n,1.0,1.36,.1,.1)[:,None]
E[0]['FLp']+=E[0]['Pd'][:,:,2]*.06*mocap.window(n,1.84,1.96,.12,.12)[:,None] # 甩下去那一刻紅方左腿往中線併太多，腳往外放 6 公分
w1,w2,w3=mocap.window(n,.62,2.10,.15,.15),mocap.window(n,2.1,M0-.35,.15,.25),mocap.window(n,2.22,2.50,.08,.10); MASK={**{(i,k):np.maximum(w1,w2) for i in(0,1) for k in('WL','WR','EL','ER')},**{(i,k):w1 for i in(0,1) for k in('P','H')},**{(1,k):w3 for k in('KL','KR','FL','FR')}} # relax.py 只准動這些
def post(t): return splice(t,g_,int(round((G0+.30)*60)),int(round(.30*60)),a,TR,12,[r.S for r in R_],{1:[k for k,b in enumerate(R_[1].keys) if b.replace('mixamorig','').endswith(('Leg','Foot','ToeBase'))]}) # 砸拳換回定案的原始角度
FX=mocap.MOC+'/hlift2_fix.npz'; fx=[{k[1:]:z[k] for k in z.files if k[0]==str(i)} for z in [np.load(FX)] for i in(0,1)] if os.path.exists(FX) else None
# 拳頭：進場前握緊、手腕打直，快碰到人才一次張開去抓，不要半開著往前伸
t_=np.arange(n)/60
for i,o in((0,(.44,.60)),(1,(.48,.64))):
    for z in 'LR': s_=smoothstep((t_-o[0])/(o[1]-o[0]))[:,None]; E[i]['g'+z]=np.maximum(E[i]['g'+z],.75*(1-smoothstep((t_-.95)/.25))[:,None])*s_
K=tracks(E,fx); NAME='抱起摔'
for i in(0,1):
    for z in 'LR': guardhand(K,i,z,(.36,.70),42 if z=='L' else 36)
for z in 'LR': straight(K,1,z,3.38,3.46,.18,.20); straight(K,0,z,4.02,9,.18,1,0) # 躺著護臉、撐完地板收拳要出拳時也一樣
GR=[(*g[:6],g[6]+O1,g[7]+O1,*g[8:]) for g in hlift.GR if g[2]!='自己']; ST={}; DOWN={}; LEGS=[(1.28+O1,1.72+O1)]
META=dict(hit=C0,zoom=[1.9,.4],orb=0,ot=[1,1.4],gm=[1,1.7],hits=[[C0,1]]+[dict(x,t=round(G0+x['t'],3)) for x in g_['hits']],snd=[[.22,'s',.3],[.5+O1,'s',.35],[1.28+O1,'e',.6],[1.5+O1,'b10',.4],[C0-.01,'b21',1],[C0+.01,'b20',.9],[C0+.08,'o',.8],[C0+.45,'b10',.4],[M0,'b20',.6]]+[[round(G0+x[0],3),*x[1:]] for x in g_['snd']])
