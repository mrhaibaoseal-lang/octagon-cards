"""在 Blender（MCP）裡減面、展 UV、烘 AO。輸出 .work/p/low_<部位>.npz：V, N, F, UV（每個角）, AO（每頂點）。
用法：PF 已載入後 exec 本檔，LOW(部位清單)。"""
import bpy, numpy as np, time
BUDGET = dict(skin=42000, face=42000, fistL=7000, fistR=7000, gloveL=7000, gloveR=7000, shorts=14000, hair=40000, beard=12000, brows=3000, eyes=3000)
def _act(o):
    for x in bpy.context.view_layer.objects: x.select_set(False)
    o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o
def low(p):
    s = PF.scene(); hi = bpy.data.objects['PF_' + p]; old = bpy.data.objects.get('PFL_' + p)
    if old: m = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m)
    o = bpy.data.objects.new('PFL_' + p, hi.data.copy()); s.collection.objects.link(o); _act(o)
    n = len(o.data.polygons)
    if n > BUDGET[p]: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = BUDGET[p] / n; bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.25, island_margin=.002, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    hi.hide_render = True; hi.hide_set(True); return len(o.data.polygons)
def ao(ps, dist=.09):
    s = PF.scene(); eng = s.render.engine; s.render.engine = 'CYCLES'; s.cycles.samples = 48
    if s.world: s.world.light_settings.distance = dist
    for p in ps:
        o = bpy.data.objects['PFL_' + p]; me = o.data
        if not me.color_attributes.get('AO'): me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT')
        me.color_attributes.active_color = me.color_attributes['AO']; _act(o); bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    s.render.engine = eng
def save(p):
    me = bpy.data.objects['PFL_' + p].data; me.calc_loop_triangles(); nv, nt = len(me.vertices), len(me.loop_triangles); g = lambda c, k, n, t=np.float32: (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(n, t))
    V = g(me.vertices, 'co', nv * 3).reshape(-1, 3); N = g(me.vertices, 'normal', nv * 3).reshape(-1, 3); F = g(me.loop_triangles, 'vertices', nt * 3, np.int32).reshape(-1, 3); L = g(me.loop_triangles, 'loops', nt * 3, np.int32); U = g(me.uv_layers.active.data, 'uv', len(me.loops) * 2).reshape(-1, 2)[L].reshape(-1, 3, 2); A = g(me.color_attributes['AO'].data, 'color', nv * 4).reshape(-1, 4)[:, 0]
    np.savez(f'{PF.OUT}/low_{p}.npz', V=V, N=N, F=F, UV=U, AO=A)
