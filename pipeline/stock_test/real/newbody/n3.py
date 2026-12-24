"""雕成選手：肌肉線條加深、腹肌、脖子手腕腰接到原本的頭手套短褲，切掉藏起來的面，換上原本的手，重新攤貼圖。輸出 hi.npz（高面數）、lo.npz（遊戲用）"""
import sys,numpy as np,bpy; sys.path.insert(0,'/tmp/bodies')
import fighter as FTR
from scipy import sparse as sp
import scipy.sparse.linalg
from scipy.spatial import cKDTree
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
z=np.load('n1.npz'); n2=np.load(FTR.f('n2')); N=[str(x) for x in z['names']]; q3=z['q3']; v3=z['v3']; A=list(zip(n2['As'],n2['ts'])); Rg=list(zip(n2['Rg'],n2['tg']))
def adj(q,n): e=np.r_[q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]; e=np.r_[e,e[:,::-1]]; a=sp.csr_matrix((np.ones(len(e),'f4'),(e[:,0],e[:,1])),(n,n)); a.data[:]=1; return sp.diags((1/np.maximum(np.asarray(a.sum(1)).ravel(),1)).astype('f4'))@a
def nor(v,q): f=np.cross(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]]); o=np.zeros_like(v); [np.add.at(o,q[:,k],f) for k in range(4)]; return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
L3=adj(q3,len(v3)); sm=lambda x,k:(lambda y:[y:=.35*y+.65*(L3@y) for _ in range(k)][-1])(x)
W3=sm(n2['W3'],40); lbs=lambda v,W,A: sum(W[:,i:i+1]*(v@A[i][0].T+A[i][1]) for i in range(len(A)))
y=lbs(lbs(v3,W3,A),W3,Rg); y[:,1]-=np.where(y[:,1]<.2,y[:,1].min()*ss(.2,.05,y[:,1]),0)
# 肌肉線條：把 0.8～2.5 公分的起伏加深；手腳指、臉不動
y=y+nor(sm(y,30),q3)*sm(FTR.size(y)[:,None],20)   # 體型：各部位加粗或縮小
gain=FTR.CFG['lines']; ax=np.abs(y[:,0]); reg=ss(.16,.28,y[:,1])*ss(1.60,1.50,y[:,1])*ss(.53,.48,ax); a=sm(y,14); b=sm(a,130); n=nor(b,q3); d=((a-b)*n).sum(1); d=np.tanh(d/.006)*.006; y=y+n*(gain*reg*np.where(d<0,1.25*d,.75*d))[:,None]
# 腹肌、側腹、背：借原本身體量好的肌肉高低
h=np.load('/tmp/body/mk/bw/out/hi_Body.npz'); Y=lambda a:np.stack([a[:,0]*(-1 if FTR.MIR else 1),a[:,2],-a[:,1]],1); r=Y(h['r']); T=h['T'][:,::-1] if FTR.MIR else h['T']; rn=np.cross(r[T[:,1]]-r[T[:,0]],r[T[:,2]]-r[T[:,0]]); o=np.zeros_like(r); [np.add.at(o,T[:,k],rn) for k in range(3)]; rn=o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12); n=nor(y,q3); tr=cKDTree(np.c_[r,rn*.05]); dd,ii=tr.query(np.c_[y,n*.05],k=6,workers=-1); w=1/(dd+.002)**2; w/=w.sum(1,keepdims=True)
cav=sm((h['cav'][ii]*w).sum(1)[:,None],10)[:,0]; tor=ss(.215,.17,ax)*ss(.98,1.03,y[:,1]); abd=tor*ss(1.31,1.25,y[:,1])*ss(-.02,.04,y[:,2]); y=y+n*(gain*(cav*(4.0*abd+1.2*tor*ss(.02,-.04,y[:,2]))))[:,None]
# 接到原本的零件
old=np.load(FTR.f('old')); G=np.load(FTR.f('guard')); on=[str(a) for a in old['names']]; WO=np.zeros((len(old['p']),len(on))); [np.add.at(WO,(np.arange(len(WO)),old['JN'][:,j]),old['W'][:,j]) for j in range(4)]
MR=np.einsum('vb,bij->vij',WO,G['R']); Mt=WO@G['t']; ro=np.linalg.solve(MR,(old['p']-Mt)[...,None])[...,0]
# 目標表面：脖子一律用遊戲版的表面（原本的脖子下緣就是它，兩層才對得上）；其他部位有自己的高面數身體就用高面數的（每個三角形取 21 點）
F=old['I'].reshape(-1,3); fn=np.cross(ro[F[:,1]]-ro[F[:,0]],ro[F[:,2]]-ro[F[:,0]]); _,wl=np.unique(np.round(old['p'],5),axis=0,return_inverse=True); wl=wl.ravel(); o=np.zeros((wl.max()+1,3)); [np.add.at(o,wl[F[:,k]],fn) for k in range(3)]; vn=(o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12))[wl]
bc=np.array([(i,j,5-i-j) for i in range(6) for j in range(6-i)])/5; r_=np.einsum('sk,tkc->tsc',bc,ro[F]).reshape(-1,3); q_=np.einsum('sk,tkc->tsc',bc,vn[F]).reshape(-1,3); q_/=np.linalg.norm(q_,axis=1,keepdims=True)+1e-12
if FTR.K=='m': a_=(r[:,1]<1.46)|(np.abs(r[:,0])>.19); b_=(r_[:,1]>=1.46)&(np.abs(r_[:,0])<=.19); r_=np.r_[r[a_],r_[b_]]; q_=np.r_[rn[a_],q_[b_]]
r,rn=r_,q_; tr=cKDTree(np.c_[r,rn*.05])
el,wr=FTR.EL,FTR.WR; fa=(wr-el)/np.linalg.norm(wr-el); m=np.c_[ax,y[:,1:]]; t=(m-el)@fa/np.linalg.norm(wr-el)
mn_=ss(1.455,1.515,y[:,1])*ss(.185,.125,ax)*ss(1.67,1.62,y[:,1]); yb=y.copy()
mask=np.maximum.reduce([mn_,ss(.62,.82,t)*(ax>.4),tor*ss(1.115,1.045,y[:,1])*(y[:,1]>.95),(0. if 'hem' in FTR.CFG else 1.)*ss(.555,.62,y[:,1])*(y[:,1]<.74)*(ax<.3)]); s_=np.where(mask>0)[0]
bare_=sm(y,20); np.savez(FTR.f('bare'),v=bare_.astype('f4'))   # 沒縮進手套短褲的光身體，newhead.py 用來定短褲粗細
PL=[(250,.3)]*5+[(120,.5)]*3+[(40,1),(25,1),(12,1),(6,1),(3,1)]
for k_,st_ in PL:   # 反覆貼近原本的表面，每次抹平位移，肌肉線條不會被拉壞。脖子差到 2～3 公分，要先用大範圍、小步走，一次到位會把斜方肌擠成碎片
    n=nor(sm(y,min(k_,30)),q3) if k_>20 else nor(y,q3); dd,ii=tr.query(np.c_[y[s_],n[s_]*.05],k=4,workers=-1); w=1/(dd+.001)**2; w/=w.sum(1,keepdims=True); tg=np.zeros((len(y),4)); e=(r[ii]*w[...,None]).sum(1)-y[s_]; g_=((rn[ii[:,0]]*n[s_]).sum(1)>.5)*np.exp(-(np.linalg.norm(e,axis=1)/.05)**2)+1e-3; tg[s_]=np.c_[n[s_]*((e*n[s_]).sum(1).clip(-.03,.03)*g_)[:,None],g_]; tg=sm(tg,k_); tg=tg[:,:3]/np.maximum(tg[:,3:],1e-3);   # 對不到的點（下巴、耳朵）不算，跟著旁邊走
    y=y+st_*tg*mask[:,None]
# 鎖骨到脖子根：位移不能用遮罩硬切（會在胸口和上背留下一道橫的台階、把鎖骨磨掉），改成從脖子到胸口的平滑內插，原本雕好的鎖骨和斜方肌保留
Dn=y-yb; zone=(yb[:,1]>1.33)&(ax<.235)&(yb[:,1]<1.60)&(mn_<.985); zi=np.where(zone)[0]; fx=np.where(~zone&((L3@zone.astype('f4'))>0)|(~zone&((L3@(L3@zone.astype('f4')))>0)))[0]; Lz=(sp.identity(len(y))-L3).tocsr().astype('f8'); al=np.unique(np.r_[zi,fx]); B_=Lz[al]; Q_=(B_.T@B_).tocsr(); D0=Dn.copy(); D0[fx[mn_[fx]<.5]]=0; Dn_=sp.linalg.spsolve(Q_[zi][:,zi].tocsc(),-(Q_[zi][:,fx]@D0[fx])); y[zi]=yb[zi]+Dn_; print('脖子根平滑',len(zi),'最大位移 cm',np.linalg.norm(Dn_,axis=1).max().round(4)*100)
# 側腰的摺痕抹平（底模自己的姿勢折出來的）
def soft(y,m,k): m=sm(m[:,None],12); return y*(1-m)+sm(y,k)*m
ax=np.abs(y[:,0]); y=soft(y,ss(1.05,1.075,y[:,1])*ss(1.165,1.135,y[:,1])*ss(.075,.105,ax)*(ax<.25)*ss(.07,.03,y[:,2]),70)
ax=np.abs(y[:,0]); y=soft(y,ss(.135,.165,ax)*ss(.235,.205,ax)*ss(1.25,1.29,y[:,1])*ss(1.43,1.39,y[:,1])*ss(.05,.01,y[:,2]),60)   # 腋下後緣（闊背肌邊）的小尖角
# 背溝：真人放鬆時約 1～1.5 公分深，底模 2.3、雕完 3.4，太深會像裂縫；收窄也不行，會變成一條細暗線（使用者退過兩次）。壓到約 0.6 公分、放寬，正中央的細紋和凹陷色也拿掉
ax=np.abs(y[:,0]); back=(y[:,2]<np.interp(y[:,1],[.95,1.1,1.3,1.5],[-.01,.03,0,-.02]))&(ax<.13); hs=np.arange(.96,1.52,.01); zc=[]; zb=[]
for h_ in hs: m_=back&(np.abs(y[:,1]-h_)<.008); zb.append(np.median(y[m_&(ax<.008),2])); zc.append(np.median([np.percentile(y[m_&(y[:,0]*s_>.03)&(ax<.10),2],4) for s_ in (1,-1)]))
from scipy.ndimage import gaussian_filter1d as g1
zc,zb=g1(np.array(zc),2),g1(np.array(zb),2); C_=np.interp(y[:,1],hs,zc); D0=np.maximum(np.interp(y[:,1],hs,zb-zc),1e-4); want=np.interp(y[:,1],[1.0,1.1,1.2,1.36,1.44,1.5],np.array([.003,.004,.0055,.006,.004,.002])*FTR.CFG.get('spine',1)); f_=(y[:,2]-C_)/D0; k_=np.minimum(1,want/D0); new=C_+D0*k_*np.sign(f_)*np.abs(f_)**.9
wz=back*ss(.115,.06,ax)*ss(.97,1.02,y[:,1])*ss(1.51,1.46,y[:,1])*(f_>0); dz=sm((wz*(new-y[:,2]))[:,None],24)[:,0]; dz*=np.maximum(ss(.125,.09,ax)*back,0); y[:,2]+=dz; fill=np.maximum(np.clip(-dz/.012,0,1)*.6,.92*ss(.034,.012,ax)*back*ss(.97,1.02,y[:,1])*ss(1.53,1.47,y[:,1])); d=d*(1-fill); cav=cav*(1-fill)
print('背溝深 公分',np.round(np.interp([1.08,1.15,1.22,1.29,1.36,1.42],hs,(zb-zc)*100),1),'→',np.round(want[np.array([np.argmin(np.abs(y[:,1]-a)+ax*9) for a in (1.08,1.15,1.22,1.29,1.36,1.42)])]*100,1))
m=np.c_[np.abs(y[:,0]),y[:,1:]]; t=(m-el)@fa/np.linalg.norm(wr-el); y=y-nor(y,q3)*(.0045*ss(.79,.85,t)*(ax>.4)+(.024 if 'hem' in FTR.CFG else FTR.THIGH[1])*ss(*((FTR.CFG['hem']-.002,FTR.CFG['hem']+.030) if 'hem' in FTR.CFG else (FTR.THIGH[0]-.03,FTR.THIGH[0]+.035)),y[:,1])*(y[:,1]<max(.8,FTR.CFG.get('hem',0)+.15))*(ax<.3)+(((.008+FTR.CFG.get('tuck',0))*ss(FTR.CFG['waist']+(.004 if 'tuck' in FTR.CFG else -.004),FTR.CFG['waist']-(.014 if 'tuck' in FTR.CFG else .022),y[:,1])+.022*ss(FTR.CFG['waist']-.026,FTR.CFG['waist']-.065,y[:,1]))*(y[:,1]>.95)*(ax<.28) if 'waist' in FTR.CFG else .009*ss(1.05,1.025,y[:,1])*(y[:,1]>.9)*(ax<.3)))[:,None]   # 手腕縮進手套裡、腰縮進腰頭裡
nk_=(mask>.9)&(y[:,1]>1.5)&(y[:,1]<1.56); ws_=(mask>.9)&(y[:,1]>1.02)&(y[:,1]<1.06); D_=cKDTree(r); print('離原本表面 脖子',np.percentile(D_.query(y[nk_])[0],[50,95]).round(4),'腰',np.percentile(D_.query(y[ws_])[0],[50,95]).round(4))
np.savez(FTR.f('hi'),v=y.astype('f4'),q=q3,n=nor(y,q3).astype('f4'),cav=cav.astype('f4'),d=d.astype('f4'))
# 遊戲用：第 1 級細分
v1=z['v1']; q1=z['q1']; k=cKDTree(v3).query(v1)[1]; x=y[k]; W1=W3[k]; ax1=np.abs(x[:,0]); t1=(np.c_[ax1,x[:,1:]]-el)@fa/np.linalg.norm(wr-el)
kr=cKDTree(r); L1=adj(q1,len(x)); nk1=(x[:,1]>1.52)&(np.abs(x[:,0])<.12)   # 脖子側邊被下巴擠皺的小塊：由旁邊好的點重新內插，再貼回原本表面
for _ in range(3):
    dn,di=kr.query(x); bad=nk1&(FTR.top(x)<.012)&((dn>.004)|((nor(x,q1)*rn[di]).sum(1)<.6)); bad=(L1@bad.astype(float)>0)&nk1; b_=np.where(bad)[0]
    if len(b_)==0: break
    A_=(sp.identity(len(x))-L1).tocsr(); g_=np.where(~bad)[0]; x[b_]=sp.linalg.spsolve(A_[b_][:,b_].tocsc(),-(A_[b_][:,g_]@x[g_])).reshape(-1,3); x[b_]+=(r[kr.query(x[b_],k=6)[1]].mean(1)-x[b_])*.7
print('重新內插',len(b_)); dn,di=kr.query(x); jaw=((FTR.top(x)>-.003)&(np.abs(x[:,0])<.13)&((dn>.006)|((nor(x,q1)*rn[di]).sum(1)<.5)))[q1].any(1)   # 底模自己的下巴：離原本脖子表面太遠的面切掉
c=x[q1].mean(1); cx=np.abs(c[:,0]); tc=t1[q1].mean(1); keep=~jaw&~((FTR.top(c)>0)&(cx<.25))&~((cx>.4)&(tc>.815))&~((c[:,1]>(FTR.CFG['hem']+.030 if 'hem' in FTR.CFG else FTR.THIGH[0]))&(x[q1][...,1].min(1)<FTR.CFG.get('waist',1.049)-(.090 if 'waist' in FTR.CFG else .041))&(cx<.28)); q=q1[keep]; u=z['u1'][keep]

F=old['I'].reshape(-1,3); _,wl=np.unique(np.round(old['p'],5),axis=0,return_inverse=True); wl=wl.ravel(); e=wl[F]; g=sp.coo_matrix((np.ones(len(F)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),(wl.max()+1,)*2); lab=sp.csgraph.connected_components(g,directed=False)[1][wl] if hasattr(sp,'csgraph') else None
hb=[i for i,a in enumerate(on) if 'Hand' in a]; hw=WO[:,hb].sum(1); H=[l for l in np.unique(lab) if hw[lab==l].mean()>.9]; fh=F[np.isin(lab[F[:,0]],H)]; th_=((np.c_[np.abs(ro[:,0]),ro[:,1:]]-el)@fa/np.linalg.norm(wr-el))[fh].mean(1); print('手的 t',np.percentile(th_,[0,5,50,100]).round(2)); fh=fh[th_>1.10]; print('手的零件',len(H),len(fh)); hv=np.unique(fh); re_=np.full(len(ro),-1); re_[hv]=np.arange(len(hv))
# 合成、攤貼圖
used=np.unique(q); m2=np.full(len(x),-1); m2[used]=np.arange(len(used)); q=m2[q]; V=np.r_[x[used],ro[hv]]; WW=np.zeros((len(V),len(on))); 
for i,a in enumerate(N): WW[:len(used),on.index(a)]=W1[used,i]
WW[len(used):]=WO[hv]
on_n=np.zeros_like(ro); f_=np.cross(ro[F[:,1]]-ro[F[:,0]],ro[F[:,2]]-ro[F[:,0]]); [np.add.at(on_n,F[:,k],f_) for k in range(3)]; on_n/=np.linalg.norm(on_n,axis=1,keepdims=True)+1e-12
nb=cKDTree(ro).query(V,k=4); wb=1/(nb[0]+.002)**2; wb/=wb.sum(1,keepdims=True); mk=0*V[:,0]; mk=np.maximum(mk,ss(1.13,1.05,V[:,1])*(V[:,1]>.9)*(np.abs(V[:,0])<.3)); tV=(np.c_[np.abs(V[:,0]),V[:,1:]]-el)@fa/np.linalg.norm(wr-el); mk=np.maximum.reduce([mk,ss(.62,.80,tV)*(np.abs(V[:,0])>.4),(0. if 'hem' in FTR.CFG else 1.)*ss(.56,.64,V[:,1])*(V[:,1]<.80)*(np.abs(V[:,0])<.3)]); mk[len(used):]=0; WW=WW/WW.sum(1,keepdims=True)*(1-mk[:,None])+(WO[nb[1]]*wb[...,None]).sum(1)*mk[:,None]; nold=(on_n[nb[1]]*wb[...,None]).sum(1)
faces=[list(a) for a in q]+[list(a+len(used)) for a in re_[fh]]
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('b'); me.from_pydata(np.stack([V[:,0],-V[:,2],V[:,1]],1).tolist(),[],faces); uv=me.uv_layers.new(name='u'); ou=old['u']; U=np.r_[u.reshape(-1,2),(ou[fh].reshape(-1,2)*np.array([1,-1])+np.array([20,21]))]; uv.data.foreach_set('uv',U.astype('f4').ravel()); ob=bpy.data.objects.new('b',me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); print(bpy.ops.uv.pack_islands(margin=.004,rotate=True)); bpy.ops.object.mode_set(mode='OBJECT'); me.calc_loop_triangles(); nl=len(me.loops); U=np.empty(nl*2,'f4'); me.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2); U[:,1]=1-U[:,1]; lt=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('loops',lt); lv=np.empty(nl,'i4'); me.loops.foreach_get('vertex_index',lv)
key=np.c_[lv,np.round(U*65536).astype(int)]; _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); vi=lv[fi]; I=inv[lt]; T3=lv[lt].reshape(-1,3); fn=np.cross(V[T3[:,1]]-V[T3[:,0]],V[T3[:,2]]-V[T3[:,0]]); nn=np.zeros_like(V); [np.add.at(nn,T3[:,k],fn) for k in range(3)]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12; m_=(ss(1.52,1.55,FTR.neck(V))*FTR.front(V)*(np.abs(V[:,0])<.2))[:,None]; nn=nn*(1-m_)+nold*m_; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12
j4=np.argsort(-WW,1)[:,:4]; w4=np.take_along_axis(WW,j4,1); print('四根骨頭外的權重',(1-w4.sum(1)/WW.sum(1)).max().round(3)); w4=np.maximum(w4-np.sort(WW,1)[:,-5:-4],0); w4/=w4.sum(1,keepdims=True)   # 減掉第五根的權重再正規化，相鄰頂點取的四根骨頭不同時才不會裂開
np.savez(FTR.f('lo'),p=V[vi].astype('f4'),n=nn[vi].astype('f4'),u=U[fi],I=I.astype('u4'),T=I.reshape(-1,3),j=j4[vi].astype('u1'),w=w4[vi].astype('f4'),hand=(vi>=len(used))); print('頂點',len(vi),'三角形',len(I)//3,'uv',U.min(0),U.max(0))
