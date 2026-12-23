"""大動作檢查：把匯出的 glb 用遊戲同樣的線性蒙皮擺成踢腿（髖抬 90 度、膝打直）和縮身。python bigpose.py a.glb [b.glb…] 輸出.jpg"""
import sys; sys.path.insert(0,'/home/user/octagon-cards/pipeline/gnm_test/body/src')
import bpy; from boot import *; from s3_pose import Poser,PRE
fs=[]; X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
def aim(P,a,b,d):   # 骨頭 a→b 指向 d
    u=(P.h(b)-P.h(a)).normalized(); d=Vector(d).normalized(); ax=u.cross(d); P.rot(a,ax.normalized(),math.degrees(u.angle(d)))
def kick(P):
    aim(P,'LeftUpLeg','LeftLeg',(.1,-1,.02)); aim(P,'LeftLeg','LeftFoot',(.1,-1,.05))
def curl(P):
    P.rot('Hips',X,25)
    for n in('Spine','Spine1','Spine2'): P.rot(n,X,14)
    for s,x in(('Left',.15),('Right',-.15)): aim(P,s+'UpLeg',s+'Leg',(x,-1,.35)); aim(P,s+'Leg',s+'Foot',(0,.35,-1))
for r,g in enumerate(sys.argv[1:-1]):
    for c,(f,az,h) in enumerate(((kick,-60,.95),(kick,60,.95),(kick,150,.95),(curl,60,.95),(curl,-120,.95))):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=g); rig=next(o for o in bpy.data.objects if o.type=='ARMATURE'); rig.animation_data_clear()
        for o in bpy.data.objects:
            if o.type=='MESH' and o.parent==rig: o.data.materials.clear(); o.data.materials.append(mat('c'+o.name,(.62,.6,.64) if 'Shorts' in o.name else (.05,.05,.055) if 'Glove' in o.name or 'Piping' in o.name else (.42,.27,.2),.6))
            elif o.type=='MESH': o.hide_render=True
        P=Poser(rig); [setattr(p,'matrix_basis',Matrix()) for p in P.b]; P.up()
        P.rest=lambda n,P=P:P.r[PRE+n].head_local.copy()
        f(P); fs.append(f'/tmp/bp{r}{c}.png'); shot(fs[-1],az,(0,-.15,h),4.6,75,res=(460,560),spp=4)
from PIL import Image
n=len(sys.argv)-2; s=Image.new('RGB',(2300,560*n))
for k,x in enumerate(fs): s.paste(Image.open(x).convert('RGB'),(k%5*460,k//5*560))
s.save(sys.argv[-1])
