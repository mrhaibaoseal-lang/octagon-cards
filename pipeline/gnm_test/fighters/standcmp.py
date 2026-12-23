"""站直的灰模跟官網照同框比：python standcmp.py"""
import sys; sys.path.insert(0,'/home/user/octagon-cards/pipeline/gnm_test/body/src')
from boot import *
from s3_pose import Poser, PRE
from PIL import Image
bpy.ops.wm.open_mainfile(filepath=OUT+'/s2.blend'); b=bpy.data.objects['Body']; rig=bpy.data.objects['Rig']; P=Poser(rig); P.up(); Y=Vector((0,1,0)); X=Vector((1,0,0))
for s_,k in (('Left',1),('Right',-1)):
    d=P.rest(s_+'ForeArm')-P.rest(s_+'Arm'); ang=math.degrees(math.atan2(-d.z,abs(d.x))); P.rot(s_+'Shoulder',Y,k*6); P.rot(s_+'Arm',Y,k*(72-ang)); P.rot(s_+'ForeArm',X,18); P.rot(s_+'UpLeg',Y,k*7)
for m in b.modifiers:
    if m.type=='ARMATURE': m.use_deform_preserve_volume=True
m=b.modifiers.new('cs','CORRECTIVE_SMOOTH'); m.iterations=12; m.factor=.5
rig.scale=SC_; b.data.materials.clear(); b.data.materials.append(mat('clay',(.55,.36,.27),.5))
H=1.78; fs=[]
for i,a in enumerate((25,-25,0,90,180)): fs.append(f'{OUT}/st{i}.png'); shot(fs[-1],a,(0,0,.89),5.2,100,res=(560,900),spp=5)
r=Image.new('RGB',(560*4,1800),(90,90,90)); pics=[]
for f in ('a1.png','b0.png'):
    i=Image.open(W+'/../raw/'+f); h=int(900*.93); i=i.resize((i.width*h//i.height,h)); c=Image.new('RGB',(560,900),(90,90,90)); c.paste(i,((560-i.width)//2,32),i); pics.append(c)
g=[Image.open(f).convert('RGB') for f in fs]
for k,i in enumerate((pics[0],g[0],pics[1],g[1],g[2],g[3],g[4])): r.paste(i,(k%4*560,k//4*900))
r.save('/tmp/stand.jpg',quality=88)
