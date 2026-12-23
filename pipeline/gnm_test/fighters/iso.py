"""髖部拆解：同一姿勢比較 蒙皮法。python iso.py out.jpg；列：線性、保體積、保體積＋修正(目前)"""
import sys; sys.path.insert(0,'/home/user/octagon-cards/pipeline/gnm_test/body/src')
from boot import *
from s3_pose import guard,PRE
f=[]
def rn(tag,row):
    for i,a in enumerate((-64+38,-64,-10,20)): f.append(f'{OUT}/i{row}{i}.png'); shot(f[-1],a,(0,0,.80),2.6,75,res=(480,520),spp=4)
bpy.ops.wm.open_mainfile(filepath=OUT+'/s4.blend'); rig=bpy.data.objects['Rig']; b=bpy.data.objects['Body']
for o in bpy.data.objects:
    if o.type=='MESH': o.scale=SC_; o.data.materials.clear(); o.data.materials.append(mat('c'+o.name,(.42,.27,.2),.6))
rn('rest',0); guard(rig)
bn=rig.pose.bones; rb=rig.data.bones
hz=lambda n:(bn[PRE+n].matrix.to_3x3()@rb[PRE+n].matrix_local.to_3x3().inverted())
hp=hz('Hips')
for S in('Left','Right'):
    th=hp.inverted()@hz(S+'UpLeg'); d=th@(rb[PRE+S+'Leg'].head_local-rb[PRE+S+'UpLeg'].head_local).normalized(); k=th@Vector((0,-1,0)); s=1 if S=='Left' else -1
    print(S,'骨盆座標 大腿：前屈',round(math.degrees(math.atan2(-d.y,-d.z))),'外展',round(math.degrees(math.asin(d.x*s))),'膝蓋外轉',round(math.degrees(math.atan2(k.x*s,-k.y))))
hd=hp@Vector((0,-1,0)); print('骨盆朝向',round(math.degrees(math.atan2(hd.x,-hd.y))),'胸口',round(math.degrees(math.atan2(*(lambda v:(v.x,-v.y))(hz('Spine2')@Vector((0,-1,0)))))))
print('髖關節 x',rb[PRE+'LeftUpLeg'].head_local, '骨盆寬')
m=[x for x in b.modifiers if x.type=='ARMATURE'][0]
m.use_deform_preserve_volume=False; rn('lbs',1); m.use_deform_preserve_volume=True; rn('dq',2)
from PIL import Image
s=Image.new('RGB',(1920,1560))
for k,x in enumerate(f): s.paste(Image.open(x).convert('RGB'),(k%4*480,k//4*520))
s.save(sys.argv[1])
