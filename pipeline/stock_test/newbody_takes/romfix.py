"""把超過真人活動範圍的關節拉回來。關節位置（膝、腳、拳頭落點）不變，只改骨頭自轉；頭、騰空的腳會少轉一點。
python3 romfix.py 動作檔.json dn.json 輸出.json [招...]   （dn.json＝同一份動作用 dumpn.cjs 倒出來的）"""
import json,sys,os,numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as G1
from rom import tw
from pose import PAR
un=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def soft(x,lim,k=.75): # 到上限的 75% 開始慢慢壓，不會突然卡住
    a=abs(x); b=lim*k; return np.sign(x)*np.where(a<b,a,b+(lim-b)*np.tanh((a-b)/(lim-b)))
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def smooth(r,s=2.5): # 修正量做時間平滑
    return R.from_rotvec(G1(r.as_rotvec(),s,axis=0,mode='nearest'))
def fix(f,n,B,U,lie=False,first=True): # lie＝倒地的人，腳沒有在支撐
    ix={b:k for k,b in enumerate(B)}; Q=np.array(f['q']).reshape(n,-1,4); P=np.array(f['p']).reshape(n,-1,3); W={b:R.from_quat(Q[:,ix[b]]) for b in B}; iU={b:R.from_quat(U[b]).inv() for b in B}; D=lambda b:W[b]*iU[b]; ch=[]
    # 頭：轉、歪、低仰都限制，脖子分一半
    C=D('Spine2'); H=C.inv()*D('Head'); t,x,z=tw(H); h=D('Hips').inv()*C; t0=tw(h)[0]
    lim=np.minimum(70,np.maximum(35,102-np.maximum(0,t0*np.sign(t)))); t1=soft(t,lim); x1=np.where(x>0,soft(x,48),soft(x,42)); z1=soft(z,32)
    N=R.from_rotvec(np.stack([x1,0*x1,z1],1),degrees=True)*R.from_euler('y',t1[:,None],degrees=True); c=smooth(H.inv()*N)
    if np.degrees(c.magnitude()).max()>3: ch.append(f"頭{np.degrees(c.magnitude()).max():.0f}"); H2=H*c; nk=C.inv()*D('Neck'); a=(H.inv()*nk); W['Neck']=C*nk*R.from_rotvec((nk.inv()*H2*H.inv()*nk).as_rotvec()*.6)*iU['Neck'].inv(); W['Head']=C*H2*iU['Head'].inv()
    for s in('Left','Right'):
        # 膝蓋：大腿、小腿都繞自己的軸轉，讓膝蓋朝向彎的那一面
        a,k,e=[P[:,ix[s+b]] for b in('UpLeg','Leg','Foot')]; th,sh=un(k-a),un(e-k); fl=np.degrees(np.arccos(np.clip((th*sh).sum(1),-1,1))); nn=un(np.cross(th,sh)+1e-9); w=sm(12,34,fl)
        for b,ax,part in((s+'UpLeg',th,8),(s+'Leg',sh,10)):
            X=D(b).apply([1,0,0]); X=un(X-ax*(X*ax).sum(1)[:,None]); g=np.degrees(np.arctan2((np.cross(X,nn)*ax).sum(1),(X*nn).sum(1))); g=np.where(abs(g)>150,0,g); q=np.sign(g)*np.maximum(abs(g)-part,0)*w
            q=G1(q,2.5,mode='nearest')
            if abs(q).max()>3: ch.append(f"{s[0]}{'大腿' if part==8 else '小腿'}{abs(q).max():.0f}"); W[b]=R.from_rotvec(ax*q[:,None],degrees=True)*W[b]
        # 大腿自轉最多 72 度，多的讓小腿分一點；膝蓋和小腿錯開最多 24 度
        hd=D('Hips').inv()*D(s+'UpLeg'); dd=hd.apply([0,-1,0]); ax0=np.cross([0,-1.,0],dd); l=np.linalg.norm(ax0,axis=1)[:,None]; sw=R.from_rotvec(ax0/np.maximum(l,1e-9)*np.arccos(np.clip(-dd[:,1:2],-1,1))); t=(sw.inv()*hd).as_rotvec(degrees=True)[:,1]; q=G1(soft(t,71,.85)-t,2.5,mode='nearest')
        if abs(q).max()>2: ch.append(f"{s[0]}髖{abs(q).max():.0f}"); W[s+'UpLeg']=R.from_rotvec(-th*q[:,None],degrees=True)*W[s+'UpLeg']
        L=D(s+'UpLeg').inv()*D(s+'Leg'); t=tw(L)[0]; X=L.apply([1,0,0]); t=np.degrees(np.arctan2(-X[:,2],X[:,0])); t=np.where(abs(t)>150,0,t); q=G1(t-soft(t,26,.6),2.5,mode='nearest')
        if abs(q).max()>2: ch.append(f"{s[0]}膝{abs(q).max():.0f}"); r=.35; W[s+'UpLeg']=R.from_rotvec(-th*q[:,None]*r,degrees=True)*W[s+'UpLeg']; W[s+'Leg']=R.from_rotvec(sh*q[:,None]*(1-r),degrees=True)*W[s+'Leg']
        # 腳踝：騰空的腳才限制（踩地的腳要貼著墊子）
        toe=P[:,ix[s+'ToeBase'],1]; air=np.ones(n) if lie else sm(.05,.12,toe); L=D(s+'Leg'); F=L.inv()*D(s+'Foot'); t,x,z=tw(F); N=R.from_rotvec(np.stack([np.where(x>0,soft(x,60),soft(x,32)),0*x,soft(z,28)],1),degrees=True)*R.from_euler('y',soft(t,35)[:,None],degrees=True); v=(F.inv()*N).as_rotvec(); v2=(F.inv()*R.from_rotvec(np.stack([np.where(x>0,soft(x,78,.9),x),0*x,z],1),degrees=True)*R.from_euler('y',t[:,None],degrees=True)).as_rotvec(); c=smooth(R.from_rotvec(v*air[:,None]+v2*(1-air)[:,None]))
        if np.degrees(c.magnitude()).max()>3: ch.append(f"{s[0]}腳{np.degrees(c.magnitude()).max():.0f}"); T=D(s+'Foot').inv()*D(s+'ToeBase'); W[s+'Foot']=L*F*c*iU[s+'Foot'].inv(); W[s+'ToeBase']=D(s+'Foot')*T*iU[s+'ToeBase'].inv()
        # 手肘：最多彎 153 度
        a,k,e=[P[:,ix[s+b]] for b in('Arm','ForeArm','Hand')]; u,v=un(k-a),un(e-k); b=np.degrees(np.arccos(np.clip((u*v).sum(1),-1,1))); g=G1(np.maximum(b-153,0),2.5,mode='nearest')
        if g.max()>1 and first: ch.append(f"{s[0]}肘{g.max():.0f}"); r=R.from_rotvec(-un(np.cross(u,v)+1e-9)*g[:,None],degrees=True); [W.__setitem__(s+j,r*W[s+j]) for j in('ForeArm','Hand')]
    return W,ch
if __name__=='__main__':
    A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']
    for k in sys.argv[4:] or d['takes']:
        T=d['takes'][k]; n=T['n']
        for i in([0] if T.get('solo') else [0,1]):
            f=dict(T['f'][i]); al=[]
            for r in range(3): # 平滑會讓最尖的一兩格沒壓夠，再壓兩次
                W,ch=fix(f,n,B,UP[T['who'][i]],lie=bool(T.get('fall')) and i==1,first=r==0); al+=ch; f['q']=np.stack([W[b].as_quat() for b in B],1).reshape(-1)
                if not ch: break
            ch=al
            # 沒有超標也寫回：播放程式每格做的脊椎修正一起存進動作檔
            q=np.array(A['takes'][k]['f'][i]['q'],float).reshape(n,len(B),4)
            for j,b in enumerate(B):
                if b=='Hips': continue
                L=(W[PAR[b]].inv()*W[b]).as_quat(); L*=np.sign((L*q[:,j]).sum(1))[:,None]; q[:,j]=L*1e4
            A['takes'][k]['f'][i]['q']=np.round(q).astype(int).reshape(-1).tolist(); print(k,'出手' if i==0 else '對手',' '.join(ch) or '-')
    json.dump(A,open(sys.argv[3],'w'))
