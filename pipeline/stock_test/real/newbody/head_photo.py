"""照片做好的頭部貼圖（photo_v3）→ 試看頁和 Unity 用的 顏色／法線／毛髮，膚色對到身體：python head_photo.py 代號"""
import sys,json,numpy as np; sys.path[:0]=['/tmp/w','/tmp/bodies']
from texlib import *; from bbake import ras; from body_real import frame,bump,n3; from glb import load
K=sys.argv[1]; C=json.load(open('/tmp/nh/body.json'))[K]; nm={'h':'holloway','p':'poirier','a':'pereira'}.get(K,C['name'].lower()); W={'m':'/tmp/hm/','t':'/tmp/ht/'}[K]; D=W+'site2/'; R=2048; G=nd.gaussian_filter; S0=np.array(C['skin'][:3],float)
u=np.load(W+'uv.npz'); ys,xs=u['ys'],u['xs']; m=np.zeros((R,R),bool); m[ys,xs]=1; ix=nd.distance_transform_edt(~m,return_distances=False,return_indices=True)
def grid(a): g=np.zeros((R,R),'f4'); g[ys,xs]=a; return g[tuple(ix)]
b=np.load(W+'beard.npz'); k=np.load(W+'mask.npz'); sc=grid(b['scalp'].astype(float)); sc=np.clip(sc if sc.max()>0 else grid(k['hair'].astype(float)),0,1); bm=np.clip(grid(b['bm']),0,1); brow=grid(k['brow'].astype(float)); P=np.stack([grid(k['p'][:,c]) for c in range(3)],-1)
# 髮際線收低、收窄（設定 hairline＝[往下, 太陽穴往內]，單位＝貼圖寬度）：眉毛以下不動，額頭皮膚稍微壓縮，頭髮一起往臉的方向移
HL=C.get('hairline'); Y_,X_=np.mgrid[0:R,0:R]/R; dx,dy=X_-.5,Y_-.345; rr=np.hypot(dx,dy)+1e-6; ang=np.degrees(np.arctan2(np.abs(dx),-dy))
if HL: rb=np.interp(ang,[0,35,60,75,90],[.130,.140,.155,.160,.17]); w_=ss(.03,1,rr/rb)*ss(rb+.14,rb+.02,rr)*ss(.325,.285,Y_); de=np.interp(ang,[0,30,60],[HL[0],(HL[0]+HL[1])/2,HL[1]]); SX,SY=(X_+dx/rr*de*w_)*R,(Y_+dy/rr*de*w_)*R
wp=lambda a:np.dstack([wp(a[...,c]) for c in range(a.shape[2])]) if a.ndim==3 else nd.map_coordinates(a.astype('f4'),[SY,SX],order=1,mode='nearest') if HL else a
sc=wp(sc); l=wp(toLab(lab(Image.open(D+'Real_face.webp'))).astype('f4')) if HL else toLab(lab(Image.open(D+'Real_face.webp'))).astype('f4'); fl=(bm<.05)&(sc<.02)&(brow<.1)&m&(P[...,1]>.25)&(P[...,2]>.05); s=np.median(l[fl],0); print('臉的膚色',s.round(1),'→',S0)
if HL:   # 前緣頭髮：髮絲之間透出的膚色壓深、去紅，鬢角缺角借另一邊補；發際最外緣留一點毛邊
    hk=ss(48,27,G(l[...,0],5))*ss(.4,.9,G(sc,3))*ss(.34,.30,Y_)*(P[...,2]>.02); l[...,0]-=np.maximum(l[...,0]-17,0)*.55*hk; l[...,1:]*=(1-.45*hk)[...,None]
    nt=(ss(.278,.290,X_)*ss(.330,.312,X_)*ss(.345,.36,Y_)*ss(.43,.405,Y_))[...,None]; l=l*(1-nt)+l[:,::-1]*nt; sc=sc*(1-nt[...,0])+sc[:,::-1]*nt[...,0]; bm=bm*(1-nt[...,0])+bm[:,::-1]*nt[...,0]
L0=l[...,0].copy(); dkh=ss(44,26,G(L0,2.5)); hz=np.clip(sc*1.3,0,1)[...,None]; q=l.copy(); q[...,1:]*=S0[1:]/s[1:]; q[...,0]+=(S0[0]-s[0])*ss(15,45,l[...,0]); l=q
# 下巴以下換成身體的膚色，跟身體接得起來（鬍渣留著）
y=P[...,1]+.35*P[...,2]; nk=ss(.204,.186,y)*(1-.75*ss(.1,.5,bm)*ss(.192,.208,y)); dk=ss(.204,.194,y)[...,None]; l[...,0]+=dk[...,0]*np.maximum(S0[0]-4-G(l[...,0],6),0); base=S0+np.stack([n3(P,.05,1,3)*.8+n3(P,.0045,9,2)*.5,n3(P,.018,5,3)*.9,n3(P,.05,1,3)*.6],-1); l=l*(1-nk[...,None])+base*nk[...,None]
ub=G(np.clip(bm,0,1),12)*ss(.190,.200,y)*ss(.232,.224,y); l[...,0]-=9*ub; l[...,1]-=2*ub   # 下巴底部（照片拍不到）跟旁邊的鬍渣一樣深
J,acc=load(f'site/{K}.glb'); pr=J['meshes'][[x for x in J['nodes'] if x.get('name')=='Head'][0]['mesh']]['primitives'][0]; A=pr['attributes']; T=acc(pr['indices']).reshape(-1,3); L,hit=ras(T,acc(A['TEXCOORD_0']).astype(float)[T],np.c_[acc(A['POSITION']),acc(A['NORMAL'])].astype('f4'),R); N=L[...,3:]/np.maximum(np.linalg.norm(L[...,3:],axis=-1,keepdims=True),1e-6); mm,ok=frame(L[...,:3],N,hit)
ud=G(ss(-.45,-.9,N[...,1])*(P[...,1]<.215)*(P[...,2]>.03)*hit,5); l[...,0]*=1-.30*ud   # 下巴底部被身體擋住，照不到地墊的反光；遊戲的光不會算這個，先畫進底色
Image.fromarray((np.clip(toRGB(l),0,1)*255).astype('u1')).save(f'out_real/{K}r_Head.webp',quality=93,method=4)
B=wp(np.asarray(Image.open(D+'Real_bump.webp').convert('L'),'f4')/255-.5); H=np.clip(G(B,.8),-.08,.08)*40*.000012*(1-sc)+n3(P,.0022,80,2)*.00002*(1-sc)+n3(P,.0016,81,2)*.00010*np.clip(sc,0,1); n=bump(H,mm,ok,.7); kk=(1-nk)[...,None]; n=n*kk+np.array([.5,.5,1.])*(1-kk); Image.fromarray((n*255).astype('u1')).save(f'out_real/{K}r_HeadN.webp',quality=90,method=4)
sc=np.maximum(sc,ss(.1,.4,bm)*(P[...,1]>.25))*dkh; bm=ss(.1,.4,bm)*dkh; hl=np.clip(G(sc,2),0,1)*C.get('hairlen',.4)*ss(.35,.9,sc); Image.fromarray(((lambda q:np.stack([np.maximum(hl,q*C.get('beardlen',.10)),np.maximum(sc,q*.7),np.maximum(sc,q*.7)],-1))(bm*ss(.188,.198,y)).clip(0,1)*255).astype('u1')).resize((1024,1024),Image.Resampling.BOX).save(f'out_real/{K}r_Hair.webp',lossless=True)
print(K,'頭貼圖完成')
# 眼珠：眼白壓暗偏暖（真人的眼白不是純白，太亮會像瞪大眼）
a=np.asarray(Image.open(D+'EyeReal.webp').convert('RGB'),'f4'); w=np.clip((a.mean(-1)-95)/60,0,1)[...,None]; Image.fromarray((a*(1-w)+a*np.array([.74,.68,.64])*w).astype('u1')).save(f'out_real/{K}r_Eye.webp',quality=94)
