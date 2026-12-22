"""在開著的 Blender（MCP）裡看灰模：重載 .work/p/*.npz 到「PF」集合，用 EEVEE 出多角度拼圖。
用法（execute_blender_code）：exec(open(r'...\mcp_view.py',encoding='utf-8').read()); PF.load(); PF.shot('body')
只動自己的 PF 集合與場景，不碰使用者的物件。"""
import bpy, math, os, numpy as np
from mathutils import Vector
class PF:
    DIR = None; OUT = None
    COL = dict(skin=(.55, .42, .34), hair=(.05, .04, .04), cloth=(.10, .10, .12), red=(.4, .03, .04), eye=(.8, .8, .78))
    PARTS = dict(skin='skin', face='skin', fistL='skin', fistR='skin', gloveL='red', gloveR='red', shorts='cloth', hair='hair', beard='hair', brows='hair', eyes='eye')
    @classmethod
    def scene(c):
        s = bpy.data.scenes.get('PF') or bpy.data.scenes.new('PF'); bpy.context.window.scene = s; return s
    @classmethod
    def load(c, only=None):
        s = c.scene(); n = {}
        for p, col in c.PARTS.items():
            f = f'{c.OUT}/{p}.npz'
            if not os.path.exists(f) or (only and p not in only): continue
            old = bpy.data.objects.get('PF_' + p)
            if old: me0 = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(me0)
            d = np.load(f); V, F = d['V'].astype(np.float32), d['F'].astype(np.int32); me = bpy.data.meshes.new('PF_' + p)
            me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(); me.validate()
            m = bpy.data.materials.get('PF_' + col) or bpy.data.materials.new('PF_' + col); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c.COL[col], 1); b.inputs['Roughness'].default_value = .55; me.materials.append(m)
            o = bpy.data.objects.new('PF_' + p, me); s.collection.objects.link(o); n[p] = len(F)
        return n
    @classmethod
    def light(c, name, loc, tgt, size, e, col):
        o = bpy.data.objects.get(name)
        if not o: o = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA')); c.scene().collection.objects.link(o)
        o.data.size = size; o.data.energy = e; o.data.color = col; o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    @classmethod
    def shots(c, name, views, res, lens=85):
        """views: (方位角, 仰角, 目標, 畫面高)"""
        s = c.scene()
        if not s.world: s.world = bpy.data.worlds.new('PF'); s.world.use_nodes = True
        bg = next(x for x in s.world.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.13, .15, .18, 1)
        s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 24; s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 100; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'PNG'
        cam = bpy.data.objects.get('PF_cam')
        if not cam: cam = bpy.data.objects.new('PF_cam', bpy.data.cameras.new('PF_cam')); s.collection.objects.link(cam)
        s.camera = cam; cam.data.lens = lens; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.clip_start = .01; row = []
        for az, el, t, h in views:
            a, e = math.radians(az), math.radians(el); T = Vector(t); D = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); cam.location = T + D * (h * lens / 36); cam.rotation_euler = (-D).to_track_quat('-Z', 'Y').to_euler(); rt = Vector((math.cos(a), math.sin(a), 0)); k = h * h
            c.light('PF_key', T + (D * 1.2 - rt * 1.3 + Vector((0, 0, 1.5))) * h * 1.6, T, h * .5, 130 * k, (1, .95, .88)); c.light('PF_rim', T + (-D * 1.2 + rt * 1.2 + Vector((0, 0, .6))) * h * 1.6, T, h * .5, 90 * k, (.6, .75, 1))
            p = f'{c.OUT}/_v.png'; s.render.filepath = p; bpy.ops.render.render(write_still=True, scene='PF'); im = bpy.data.images.load(p, check_existing=False); q = np.empty(res[0] * res[1] * 4, np.float32); im.pixels.foreach_get(q); row.append(q.reshape(res[1], res[0], 4)); bpy.data.images.remove(im)
        q = np.concatenate(row, 1); im = bpy.data.images.new('_pf', q.shape[1], q.shape[0]); im.pixels.foreach_set(q.ravel()); im.filepath_raw = f'{c.OUT}/{name}.png'; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); return f'{c.OUT}/{name}.png'
