"""左架選手的動作：把同一段真人對打裡的一個人左右鏡像，另一個人不動。python3 mirror.py strike.json duo.json
每招兩個版本：<招>_m＝Makhachev 出手（紅位鏡像）、<招>_t＝Topuria 出手（藍位鏡像）。
兩人原本會一起繞圈，只鏡像一個就會走散：先把「兩人連線」的平移和旋轉拿掉，腳只在本來就離地或移動時才補位移，所以不會滑步。"""
import json,sys,numpy as np
from scipy.ndimage import gaussian_filter1d as gf
from scipy.spatial.transform import Rotation as Ro
SRC,DST=sys.argv[1:3]; S=json.load(open(SRC)); N=S['bones']
SW=[N.index(b.replace('Left','#').replace('Right','Left').replace('#','Right')) for b in N]
swap=lambda s:s.replace('Left','#').replace('Right','Left').replace('#','Right')
def clock(ft,fall):
    """每隻腳自己的時鐘：踩住時停、移動時才走"""
    n=len(ft); t=np.arange(n,dtype=float); v=np.linalg.norm(np.gradient(gf(ft[:,[0,2]],1,axis=0),axis=0),axis=1)*60; still=(v<.35)&(ft[:,1]<.05); out=t.copy(); keep=np.zeros(n,bool); i=0
    while i<n:
        if not still[i]: i+=1; continue
        j=i
        while j+1<n and still[j+1]: j+=1
        if j-i>=5: out[i:j+1]=(i+j)/2; keep[i:j+1]=1
        i=j+1
    keep[[0,-1]]=1; k=np.flatnonzero(keep); return np.interp(t,k,out[k])
def aligned(T):
    n=T['n']; P=[np.array(f['p']).reshape(n,3) for f in T['f']]; e=int(T['fall']*60)+6 if 'fall' in T else n
    d=P[1]-P[0]; b=np.unwrap(np.arctan2(d[:,2],d[:,0])); m=(P[0]+P[1])/2
    for a in (b,m): a[e:]=a[min(e,n-1)]
    b=gf(b,14,mode='nearest'); mz=gf(m,14,axis=0,mode='nearest'); mz[:,1]=0; h=int(T['hits'][-1]['t']*60)
    at=lambda A,t:np.interp(t,np.arange(n),A)
    def tf(p,t):      # 位置 p 在時刻 t 的對齊
        a=at(b,t); q=p-np.stack([at(mz[:,0],t),0*t,at(mz[:,2],t)],1); c,s=np.cos(a),np.sin(a); return np.stack([q[:,0]*c+q[:,2]*s+mz[h,0],q[:,1],-q[:,0]*s+q[:,2]*c],1)
    out=[]; t=np.arange(n,dtype=float)
    for i,f in enumerate(T['f']):
        q=(Ro.from_euler('y',np.repeat(b,22)[:,None])*Ro.from_quat(np.array(f['q']).reshape(-1,4))).as_quat().reshape(n,22,4); F=np.array(f['foot']).reshape(n,2,5).copy(); sl=[]
        for j in(0,1):
            c=clock(F[:,j],0); x=tf(F[:,j,:3]*[1,0,1],c); F[:,j,0],F[:,j,2]=x[:,0],x[:,2]; F[:,j,3]+=at(b,c)
        out.append(dict(q=q,p=tf(P[i],t),foot=F,fa=np.array(f['fa']).reshape(n,2)))
    print(f"  連線轉 {np.degrees(np.ptp(b)):.0f} 度、中點走 {np.linalg.norm(mz-mz[h],axis=1).max():.2f} 公尺（已拿掉）"); return out
def mirror(f):
    # 世界對 z 鏡像，但人站直時的左右是 x 軸，所以要再補轉 180 度
    n=len(f['q']); q=(Ro.from_quat((f['q'][:,SW]*[-1,-1,1,1]).reshape(-1,4))*Ro.from_euler('y',np.pi)).as_quat().reshape(n,22,4); F=f['foot'][:,::-1].copy(); F[...,2]*=-1; F[...,3]=np.pi-F[...,3]; return dict(q=q,p=f['p']*[1,1,-1],foot=F,fa=f['fa'][:,::-1])
def pack(f):
    q=f['q'].copy()
    for i in range(1,len(q)): z=(q[i]*q[i-1]).sum(1)<0; q[i][z]*=-1
    return dict(q=q.round(4).ravel().tolist(),p=f['p'].round(4).ravel().tolist(),foot=f['foot'].round(4).ravel().tolist(),fa=f['fa'].round(3).ravel().tolist())
out={**S,'takes':{}}
for k,T in S['takes'].items():
    print(k); A=aligned(T)
    for w,r in((0,'m'),(1,'t')):
        f=[mirror(x) if i==w else x for i,x in enumerate(A)]; ks=int(T['hits'][-1]['l'].startswith('Right'))^(w==0)
        if k=='block':      # 抬膝擋的那條腿鏡像後在另一側，擋不到這一踢：改成兩腳踩穩、手臂硬擋
            g=f[1]; g['fa']=g['fa']*0; b=g['foot']; i0=0
            for j in(0,1): b[:,j,1]=np.minimum(b[:,j,1],.02)
        # 有些片段停在踏步踏到一半：最後半秒把還抬著的腳放下來，不要單腳懸著停住
        n=T['n']; u=np.clip((np.arange(n)-(n-32))/20,0,1); u=(1-u*u*(3-2*u))[:,None]
        for i,x in enumerate(f):
            if 'fall' in T and T['fall']>0 and i==1: continue
            x['fa']=x['fa']*u; x['foot'][...,1]=np.where(x['foot'][...,1]>0,x['foot'][...,1]*u,x['foot'][...,1])
        H=[{**h,'l':swap(h['l']) if h['w']==w else h['l']} for h in T['hits']]
        out['takes'][f'{k}_{r}']={**T,'hits':H,'f':[pack(x) for x in f],'who':['m','t'] if w==0 else ['t','m'],'ks':ks,**({'orb':.55} if (k,r)==('ko','t') else {}),   # 鏡像後他往遠側倒，會被站著的人擋住：鏡頭轉過去看
            'hj':0 if w==0 else 1}
json.dump(out,open(DST,'w'),separators=(',',':'))
