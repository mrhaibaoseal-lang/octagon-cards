"""腿部檢查：上排穿褲、下排不穿。python legs.py 輸出.jpg；並量大腿、小腿、褲管寬度"""
import sys; sys.path.insert(0,'/home/user/octagon-cards/pipeline/gnm_test/body/src')
from boot import *
from s3_pose import PRE
bpy.ops.wm.open_mainfile(filepath=OUT+'/s5.blend'); rig=bpy.data.objects['Rig']; f=[]
for o in bpy.data.objects:
    if o.type=='MESH': o.scale=SC_; o.data.materials.clear(); o.data.materials.append(mat('c'+o.name,{'Body':(.42,.27,.2),'Shorts':(.6,.58,.62)}.get(o.name,(.05,.05,.055)),.6))
from s3_pose import guard
guard(rig)
def width(o,S):
    c=getco(o.data)*SC_; A=np.array(rig.pose.bones[PRE+S+'UpLeg'].head)*SC_; B=np.array(rig.pose.bones[PRE+S+'Leg'].head)*SC_; L=np.linalg.norm(B-A); d=(B-A)/L; w=c-A; t=w@d/L; q=w-(w@d)[:,None]*d; r=np.linalg.norm(q,axis=1); out=[]
    for k in(.35,.5,.65,.8,.95):
        m=(abs(t-k)<.03)&(r<.17); out.append((round(np.median(r[m])*200,1),round(np.percentile(r[m],98)*200,1)))
    return round(L*100,1),out
for S in('Left','Right'):
    for n in('Body','Shorts'): print(S,n,width(bpy.data.objects[n],S))
    b=rig.pose.bones; h=[np.array(b[PRE+S+n].head)*SC_ for n in('UpLeg','Leg','Foot')]; u=h[1]-h[0]; v=h[2]-h[1]; print(S,'膝彎',round(math.degrees(math.acos(u@v/np.linalg.norm(u)/np.linalg.norm(v)))),'關節',[x.round(2).tolist() for x in h])
for row in range(2):
    bpy.data.objects['Shorts'].hide_render=bool(row)
    for i,a in enumerate((-64,-26,26,64)): f.append(f'{OUT}/l{row}{i}.png'); shot(f[-1],a,(0,0,.6),3.4,75,res=(480,560),spp=5)
from PIL import Image
s=Image.new('RGB',(1920,1120))
for k,x in enumerate(f): s.paste(Image.open(x).convert('RGB'),(k%4*480,k//4*560))
s.save(sys.argv[1])
