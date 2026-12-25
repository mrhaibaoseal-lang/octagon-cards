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
y=FTR.width(y); ap_=FTR.AR+np.array([.022,-.103,0]); da_=np.linalg.norm((np.c_[np.abs(y[:,0]),y[:,1:]]-ap_)*[1,1,.7],axis=1)[:,None]   # 腋下最深處：手臂加粗時這裡不加，兩面皮膚才不會擠進彼此、彎腰時皺成一團
y=y+nor(sm(y,30),q3)*sm(FTR.size(y)[:,None],20)*(1-np.exp(-(da_/.05)**2))   # 體型：各部位加粗或縮小
gain=FTR.CFG['lines']; ax=np.abs(y[:,0]); reg=ss(.16,.28,y[:,1])*ss(1.60,1.50,y[:,1])*ss(.53,.48,ax); a=sm(y,14); b=sm(a,130); n=nor(b,q3); d=((a-b)*n).sum(1); d=np.tanh(d/.006)*.006; y=y+n*(gain*reg*np.where(d<0,1.25*d,.75*d))[:,None]
# 腹肌、側腹、背：借原本身體量好的肌肉高低
h=np.load('/tmp/body/mk/bw/out/hi_Body.npz'); Y=lambda a:np.stack([a[:,0]*(-1 if FTR.MIR else 1),a[:,2],-a[:,1]],1); r=Y(h['r']); T=h['T'][:,::-1] if FTR.MIR else h['T']; rn=np.cross(r[T[:,1]]-r[T[:,0]],r[T[:,2]]-r[T[:,0]]); o=np.zeros_like(r); [np.add.at(o,T[:,k],rn) for k in range(3)]; rn=o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12); n=nor(y,q3); tr=cKDTree(np.c_[r,rn*.05]); dd,ii=tr.query(np.c_[y,n*.05],k=6,workers=-1); w=1/(dd+.002)**2; w/=w.sum(1,keepdims=True)
cav=sm((h['cav'][ii]*w).sum(1)[:,None],10)[:,0]; tor=ss(.215,.17,ax)*ss(.98,1.03,y[:,1]); abd=tor*ss(1.31,1.25,y[:,1])*ss(-.02,.04,y[:,2]); y=y+n*(gain*(cav*(1.2*abd+1.2*tor*ss(.02,-.04,y[:,2]))))[:,None]
# 接到原本的零件
old=np.load(FTR.f('old')); G=np.load(FTR.f('guard')); on=[str(a) for a in old['names']]; WO=np.zeros((len(old['p']),len(on))); [np.add.at(WO,(np.arange(len(WO)),old['JN'][:,j]),old['W'][:,j]) for j in range(4)]
MR=np.einsum('vb,bij->vij',WO,G['R']); Mt=WO@G['t']; ro=np.linalg.solve(MR,(old['p']-Mt)[...,None])[...,0]
# 目標表面：脖子一律用遊戲版的表面（原本的脖子下緣就是它，兩層才對得上）；其他部位有自己的高面數身體就用高面數的（每個三角形取 21 點）
F=old['I'].reshape(-1,3); fn=np.cross(ro[F[:,1]]-ro[F[:,0]],ro[F[:,2]]-ro[F[:,0]]); _,wl=np.unique(np.round(old['p'],5),axis=0,return_inverse=True); wl=wl.ravel(); o=np.zeros((wl.max()+1,3)); [np.add.at(o,wl[F[:,k]],fn) for k in range(3)]; vn=(o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12))[wl]
bc=np.array([(i,j,5-i-j) for i in range(6) for j in range(6-i)])/5; r_=np.einsum('sk,tkc->tsc',bc,ro[F]).reshape(-1,3); q_=np.einsum('sk,tkc->tsc',bc,vn[F]).reshape(-1,3); q_/=np.linalg.norm(q_,axis=1,keepdims=True)+1e-12
dv_=np.array([FTR.REST[a]['d'] for a in on]); d_h=(WO@dv_)[cKDTree(ro-WO@dv_).query(r,workers=-1)[1]]; r=r+d_h   # 原本的高面數身體也要跟著標準身體的關節位移
if FTR.K=='m': a_=(r[:,1]<1.46)|(np.abs(r[:,0])>.19); b_=(r_[:,1]>=1.46)&(np.abs(r_[:,0])<=.19); r_=np.r_[r[a_],r_[b_]]; q_=np.r_[rn[a_],q_[b_]]
r,rn=r_,q_; tr=cKDTree(np.c_[r,rn*.05])
el,wr=FTR.EL,FTR.WR; fa=(wr-el)/np.linalg.norm(wr-el); m=np.c_[ax,y[:,1:]]; t=(m-el)@fa/np.linalg.norm(wr-el)
mn_=0*ax;   # 標準身體用底模自己的脖子，頭的下緣反過來貼它（newhead.py）
yb=y.copy()
arm_=(ax>.4); u_=m-el; ra_=u_-(u_@fa)[:,None]*fa; ra_[:,0]*=np.sign(y[:,0]); y=y-ra_*(.10*ss(.50,.82,t)*arm_)[:,None]   # 前臂往手腕順順收細，不要到手套口才突然變細
mask=np.maximum.reduce([mn_,ss(.82,.94,t)*arm_]); s_=np.where(mask>0)[0]
bare_=sm(y,20); np.savez(FTR.f('bare'),v=bare_.astype('f4'),q=q3); y=bare_+FTR.CFG.get('detail',.75)*(y-bare_)   # 沒縮進手套短褲的光身體，newhead.py 用來定短褲粗細
PL=[(250,.3)]*5+[(120,.5)]*3+[(40,1),(25,1),(12,1),(6,1),(3,1)]
for k_,st_ in PL:   # 反覆貼近原本的表面，每次抹平位移，肌肉線條不會被拉壞。脖子差到 2～3 公分，要先用大範圍、小步走，一次到位會把斜方肌擠成碎片
    n=nor(sm(y,min(k_,30)),q3) if k_>20 else nor(y,q3); dd,ii=tr.query(np.c_[y[s_],n[s_]*.05],k=4,workers=-1); w=1/(dd+.001)**2; w/=w.sum(1,keepdims=True); tg=np.zeros((len(y),4)); e=(r[ii]*w[...,None]).sum(1)-y[s_]; g_=((rn[ii[:,0]]*n[s_]).sum(1)>.5)*np.exp(-(np.linalg.norm(e,axis=1)/.05)**2)+1e-3; tg[s_]=np.c_[n[s_]*((e*n[s_]).sum(1).clip(-.03,.03)*g_)[:,None],g_]; tg=sm(tg,k_); tg=tg[:,:3]/np.maximum(tg[:,3:],1e-3);   # 對不到的點（下巴、耳朵）不算，跟著旁邊走
    y=y+st_*tg*mask[:,None]
# 鎖骨到脖子根：位移不能用遮罩硬切（會在胸口和上背留下一道橫的台階、把鎖骨磨掉），改成從脖子到胸口的平滑內插，原本雕好的鎖骨和斜方肌保留
if 0: Dn=y-yb; zone=(yb[:,1]>1.33)&(ax<.235)&(yb[:,1]<1.60)&(mn_<.985); zi=np.where(zone)[0]; fx=np.where(~zone&((L3@zone.astype('f4'))>0)|(~zone&((L3@(L3@zone.astype('f4')))>0)))[0]; Lz=(sp.identity(len(y))-L3).tocsr().astype('f8'); al=np.unique(np.r_[zi,fx]); B_=Lz[al]; Q_=(B_.T@B_).tocsr(); D0=Dn.copy(); D0[fx[mn_[fx]<.5]]=0; Dn_=sp.linalg.spsolve(Q_[zi][:,zi].tocsc(),-(Q_[zi][:,fx]@D0[fx])); Dn_*=ss(1.325,1.42,yb[zi,1])[:,None]; y[zi]=yb[zi]+Dn_; print('脖子根平滑',len(zi),'最大位移 cm',np.linalg.norm(Dn_,axis=1).max().round(4)*100)
# 腹部兩側的斜溝減輕：本人的腹肌很淡，太深看起來像髒塊
ax=np.abs(y[:,0]); mb=ss(.98,1.03,y[:,1])*ss(1.30,1.22,y[:,1])*ss(-.01,.04,y[:,2])*ss(.20,.16,ax)*FTR.CFG.get('absoft',.5); y=y*(1-mb[:,None])+sm(y,170)*mb[:,None]; d=d*(1-mb); cav=cav*(1-mb)
# 側腰的摺痕抹平（底模自己的姿勢折出來的）
def soft(y,m,k): m=sm(m[:,None],12); return y*(1-m)+sm(y,k)*m
ax=np.abs(y[:,0]); y=soft(y,ss(1.05,1.075,y[:,1])*ss(1.165,1.135,y[:,1])*ss(.075,.105,ax)*(ax<.25)*ss(.07,.03,y[:,2]),70)
ax=np.abs(y[:,0]); y=soft(y,ss(.135,.165,ax)*ss(.235,.205,ax)*ss(1.17,1.21,y[:,1])*ss(1.41,1.37,y[:,1])*ss(.05,.01,y[:,2]),60)   # 腋下後緣（闊背肌邊）的小尖角
# 背溝：真人放鬆時約 1～1.5 公分深，底模 2.3、雕完 3.4，太深會像裂縫；收窄也不行，會變成一條細暗線（使用者退過兩次）。壓到約 0.6 公分、放寬，正中央的細紋和凹陷色也拿掉
# 2026-12-24 第三次：溝底太平、兩邊像兩道牆，會變成兩條直直的暗線。改成先把脊椎兩側的背面擬合成一片平順的弧面，再壓一道圓弧淺溝，中段最深、上下淡掉
ax=np.abs(y[:,0]); back=(y[:,2]<np.interp(y[:,1],[.95,1.1,1.3,1.5],[-.01,.03,0,-.02]))&(ax<.13); hs=np.arange(.94,1.54,.01); from scipy.ndimage import gaussian_filter1d as g1
fit=[]
for h_ in hs: m_=back&(np.abs(y[:,1]-h_)<.01)&(ax>.045)&(ax<.11); fit.append(np.linalg.lstsq(np.c_[np.ones(m_.sum()),ax[m_]**2],y[m_,2],rcond=None)[0])
fa_,fb_=(g1(a,3) for a in np.array(fit).T); want=np.interp(y[:,1],[1.02,1.12,1.22,1.32,1.42,1.50],np.array([0,.0016,.0036,.0034,.0016,0])*FTR.CFG.get('spine',1)); new=np.interp(y[:,1],hs,fa_)+np.interp(y[:,1],hs,fb_)*ax**2+want*np.exp(-(ax/.024)**2)
ve=ss(.97,1.05,y[:,1])*ss(1.53,1.44,y[:,1])*back; dz=sm((ve*ss(.095,.045,ax)*(new-y[:,2]))[:,None],24)[:,0]; print('背溝改動 cm',(dz.min()*100).round(2),(dz.max()*100).round(2)); y[:,2]+=dz*back; fill=ss(.10,.05,ax)*ve; d=d*(1-fill); cav=cav*(1-fill)
# 腳趾：底模整排往上翹、大腳趾又往內岔開。大腳趾轉回來跟其他腳趾並排，整排放下貼地（試法見 /tmp/toe.py）
from scipy.spatial.transform import Rotation as Ro_
f_=np.c_[np.abs(y[:,0]),y[:,1:]]; lo_=f_[:,1]<.13; gap=np.interp(f_[:,2],[.19,.20,.215,.25],[.226,.231,.2385,.2395]); tm=ss(.165,.215,f_[:,2])*ss(gap+.003,gap-.004,f_[:,0])*(f_[:,1]<.09); pv=np.array([.205,.024,.186])
g_=f_.copy(); g_[lo_]=pv+Ro_.from_rotvec(np.c_[0*tm,np.radians(6)*tm,0*tm][lo_]).apply(f_[lo_]-pv); g_[:,0]+=.004*tm
zb_=np.interp(f_[:,0],[.2,.235,.305],[.152,.168,.13]); g_[:,1]-=.014*(1+.35*tm)*ss(zb_,zb_+.045,f_[:,2])*lo_*ss(.10,.06,f_[:,1])*ss(-.002,.022,f_[:,1]); y=np.c_[g_[:,0]*np.where(y[:,0]<0,-1,1),g_[:,1:]]
wt_=(.65*ss(.160,.180,f_[:,2])*ss(.210,.196,f_[:,2])*ss(.236,.224,f_[:,0])*ss(.0,.012,f_[:,1])*lo_)[:,None]
for _ in range(60): y=y+wt_*(L3@y-y)   # 大腳趾根部的凸塊磨平，不然看起來像扣起來
m=np.c_[np.abs(y[:,0]),y[:,1:]]; t=(m-el)@fa/np.linalg.norm(wr-el); y=y-nor(y,q3)*(.0065*ss(.80,.875,t)*(ax>.4)+(.024 if 'hem' in FTR.CFG else FTR.THIGH[1])*ss(*((FTR.CFG['hem']-.002,FTR.CFG['hem']+.030) if 'hem' in FTR.CFG else (FTR.THIGH[0]-.03,FTR.THIGH[0]+.035)),y[:,1])*(y[:,1]<max(.8,FTR.CFG.get('hem',0)+.15))*(ax<.3)+(((.008+FTR.CFG.get('tuck',0))*ss(FTR.CFG['waist']+(.004 if 'tuck' in FTR.CFG else -.004),FTR.CFG['waist']-(.014 if 'tuck' in FTR.CFG else .022),y[:,1])+.022*ss(FTR.CFG['waist']-.026,FTR.CFG['waist']-.065,y[:,1]))*(y[:,1]>.95)*(ax<.28) if 'waist' in FTR.CFG else .007*ss(1.05+FTR.DY,1.025+FTR.DY,y[:,1])*(y[:,1]>.9)*(ax<.3)))[:,None]   # 手腕縮進手套裡
np.savez(FTR.f('hi'),v=y.astype('f4'),q=q3,n=nor(y,q3).astype('f4'),cav=cav.astype('f4'),d=d.astype('f4'))
# 遊戲用：第 1 級細分
v1=z['v1']; q1=z['q1']; k=cKDTree(v3).query(v1)[1]; x=y[k]; W1=W3[k]; ax1=np.abs(x[:,0]); t1=(np.c_[ax1,x[:,1:]]-el)@fa/np.linalg.norm(wr-el)
kr=cKDTree(r); L1=adj(q1,len(x)); nk1=(x[:,1]>1.52)&(np.abs(x[:,0])<.12)   # 脖子側邊被下巴擠皺的小塊：由旁邊好的點重新內插，再貼回原本表面
for _ in range(3):
    dn,di=kr.query(x); bad=nk1&(FTR.top(x)<-9)&((dn>.004)|((nor(x,q1)*rn[di]).sum(1)<.6)); bad=(L1@bad.astype(float)>0)&nk1; b_=np.where(bad)[0]
    if len(b_)==0: break
    A_=(sp.identity(len(x))-L1).tocsr(); g_=np.where(~bad)[0]; x[b_]=sp.linalg.spsolve(A_[b_][:,b_].tocsc(),-(A_[b_][:,g_]@x[g_])).reshape(-1,3); x[b_]+=(r[kr.query(x[b_],k=6)[1]].mean(1)-x[b_])*.7
print('重新內插',len(b_)); dn,di=kr.query(x); jaw=((FTR.top(x)>9)&(np.abs(x[:,0])<.13)&((dn>.006)|((nor(x,q1)*rn[di]).sum(1)<.5)))[q1].any(1)   # 底模自己的下巴：離原本脖子表面太遠的面切掉
c=x[q1].mean(1); cx=np.abs(c[:,0]); tc=t1[q1].mean(1); keep=~jaw&~((FTR.top(c)>0)&(cx<.25))&~((cx>.4)&(tc>.815))&~((c[:,1]>(FTR.CFG['hem']+.030 if 'hem' in FTR.CFG else FTR.THIGH[0]))&(x[q1][...,1].min(1)<(FTR.CFG['waist']-.090 if 'waist' in FTR.CFG else 1.049+FTR.DY-.075))&(cx<.28)); q=q1[keep]; u=z['u1'][keep]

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
key=np.c_[lv,np.round(U*65536).astype(int)]; _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); vi=lv[fi]; I=inv[lt]; T3=lv[lt].reshape(-1,3); fn=np.cross(V[T3[:,1]]-V[T3[:,0]],V[T3[:,2]]-V[T3[:,0]]); nn=np.zeros_like(V); [np.add.at(nn,T3[:,k],fn) for k in range(3)]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12; m_=0*(ss(1.52,1.55,FTR.neck(V))*FTR.front(V)*(np.abs(V[:,0])<.2))[:,None]; nn=nn*(1-m_)+nold*m_; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12
j4=np.argsort(-WW,1)[:,:4]; w4=np.take_along_axis(WW,j4,1); print('四根骨頭外的權重',(1-w4.sum(1)/WW.sum(1)).max().round(3)); w4=np.maximum(w4-np.sort(WW,1)[:,-5:-4],0); w4/=w4.sum(1,keepdims=True)   # 減掉第五根的權重再正規化，相鄰頂點取的四根骨頭不同時才不會裂開
np.savez(FTR.f('lo'),p=V[vi].astype('f4'),n=nn[vi].astype('f4'),u=U[fi],I=I.astype('u4'),T=I.reshape(-1,3),j=j4[vi].astype('u1'),w=w4[vi].astype('f4'),hand=(vi>=len(used))); print('頂點',len(vi),'三角形',len(I)//3,'uv',U.min(0),U.max(0))
