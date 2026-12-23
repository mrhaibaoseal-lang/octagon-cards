import sys,numpy as np; sys.path.insert(0,'/home/user/octagon-cards/pipeline/opus_fighter'); import bpy; from boot import *
bpy.ops.wm.read_factory_settings(use_empty=True); key,out=sys.argv[1:3]; d=np.load('mesh.npz'); v=d[key].astype(float)
if key!='neutral':  # 相機座標 y 向下、z 向前
    z0=v[:,2].mean(); P=np.c_[v[:,0],v[:,2]-z0,-v[:,1]]; dist=z0
else:
    a=np.radians(float(sys.argv[3])); c=(v.min(0)+v.max(0))/2; v=v-c; P=np.c_[v[:,0]*np.cos(a)-v[:,2]*np.sin(a),-(v[:,0]*np.sin(a)+v[:,2]*np.cos(a)),v[:,1]-.03]; dist=2.9
me=bpy.data.meshes.new('m'); me.from_pydata(P.tolist(),[],d['tri'].tolist()); me.shade_smooth(); me.materials.append(mat('c',(.42,.40,.38),.6)); bpy.context.collection.objects.link(bpy.data.objects.new('m',me))
for n,l,e,s in(('a',(-1,-1.3,1.1),22,.5),('b',(1.2,-1,.2),5,1),('r',(.9,1,.9),30,.5)): light(n,l,(0,0,0),s,e)
w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.045,.05,.06,1)
light('Key',(0,0,50),(0,0,0),.1,0)
cam=bpy.data.cameras.new('Cam'); co=bpy.data.objects.new('Cam',cam); bpy.context.collection.objects.link(co); cam.sensor_fit='VERTICAL'; cam.sensor_height=24
shot(out,0,(0,0,0),dist,24*6 if key!='neutral' else 24*6,(384,480),0,24)
