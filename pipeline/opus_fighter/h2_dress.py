"""從零雕的頭：減面、展 UV、長同款毛髮、烘座標圖。輸出 h2.blend 與 m_Head0_*.npy（再跑 s7_paint.py Head0）。"""
from boot import *
import s4_gear as G
from mathutils.bvhtree import BVHTree
from s2_sculpt import smooth
bpy.ops.wm.open_mainfile(filepath=OUT + '/h1.blend'); sc = bpy.context.scene; o = bpy.data.objects['Head0']; vl = bpy.context.view_layer
for x in list(sc.objects):
    if x != o: bpy.data.objects.remove(x)
r = bpy.data.objects.new('Rig', bpy.data.armatures.new('Rig')); sc.collection.objects.link(r)
me = o.data; c = getco(me); n = getno(me); E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); dg = np.bincount(E.ravel(), minlength=len(c)).astype(float); cav = ((c - smooth(c, E, dg, 60)) * n).sum(1)
def at(m, k, a): x = m.attributes.new(k, 'FLOAT_VECTOR', 'POINT'); x.data.foreach_set('vector', np.asarray(a, np.float32).ravel())
at(me, 'cav', np.repeat(cav[:, None], 3, 1))
bv = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); me.calc_loop_triangles(); ti = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', ti); tri = c[ti.reshape(-1, 3)]; tn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); tn /= np.linalg.norm(tn, axis=1)[:, None] + 1e-12
M = G.mats(); G.eyes(M); G.braid(M, bv); G.hairs(M, bv, tri, tn); G.lashes(M, o)
hi = o.copy(); hi.data = me.copy(); sc.collection.objects.link(hi); vl.objects.active = o
m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, 90000 / len(me.loop_triangles)); bpy.ops.object.modifier_apply(modifier='d')
import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); g = bm.verts[:] + bm.edges[:] + bm.faces[:]; bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, -.06, 1.585), plane_no=(0, -.35, 1), clear_inner=True); bm.to_mesh(o.data); bm.free()
for x in sc.objects: x.select_set(x == o)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(75), island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
m = o.modifiers.new('n', 'DATA_TRANSFER'); m.object = hi; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'POLYINTERP_NEAREST'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(hi)
at(o.data, 'rest', getco(o.data)); at(o.data, 'rnor', getno(o.data))
for p in o.data.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/h2.blend')
import s6_bake; s6_bake.bake_all(sc, [('Head0', ('rest', 'rnor', 'cav'))], int(os.environ.get('SZ', 2048)))
