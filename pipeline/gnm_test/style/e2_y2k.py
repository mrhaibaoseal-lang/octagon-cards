# 2000 年初主機風：低面數、256 貼圖、光影直接烤進貼圖
import numpy as np
src_=open('d3.py').read(); pre=src_[:src_.index("hp=Gd[...,0]")].replace("site/","v3/"); exec(pre)
used=np.unique(T); bvh=BVHTree.FromPolygons(v.tolist(),T.tolist()); dirs=rg.normal(size=(28,3)); dirs/=np.linalg.norm(dirs,axis=1,keepdims=True); ao=np.ones(len(v))
for i in used:
    d=np.where((dirs@nv[i])[:,None]<0,-dirs,dirs); w=(d*nv[i]).sum(1); h=[bvh.ray_cast(Vector(v[i]+nv[i]*.0012),Vector(x),.05)[0] is None for x in d]; ao[i]=(w*h).sum()/w.sum()
at=lambda a:(a[tri]*(W if a.ndim==1 else W[...,None])).sum(1); n=at(nv); lit=.50+.42*ss(-.5,.9,n[:,1]*.75+n[:,2]*.45); lit*=.45+.55*ss(.1,.9,at(ao)); a=rgb*grid(lit)[...,None]*1.18; a=np.clip((a-.5)*1.12+.5,0,1); g_=a.mean(2,keepdims=True); k_=ss(.30,.12,g_); a=a*(1-k_)+k_*(g_*np.array([1.12,.98,.86])*.8+np.array([.105,.088,.074]))
im=Image.fromarray((a*255).astype(np.uint8)).resize((256,256),Image.Resampling.BOX); im=im.quantize(96,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).convert('RGB'); im.save('site2/Y2k_col.webp',lossless=True); im.resize((1000,1000),0).save('v3/y2k.jpg')
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
cen=v[T].mean(1); keep=~((uv[:,:,0].min(1)>.86)&(uv[:,:,1].min(1)>.90)); F=T[keep]; UV=uv[keep]; un,inv=np.unique(F,return_inverse=True); me=bpy.data.meshes.new('s'); me.from_pydata(v[un].tolist(),[],inv.reshape(-1,3).tolist()); l=me.uv_layers.new(); l.data.foreach_set('uv',UV.reshape(-1).astype(np.float32)); ob=bpy.data.objects.new('s',me); bpy.context.collection.objects.link(ob)
# 五官留多一點面，後腦少一點
vg=ob.vertex_groups.new(name='w'); q=v[un]; ww=np.clip(1-.85*np.exp(-((np.abs(q[:,:1])-.022)**2/.03**2+((q[:,1:2]-.265)/.05)**2+((q[:,2:]-.10)/.05)**2).sum(1)),.05,1); [vg.add([i],float(x),'REPLACE') for i,x in enumerate(ww)]
md=ob.modifiers.new('d','DECIMATE'); md.ratio=1700/len(F); md.vertex_group='w'; md.vertex_group_factor=1.; md.use_collapse_triangulate=True; e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles()
V=np.array([x.co[:] for x in e.vertices]); F2=np.array([t.vertices[:] for t in e.loop_triangles]); lo=np.array([t.loops[:] for t in e.loop_triangles]); uvl=np.array([d.uv[:] for d in e.uv_layers[0].data]); ed_={}
for t_,f_ in enumerate(F2):
    for c_ in range(3): ed_.setdefault(tuple(sorted((f_[c_],f_[(c_+1)%3]))),[]).append((t_,c_))
bd_={k:x[0] for k,x in ed_.items() if len(x)==1 and V[list(k)][:,1].min()>.17 and V[list(k)][:,2].max()<.08}; nb_={}
for a_,b_ in bd_: nb_.setdefault(a_,[]).append(b_); nb_.setdefault(b_,[]).append(a_)
seen=set()
for st in nb_:                                  # 補後腦減面留下的小洞
    if st in seen: continue
    lp=[st]; seen.add(st)
    while True:
        nx=[x for x in nb_[lp[-1]] if x not in seen]
        if not nx: break
        lp.append(nx[0]); seen.add(nx[0])
    t0,c0=bd_[next(k for k in bd_ if st in k)]
    print('補洞',len(lp),V[lp].mean(0).round(3))
    for i in range(1,len(lp)-1): F2=np.r_[F2,[[lp[0],lp[i],lp[i+1]]]]; lo=np.r_[lo,[lo[t0]]]
N2=vnorm(V,F2)
key=np.c_[F2.ravel(),np.round(uvl[lo.ravel()]*1e5).astype(int)]; un2,inv2=np.unique(key,axis=0,return_inverse=True)
from trimesh.visual import TextureVisuals as TV; from trimesh.visual.material import PBRMaterial as PM
sc=trimesh.Scene()
def add(nm,V,F,N,UV): sc.add_geometry(trimesh.Trimesh(V,F,vertex_normals=N,process=False,visual=TV(uv=UV,material=PM(name=nm+'_'))),geom_name=nm,node_name=nm)
add('Skin',V[un2[:,0]],inv2.reshape(-1,3),N2[un2[:,0]],un2[:,1:]/1e5)
for nm in('left_eye','right_eye'):
    I=np.where((B[nm]>.5)&(B['scleras']>.5))[0]; Q=v[I]; s=np.linalg.lstsq(np.c_[2*Q,np.ones(len(Q))],(Q**2).sum(1),rcond=None)[0]; c=s[:3]; R=np.sqrt(s[3]+c@c)*1.0; th=np.linspace(0,1.7,6); ph=np.linspace(0,2*np.pi,11); a_,b_=np.meshgrid(th,ph,indexing='ij'); D_=np.stack([np.sin(a_)*np.cos(b_),np.sin(a_)*np.sin(b_),np.cos(a_)],2).reshape(-1,3); U_=np.stack([.5+a_/1.9*.5*np.cos(b_),.5+a_/1.9*.5*np.sin(b_)],2).reshape(-1,2); i,j=np.meshgrid(range(5),range(10),indexing='ij'); k=(i*11+j).ravel(); add('Eye_'+nm[0].upper(),c+D_*R,np.r_[np.c_[k,k+11,k+12],np.c_[k,k+12,k+1]],D_,U_)
y_,x_=np.mgrid[0:64,0:64]; r_=np.hypot(x_-31.5,y_-31.5)/64*3.8; e_=np.zeros((64,64,3))+[168,156,150]; e_[r_>.75]=[132,112,108]; e_[r_<.56]=[30,18,14]; e_[r_<.46]=[84,50,30]; e_[(r_<.46)&(y_<30)]=[56,32,20]; e_[r_<.22]=[8,6,8]; e_[y_<24]*=.55; e_[27:30,27:30]=[250,250,250]; Image.fromarray(e_.astype(np.uint8)).save('site2/EyeY2k.webp',lossless=True)
sc.export('v3/y2k.glb'); print({k:len(g.faces) for k,g in sc.geometry.items()})
