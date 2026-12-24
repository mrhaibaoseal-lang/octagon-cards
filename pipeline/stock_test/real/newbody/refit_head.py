"""只重解脖子和頭的角度：python refit_head.py 代號
標記檔的 lm68＝照片上的臉部特徵點（68 點編號：36/39/42/45 眼角、33 鼻底、48/54 嘴角、51 上唇、8 下巴），
比「眼睛、鼻尖、下巴」四點準：四點的模型位置是猜的，會把頭解成低頭，臉看起來變長。先跑 lmi.py。"""
import fitpose as fp; from fitpose import *
from scipy.spatial.transform import Rotation as Rn
x=np.load(H+f"pose_{K}.npz")["x"]; L=np.load(H+f'lmi_{K}.npy'); ks=[int(k) for k in MK['lm68']]; V=np.array([MK['lm68'][str(k)] for k in ks],float); hd=G.parts['Head']; print(len(hd['p']))
iN=3*[b for b,_,_ in DOF].index('Neck')
def q_(h): y=x.copy(); y[iN:iN+6]=h; rot,rt=un(y); R,t=G.fk({**G.fist,**rot},rt); return cam(G.pose(hd,R,t,[L[k] for k in ks])[0])[:,:2]
# 整體平移不管（脖子長短由身體決定），只看形狀；大小差異也列出來
def r2(h): q=q_(h)-V; return np.r_[(q-q.mean(0)).ravel()/3,(h[:3]-h[3:])/.25]
h=min((least_squares(r2,np.r_[s,s],max_nfev=80) for s in ([0,0,0],[.2,0,0],[-.2,0,0],[0,.3,0],[0,-.3,0])),key=lambda r:r.cost).x
q=q_(h); print(K,'脖子、頭轉角（度）',np.degrees(np.linalg.norm(h[:3])).round(),np.degrees(np.linalg.norm(h[3:])).round(),'整體偏移 px',(q-V).mean(0).round(),'誤差',dict(zip(ks,((q-V)-(q-V).mean(0)).round(1).tolist())))
s=lambda a,b,Q:np.linalg.norm(Q[ks.index(a)]-Q[ks.index(b)]); print('兩眼寬 模型/照片',round(s(36,45,q)/s(36,45,V),3),'眼到下巴',round(np.linalg.norm((q[ks.index(36)]+q[ks.index(45)])/2-q[ks.index(8)])/np.linalg.norm((V[ks.index(36)]+V[ks.index(45)])/2-V[ks.index(8)]),3))
x[iN:iN+6]=h; np.savez(H+f"pose_{K}.npz",x=x)
