import mocap,hsw,dbl,mnt
from comp import *
import os,json
# 掃腿放倒（真人版）：站架 → 踏進去、右前臂橫壓對方胸口 → 右腿繞到對方腿後面、往後摔 → 順勢跪下側壓 → 轉騎乘 → 接定案的砸拳
R_=mocap.rigs(); O1=.30 # 真人段落從第幾秒開始算
ST0=ext(R_,dbl.K,.3); ST0=[{k:(v+([.06,0,.04] if i==0 else [.24,0,0]) if k in VEC else v) for k,v in e.items()} for i,e in enumerate(ST0)]
A=ext(R_,hsw.K,hsw.T)
for k in('FLp','FLa','FLt'): A[0][k][:16]=A[0][k][16] # 紅方左腳先踩定，右腳才離地掃過去，不要兩腳都在空中
B0=B=mirror(ext(R_,mnt.K,mnt.T)) # 紅方落在藍方左側，側壓段落要鏡像
# 側壓段落擺到藍方落地的位置和方向
c=int(1.15*60); d=A[1]['C'][c][:,1]; d0=B[1]['C'][0][:,1]; a=np.degrees(np.arctan2(d0[2],d0[0])-np.arctan2(d[2],d[0])); B=move(B,a,np.zeros(3)); B=move(B,0,(A[1]['P'][c]-B[1]['P'][0])*[1,0,1])
g_=json.load(open(mocap.MOC+'/gnp.json')); g_=g_.get('takes',g_)['gnp_m']; TR=np.array([.06,0,0])@rot([0,1,0],a).T+(A[1]['P'][c]-move([B0[1]],a,np.zeros(3))[0]['P'][0])*[1,0,1]
D=move(extb(R_,g_),a,TR)
L0=1.12; C0=O1+L0; S0=C0+.50; M0=S0+1.12; G0=M0+.12 # 背著地、側壓、騎上去、砸拳開始
T=G0+(g_['n']-1)/60; n=int(round(T*60))+1
u_=lambda v:v/np.linalg.norm(v); BX=u_(D[1]['C'][0][:,1]*[1,0,1]) # 藍方躺著時，從腳到頭的方向
def kick(F,z,t0,t1,back,up): # 躺著的人換腳踩、蹬一下再回來
    x=np.arange(len(F['P']))/60; w=np.sin(np.pi*np.clip((x-t0)/(t1-t0),0,1))**2; F['F'+z+'p']=F['F'+z+'p']+w[:,None]*(BX*back+np.array([0,up,0]))
for z,q in(('L',[(.80,1.30,.12,.07),(1.95,2.35,-.05,.10)]),('R',[(1.30,1.80,.12,.07),(2.10,2.60,-.06,.09)])):
    for x in q: kick(D[1],z,*x)
E=seq([(ST0,lambda t:.12*np.sin(min(t/.3,1)*np.pi)),(A,lambda t:t-O1 if t<C0 else hsw.T-(hsw.T-L0)*np.exp(-(t-C0)/(hsw.T-L0))),(B,lambda t:max(t-S0,0)+.34),(D,lambda t:t-G0)],
 [dict(b={0:(.12,.58),1:(.20,.66)},feet={(0,'R'):(.33,.66,.03),(0,'L'):(.08,.34,.05),(1,'L'):(.24,.46,.03),(1,'R'):(.12,.30,.04)}),
  dict(b={0:(C0-.02,C0+.56),1:(C0+.02,C0+.44)},feet={(0,'R'):(C0+.02,C0+.38,.10),(0,'L'):(C0+.20,C0+.54,.05),(1,'L'):(C0+.0,C0+.46,.06),(1,'R'):(C0+.06,C0+.52,.06)}),
  dict(b={0:(M0-.02,M0+.42),1:(M0,M0+.40)},feet={(0,'L'):(M0+.05,M0+.30,.0),(0,'R'):(M0+.05,M0+.30,.0),(1,'L'):(M0+.02,M0+.30,.09),(1,'R'):(M0+.24,M0+.56,.09)})],n)
W=lambda t0,t1,e=.12:mocap.window(n,t0,t1,e,e)
posthand(E,0,'R',C0+.30,M0-.45); E[1]['WL']+=mocap.window(n,S0+.40,M0-.15,.25,.25)[:,None]*np.array([.10,0,.03]); gaze(E,1,.1,.8); gaze(E,0,.2,.62,.5); calm(E,0,'L',.95,1.45,5); calm(E,1,'L',1.15,1.5,4); calm(E,0,'R',.60,1.35,3); neck(E,1,32,.25); neck(E,0,40,.3)
handmove(E,1,'L',2.92,3.08,by=E[0]['C'][:,:,0]*.06,edge=.12) # 對方騎上來時，左拳留在兩人中間，不要碰進對方肚子
FX=mocap.MOC+'/hsw2_fix.npz'; fx=[{k[1:]:z[k] for k in z.files if k[0]==str(i)} for z in [np.load(FX)] for i in(0,1)] if os.path.exists(FX) else None
w1,w2=W(.52,C0+.30,.12),W(C0+.25,M0-.35,.2); MASK={**{(i,k):np.maximum(w1,w2) for i in(0,1) for k in('WL','WR','EL','ER')},**{(i,k):w1 for i in(0,1) for k in('P','H')}} # relax.py 只准動這些
def post(t): return splice(t,g_,int(round((G0+.30)*60)),int(round(.30*60)),a,TR,12,[r.S for r in R_],{1:[k for k,b in enumerate(R_[1].keys) if b.replace('mixamorig','').endswith(('Leg','Foot','ToeBase'))]}) # 砸拳換回定案的原始角度
t_=np.arange(n)/60
for i,o in((0,(.56,.70)),(1,(.58,.74))): # 拳頭：進場前握緊，快碰到人才一次張開去抓
    for z in 'LR': s_=smoothstep((t_-o[0])/(o[1]-o[0]))[:,None]; E[i]['g'+z]=np.maximum(E[i]['g'+z],.75*(1-smoothstep((t_-.95)/.25))[:,None])*s_
E[0]['gR']*=.3 # 右手是用前臂橫壓，不是抓，保持半握拳
K=tracks(E,fx); NAME='掃腿放倒'
for i in(0,1):
    for z in 'LR': guardhand(K,i,z,(.40,.66),42 if z=='L' else 36)
for z in 'LR': straight(K,1,z,M0-.28,M0-.20,.18,.20); straight(K,0,z,M0+.36,9,.18,1,0) # 躺著護臉、撐完地板收拳要出拳時也一樣
GR=[(*g[:6],g[6]+O1,g[7]+O1,*g[8:]) for g in hsw.GR if g[2]!='自己']; ST={}; DOWN={}; LEGS=[]
META=dict(hit=C0,zoom=[1.9,.4],orb=0,ot=[1,1.4],gm=[1,1.7],hits=[[C0,1]]+[dict(x,t=round(G0+x['t'],3)) for x in g_['hits']],snd=[[.22,'s',.3],[.42+O1,'b10',.4],[.60+O1,'s',.4],[.76+O1,'e',.55],[C0-.14,'s',.4],[C0-.01,'b21',1],[C0+.01,'b20',.9],[C0+.08,'o',.8],[C0+.45,'b10',.4],[M0,'b20',.6]]+[[round(G0+x[0],3),*x[1:]] for x in g_['snd']])
