"""快速試站姿（不做布料）：python pose_try.py 輸出.jpg"""
import sys; sys.path.insert(0,'/home/user/octagon-cards/pipeline/gnm_test/body/src')
from boot import *
from s3_pose import guard,PRE
bpy.ops.wm.open_mainfile(filepath=OUT+'/s4.blend'); rig=bpy.data.objects['Rig']; guard(rig); f=[]
for o in bpy.data.objects:
    if o.type=='MESH':
        o.data.materials.clear(); o.data.materials.append(mat('c'+o.name,(.42,.27,.2) if o.name=='Body' else (.05,.05,.055),.6))
        for m in o.modifiers:
            if m.type=='ARMATURE': m.use_deform_preserve_volume=True
b=rig.pose.bones
for S in('Left','Right'):
    h=[np.array(b[PRE+S+n].head) for n in('UpLeg','Leg','Foot')]; u=h[1]-h[0]; v=h[2]-h[1]; print(S,'膝彎',round(math.degrees(math.acos(u@v/np.linalg.norm(u)/np.linalg.norm(v)))),[x.round(2).tolist() for x in h])
for i,a in enumerate((-90,-26,10,45,180)): f.append(f'{OUT}/p{i}.png'); shot(f[-1],a,(0,0,.92),4.6,75,res=(400,760),spp=4)
from PIL import Image
s=Image.new('RGB',(2000,760))
for k,x in enumerate(f): s.paste(Image.open(x).convert('RGB'),(k*400,0))
s.save(sys.argv[1])
