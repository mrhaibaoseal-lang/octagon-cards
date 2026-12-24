"""新底模：綁骨頭、調長度、擺到舊身體的中性姿勢。輸出 n1.npz（座標 y 朝上、z 朝前）"""
import bpy,numpy as np,json
from mathutils import Vector
LV=1
bpy.ops.wm.open_mainfile(filepath='/tmp/bodies/hbm/human_base_meshes_bundle.blend',load_ui=False,use_scripts=False)
o=bpy.data.objects['GEO-body_male_realistic']; sc=o.users_collection[0]
def ev(l):
    m=o.modifiers[0]; m.levels=l; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=o.evaluated_get(dg).to_mesh(); n=len(me.vertices); a=np.empty(n*3,'f4'); me.vertices.foreach_get('co',a); q=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',q); u=np.empty(len(me.loops)*2,'f4'); me.uv_layers['UVMap'].data.foreach_get('uv',u); return a.reshape(-1,3).astype(float),q.reshape(-1,4),u.reshape(-1,4,2)
v0,q0,u0=ev(0); v1,q1,u1=ev(LV); v3,q3,u3=ev(3); print(len(v0),len(v1),len(v3),'uv',u1.min((0,1)),u1.max((0,1)))
Y=lambda a:np.stack([a[...,0],a[...,2],-a[...,1]],-1)
J={'Hips':(0,0,.92),'Spine':(0,.005,1.0),'Spine1':(0,.02,1.09),'Spine2':(0,.045,1.21),'Neck':(0,.012,1.405),'Head':(0,-.01,1.475),'HeadEnd':(0,-.02,1.68),'LeftShoulder':(.045,.0,1.375),'LeftArm':(.192,.018,1.325),'LeftForeArm':(.287,.004,1.075),'LeftHand':(.378,-.058,.868),'HandEnd':(.41,-.10,.74),'LeftUpLeg':(.098,-.005,.885),'LeftLeg':(.130,.0,.478),'LeftFoot':(.176,.060,.085),'LeftToeBase':(.208,-.075,.02),'ToeEnd':(.225,-.135,.012)}
# 關節放到截面正中央
def cen(n,ax,w=.012):
    p=np.array(J[n]); s=(np.abs((v1-p)@ax)<w)&(np.linalg.norm(v1-p,axis=1)<.11); c=v1[s]; c=(c.min(0)+c.max(0))/2; print(n,p,'→',c.round(3)); J[n]=tuple(c-ax*((c-p)@ax))
nz=lambda a:np.array(a)/np.linalg.norm(a)
cen('LeftForeArm',nz((.095,-.02,-.25))); cen('LeftHand',nz((.09,-.06,-.2))); cen('LeftLeg',nz((.03,.0,-1.)))
PAR={'Spine':'Hips','Spine1':'Spine','Spine2':'Spine1','Neck':'Spine2','Head':'Neck','LeftShoulder':'Spine2','LeftArm':'LeftShoulder','LeftForeArm':'LeftArm','LeftHand':'LeftForeArm','LeftUpLeg':'Hips','LeftLeg':'LeftUpLeg','LeftFoot':'LeftLeg','LeftToeBase':'LeftFoot'}
NXT={'Hips':'Spine','Spine':'Spine1','Spine1':'Spine2','Spine2':'Neck','Neck':'Head','Head':'HeadEnd','LeftShoulder':'LeftArm','LeftArm':'LeftForeArm','LeftForeArm':'LeftHand','LeftHand':'HandEnd','LeftUpLeg':'LeftLeg','LeftLeg':'LeftFoot','LeftFoot':'LeftToeBase','LeftToeBase':'ToeEnd'}
B=[]; 
for n in NXT:
    for s,sg in (('Left',1),('Right',-1)) if n.startswith('Left') else ((None,1),):
        nn=n.replace('Left',s) if s else n; f=np.array([sg,1,1]); pa=PAR.get(n); B.append((nn,(pa.replace('Left',s) if s and pa else pa),np.array(J[n])*f,np.array(J[NXT[n]])*f))
# 自動權重（在第 1 級細分上算）
me=bpy.data.meshes.new('b'); me.from_pydata(v1.tolist(),[],q1.tolist()); ob=bpy.data.objects.new('b',me); S=bpy.context.scene; S.collection.objects.link(ob)
ar=bpy.data.armatures.new('a'); ao=bpy.data.objects.new('a',ar); S.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT'); eb={}
for n,pa,h,t in B: e=ar.edit_bones.new(n); e.head=h; e.tail=t; eb[n]=e
for n,pa,h,t in B:
    if pa: eb[n].parent=eb[pa]
bpy.ops.object.mode_set(mode='OBJECT'); [x.select_set(False) for x in S.objects]; ob.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active=ao; print(bpy.ops.object.parent_set(type='ARMATURE_AUTO'))
names=[b[0] for b in B]; W=np.zeros((len(v1),len(B))); gi={g.index:names.index(g.name) for g in ob.vertex_groups}
for i,x in enumerate(me.vertices):
    for g in x.groups: W[i,gi[g.group]]=g.weight
print('沒權重',(W.sum(1)<.01).sum()); W/=np.maximum(W.sum(1,keepdims=True),1e-9)
np.savez('n1.npz',v1=Y(v1),q1=q1,u1=u1,v3=Y(v3),q3=q3,u3=u3,W=W,names=names,h=Y(np.array([b[2] for b in B])),t=Y(np.array([b[3] for b in B])),par=[b[1] or '' for b in B])
