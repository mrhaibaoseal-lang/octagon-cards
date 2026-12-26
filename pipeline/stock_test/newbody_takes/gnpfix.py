"""騎乘砸拳：把腰的扭轉分給骨盆、整條脊椎和鎖骨。拳頭、手掌、腳踝的位置和節奏一格都不動，用反向運動接回去。
python3 gnpfix.py 舊動作檔 新動作檔 模型資料夾 [招...]"""
import sys,json,os
from raw import *
from rom import tw
from scipy.ndimage import gaussian_filter1d as G1
PEL,CH,LEAD,PIT=float(os.environ.get('PEL',.35)),float(os.environ.get('CH',.12)),2,float(os.environ.get('PIT',.15))   # 骨盆分幾成、胸口少轉幾成、骨盆比胸口早動幾格、前彎由骨盆分幾成
FR=(.36,.70)                                                                    # 腰、中背各走到總彎扭的幾成
CLAV=(.6,14)                                                                    # 鎖骨補幾成、最多幾度
nm=lambda v:np.linalg.norm(v,axis=1)[:,None]
un=lambda v:v/nm(v)
def arc(a,b): # 每格把方向 a 轉到 b 的最短轉動
    a,b=un(a),un(b); x=np.cross(a,b); s=nm(x); g=np.arctan2(s,(a*b).sum(1)[:,None]); return R.from_rotvec(x/np.maximum(s,1e-9)*g)
def two(r,a,b,c,T,K,L): # 兩段反向運動：c 到 T，中間關節靠近原本的位置 K；末端朝向 L 不變
    A=r.pos(a); l1,l2=np.linalg.norm(r.off[b]),np.linalg.norm(r.off[c]); d=T-A; m=nm(d); g=np.minimum(m,(l1+l2)*.998); d=d/m; x=(l1*l1-l2*l2+g*g)/(2*g); h=np.sqrt(np.maximum(l1*l1-x*x,0)); p=K-A; p=un(p-d*(p*d).sum(1)[:,None]); k=A+d*x+p*h
    r.W[a]=arc(r.pos(b)-A,k-A)*r.W[a]; B=r.pos(b); r.W[b]=arc(r.pos(c)-B,A+d*g-B)*r.W[b]; r.W[c]=L; return float((m-g).max())
LIFT=.03 # 腳背原本陷進墊子約 3 公分
def foe(f,B,sk): # 躺著的人：兩腳原本離墊子約 2.5 公分，踩回去
    r=Raw(f,B,sk)
    for s in('Left','Right'): T=r.pos(s+'Foot').copy(); T[:,1]-=.026; L=r.W[s+'Foot']; two(r,s+'UpLeg',s+'Leg',s+'Foot',T,r.pos(s+'Leg'),L)
    f['q']=r.q()
def fix(f,B,U,sk):
    r=Raw(f,B,sk); U={b:R.from_quat(U[b]) for b in r.B}; D=lambda b:r.W[b]*U[b].inv(); S=('Left','Right')
    keep={b:r.pos(b) for s in S for b in(s+'Arm',s+'ForeArm',s+'Hand',s+'Leg',s+'Foot')}; W0=dict(r.W); hd0=r.pos('Head'); toe0={s:r.pos(s+'ToeBase')[:,1] for s in S}; H,C,N,Hd=[D(b) for b in('Hips','Spine2','Neck','Head')]
    t,bx,_=tw(H.inv()*C); ld=G1(t[np.minimum(np.arange(r.n)+LEAD,r.n-1)],1.2,mode='nearest'); Y=lambda a:R.from_euler('y',a[:,None],degrees=True)
    H2=Y(PEL*ld)*H*R.from_euler('x',PIT*G1(bx,3,mode='nearest')[:,None],degrees=True); C2=C*Y(-CH*t); v=(H2.inv()*C2).as_rotvec(); d=C2*C.inv()
    r.W['Hips']=H2*U['Hips']; r.W['Spine']=H2*R.from_rotvec(v*FR[0])*U['Spine']; r.W['Spine1']=H2*R.from_rotvec(v*FR[1])*U['Spine1']; r.W['Spine2']=C2*U['Spine2']
    r.W['Neck']=C2*R.from_rotvec((C2.inv()*Hd).as_rotvec()*.5)*U['Neck']; err=0
    for s in S:
        r.W[s+'Shoulder']=d*W0[s+'Shoulder']; o=r.pos(s+'Shoulder'); a=arc(r.pos(s+'Arm')-o,keep[s+'Arm']-o).as_rotvec(degrees=True)*CLAV[0]; m=np.linalg.norm(a,axis=1)[:,None]; r.W[s+'Shoulder']=R.from_rotvec(a*np.minimum(1,CLAV[1]*np.tanh(m/CLAV[1])/np.maximum(m,1e-6)),degrees=True)*r.W[s+'Shoulder']
        for _ in range(4): # 手臂伸直還差幾公分：肩膀往拳頭送過去
            A=r.pos(s+'Arm'); v2=keep[s+'Hand']-A; gap=G1(np.maximum(nm(v2)-(np.linalg.norm(r.off[s+'ForeArm'])+np.linalg.norm(r.off[s+'Hand']))*.992,0),1,axis=0,mode='nearest'); r.W[s+'Shoulder']=arc(A-o,A+un(v2)*gap*1.2-o)*r.W[s+'Shoulder']
        err=max(err,two(r,s+'Arm',s+'ForeArm',s+'Hand',keep[s+'Hand'],keep[s+'ForeArm'],W0[s+'Hand']),two(r,s+'UpLeg',s+'Leg',s+'Foot',keep[s+'Foot'],keep[s+'Leg'],W0[s+'Foot']))
    for s in S: # 腳踝側翻本來就超過真人範圍幾度，壓回來
        L,F=D(s+'Leg'),D(s+'Foot'); tt,x,z=tw(L.inv()*F); c=lambda v,m:np.sign(v)*np.minimum(abs(v),m); N=L*R.from_rotvec(np.stack([x,0*x,c(z,43)],1),degrees=True)*R.from_euler('y',c(tt,53)[:,None],degrees=True); d=N*F.inv(); r.W[s+'Foot']=d*r.W[s+'Foot']; r.W[s+'ToeBase']=d*W0[s+'ToeBase']; up=toe0[s]-r.pos(s+'ToeBase')[:,1]+LIFT; T=keep[s+'Foot'].copy(); T[:,1]+=up; F2=r.W[s+'Foot']; toe=r.W[s+'ToeBase']; two(r,s+'UpLeg',s+'Leg',s+'Foot',T,keep[s+'Leg'],F2); r.W[s+'ToeBase']=toe
    for n in(48,80,124): print(n,'打中時拳頭差',[round(float(nm(r.pos(s+'Hand')-keep[s+'Hand'])[n,0]*100),2) for s in S],end=' ')
    t2=tw((D('Hips')).inv()*D('Spine2'))[0]; mv=lambda b:max(float(nm(r.pos(s+b)-keep[s+b]).max()) for s in S)*100
    print(f'扭轉 {abs(t).max():.0f}→{abs(t2).max():.0f} 度；伸不到 {err*100:.1f} 公分；最多移動：頭 {float(nm(r.pos("Head")-hd0).max())*100:.1f} 肩 {mv("Arm"):.1f} 肘 {mv("ForeArm"):.1f} 拳 {mv("Hand"):.1f} 膝 {mv("Leg"):.1f} 踝 {mv("Foot"):.1f} 公分')
    f['q']=r.q()
if __name__=='__main__':
    a,b,site=sys.argv[1:4]; d=json.load(open(a)); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json'))
    for k in sys.argv[4:] or('gnp_m','gnp_t'):
        w=d['takes'][k]['who'][0]; print(k,end=' '); fix(d['takes'][k]['f'][0],d['bones'],UP[w],skel(f'{site}/{w}.glb')); foe(d['takes'][k]['f'][1],d['bones'],skel(f"{site}/{d['takes'][k]['who'][1]}.glb"))
        for h in d['takes'][k]['hits']: # 舊檔把出拳的手標反了（第 1、3 拳是右手）；汗珠和音效會跟著手跑
            i=int(np.argmin([abs(h['t']*60-n) for n in(48,80,124)])); h['l']=('RightHand','LeftHand','RightHand')[i]
    json.dump(d,open(b,'w'),separators=(',',':'),ensure_ascii=False)
