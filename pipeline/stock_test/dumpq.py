from boot import *
import re,json
src=open('f2_join.py').read().split('\n')[:10]
exec('\n'.join(src))
from mathutils import Matrix
Y=Matrix(((1,0,0),(0,0,1),(0,-1,0)))
o={}
for b in rig.pose.bones:
    D=(b.matrix.to_3x3().normalized() @ rig.data.bones[b.name].matrix_local.to_3x3().inverted()); q=(Y@D@Y.transposed()).to_quaternion(); d=Y@(rig.data.bones[b.name].tail_local-rig.data.bones[b.name].head_local).normalized()
    o[b.name.replace('mixamorig:','')]=dict(g=[q.x,q.y,q.z,q.w],h=list(Y@rig.data.bones[b.name].head_local))
json.dump(o,open('/tmp/claude-0/s/780789901600/scratchpad/stock/ours_rest.json','w')); print('OKDUMP',len(o),o['LeftArm'],o['LeftForeArm']['h'],o['LeftHand']['h'])
