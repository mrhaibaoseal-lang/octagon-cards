"""快速看手的位置：量手套到下顎的距離，出兩張近照。python quick.py "rx,ry,rz" "lx,ly,lz" 名稱"""
from boot import *
import s3_pose, sys
from mathutils.bvhtree import BVHTree
s3_pose.REAR = tuple(map(float, sys.argv[1].split(','))); s3_pose.LEAD = tuple(map(float, sys.argv[2].split(','))); nm = sys.argv[3]
bpy.ops.wm.open_mainfile(filepath=OUT + '/s4.blend'); rig = bpy.data.objects['Rig']; P = s3_pose.guard(rig); dg = bpy.context.evaluated_depsgraph_get()
R = getco(bpy.data.objects['Body'].data); H = R[:, 2] > 1.52; e = bpy.data.objects['Body'].evaluated_get(dg); m = e.to_mesh(); V = [v.co.copy() for v in m.vertices]; bv = BVHTree.FromPolygons(V, [p.vertices[:] for p in m.polygons if all(H[i] for i in p.vertices if i < len(H))])
for g in ('GloveR', 'GloveL'):
    o = bpy.data.objects[g].evaluated_get(dg).to_mesh(); d = []
    for v in o.vertices:
        q, n, _, k = bv.find_nearest(v.co); d.append(k if (v.co - q).dot(n) > 0 or k > .05 else -k)
    print(nm, g, '最近', round(min(d) * 100, 1), 'cm，穿入點', sum(x < -.002 for x in d))
f = []
for i, a in enumerate((-64, 0, 64)): f.append(f'{OUT}/q{nm}{i}.png'); shot(f[-1], a, (0, -.25, 1.3), 1.5, 60, res=(420, 420), spp=4)
sheet(f, f'{OUT}/q{nm}.jpg')
