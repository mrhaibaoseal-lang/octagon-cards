"""頭的大小、後腦、脖子厚度和肌肉：直接改做好的頭（<底稿>.glb、_cards.json）和身體（nb_*.bin），兩層用同一個形變，接縫不會分開。
python3 neckfix.py 代號 輸入資料夾 輸出資料夾；設定在 body.json 的 neck。單位公分（乘過身高比例），原點在腳底正中。"""
import sys,os,json,struct,base64,shutil,numpy as np
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d,median_filter
from scipy.spatial import cKDTree
K,IN,OUT=sys.argv[1:4]; S='t' if K in 'tha' else 'm'; os.environ['FT']=K; sys.path.insert(0,'/tmp/bodies')
import fighter as F; from glb import load
C=dict(json.load(open(os.path.dirname(os.path.abspath(__file__))+'/body.json'))[K].get('neck',{}),**json.loads(os.environ.get('NECK','{}'))); sc=np.array(F.CFG['sc'],float)*100
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
U=np.array(json.load(open(os.path.dirname(os.path.abspath(__file__))+'/body.json'))['m']['sc'])*100/sc   # 脖子肌肉的位置照 Makhachev 量，換算到這位
# ── 讀 ──
g=bytearray(open(f'{IN}/{S}.glb','rb').read()); D,acc=load(f'{IN}/{S}.glb'); n0=struct.unpack('<I',g[12:16])[0]; off=28+n0; sk=D['skins'][0]; nm=[D['nodes'][j]['name'].replace('mixamorig:','') for j in sk['joints']]
ibm=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); R=np.array([Ro.from_quat(F.REST[n]['g']).as_matrix() for n in nm]); J=np.array([F.REST[n]['h'] for n in nm]); t=np.array([np.linalg.inv(ibm[b])[:3,3]-R[b]@J[b] for b in range(len(nm))])
prim=lambda n:D['meshes'][[x for x in D['nodes'] if x.get('name')==n and 'mesh' in x][0]['mesh']]['primitives'][0]
def neutral(A):
    w=A['WEIGHTS_0'].astype(float); w/=w.sum(1,keepdims=True); j=A['JOINTS_0']; M=np.einsum('vk,vkij->vij',w,R[j]); T=np.einsum('vk,vki->vi',w,t[j]); return np.linalg.solve(M,(A['POSITION']-T)[...,None])[...,0]*sc,M,T
def put(i,a):
    a=np.ascontiguousarray(a,'<f4'); A=D['accessors'][i]; o=off+D['bufferViews'][A['bufferView']].get('byteOffset',0)+A.get('byteOffset',0); assert A['count']*3==a.size; g[o:o+a.nbytes]=a.tobytes()
rd=lambda n:{k:acc(i) for k,i in prim(n)['attributes'].items()}
HA=rd('Head'); H,HM,HT=neutral(HA); HI=acc(prim('Head')['indices']).reshape(-1,3); EY={n:neutral(rd(n)) for n in('Eye_L','Eye_R')}
nb=bytearray(open(f'{IN}/nb_{S}.bin','rb').read()); ix=json.load(open(f'{IN}/nb_{S}.json')); f=lambda k,ty,c:np.frombuffer(bytes(nb),ty,ix[k][1],ix[k][0]).reshape(-1,c); P=f('p','<f4',3).astype(float)*sc; PN=f('n','<f4',3).astype(float); PI=f('i','<u2',3).astype(int)
def normals(P,I):
    _,w=np.unique(P.round(3),axis=0,return_inverse=True); w=w.ravel(); fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); q=np.zeros((w.max()+1,3)); [np.add.at(q,w[I[:,k]],fn) for k in range(3)]; return nz(q)[w]
# ── 形變 ──
ey=np.concatenate([EY['Eye_L'][0],EY['Eye_R'][0]]); eye=ey[:,1].mean(); fz=ey[:,2].max(); mid=H[(np.abs(H[:,0])<.7)&(H[:,1]<eye-8)&(H[:,2]>fz-3)]; chin=mid[:,1].min()
def skull(p,w=None):
    """頭整體縮放（下巴留在原位），再把耳朵後面的深度收一點"""
    k=C.get('scale',1.); q=np.c_[p[:,0]*k*C.get('width',1.),chin+(p[:,1]-chin)*k,8+(p[:,2]-8)*k]; b=5.*k; d=np.minimum(q[:,2]-b,0); q[:,2]+=-d*(1-C.get('back',1.))*ss(0,-3,d)
    if w is None: x,y,z=p.T; w=np.maximum(ss(chin+1.5,chin+10,y),ss(10.5,13.5,z)*ss(chin-2.5,chin-.5,y))
    return p+(q-p)*w[:,None]
def seg(p,a,b):
    a,b=np.array(a,float)/U,np.array(b,float)/U; d=b-a; s=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-s[:,None]*d,axis=1),s
def neck(p,n):
    """沿法線推：後頸和斜方肌加厚、胸鎖乳突肌、喉結、鎖骨上方的凹處。k＝肌肉深淺"""
    m=p*[1,1,1]; a=np.c_[np.abs(p[:,0]),p[:,1:]]; k=C.get('muscle',1.); th=C.get('thick',.8); G=lambda d,r:np.exp(-(d/r)**2); h=np.zeros(len(p)); y=p[:,1]*U[1]; z=p[:,2]*U[2]
    d,s=seg(a,(5.4,162.,-.8),(8.6,150.4,-1.6)); d2,s2=seg(a,(8.6,150.4,-1.6),(14.5,146.8,-3.2)); h+=th*np.maximum(1.9*G(d,3.3)*ss(.1,.65,s)*(1-.6*ss(.6,1.,s)),.76*G(d2,3.3)*(1-ss(0,1.,s2)))           # 斜方肌：後腦斜到肩膀
    d,s=seg(a,(0,160,-1),(0,151,-3.5)); h+=.3*th*G(d,3.2)*(1-ss(.6,1.,s))
    d,s=seg(a,(6.4,158.5,3.2),(1.7,147.8,9.2)); h+=k*(.60*G(d,1.6)-.10*G(d,3.))*ss(.02,.38,s)*(1-.3*s)        # 胸鎖乳突肌
    d,s=seg(a,(5.2,152.5,7.2),(5.0,147.5,8.)); h+=.18*k*G(d,1.)
    d=np.linalg.norm((a-np.array([0,150.3,10.3])/U)*[1,.75,1],axis=1); h+=.16*k*G(d,1.2)                        # 喉結
    d=np.linalg.norm(a-np.array([0,146.6,9.])/U,axis=1); h-=.06*k*G(d,1.6)                                         # 胸骨上窩
    d=np.linalg.norm(a-np.array([7.4,149.2,3.6])/U,axis=1); h-=.05*k*G(d,2.2)                                      # 鎖骨上方
    return h*ss(141,146,y)*(1-ss(159,164,y))
def despike(z):
    """頭和身體交界那幾格只量得到裡層的點，會突然往前跳；跟前後 4 公分的中位數差太多就不採用"""
    k=~np.isnan(z); z=np.interp(_y,_y[k],z[k]); md=median_filter(z,17,mode='nearest'); k=z<md+.8; return np.interp(_y,_y[k],z[k])
# 後頸：量正中線，前後厚度不夠就整圈往後撐（頭和身體量同一條線）
_c=np.concatenate([H[np.abs(H[:,0])<1.2],P[(np.abs(P[:,0])<1.2)&(P[:,1]>chin-16)]]); _y=np.arange(chin-10,chin+18,.5); _z=np.array([_c[np.abs(_c[:,1]-y)<.7][:,2].min() if (np.abs(_c[:,1]-y)<.7).any() else np.nan for y in _y]); _z=despike(_z)
_y1,_y0=chin+11.,chin-4.; _z1,_z0=np.interp([_y1,_y0],_y,_z); _s=np.clip((_y-_y0)/(_y1-_y0),0,1); _tg=_z0+(_z1-_z0)*_s+C.get('nape',1.7)*4*_s*(1-_s)   # nape：後頸凹進去多少
_dz=np.maximum(_z-_tg,0)*((_y>_y0)&(_y<_y1)); _dz=gaussian_filter1d(_dz,2.5)
def nape(p): dz=np.interp(p[:,1],_y,_dz,0,0); zb=np.interp(p[:,1],_y,_z); q=p.copy(); f_=np.clip((5-p[:,2])/(5-zb),0,1.3); q[:,2]-=dz*f_*ss(9.5,6.5,np.abs(p[:,0])); return q
def warp(P,I,N0):
    n=normals(P,I); q=nape(P); q=q+normals(q,I)*neck(P,n)[:,None]; return skull(q),None
hN0=nz(np.linalg.solve(HM,HA['NORMAL'][...,None].astype(float))[...,0]); nP,_=warp(P,PI,PN); qH,_=warp(H,HI,hN0)
# 最後再量一次後頸正中線，整條換成一條平順的曲線（後腦 → 第七頸椎），兩層同一個位移
def midline(H,P): c=np.concatenate([H[np.abs(H[:,0])<1.2],P[(np.abs(P[:,0])<1.2)&(P[:,1]>chin-16)]]); z=np.array([c[np.abs(c[:,1]-y)<.6][:,2].min() if (np.abs(c[:,1]-y)<.6).any() else np.nan for y in _y]); return gaussian_filter1d(despike(z),1.)
_m=midline(qH,nP); _hi,_lo=chin+C.get('nape_top',13.),chin-5.; ip=lambda y:np.interp(y,_y,_m)
from scipy.interpolate import CubicHermiteSpline
_sl=lambda y:(ip(y+1)-ip(y-1))/2; _cv=CubicHermiteSpline([_lo,_hi],[ip(_lo),ip(_hi)],[C.get('nape_lo',.42),C.get('nape_hi',-.32)]); _d2=np.where((_y>_lo)&(_y<_hi),_cv(_y)-_m,0); _d2=gaussian_filter1d(_d2,1.)
def smooth(p): q=p.copy(); zb=np.interp(p[:,1],_y,_m); q[:,2]+=np.interp(p[:,1],_y,_d2,0,0)*np.clip((4-p[:,2])/(4-zb),0,1.2)*ss(9,4.5,np.abs(p[:,0])); return q
if os.environ.get('DBG'): print(np.c_[_y,_m,_m+_d2][::2].round(1))
def front(H,P): c=np.concatenate([H[np.abs(H[:,0])<1.],P[(np.abs(P[:,0])<1.)&(P[:,1]>chin-16)]]); return [(y,round(c[np.abs(c[:,1]-y)<.4][:,2].max(initial=-9),1)) for y in np.arange(chin-10,chin+3,.75)]
if os.environ.get('DBG'): print('前',front(H,P)); print('後',front(qH,nP))
# 從背面看的脖子側邊：量每個高度的半寬，中間不夠寬就補成一條弧線（脖子慢慢張開接到斜方肌，沒有折角）
def halfw(H,P): c=np.concatenate([H[H[:,1]<chin+8],P[P[:,1]>chin-12]]); c=c[c[:,2]<2.5]; return gaussian_filter1d(np.array([np.abs(c[np.abs(c[:,1]-y)<.5][:,0]).max(initial=0) for y in _y]),.8)
_w0=halfw(qH,nP); _a,_b=chin+C.get('side_top',7.5),chin+C.get('side_lo',-3.5); _wa,_wb=np.interp([_a,_b],_y,_w0); _s=np.clip((_a-_y)/(_a-_b),0,1); _dw=np.where((_y>_b)&(_y<_a),np.maximum(_wa+(_wb-_wa)*_s**C.get('side',1.45)-_w0,0).clip(0,1.4),0); _dw=gaussian_filter1d(_dw,2.2)
if os.environ.get('DBG'): print('半寬',np.c_[_y,_w0,_w0+_dw][8:44:2].round(1).tolist())
def flare(p): q=p.copy(); wy=np.interp(p[:,1],_y,_w0); q[:,0]+=np.sign(p[:,0])*np.interp(p[:,1],_y,_dw,0,0)*ss(.35,1.,np.abs(p[:,0])/np.maximum(wy,1))*ss(5.5,1.5,p[:,2]); return q
qH,nP=flare(smooth(qH)),flare(smooth(nP))
# 脖子跟斜方肌的夾角：量斜方肌上緣的高度，太平的那一段往上補成弧線
_x=np.arange(5.,18.,.25); _c=nP[(nP[:,1]>chin-14)&(nP[:,2]<3)]; _ht=gaussian_filter1d(np.array([_c[np.abs(np.abs(_c[:,0])-x)<.45][:,1].max(initial=chin-14) for x in _x]),1.2); _xa,_xb=C.get('crook_in',7.2),C.get('crook_out',15.); _ya,_yb=chin+C.get('crook',4.6),np.interp(_xb,_x,_ht); _s=np.clip((_x-_xa)/(_xb-_xa),0,1)
_dh=np.where(_x<_xb,np.maximum(_yb+(_ya-_yb)*(1-_s)**C.get('crook_p',1.7)-_ht,0),0).clip(0,C.get('crook_max',0.)); _dh=gaussian_filter1d(_dh,3.)*ss(6.,9.,_x)
if os.environ.get('DBG'): print('夾角',np.c_[_x,_ht,_ht+_dh][::4].round(1).tolist())
def lift(p): q=p.copy(); x=np.abs(p[:,0]); q[:,1]+=np.interp(x,_x,_dh,0,0)*ss(6.,.5,np.interp(x,_x,_ht)-p[:,1])*ss(5.5,2.,p[:,2]); return q
nP,qH=lift(nP),lift(qH); nN=nz(PN+normals(nP,PI)-normals(P,PI)); qN=nz(hN0+normals(qH,HI)-normals(H,HI))
# 鬍子有厚度：下巴的鬍子往下、往前長出來一點（beard 公分）
if C.get('beard'):
    from PIL import Image
    _h=np.asarray(Image.open(f"{IN}/{C.get('hair_map',S+'r_Hair')}.webp").convert('RGB').resize((512,512)),'f4')/255; _u=HA['TEXCOORD_0']; _g=_h[(_u[:,1]*512).clip(0,511).astype(int),(_u[:,0]*512).clip(0,511).astype(int)]
    _m2=ss(.3,.7,_g[:,1])*(_g[:,0]>_g[:,2]+.05)*ss(chin+5.5,chin+.5,qH[:,1])*ss(4.,7.5,qH[:,2]); d,i=cKDTree(qH).query(qH,k=24); w=np.exp(-(d/.9)**2); w/=w.sum(1,keepdims=True)
    for _ in range(2): _m2=(_m2[i]*w).sum(1)
    n=normals(qH,HI); qH=qH+(n*.55+np.array([0,-.6,.12]))*(C['beard']*_m2)[:,None]*(n[:,1:2]<.35)
    qN=nz(qN+normals(qH,HI)-n)
# 頭最下緣是壓扁的收邊，法線朝上，打光會出現一塊方形色塊：淡出區改用身體表面的法線
_fa=np.fromfile(f'{IN}/hf_{S}.bin','<f4'); _lo=qH[_fa<.6]; _w=ss(3.5,1.2,cKDTree(_lo).query(qH)[0]); _dd,_ii=cKDTree(nP).query(qH,k=8); _wt=1/(_dd+.15)**2; _bn=nz((nN[_ii]*_wt[...,None]).sum(1)); _w=_w*ss(2.5,1.,_dd[:,0]); qN=nz(qN*(1-_w[:,None])+_bn*_w[:,None])
_of=(((nP[_ii]-qH[:,None])*_bn[:,None]).sum(-1)*_wt).sum(1)/_wt.sum(1); qH=qH+_bn*(np.clip(_of+.04,-.7,.7)*_w)[:,None]   # 頭的下緣貼到身體表面上，側面輪廓才不會有小台階
print(K,'下巴 %.1f 眼 %.1f'%(chin,eye),'身體最多動 %.2f 公分'%np.linalg.norm(nP-P,axis=1).max(),'頭最多動 %.2f 公分'%np.linalg.norm(qH-H,axis=1).max(),'頭高 %.1f→%.1f'%(H[:,1].max()-chin,qH[:,1].max()-chin),'頭深 %.1f→%.1f'%tuple(np.ptp(q[q[:,1]>eye+1][:,2]) for q in(H,qH)))
# 淡出提早：頭最下面一圈貼圖被拉長、糊掉，底下有身體的地方就先換成身體的皮膚
_az=lambda p:np.arctan2(p[:,0],p[:,2]-2.5); _nk=(P[:,1]>chin-6)&(np.hypot(P[:,0],P[:,2]-2.5)<11); _t=np.linspace(-np.pi,np.pi,73); _top=np.array([max([P[_nk][np.abs((_az(P[_nk])-t+np.pi)%(2*np.pi)-np.pi)<.12][:,1].max(initial=0)]) for t in _t]); _top=gaussian_filter1d(_top,1.5,mode='wrap'); _tp=np.interp(_az(H),_t,_top)
if os.environ.get('DBG'): print('身體上緣',_top[::6].round(1))
_bk=lambda q:ss(3.,-1.,q[:,2])   # 後頸早一點換（那排貼圖拉長最多），喉嚨慢慢淡
fa2=np.minimum(_fa,np.where(_tp>0,ss(_tp-2.6+1.1*_bk(H),_tp-.7+.4*_bk(H),H[:,1]),1)).astype('<f4')
# 看得到的那層皮（上面是頭、下面是身體）當成同一張皮抹平：只拿掉 1～2 公分的小凹凸，大的弧度留著；藏在底下的也貼到同一張皮上
_tb=np.interp(_az(P),_t,_top); _al=lambda y,t_,q:ss(t_-2.6+1.1*_bk(q),t_-.7+.4*_bk(q),y); _ab=_al(P[:,1],_tb,P)*(P[:,1]>chin-6)*(np.hypot(P[:,0],P[:,2]-2.5)<11)
_am=lambda p:ss(chin-9,chin-6,p[:,1])*ss(chin+11,chin+8,p[:,1])*ss(12.,9.5,np.hypot(p[:,0],p[:,2]-2.5))*np.maximum(ss(6.,3.,p[:,2]),C.get('even_front',1.)*ss(chin-.5,chin-2.5,p[:,1]))
for it in range(C.get('even',3)):
    vh,vb=(fa2>.6)&(H[:,1]<chin+14)&(H[:,1]>chin-12),(_ab<.5)&(P[:,1]>chin-14)&(np.hypot(P[:,0],P[:,2]-2.5)<15); V_=np.concatenate([qH[vh],nP[vb]]); _,u_=np.unique(V_.round(2),axis=0,return_index=True); V_=V_[u_]; NV=np.concatenate([qN[vh],nN[vb]])[u_]; tv=cKDTree(V_)
    def low(q,n,val,r,k):
        d,i=tv.query(q,k=k); w=np.exp(-(d/r)**2)*np.clip((NV[i]*n[:,None]).sum(-1),0,1)+1e-9; w/=w.sum(1,keepdims=True); return ((V_[i]-q[:,None])*n[:,None]).sum(-1)*w if val is None else val[i]*w
    dv=low(V_,NV,None,1.5,90).sum(1); big=lambda q,n:low(q,n,dv,3.,160).sum(1)
    mb,mh=np.where(_am(nP)>.01)[0],np.where(_am(qH)>.01)[0]; eb=(low(nP[mb],nN[mb],None,1.5,90).sum(1)-big(nP[mb],nN[mb])).clip(-.8,.8); eh=(low(qH[mh],qN[mh],None,1.5,90).sum(1)-big(qH[mh],qN[mh])).clip(-.8,.8)
    nP[mb]+=nN[mb]*(eb*_am(nP[mb]))[:,None]; qH[mh]+=qN[mh]*(eh*_am(qH[mh]))[:,None]
    a_,b_=normals(nP,PI),normals(qH,HI); w_=_am(nP)[:,None]; nN=nz(nN*(1-w_)+a_*w_) if it==C.get('even',3)-1 else nN; w_=(_am(qH)*(fa2>.9)*(cKDTree(H[fa2<.5]).query(H)[0]>1.5))[:,None]; qN=nz(qN*(1-w_)+b_*w_) if it==C.get('even',3)-1 else qN
print('抹平 最多 %.2f 公分'%max(np.abs(eb).max(),np.abs(eh).max()))
# 身體最上緣往裡收，藏到頭那層底下：轉頭時邊緣不會翹出來
_tb=np.interp(_az(P),_t,_top); _k=(np.hypot(P[:,0],P[:,2]-2.5)<11)&(P[:,1]>chin-6); nP=nP-nN*(C.get('tuck',.9)*(ss(.8,1.,_ab)*_bk(P)+ss(_tb-1.3,_tb-.1,P[:,1])*(1-_bk(P)))*_k)[:,None]
# 權重：重疊的地方兩層用同一個函數（頭的權重 → 身體的權重，慢慢換過去），轉頭、抬頭時才不會裂成兩圈
BN=[str(b).replace('mixamorig','').replace(':','') for b in ix['bones']]; BN+=[f'輔助{i}' for i in range(len(BN),58)]; NM=BN+[n for n in nm if n not in BN]; bw=f('w','<f4',4).astype(float); bj=f('j','u1',4).astype(int); hw=HA['WEIGHTS_0'].astype(float); hw/=hw.sum(1,keepdims=True); hj=np.array([NM.index(n) for n in nm])[HA['JOINTS_0'].astype(int)]
def dense(j,w): D_=np.zeros((len(j),len(NM))); [np.add.at(D_,(np.arange(len(j)),j[:,k]),w[:,k]) for k in range(j.shape[1])]; return D_
Wb,Wh=dense(bj,bw),dense(hj,hw); tb,th_=cKDTree(P),cKDTree(H)
def samp(t_,W_,q): d,i=t_.query(q,k=6); w=1/(d+.08)**2; w/=w.sum(1,keepdims=True); return (W_[i]*w[...,None]).sum(1)
top=lambda q:np.interp(_az(q),_t,_top)
def mix(q): t_=ss(top(q)-C.get('blend',6.),top(q)-1.,q[:,1])[:,None]; return t_
zb=(np.hypot(P[:,0],P[:,2]-2.5)<12)&(P[:,1]>top(P)-7.5)&(P[:,1]>chin-9); zh=(H[:,1]<top(H)+.5)&(cKDTree(P[zb]).query(H)[0]<1.6)
Fb,Fh=Wb.copy(),Wh.copy(); Fb[zb]=mix(P[zb])*samp(th_,Wh,P[zb])+(1-mix(P[zb]))*Wb[zb]; Fh[zh]=mix(H[zh])*Wh[zh]+(1-mix(H[zh]))*samp(tb,Wb,H[zh])
# 脖子中段以上不跟肩膀骨走（留著的話轉頭時那一截不轉，脖子旁邊會翹出一圈）
for Q__,F__ in((P,Fb),(H,Fh)):
    t_=ss(chin-2.5,chin+2.5,Q__[:,1])*ss(11.,7.,np.hypot(Q__[:,0],Q__[:,2]-2.5))
    for b in('LeftShoulder','RightShoulder'): i=NM.index(b); F__[:,NM.index('Neck')]+=F__[:,i]*t_; F__[:,i]*=1-t_
# 再沿著脖子抹平，彎曲分散到整段脖子；下巴、臉不動
for _ in range(C.get('soft',3)):
    Q_=np.concatenate([P,H]); F_=np.concatenate([Fb,Fh]); s_=np.where((Q_[:,1]>chin-8)&(Q_[:,1]<chin+13)&(np.hypot(Q_[:,0],Q_[:,2]-2.5)<11))[0]; tt=cKDTree(Q_[s_]); jaw=lambda q:ss(7.5,4.,q[:,2]+np.maximum(0,chin-1-q[:,1])*-1.5)*ss(chin+9.5,chin+5.,q[:,1]); amt=lambda q:jaw(q)*ss(chin-7,chin-3,q[:,1])*ss(11,8.5,np.hypot(q[:,0],q[:,2]-2.5))
    for Q__,F__ in((P,Fb),(H,Fh)): g_=np.where((amt(Q__)>.01)&(Q__[:,1]<chin+12)&(Q__[:,1]>chin-8))[0]; d,i=tt.query(Q__[g_],k=C.get('softk',60)); w=np.exp(-(d/C.get('softr',1.8))**2); w/=w.sum(1,keepdims=True); m_=(F_[s_][i]*w[...,None]).sum(1); F__[g_]+=(m_-F__[g_])*amt(Q__[g_])[:,None]
def top4(F_,names): idx=[NM.index(n) for n in names]; G_=F_[:,idx]; o=np.argsort(-G_,1)[:,:4]; w=np.take_along_axis(G_,o,1); return o,w/w.sum(1,keepdims=True)
jB,wB=top4(Fb,BN); jH,wH=top4(Fh,nm); chg=np.abs(Fb-Wb).sum(1)>1e-4; jB[~chg],wB[~chg]=bj[~chg],bw[~chg]; ch=np.abs(Fh-Wh).sum(1)>1e-4; jH[~ch],wH[~ch]=HA['JOINTS_0'][~ch],hw[~ch]; print('改權重 身體',chg.sum(),'頭',ch.sum())
HM=np.einsum('vk,vkij->vij',wH,R[jH]); HT=np.einsum('vk,vki->vi',wH,t[jH])
def raw(i,a): A=D['accessors'][i]; ty={5121:'u1',5123:'<u2',5126:'<f4'}[A['componentType']]; b_=np.ascontiguousarray(a,ty); o=off+D['bufferViews'][A['bufferView']].get('byteOffset',0)+A.get('byteOffset',0); assert ty=='<f4' or 'JOINTS' ; g[o:o+b_.nbytes]=b_.tobytes()
_ha=prim('Head')['attributes']; assert D['accessors'][_ha['WEIGHTS_0']]['componentType']==5126; raw(_ha['JOINTS_0'],jH); raw(_ha['WEIGHTS_0'],wH)
for k_,v,ty in(('w',wB,'<f4'),('j',jB,'u1')): v=np.ascontiguousarray(v,ty); nb[ix[k_][0]:ix[k_][0]+v.nbytes]=v.tobytes()
_,_w=np.unique(H.round(3),axis=0,return_inverse=True); _w=_w.ravel(); _e=np.sort(np.concatenate([_w[HI[:,[0,1]]],_w[HI[:,[1,2]]],_w[HI[:,[2,0]]]]),1); _e,_n=np.unique(_e,axis=0,return_counts=True); _b=np.isin(_w,_e[_n==1])&(H[:,1]<chin+7); print('下緣開口',_b.sum(),H[_b][:,1].min().round(1),H[_b][:,1].max().round(1)); fa2=np.minimum(fa2,ss(.25,C.get('edge',2.),cKDTree(H[_b]).query(H)[0])).astype('<f4')
# 轉頭、抬頭、低頭、歪頭各擺一次：頭那層不透明的地方，底下的身體不能比它凸出來，凸的就往裡收
jn,jh=J[nm.index('Neck')]*sc,J[nm.index('Head')]*sc
def bend(p,n,jt,w_,names,e):
    A,B=Ro.from_euler('xyz',np.array(e)*.48,degrees=True).as_matrix(),Ro.from_euler('xyz',e,degrees=True).as_matrix(); hh=jn+A@(jh-jn); W_=dense2(jt,w_,names); wn_,wh_=W_[:,:1],W_[:,1:]; r_=1-wn_-wh_
    return r_*p+wn_*((p-jn)@A.T+jn)+wh_*((p-jh)@B.T+hh), nz(r_*n+wn_*(n@A.T)+wh_*(n@B.T))
def dense2(jt,w_,names): nn=np.array(names); return np.stack([(w_*(nn[jt]==b)).sum(1) for b in('Neck','Head')],1)
_rim=np.where((np.hypot(P[:,0],P[:,2]-2.5)<12)&(P[:,1]>chin-6)&(P[:,1]>_tb-3.5))[0]; _vis=fa2>.5; _n0=np.zeros(len(_rim))
for it in range(3):
    need=np.zeros(len(_rim))
    for e in((0,62,0),(0,-62,0),(38,0,0),(-38,0,0),(18,-26,16),(18,26,-16),(0,0,0)):
        a_,an=bend(qH,qN,jH,wH,nm,e); b_,bn=bend(nP[_rim],nN[_rim],jB[_rim],wB[_rim],BN,e); vi=np.where((H[:,1]<chin+16))[0]; d,i=cKDTree(a_[vi]).query(b_,k=5); i=vi[i]; w=1/(d+.05)**2; w/=w.sum(1,keepdims=True); out_=(((b_[:,None]-a_[i])*an[i]).sum(-1)*w).sum(1); cov=(fa2[i]*w).sum(1)
        need=np.maximum(need,np.where((d[:,0]<1.6)&(cov>.45),(out_+.12)*ss(.45,.8,cov),0))
    d,i=cKDTree(P[_rim]).query(P[_rim],k=8); need=np.maximum(need,need[i].mean(1)); nP[_rim]-=nN[_rim]*np.clip(need,0,.8)[:,None]; _n0+=np.clip(need,0,.8)
print('身體上緣再往裡收 平均 %.2f 最大 %.2f 公分'%(_n0.mean(),_n0.max()))
# 反過來，頭那層淡出的下緣也不能凸在身體外面，不然轉頭時輪廓上會多一個小角
_he=np.where((fa2<.75)&(H[:,1]<chin+7))[0]; _bi=np.where((np.hypot(P[:,0],P[:,2]-2.5)<14)&(P[:,1]>chin-10))[0]
for it in range(2):
    need=np.zeros(len(_he))
    for e in((0,62,0),(0,-62,0),(38,0,0),(-38,0,0),(18,-26,16),(18,26,-16),(0,0,0)):
        a_,an=bend(qH[_he],qN[_he],jH[_he],wH[_he],nm,e); b_,bn=bend(nP[_bi],nN[_bi],jB[_bi],wB[_bi],BN,e); d,i=cKDTree(b_).query(a_,k=5); w=1/(d+.05)**2; w/=w.sum(1,keepdims=True); need=np.maximum(need,np.where(d[:,0]<1.6,((((a_[:,None]-b_[i])*bn[i]).sum(-1)*w).sum(1)-.05)*ss(.75,.45,fa2[_he]),0))
    qH[_he]-=qN[_he]*need.clip(0,.6)[:,None]; print('頭下緣往裡收 最大 %.2f 公分'%need.max())
if os.environ.get('DBG2'):
    for y in np.arange(chin-6,chin+9,.5):
        a=(np.abs(P[:,0])<.9)&(np.abs(nP[:,1]-y)<.3)&(P[:,2]<0); b=(np.abs(H[:,0])<.9)&(np.abs(qH[:,1]-y)<.3)&(H[:,2]<0); print('剖面 %.1f'%(y-chin),'身',nP[a][:,2].round(2)[:4],'頭',np.c_[qH[b][:,2],fa2[b]].round(2)[:4].tolist())
# ── 寫 ──
os.makedirs(OUT,exist_ok=True); fa2.tofile(f'{OUT}/hf_{S}.bin'); a=prim('Head')['attributes']; put(a['POSITION'],np.einsum('vij,vj->vi',HM,qH/sc)+HT); put(a['NORMAL'],nz(np.einsum('vij,vj->vi',HM,qN)))
for n,(p,M,T) in EY.items(): put(prim(n)['attributes']['POSITION'],np.einsum('vij,vj->vi',M,skull(p,np.ones(len(p)))/sc)+T)
open(f'{OUT}/{S}.glb','wb').write(g)
for k_,v in(('p',nP/sc),('n',nN)): v=np.ascontiguousarray(v,'<f4'); nb[ix[k_][0]:ix[k_][0]+v.nbytes]=v.tobytes()
open(f'{OUT}/nb_{S}.bin','wb').write(nb)
c=json.load(open(f'{IN}/{S}_cards.json')); q=np.frombuffer(base64.b64decode(c['p']),'<f4').reshape(-1,3).astype(float); b=nm.index(c['bone'].replace(':','').replace('mixamorig','')); q=((q-t[b])@R[b])*sc; q=skull(q,np.ones(len(q)))/sc; c['p']=base64.b64encode((q@R[b].T+t[b]).astype('<f4').tobytes()).decode(); json.dump(c,open(f'{OUT}/{S}_cards.json','w'))
