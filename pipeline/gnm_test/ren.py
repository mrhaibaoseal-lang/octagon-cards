import sys,numpy as np; import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../opus_fighter')); import bpy; from boot import *
bpy.ops.wm.read_factory_settings(use_empty=True)
f,key,az,tz,dist,out=sys.argv[1:7]; d=np.load(f); v=d[key]; me=bpy.data.meshes.new('m'); me.from_pydata(np.c_[v[:,0],-v[:,2],v[:,1]].tolist(),[],d['tri'].tolist()); me.shade_smooth(); me.materials.append(mat('c',(.42,.40,.38),.6))
bpy.context.collection.objects.link(bpy.data.objects.new('m',me)); shot(out,float(az),(0,0,float(tz)),float(dist),70,(420,680),0,16)
