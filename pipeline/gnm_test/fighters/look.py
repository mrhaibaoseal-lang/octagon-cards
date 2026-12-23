import sys; sys.path.insert(0,'/home/user/octagon-cards/pipeline/gnm_test/body/src')
from boot import *
bpy.ops.wm.open_mainfile(filepath=OUT+'/s5.blend'); f=[]
for o in bpy.data.objects:
    if o.type=='MESH': o.scale=SC_; o.data.materials.clear(); o.data.materials.append(mat('c'+o.name,{'Body':(.42,.27,.2),'Shorts':(.6,.58,.62)}.get(o.name,(.05,.05,.055)),.6))
for i,(a,t,d) in enumerate((( -64,(0,0,.8),2.9),(0,(0,0,.8),2.9),(64,(0,0,.8),2.9),(150,(0,0,.8),2.9))): f.append(f'{OUT}/k{i}.png'); shot(f[-1],a,t,d,60,res=(500,640),spp=5)
sheet(f,'/tmp/look.jpg')
