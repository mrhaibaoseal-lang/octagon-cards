"""下顎輪廓照照片修：python jawfit.py 代號 工作資料夾 [apply]
標記檔的 jaw＝照片上臉的外緣（耳垂到下巴一圈）。先用五官做相似對齊（只差平移、大小、旋轉），再量模型外緣差多少；
左右取平均保持對稱，五官、耳朵、頭頂釘住不動。apply 時存 jaw_代號.npy（GNM 座標的位移），newhead.py 會加上去。"""
import sys; WD=sys.argv[2]; AP='apply' in sys.argv
import fitpose as fp; from fitpose import *
from scipy.interpolate import RBFInterpolator
x=np.load(H+f'pose_{K}.npz')['x']; L=np.load(H+f'lmi_{K}.npy'); hd=G.parts['Head']; rot,rt=un(x); R,t=G.fk({**G.fist,**rot},rt); W,M=G.pose(hd,R,t); c=cam(W); q=c[:,:2]
ks=[int(k) for k in MK['lm68'] if k not in('8','57')]; V=np.array([MK['lm68'][str(k)] for k in ks],float); A=q[L[ks]]; ma,mv=A.mean(0),V.mean(0); a=(A-ma)@[1,1j]; b=(V-mv)@[1,1j]; z=(a.conj()@b)/(a.conj()@a); T=lambda p:(lambda s:np.c_[s.real,s.imag])(((p-ma)@[1,1j])*z)+mv; q2=T(q); print(K,'五官大小 照片/模型',abs(z).round(3),'旋轉',np.degrees(np.angle(z)).round(1))
b0=np.load(WD+'/base.npz'); XG=np.load(H+f'xg_{K}.npy'); ear=b0['ears'][cKDTree(b0['v']).query(XG)[1]]>0; lm=b0['lm']; P=np.array(MK['jaw'],float)
tri=hd['T']; fn=np.cross(W[tri[:,1]]-W[tri[:,0]],W[tri[:,2]]-W[tri[:,0]]); n=np.zeros_like(W); [np.add.at(n,tri[:,i],fn) for i in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; vd=np.array([0,cy,DST])-W; vd/=np.linalg.norm(vd,axis=1,keepdims=True); f=(n*vd).sum(1); f*=np.sign(np.median(f[L[ks]]))
JL=np.concatenate([np.linspace(lm[i],lm[i+1],8) for i in range(16)]); jaw=(~ear)&(cKDTree(JL).query(XG)[0]<.012)&(f>-.05); cen=V.mean(0); I=np.where(jaw)[0]; ang=lambda p:np.arctan2(p[:,0]-cen[0],p[:,1]-cen[1]); mpp=DST/F
ai=ang(q2[I]); r=np.linalg.norm(q2[I]-cen,axis=1); D=[];Q=[]
for p in P:
    s=np.abs(ai-ang(p[None]))<.035
    if not s.any(): D.append(np.nan); Q.append(-1); continue
    m=np.where(s)[0]; j=m[np.argmax(r[m])]; D.append((np.linalg.norm(p-cen)-r[j])*mpp*1000); Q.append(I[j])
D=np.array(D); Q=np.array(Q); print('下顎外緣 照片比模型多幾公釐（畫面左→下巴→右）',D.round(1).tolist())
if AP:
    ok=Q>=0; s0=float(np.linalg.norm(XG[L[36]]-XG[L[45]])/np.linalg.norm(q2[L[36]]-q2[L[45]])/mpp); X0=XG[Q[ok]]; Dm=D[ok]/1000*s0; ctr=np.array([0,lm[[36,45,48,54],1].mean(),0]); u=X0*[1,1,0]-ctr; u/=np.linalg.norm(u,axis=1,keepdims=True); d=u*Dm[:,None]; pts=np.r_[X0,X0*[-1,1,1]]; dd=np.r_[d,d*[-1,1,1]]/1.0
    # 左右同一高度的量取平均
    from scipy.ndimage import gaussian_filter1d; w=np.exp(-((pts[:,None]-pts[None])**2).sum(-1)/(2*.008**2)); dd=(w@dd)/w.sum(1,keepdims=True)
    top=XG[:,1]>lm[27,1]; fix=np.r_[lm[17:68],XG[ear][::40],XG[top][::60],XG[(XG[:,2]<-.01)][::60],XG[XG[:,1]<lm[8,1]-.07][::30]]; f_=RBFInterpolator(np.r_[pts,fix],np.r_[dd,0*fix],kernel='linear',smoothing=1e-3,neighbors=60)(XG); _t=cKDTree(XG); _d,_i=_t.query(XG,k=60); _w=np.exp(-_d**2/(2*.010**2))[...,None]; f_=(f_[_i]*_w).sum(1)/_w.sum(1); f_[ear]*=1; old=np.load(H+f'jaw_{K}.npy') if os.path.exists(H+f'jaw_{K}.npy') else 0; np.save(H+f'jaw_{K}.npy',old+f_); print('最大位移 mm',(np.linalg.norm(f_,axis=1).max()*1000).round(1))

from PIL import ImageDraw
bg=Image.new('RGBA',im.size,(120,120,120,255)); bg.alpha_composite(im); d_=ImageDraw.Draw(bg); [d_.ellipse((*(p-1),*(p+1)),fill=(0,255,0,255)) for p in q2[I]]; [d_.ellipse((*(p-2),*(p+2)),fill=(255,0,0,255)) for p in P]; [d_.ellipse((*(q2[j]-2),*(q2[j]+2)),fill=(0,0,255,255)) for j in Q if j>=0]; [d_.ellipse((*(p-2),*(p+2)),fill=(255,255,0,255)) for p in q2[L]]
bg.crop((int(cen[0]-200),int(cen[1]-230),int(cen[0]+200),int(cen[1]+220))).resize((800,900)).convert('RGB').save(f'/tmp/jw_{K}.png')
