"""兩顆頭（A：素體版、B：從零版）都還原到靜止姿勢，匯出 busts_raw.glb 給頁面並排比較。"""
from boot import *
import bmesh
NM = {'Head': 'skinHead', 'Head0': 'skinHead0', 'EyeL': 'eye', 'EyeR': 'eye', 'Braids': 'braid', 'Ties': 'trim'}
bpy.ops.wm.open_mainfile(filepath=OUT + '/s6.blend'); sc = bpy.context.scene; KEEP = ['Head', 'EyeL', 'EyeR', 'Braids', 'Ties', 'Beard', 'Brows', 'Fade', 'Lashes']
for x in list(sc.objects):
    if x.name not in KEEP: bpy.data.objects.remove(x)
A = list(sc.objects)
for x in A:
    x.parent = None; x.matrix_world.identity(); a = np.empty(len(x.data.vertices) * 3, np.float32); x.data.attributes['rest'].data.foreach_get('vector', a); setco(x.data, a.reshape(-1, 3)); x.name = 'A_' + x.name
h = bpy.data.objects['A_Head']; hi = h.copy(); hi.data = h.data.copy(); sc.collection.objects.link(hi); bpy.context.view_layer.objects.active = h; m = h.modifiers.new('d', 'DECIMATE'); m.ratio = .62; bpy.ops.object.modifier_apply(modifier='d')
m = h.modifiers.new('n', 'DATA_TRANSFER'); m.object = hi; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'POLYINTERP_NEAREST'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(hi)
with bpy.data.libraries.load(OUT + '/h2.blend') as (s, d): d.objects = [n for n in s.objects if n != 'Rig']
B = []
for x in d.objects:
    if x and x.type == 'MESH': sc.collection.objects.link(x); x.parent = None; x.matrix_world.identity(); B.append(x)
for x in A + B:
    k = x.name.split('_')[-1].split('.')[0]; b = x in B
    for m in list(x.modifiers): x.modifiers.remove(m)
    if k == 'Fade': bm = bmesh.new(); bm.from_mesh(x.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.index // 7) % 2], context='VERTS'); bm.to_mesh(x.data); bm.free()
    for a in list(x.data.attributes):
        if a.name in ('rest', 'rnor', 'cav', 'zone'): x.data.attributes.remove(a)
    for g in list(x.vertex_groups): x.vertex_groups.remove(g)
    n = NM.get(k, 'hair') + '_'; x.data.materials.clear(); x.data.materials.append(bpy.data.materials.get(n) or mat(n, (.5, .5, .5))); x.location.x = -.125 if b else .125; x.name = ('B_' if b else 'A_') + k
outward(sc.objects); bpy.ops.export_scene.gltf(filepath=OUT + '/busts_raw.glb', export_format='GLB', export_animations=False, export_skins=False, export_yup=True); print('ok', len(A), len(B))
