import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cfg; CF=cfg.load()
# 照 6 張照片的輪廓修頭型：頭頂、後腦、額頭、臉側、下顎。在 hair.py 之後、paint.py 之前跑；讀 cari_raw.npz、寫 cari.npz
# 五官、耳朵、脖子不動。python shape.py report 只量不改（check.py 也用這裡的 measure）
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
from scipy.ndimage import distance_transform_edt as EDT, binary_opening as BO
from PIL import Image, ImageDraw
F=5760; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
SH=CF['shape']; T=np.load('uv.npz')['T']; BF=np.load('base_fit.npz'); m=np.load('mesh.npz'); D=np.load('v2/disp.npz')
v0=BF['v']; pc=cfg.canon(v0,BF); ears=BF['ears']; sel=(v0[:,1]>.245)&(v0[:,2]>.06); used=np.unique(T)
def vnorm(v):
    n=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); o=np.zeros_like(v); [np.add.at(o,T[:,i],n) for i in range(3)]; return o/np.linalg.norm(o,axis=1,keepdims=True).clip(1e-12)
def pose(k):
    c=m[f'c{k}'].astype(float); a=v0[sel]-v0[sel].mean(0); b=c[sel]-c[sel].mean(0); U,_,Vt=np.linalg.svd(a.T@b); R=(U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt).T; return R,c[sel].mean(0)-R@v0[sel].mean(0)
def outer(v): return v+vnorm(v)*D['d'][:,None]+(D['off'] if 'off' in D else 0)          # 含頭髮、鬍子厚度的外表面
MASK={}
def photo(k):
    if k not in MASK:
        a=np.asarray(Image.open(f'v2/p{k}.png').convert('RGBA').resize((768,960),Image.LANCZOS))[...,3]>128; a=BO(a,iterations=3); MASK[k]=(a,EDT(a)-EDT(~a))
    return MASK[k]
def raster(x):
    im=Image.new('L',(768,960)); d=ImageDraw.Draw(im); [d.polygon([tuple(x[i]) for i in t],fill=255) for t in T]; return np.asarray(im)>0
th=np.degrees(np.arctan2(np.abs(pc[:,0]),pc[:,2]-.030)); y=pc[:,1]
skull=(y>.335)|((th>85)&(y>.262)); fore=(th<55)&(y>.330)&(y<.365); jaw=(y<.300)&(y>.172)&(th<92)&(ears<.05)
def measure(v):
    "每個角度：模型外緣的頂點離照片輪廓多遠（公尺，正＝模型太小）"
    x=outer(v); n=vnorm(x); I,E,K=[],[],[]
    for k in range(6):
        R,t=pose(k); c=x@R.T+t; px=np.c_[384+F*c[:,0]/c[:,2],480+F*c[:,1]/c[:,2]]; mk=raster(px); dm=EDT(mk); a,sd=photo(k)
        q=np.round(px).astype(int); ok=np.zeros(len(v),bool); ok[used]=1; ok&=(q[:,0]>4)&(q[:,0]<763)&(q[:,1]>4)&(q[:,1]<955); q=np.clip(q,0,[767,959])
        nv=n@R.T; ray=c/np.linalg.norm(c,axis=1,keepdims=True); ok&=(dm[q[:,1],q[:,0]]<2.5)&(np.abs((nv*ray).sum(1))<.30)&(ears<.05)
        ok&=(skull if k in SH['full'] else fore&(k in SH['forehead']))|(jaw&(k in SH['jaw']))
        i=np.where(ok)[0]; e=(sd[q[i,1],q[i,0]]-dm[q[i,1],q[i,0]])*c[i,2]/F; g=np.abs(e)<.016; I.append(i[g]); E.append(e[g]); K.append(np.full(g.sum(),k))
    return np.concatenate(I),np.concatenate(E),np.concatenate(K)
def table(v):
    i,e,k=measure(v); out={}
    for nm,w in (('頭頂與後腦',skull[i]&(th[i]>=0)),('臉側與下顎',jaw[i]&~skull[i])):
        for kk in range(6):
            s=w&(k==kk)
            if s.sum()>12: out[f'照片{kk} {nm}']=(np.median(e[s])*1e3,np.percentile(np.abs(e[s]),90)*1e3)
    return out
def dent(v):
    "頭頂正中央比兩旁低多少（毫米）：前後切片看，正常的頭中間最高"
    x=outer(v); d=[]
    for z0 in np.arange(-.05,.066,.01):
        g=(skull&np.isin(np.arange(len(v)),used))&(np.abs(x[:,2]-z0)<.006); mid=g&(np.abs(x[:,0])<.006); s=g&(np.abs(np.abs(x[:,0])-.022)<.006)
        if mid.sum()>2 and s.sum()>4: d.append(np.sort(x[s,1])[-4:].mean()-np.sort(x[mid,1])[-3:].mean())
    return max(d)*1e3
if __name__=='__main__':
    raw='cari_raw.npz' if os.path.exists('cari_raw.npz') else 'cari.npz'; C=dict(np.load(raw)); v=C['vb'].copy()
    show=lambda h,t:print(h,*[f'{k} 中位 {a:+.1f} / 九成 {b:.1f} mm' for k,(a,b) in t.items()],sep='\n  ')
    show('修之前',table(v))
    if SH['on'] and 'report' not in sys.argv:
        n_=len(v); i=np.r_[T[:,0],T[:,1],T[:,2]]; j=np.r_[T[:,1],T[:,2],T[:,0]]; A=sp.coo_matrix((np.ones(len(i)*2),(np.r_[i,j],np.r_[j,i])),shape=(n_,n_)).tocsr(); A.data[:]=1; L=sp.diags(np.asarray(A.sum(1)).ravel())-A
        mi=np.load('mirror.npy'); face=ss(.050,.042,np.abs(pc[:,0]))*ss(.336,.326,y)*(pc[:,2]>.05)                                                    # 五官區
        free=(1-face)*(1-ss(.0,.05,ears))*ss(.168,.182,y+.25*np.clip(.06-pc[:,2],0,.09)*(y<.30)); free[(y<.25)&(th>92)]=0; total=np.zeros((n_,3))
        for it in range(6):
            i,e,k=measure(v); w=np.zeros(n_); s=np.zeros(n_); np.add.at(w,i,1.); np.add.at(s,i,np.clip(e,-.010,.010)); w=w+w[mi]; s=s+s[mi]   # 左右平均，避免歪頭
            b=np.divide(s,w,out=np.zeros(n_),where=w>0); W=sp.diags(np.minimum(w,3)); H=W+SH['smooth']*(L.T@L)+sp.diags(1e-4+200*(1-free)); d=splu(H.tocsc()).solve(np.minimum(w,3)*b)
            d=np.clip(.5*(d+d[mi]),-.012,.012)*free; dv=vnorm(v)*(d*.8)[:,None]; v=v+dv; total+=dv
        for q in C:
            if q.startswith('v'): C[q]=C[q]+total
        show('修之後',table(v)); print('頭頂中央凹陷 mm',round(dent(v),2)); print('最大移動 mm',(np.linalg.norm(total,axis=1).max()*1e3).round(1))
    np.savez('cari.npz',**C)
