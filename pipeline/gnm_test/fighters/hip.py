"""髖部放大：上排穿褲、下排不穿。python hip.py 輸出.jpg"""
import sys; sys.path.insert(0,'/home/user/octagon-cards/pipeline/gnm_test/body/src')
from boot import *
bpy.ops.wm.open_mainfile(filepath=OUT+'/s5.blend'); f=[]
for o in bpy.data.objects:
    if o.type=='MESH': o.scale=SC_; o.data.materials.clear(); o.data.materials.append(mat('c'+o.name,{'Body':(.42,.27,.2),'Shorts':(.6,.58,.62)}.get(o.name,(.05,.05,.055)),.6))
for row in range(2):
    bpy.data.objects['Shorts'].hide_render=bool(row)
    for i,a in enumerate((-50,-15,20,60,180)): f.append(f'{OUT}/h{row}{i}.png'); shot(f[-1],a,(0,0,.78),2.6,75,res=(480,600),spp=6)
from PIL import Image
s=Image.new('RGB',(2400,1200))
for k,x in enumerate(f): s.paste(Image.open(x).convert('RGB'),(k%5*480,k//5*600))
s.save(sys.argv[1])
