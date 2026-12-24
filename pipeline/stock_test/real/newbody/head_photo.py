"""照片做好的頭部貼圖（photo_v3）→ 試看頁和 Unity 用的 顏色／法線／毛髮，膚色對到身體：python head_photo.py 代號"""
import sys,json,numpy as np; sys.path[:0]=['/tmp/w','/tmp/bodies']
from texlib import *; from bbake import ras; from body_real import frame,bump,n3; from glb import load
K=sys.argv[1]; C=json.load(open('/tmp/bodies/body.json'))[K]; nm={'h':'holloway','p':'poirier','a':'pereira'}.get(K,C['name'].lower()); FP='hem' in C; W=C.get('work',f'/home/user/w/{nm}_n/'); D=C.get('tex',f'/mnt/project-files/fighters/{nm}_work/photo_v3/'); R=2048; G=nd.gaussian_filter; S0=np.array(C['skin'][:3],float)   # FP＝全身照片流程（身體也取自照片）；work／tex＝臉型和貼圖的資料夾
u=np.load(W+'uv.npz'); ys,xs=u['ys'],u['xs']; m=np.zeros((R,R),bool); m[ys,xs]=1; ix=nd.distance_transform_edt(~m,return_distances=False,return_indices=True)
def grid(a): g=np.zeros((R,R),'f4'); g[ys,xs]=a; return g[tuple(ix)]
b=np.load(W+'beard.npz'); k=np.load(W+'mask.npz'); sc=grid(b['scalp'].astype(float)); sc=np.clip(sc if sc.max()>0 else grid(k['hair'].astype(float)),0,1); bm=np.clip(grid(b['bm']),0,1); brow=grid(k['brow'].astype(float)); P=np.stack([grid(k['p'][:,c]) for c in range(3)],-1)
l=toLab(lab(Image.open(D+'Real_face.webp'))).astype('f4'); fl=(bm<.05)&(sc<.02)&(brow<.1)&m&(P[...,1]>.25)&(P[...,2]>.05); s=np.median(l[fl],0); print('臉的膚色',s.round(1),'→',S0)
L0=l[...,0].copy(); dkh=ss(44,26,G(L0,2.5)); hz=np.clip(sc*1.3,0,1)[...,None]; q=l.copy(); q[...,1:]*=S0[1:]/s[1:]; q[...,0]+=(S0[0]-s[0])*ss(15,45,l[...,0]); l=q
if C.get('hair_fill'):   # 髮際線：頭髮範圍裡照片還是亮皮膚的地方，補成頭髮的顏色，不然額頭上緣會有一圈斑點
    hm=np.median(l[(sc>.9)&m],0); hh=(ss(.10,.55,G(sc,2))*(P[...,1]>.25)*(P[...,2]>0))[...,None]; tg=hm+np.stack([n3(P,.0018,83,2)*5,0*sc,0*sc],-1); l=l*(1-hh)+np.where(l[...,:1]>tg[...,:1],tg,l)*hh
# 下巴以下換成身體的膚色，跟身體接得起來（鬍渣留著）
y=P[...,1]+.35*P[...,2]; nk=ss(.204,.186,y)*(1-.75*ss(.1,.5,bm)*ss(.192,.208,y)); dk=ss(.204,.194,y)[...,None]; l[...,0]+=dk[...,0]*np.maximum(S0[0]-4-G(l[...,0],6),0); base=S0+np.stack([n3(P,.05,1,3)*.8+n3(P,.0045,9,2)*.5,n3(P,.018,5,3)*.9,n3(P,.05,1,3)*.6],-1); l=l*(1-nk[...,None])+base*nk[...,None]
ub=G(np.clip(bm,0,1),12)*ss(.190,.200,y)*ss(.232,.224,y); l[...,0]-=9*ub; l[...,1]-=2*ub   # 下巴底部（照片拍不到）跟旁邊的鬍渣一樣深
J,acc=load(f'site/{K}.glb'); pr=J['meshes'][[x for x in J['nodes'] if x.get('name')=='Head'][0]['mesh']]['primitives'][0]; A=pr['attributes']; T=acc(pr['indices']).reshape(-1,3); L,hit=ras(T,acc(A['TEXCOORD_0']).astype(float)[T],np.c_[acc(A['POSITION']),acc(A['NORMAL'])].astype('f4'),R); N=L[...,3:]/np.maximum(np.linalg.norm(L[...,3:],axis=-1,keepdims=True),1e-6); mm,ok=frame(L[...,:3],N,hit)
ud=G(ss(-.45,-.9,N[...,1])*(P[...,1]<.215)*(P[...,2]>.03)*hit,5); l[...,0]*=1-.30*ud   # 下巴底部被身體擋住，照不到地墊的反光；遊戲的光不會算這個，先畫進底色
gr=1+.35*n3(P,.0018,82,2); l[...,0]-=(C.get('hair_dark',0)*ss(.2,.9,sc)+C.get('beard_dark',0)*np.clip(bm/.42,0,1)*ss(.186,.198,y))*gr.clip(.3,1.7); l[...,1:]*=1-.35*(C.get('beard_dark',0)>0)*np.clip(bm/.42,0,1)[...,None]   # 照片的頭髮、鬍渣比臉照深的選手
if C.get('mouth_photo'):   # 嘴巴周圍和鬍子直接用全身照（facephoto.py），不靠手動加深
    fz=np.load(f'/tmp/bodies/face_{K}.npz'); fl_=fz['lab'].astype('f4'); lb=np.load(f'/tmp/bodies/lmi_{K}.npy'); LP=np.load(W+'base.npz')['lm']; ln,lc,lm_=LP[33],LP[8],LP[[48,54]]
    w_=fz['w'].astype('f4')*ss(ln[1]+.004,ln[1]-.004,P[...,1])*ss(lc[1]-.004,lc[1]+.006,P[...,1])*ss(.056,.040,np.abs(P[...,0]))*(P[...,2]>.04); w_=G(w_,3)*(w_>0)
    lip=(np.abs(P[...,1]-LP[[48,54,51,57],1].mean())<.016)&(np.abs(P[...,0])<.034); rf=(w_>.9)&~lip; rf&=fl_[...,0]>np.percentile(fl_[rf][:,0],60); mr=np.median(fl_[rf],0); print('照片嘴邊膚色',mr.round(1))
    t_=fl_.copy(); t_[...,0]=S0[0]+(fl_[...,0]-mr[0])*C['mouth_photo']; t_[...,1:]=S0[1:]+(fl_[...,1:]-mr[1:])*.8; l=l*(1-w_[...,None])+t_*w_[...,None]
    uc=.8*G(ss(-.5,-.85,N[...,1])*(P[...,1]<lc[1]+.012)*(P[...,2]>.02)*hit,4)[...,None]; l=l*(1-uc)+(S0-np.array([7,0,0]))*uc   # 照片裡下巴底下沒有鬍子
Image.fromarray((np.clip(toRGB(l),0,1)*255).astype('u1')).save(f'out_real/{K}r_Head.webp',quality=93,method=4)
B=np.asarray(Image.open(D+'Real_bump.webp').convert('L'),'f4')/255-.5; H=(B*40*.000020 if FP else np.clip(G(B,.8),-.08,.08)*40*.000012)*(1-sc)+n3(P,.0022,80,2)*.00002*(1-sc)+n3(P,.0016,81,2)*.00010*np.clip(sc,0,1); n=bump(H,mm,ok,.7); kk=(1-nk)[...,None]; n=n*kk+np.array([.5,.5,1.])*(1-kk); Image.fromarray((n*255).astype('u1')).save(f'out_real/{K}r_HeadN.webp',quality=90,method=4)
if not FP: sc=np.maximum(sc,ss(.1,.4,bm)*(P[...,1]>.25))*dkh; bm=ss(.1,.4,bm)*dkh   # 黑髮濃鬍：照片裡夠暗的才算毛
hl=np.clip(G(sc,2),0,1)*C.get('hairlen',.4)*ss(.35,.9,sc); Image.fromarray(((lambda q:np.stack([np.maximum(hl,q*C.get('beardlen',.10)),np.maximum(sc,q*.7),np.maximum(sc,q*.7)],-1))(bm*ss(.188,.198,y)).clip(0,1)*255).astype('u1')).resize((1024,1024),Image.Resampling.BOX).save(f'out_real/{K}r_Hair.webp',lossless=True)
if FP:
    Bd={'t':(62.5,14.6,24.),'m':(67.5,13.2,19.5)}[C['base']]; o=toLab(lab(Image.open(f"out_real/{C['base']}r_Body.webp"))); o=o+(S0-np.array(Bd)); Image.fromarray((np.clip(toRGB(o),0,1)*255).astype('u1')).save(f'out_real/{K}r_Body.webp',quality=90,method=4); Image.open(f"out_real/{C['base']}r_BodyN.webp").save(f'out_real/{K}r_BodyN.webp',quality=90,method=4)
print(K,'頭貼圖完成')
# 眼珠：眼白壓暗偏暖（真人的眼白不是純白，太亮會像瞪大眼）
a=np.asarray(Image.open(D+'EyeReal.webp').convert('RGB'),'f4'); w=np.clip((a.mean(-1)-95)/60,0,1)[...,None]; Image.fromarray((a*(1-w)+a*np.array([.74,.68,.64])*w).astype('u1')).save(f'out_real/{K}r_Eye.webp',quality=94)
