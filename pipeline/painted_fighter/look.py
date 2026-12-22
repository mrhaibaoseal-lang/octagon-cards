"""灰模快照：look.py 部位… 視角。讀 $OPUS_WORK/p/*.npz（V,F），用 Cycles 出圖。"""
import bpy, sys, math, os, numpy as np
from mathutils import Vector
from core import OUT
COL = dict(skin=(.55, .42, .34), hair=(.05, .04, .04), cloth=(.10, .10, .12), red=(.4, .03, .04), eye=(.8, .8, .78))
def load(n, col='skin'):
    d = np.load(f'{OUT}/{n}.npz'); me = bpy.data.meshes.new(n); me.from_pydata(d['V'].tolist(), [], d['F'].tolist()); me.update(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*COL[col], 1); b.inputs['Roughness'].default_value = .55; me.materials.append(m); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); return o
def light(loc, tgt, size, e, c):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = e; l.color = c; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def shots(objs, views, out, res=(560, 640), spp=10, lens=85):
    """views: (az, el, 目標, 畫面高)"""
    from PIL import Image
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.13, .15, .18, 1)
    s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = res; s.view_settings.view_transform = 'Standard'
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = lens; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36; c.data.clip_start = .01; ims = []
    for az, el, t, h in views:
        for l in [o for o in s.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
        d = h / 2 / (18 / lens); a, e = math.radians(az), math.radians(el); T = Vector(t); D = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); c.location = T + D * d; c.rotation_euler = (T - c.location).to_track_quat('-Z', 'Y').to_euler()
        rt = Vector((math.cos(a), math.sin(a), 0)); k = h * h
        light(T + (D * 1.2 - rt * 1.3 + Vector((0, 0, 1.5))) * h * 1.6, T, h * .5, 130 * k, (1, .95, .88)); light(T + (-D * 1.2 + rt * 1.2 + Vector((0, 0, .6))) * h * 1.6, T, h * .5, 90 * k, (.6, .75, 1))
        p = f'{OUT}/_s{os.getpid()}.png'; s.render.filepath = p; bpy.ops.render.render(write_still=True); ims.append(Image.open(p).convert('RGB').copy())
    S = Image.new('RGB', (sum(i.width for i in ims), ims[0].height)); x = 0
    for i in ims: S.paste(i, (x, 0)); x += i.width
    S.save(out, quality=88)
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True)
