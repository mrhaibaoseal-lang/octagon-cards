import mocap,htrip,dbl,mnt
from comp import *
import os,json
# 絆腿摔（真人版）：站架 → 踏進去搭手 → 真人的轉身掃腿、帶倒 → 順勢跪壓成側壓 → 轉騎乘 → 接定案的砸拳
R_=mocap.rigs(); O1=.30 # 真人段落從第幾秒開始算
ST0=ext(R_,dbl.K,.3); ST0=[{k:(v+([-.36,0,0] if i==0 else [.18,0,0]) if k in VEC else v) for k,v in e.items()} for i,e in enumerate(ST0)]
A=ext(R_,htrip.K,htrip.T); B0=B=ext(R_,mnt.K,mnt.T) # 紅方落在藍方右側，跟側壓段落同一邊，不用鏡像
# 側壓段落擺到藍方落地的位置和方向
c=int(1.46*60); d=A[1]['C'][c][:,1]; d0=B[1]['C'][0][:,1]; a=np.degrees(np.arctan2(d0[2],d0[0])-np.arctan2(d[2],d[0])); B=move(B,a,np.zeros(3)); B=move(B,0,(A[1]['P'][c]-B[1]['P'][0])*[1,0,1])
g_=json.load(open(mocap.MOC+'/gnp.json')); g_=g_.get('takes',g_)['gnp_m']; TR=np.array([.06,0,0])@rot([0,1,0],a).T+(A[1]['P'][c]-move([B0[1]],a,np.zeros(3))[0]['P'][0])*[1,0,1]
D=move(extb(R_,g_),a,TR)
L0=1.40; C0=O1+L0; S0=C0+.34; M0=S0+1.12; G0=M0+.12 # 背著地、側壓、騎上去、砸拳開始
T=G0+(g_['n']-1)/60; n=int(round(T*60))+1
u_=lambda v:v/np.linalg.norm(v); BX=u_(D[1]['C'][0][:,1]*[1,0,1]) # 藍方躺著時，從腳到頭的方向
def kick(F,z,t0,t1,back,up): # 躺著的人換腳踩、蹬一下再回來
    x=np.arange(len(F['P']))/60; w=np.sin(np.pi*np.clip((x-t0)/(t1-t0),0,1))**2; F['F'+z+'p']=F['F'+z+'p']+w[:,None]*(BX*back+np.array([0,up,0]))
for z,q in(('L',[(.80,1.30,.12,.07),(1.95,2.35,-.05,.10)]),('R',[(1.30,1.80,.12,.07),(2.10,2.60,-.06,.09)])):
    for x in q: kick(D[1],z,*x)
E=seq([(ST0,lambda t:.12*np.sin(min(t/.3,1)*np.pi)),(A,lambda t:t-O1 if t<C0 else htrip.T-(htrip.T-L0)*np.exp(-(t-C0)/(htrip.T-L0))),(B,lambda t:max(t-S0,0)+.34),(D,lambda t:t-G0)],
 [dict(b={0:(.14,.72),1:(.20,.72)},feet={(0,'R'):(.14,.44,.05),(0,'L'):(.46,.72,.05),(1,'L'):(.24,.46,.04),(1,'R'):(.46,.70,.05)}),
  dict(b={0:(C0-.02,C0+.44),1:(C0+.02,C0+.40)},feet={(0,'L'):(C0+.10,C0+.34,.0),(0,'R'):(C0+.12,C0+.44,.05),(1,'L'):(C0+.0,C0+.44,.06),(1,'R'):(C0+.06,C0+.50,.06)}),
  dict(b={0:(M0-.02,M0+.42),1:(M0,M0+.40)},feet={(0,'R'):(M0+.05,M0+.30,.0),(0,'L'):(M0+.05,M0+.30,.0),(1,'R'):(M0+.02,M0+.30,.09),(1,'L'):(M0+.24,M0+.56,.09)})],n)
W=lambda t0,t1,e=.12:mocap.window(n,t0,t1,e,e)
posthand(E,1,'R',O1+.92,O1+1.16,.85); E[1]['gR']=np.maximum(E[1]['gR'],mocap.window(n,O1+.74,O1+1.16,.14,.24)[:,None]); calm(E,0,'L',1.32,1.55,4); calm(E,1,'L',1.42,1.66,4) # 藍方手掌張開撐地
posthand(E,0,'L',C0+.22,M0-.45); gaze(E,1,.1,.9); neck(E,1,32,.25); neck(E,0,40,.3)
arch(E,1,1.02,1.50,4)
E[0]['FLp'][:,1]-=.055*W(.93,1.05,.06) # 紅方轉身時左腳前掌貼地轉，不要兩腳都離地
E[1]['KR']+=(gf(E[1]['KR'],6,axis=0)-E[1]['KR'])*W(1.18,1.42,.1)[:,None] # 藍方右膝不要往內轉過頭
E[0]['FLp']+=W(1.72,1.90,.14)[:,None]*np.array([0,0,.30]); plant(E,0,'L',1.75,1.83,1.38) # 跨過去壓制的那一步要踩實；步子收小 30 公分，膝蓋才不會頂到自己的前臂
handmove(E,0,'L',.82,.92,by=E[1]['C'][:,:,0]*.045,edge=.09) # 左手沿著對方胸口往下滑，不要陷進去
handmove(E,1,'L',1.50,1.60,by=-E[0]['C'][:,:,0]*.05) # 鬆手時從對方背上滑開，不要陷進背裡
apart(E,1.04,1.33,((.02,.035,.05),(-.03,-.05,-.04)),((0,'L'),(0,'R'),(1,'L'))) # 掃腿時紅方腋下跟藍方肩膀貼太深，兩人挪開幾公分
handmove(E,1,'R',1.26,1.48,to=(.57,.095,-.93)) # 藍方掌心撐在墊子上不滑
# 藍方左手是從紅方腋下穿過去抱背（真人也是），上臂要一直在紅方上臂下面：手肘放低、兩人再錯開，不然會從肩膀根部穿過去又穿回來
E[1]['eL']+=np.einsum('nji,j->ni',E[1]['C'],np.array([.8,-.7,-.4]))*W(1.08,1.36)[:,None]
apart(E,1.14,1.32,((-.03,.03,-.02),(.055,-.10,.02)),((0,'L'),(0,'R'),(1,'L')))
handmove(E,1,'L',1.14,1.36,by=E[0]['C'][:,:,1]*-.10,edge=.12)
E[0]['FLp'][:,1]+=.022*W(1.08,1.36) # 紅方左腿撐直時留一點彎，膝蓋才不會突然鎖死
E[1]['KR']-=E[1]['Pd'][:,:,2]*.15*W(1.2,1.34)[:,None]; calm(E,0,'R',1.2,1.42,4) # 藍方落地的右膝不要往內轉過頭；紅方右手抹平
FX=mocap.MOC+'/htrip2_fix.npz'; fx=[{k[1:]:z[k] for k in z.files if k[0]==str(i)} for z in [np.load(FX)] for i in(0,1)] if os.path.exists(FX) else None
w1,w2=W(.55,C0+.30,.15),W(C0+.25,M0-.35,.2); MASK={**{(i,k):np.maximum(w1,w2) for i in(0,1) for k in('WL','WR','EL','ER')},**{(i,k):w1 for i in(0,1) for k in('P','H')}} # relax.py 只准動這些
def post(t): return splice(t,g_,int(round((G0+.30)*60)),int(round(.30*60)),a,TR,12,[r.S for r in R_],{1:[k for k,b in enumerate(R_[1].keys) if b.replace('mixamorig','').endswith(('Leg','Foot','ToeBase'))]}) # 砸拳換回定案的原始角度
t_=np.arange(n)/60
for i,o in((0,(.50,.66)),(1,(.52,.68))): # 拳頭：進場前握緊，快碰到人才一次張開去抓
    for z in 'LR': s_=smoothstep((t_-o[0])/(o[1]-o[0]))[:,None]; E[i]['g'+z]=np.maximum(E[i]['g'+z],.75*(1-smoothstep((t_-.95)/.25))[:,None])*s_
K=tracks(E,fx); NAME='絆腿摔'
for i in(0,1):
    for z in 'LR': guardhand(K,i,z,(.40,.72),42 if z=='L' else 36)
for z in 'LR': straight(K,1,z,2.88,2.96,.18,.20); straight(K,0,z,3.52,9,.18,1,0) # 躺著護臉、撐完地板收拳要出拳時也一樣
GR=[(*g[:6],g[6]+O1,g[7]+O1,*g[8:]) for g in htrip.GR]; ST={}; DOWN={}; LEGS=[(x+O1,y+O1) for x,y in htrip.LEGS]
META=dict(hit=C0,zoom=[1.9,.4],orb=-1.15,ot=[.8,1.6],gm=[1,1.7],hits=[[C0,1]]+[dict(x,t=round(G0+x['t'],3)) for x in g_['hits']],snd=[[.22,'s',.3],[.45+O1,'b10',.35],[.62+O1,'s',.45],[.80+O1,'e',.5],[C0-.18,'b10',.5],[C0-.01,'b21',.9],[C0+.01,'b20',.8],[C0+.08,'o',.7],[C0+.40,'b10',.4],[M0,'b20',.6]]+[[round(G0+x[0],3),*x[1:]] for x in g_['snd']])
