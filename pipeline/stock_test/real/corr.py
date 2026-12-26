"""關節修正形狀：手肘、膝蓋彎到指定角度時該長的樣子，換算回綁定姿勢的位移（morph target／blendshape），網頁和 Unity 共用。
python3 corr.py 代號 → site/nc_<代號>.bin/.json。在 export_n.py 之後跑（讀它寫好的權重）。
角度＝從綁定姿勢起算（手肘綁定時已彎約 45 度）；執行時每側兩個形狀：0→中角度→大角度 線性內插"""
import numpy as np,json,sys; from scipy import sparse as sp
from scipy.spatial.transform import Rotation as Ro
K=sys.argv[1]; ix=json.load(open(f'site/nb_{K}.json')); b=open(f'site/nb_{K}.bin','rb').read()
rd=lambda k,t,c:np.frombuffer(b,t,ix[k][1],ix[k][0]).reshape(-1,c)
p=rd('p','<f4',3).astype(float); w=rd('w','<f4',4).astype(float); j=rd('j','u1',4).astype(int); T=rd('i','<u2',3).astype(int); B=ix['bones']; H=len(B)
J={n:np.linalg.inv(np.array(m).reshape(4,4).T)[:3,3] for n,m in zip(B,ix['inv'])}
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); G=lambda x,s:np.exp(-(x/s)**2); un=lambda v:v/np.linalg.norm(v)
_,wd=np.unique(p.round(5),axis=0,return_inverse=True); wd=wd.ravel(); fst=np.zeros(wd.max()+1,int); fst[wd]=np.arange(len(wd)); tw=wd[T]; ed=np.r_[tw[:,[0,1]],tw[:,[1,2]],tw[:,[2,0]]]; ed=np.r_[ed,ed[:,::-1]]; nw=len(fst); A=sp.csr_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),(nw,nw)); A.data[:]=1; A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def nrm(P): f=np.cross(P[tw[:,1]]-P[tw[:,0]],P[tw[:,2]]-P[tw[:,0]]); o=np.zeros_like(P); [np.add.at(o,tw[:,k],f) for k in range(3)]; return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
def sm(x,k,m=1.):
    for _ in range(k): x=x+.6*m*(A@x-x)
    return x
P=p[fst]; W=np.zeros((nw,H+6)); [np.add.at(W,(np.arange(nw),j[fst][:,k]),w[fst][:,k]) for k in range(4)]
out=[]; meta=[]
def child(n): S=n[:4] if n[:4]=='Left' else 'Right'; return [i for i,x in enumerate(B) if x.startswith((S+'ForeArm',S+'Hand') if 'Arm' in n else (S+'Leg',S+'Foot',S+'Toe'))]
def joint(S,kind,angs):
    up,mid,end=(S+x for x in(('Arm','ForeArm','Hand') if kind=='elbow' else ('UpLeg','Leg','Foot'))); a0,c,e0=J[up],J[mid],J[end]; U=un(c-a0); D=un(e0-c); LU=np.linalg.norm(c-a0); LD=np.linalg.norm(e0-c)
    if kind=='elbow': ax=un(np.cross(U,D)); base=np.degrees(np.arccos(U@D))
    else: ax=un(np.array([.99,.11 if S=='Left' else -.11,0])); base=6
    F=W[:,child(mid)].sum(1); near=np.linalg.norm(P-c,axis=1)<(.30 if kind=='elbow' else .42); sd=(np.sign(P[:,0])==np.sign(c[0])); act=near&sd&(F+W[:,B.index(up)]+W[:,H+1+(0 if S=='Left' else 3)]*(kind=='elbow')>.35)&(((P-c)@D)/LD<.82)
    N0=nrm(P); lat=(P-c)@ax
    for an in angs:
        R=Ro.from_rotvec(ax*np.radians(an)).as_matrix(); lbs=(1-F)[:,None]*P+F[:,None]*((P-c)@R.T+c)
        S_=np.clip((F-.5)*1.25+.5,0,1); S_=S_*S_*(3-2*S_)*.5+S_*.5; V=Ro.from_rotvec(ax*np.radians(an*S_)[:,None]).apply(P-c)+c   # 每點繞關節轉自己的角度：不會像直接混合那樣往內縮
        d2=R@D; hf=un(U-d2); f=an/angs[-1]; q=V-c; r=q-(q@ax)[:,None]*ax; rn=np.linalg.norm(r,axis=1)+1e-9; u=r/rn[:,None]; ta=un(np.cross(ax,hf)); th=np.degrees(np.arctan2(u@ta,u@hf))   # th：0＝關節最外側的尖端，正負＝沿著上下兩段
        us=((P-a0)@U)/LU; ds=((P-c)@D)/LD; fr=-un(np.cross(ax,U)) if 0 else un(d2-(d2@U)*U)   # fr：大骨這邊的內側（二頭肌／膕窩）
        rad=P-a0-((P-a0)@U)[:,None]*U; rad/=np.linalg.norm(rad,axis=1,keepdims=True)+1e-9; fro=(rad@fr).clip(-1,1)
        dr=D; rd2=P-c-((P-c)@D)[:,None]*D; rd2/=np.linalg.norm(rd2,axis=1,keepdims=True)+1e-9; fd=un(-U-((-U)@D)*D); fdo=(rd2@fd).clip(-1,1)
        h=np.zeros(nw); L=np.abs(lat); lc=ss(.095,.06,rn) if kind=='elbow' else ss(.13,.085,rn)
        if kind=='elbow':
            h+=.0145*f*lc*G(th,25)*G(lat,.026)                                   # 鷹嘴突：手肘的尖
            h-=.0035*f*lc*(G(np.abs(th)-52,20))*G(lat,.030)                      # 尖的上下兩側是平的
            h-=.0030*f*lc*G(th,40)*G(L-.030,.013)                                # 尖的兩旁小凹
            h+=.0110*f*G(us-.60,.20)*ss(.05,.85,fro)*(1-F)                    # 二頭肌縮起來變高
            h-=.0025*f*G(us-.55,.25)*ss(-.2,-.9,fro)*(1-F)                    # 三頭肌拉平
            h+=.0035*f*G(ds-.24,.14)*ss(-.1,.8,fdo)*F                         # 前臂上段被擠鼓
        else:
            h+=.0075*f*lc*G(th+6,20)*G(lat,.024)                                 # 髕骨
            h+=.0045*f*lc*G(th-34,13)*G(lat,.018)                                # 脛骨粗隆
            h-=.0040*f*lc*G(th-15,12)*G(L-.034,.013)                             # 髕骨兩側的凹
            h+=.0050*f*lc*G(th+30,20)*G(L-.036,.018)                             # 股骨髁：膝蓋上緣兩個角，正面看是方的
            h+=.0060*f*G(ds-.24,.16)*ss(-.1,.8,fdo)*F+.005*f*G(us-.72,.18)*ss(.0,.8,fro)*(1-F)   # 小腿肚、大腿後側互相擠鼓
        inn=ss(70,120,np.abs(th))*lc*act*ss(25,75,an); V=lbs+(V-lbs)*.0; V=sm(V,14,sm(inn[:,None],6)*.8)   # 彎折內側攤平，不要擠出小洞（只在大角度；磨太多次整條腿會跟著變細）
        V=V+nrm(V)*(h*act*(1-.8*inn))[:,None]
        # 粗細下限：離關節遠一點的每一點，到骨頭軸線的距離不可以比伸直時小（使用者抓過「腿是不是變細了」）
        for _ in range(4):
            for side,(o0,dd,o1,d1,LL) in enumerate(((a0,U,a0,U,LU),(c,D,c,d2,LD))):
                own=((F<.5) if side==0 else (F>=.5))&act; r0=P-o0; r0=r0-(r0@dd)[:,None]*dd; r0=np.linalg.norm(r0,axis=1); rv=V-o1; al=(rv@d1)/LL; rv=rv-(rv@d1)[:,None]*d1; rr=np.linalg.norm(rv,axis=1)+1e-9
                k=np.maximum(r0/rr-1,0).clip(0,.35)*own*(ss(1.0,.90,al) if side==0 else ss(.0,.09,al)); V=V+rv*k[:,None]
            V=V+.35*act[:,None]*(A@(V-lbs)-(V-lbs))
        V=sm(V,80 if kind=='elbow' else 22,sm((ss(55,100,np.abs(th))*ss(.066,.040,rn)*act*ss(20,60,an) if kind=='elbow' else inn*ss(.085,.05,rn))[:,None],3))   # 只有折痕正中央那一小塊多磨
        ed_=ss(.0,1.,act.astype(float)); m=sm(ed_[:,None],6); V=sm(V,3,.5*m*(F*(1-F)*4).clip(0,1)[:,None]); d=(V-lbs)*m
        M=(1-F)[:,None,None]*np.eye(3)+F[:,None,None]*R; d=np.einsum('vji,vj->vi',M,d); I_=np.einsum('vji,vjk->vik',M,M)+np.eye(3)*.02; d=np.linalg.solve(I_,d[...,None])[...,0]
        # 法線：目標表面的法線轉回綁定姿勢
        Vt=lbs+(V-lbs)*m; nt=nrm(Vt); nr=np.einsum('vji,vj->vi',M,nt); nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9; dn=(nr-N0)*m
        out.append((d,dn)); meta.append(dict(name=f'{S}_{kind}_{an}',up=up,mid=mid,end=end,axis=ax.round(5).tolist(),dir=D.round(5).tolist(),ang=an)); q_=np.linalg.norm(d,axis=1); print(meta[-1]['name'],'綁定彎',round(float(base)),'位移最大 cm',(q_.max()*100).round(2),'點',int((q_>1e-4).sum()))
for S in('Left','Right'): joint(S,'elbow',(50,105)); joint(S,'knee',(65,130))
bn=b''; R_=[]
for (d,dn),m in zip(out,meta):
    k=(np.abs(d).max(1)>1e-4)|(np.abs(dn).max(1)>.02); v=np.where(k[wd])[0]; a=np.round(d[wd[v]]*1e5).clip(-32767,32767).astype('<i2'); n=np.round(dn[wd[v]]*1e4).clip(-32767,32767).astype('<i2'); m['at']=[len(bn),int(len(v))]; bn+=v.astype('<u2').tobytes()+a.tobytes()+n.tobytes(); bn+=b'\0'*(-len(bn)%4)
open(f'site/nc_{K}.bin','wb').write(bn); json.dump(meta,open(f'site/nc_{K}.json','w')); print(len(bn)//1024,'KB')
