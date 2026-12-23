"""9. 匯出：減面（法線從高面數轉移）、以架式為綁定姿勢、烘 2 段呼吸晃動的待機循環，輸出 fighter_raw.glb（貼圖另外放）。"""
from boot import *
from s3_pose import guard
FR, LEN = 30, 3.2
def main():
    bpy.ops.wm.open_mainfile(filepath=OUT + '/s6.blend'); sc = bpy.context.scene; rig = bpy.data.objects['Rig']; vl = bpy.context.view_layer
    for o in list(sc.objects):
        if o.type != 'MESH' and o != rig: bpy.data.objects.remove(o)
    # 推短的髮渣很多，匯出時抽掉一半
    f = bpy.data.objects['Fade']; import bmesh; bm = bmesh.new(); bm.from_mesh(f.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.index // 7) % 2], context='VERTS'); bm.to_mesh(f.data); bm.free()
    for n, tgt in (('Head', 76000), ('Body', 120000), ('Shorts', 34000), ('GloveL', 14000), ('GloveR', 14000)):
        o = bpy.data.objects[n]; hi = o.copy(); hi.data = o.data.copy(); sc.collection.objects.link(hi); o.data.calc_loop_triangles(); k = len(o.data.loop_triangles)
        vl.objects.active = o; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tgt / k); bpy.ops.object.modifier_apply(modifier='d')
        m = o.modifiers.new('n', 'DATA_TRANSFER'); m.object = hi; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'POLYINTERP_NEAREST'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(hi); print(n, k, '->', len(o.data.polygons))
    for o in sc.objects:
        if o.type != 'MESH': continue
        for a in list(o.data.attributes):
            if a.name in ('rest', 'rnor', 'cav', 'zone'): o.data.attributes.remove(a)
        nm = {'Head': 'skinHead', 'Body': 'skinBody', 'Shorts': 'shorts', 'GloveL': 'gloveL', 'GloveR': 'gloveR', 'EyeL': 'eye', 'EyeR': 'eye', 'Braids': 'braid'}.get(o.name, 'trim' if o.name in ('PipingL', 'PipingR', 'Ties') else 'hair')
        o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get(nm + '_') or mat(nm + '_', (.5, .5, .5)))
        if not any(g.name.startswith('mixamorig') for g in o.vertex_groups): o.vertex_groups.new(name='mixamorig:Head').add(range(len(o.data.vertices)), 1, 'REPLACE')
        for g in list(o.vertex_groups):
            if not g.name.startswith('mixamorig'): o.vertex_groups.remove(g)
    outward(sc.objects); N = 24; order = []; st = [b for b in rig.pose.bones if not b.parent]
    while st: b = st.pop(0); order.append(b.name); st += list(b.children)
    rec = []
    for i in range(N): guard(rig, i / N); rec.append({b.name: b.matrix.copy() for b in rig.pose.bones})
    guard(rig); vl.objects.active = rig; bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
    for o in sc.objects:
        if o.type == 'MESH': a = o.modifiers.new('arm', 'ARMATURE'); a.object = rig; o.parent = rig
    sc.render.fps = FR; sc.frame_start = 0; sc.frame_end = int(FR * LEN)
    for i in range(N + 1):
        fr = i / N * FR * LEN; M = rec[i % N]
        for n in order:
            b = rig.pose.bones[n]; b.matrix = M[n]; vl.update()
            b.keyframe_insert('rotation_quaternion', frame=fr)
            if not b.parent: b.keyframe_insert('location', frame=fr)
    if rig.animation_data.action: rig.animation_data.action.name = 'idle'
    bpy.ops.export_scene.gltf(filepath=OUT + '/fighter_raw.glb', export_format='GLB', export_animations=True, export_force_sampling=True, export_frame_step=3, export_materials='EXPORT', export_tangents=False, export_yup=True, export_optimize_animation_size=True, export_skins=True, export_all_influences=False)
    print('tris', sum(len(o.data.polygons) if False else sum(len(p.vertices) - 2 for p in o.data.polygons) for o in sc.objects if o.type == 'MESH'), os.path.getsize(OUT + '/fighter_raw.glb') / 1e6)
main()
