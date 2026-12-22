"""在 Blender（MCP）裡看成品：手繪貼圖 × 三階卡通光（邊緣帶筆觸）＋藍色輪廓光。PF 已載入後 exec 本檔，TOON()。"""
import bpy, os
def toon(p):
    n = 'PFT_' + p; m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda k: t.nodes.new('ShaderNode' + k); K = t.links.new
    im = bpy.data.images.get(n); f = f'{PF.OUT}/../tex/{p}.png'
    if im: bpy.data.images.remove(im)
    im = bpy.data.images.load(f); im.name = n; tx = N('TexImage'); tx.image = im
    df = N('BsdfDiffuse'); df.inputs[0].default_value = (1, 1, 1, 1); sr = N('ShaderToRGB'); K(df.outputs[0], sr.inputs[0]); bw = N('RGBToBW'); K(sr.outputs[0], bw.inputs[0])
    g = N('NewGeometry'); mp = N('Mapping'); mp.inputs['Scale'].default_value = (70, 70, 14); K(g.outputs['Position'], mp.inputs[0]); nz = N('TexNoise'); nz.inputs['Scale'].default_value = 1; nz.inputs['Detail'].default_value = 1; K(mp.outputs[0], nz.inputs['Vector'])
    a = N('Math'); a.operation = 'MULTIPLY_ADD'; K(nz.outputs[0], a.inputs[0]); a.inputs[1].default_value = .13; a.inputs[2].default_value = -.065; s = N('Math'); K(bw.outputs[0], s.inputs[0]); K(a.outputs[0], s.inputs[1])
    r = N('ValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.25, .23, .42, 1); e[1].position = .16; e[1].color = (.62, .55, .62, 1); h = e.new(.42); h.color = (1.15, 1.02, .90, 1); K(s.outputs[0], r.inputs[0])
    mu = N('Mix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; K(tx.outputs[0], mu.inputs[6]); K(r.outputs[0], mu.inputs[7])
    lw = N('LayerWeight'); lw.inputs[0].default_value = .30; sx = N('VectorTransform'); sx.vector_type = 'NORMAL'; sx.convert_from = 'WORLD'; sx.convert_to = 'CAMERA'; K(g.outputs['Normal'], sx.inputs[0]); sp = N('SeparateXYZ'); K(sx.outputs[0], sp.inputs[0])
    q = N('Math'); q.operation = 'MULTIPLY'; K(lw.outputs['Facing'], q.inputs[0]); K(sp.outputs[0], q.inputs[1]); w = N('Math'); w.operation = 'GREATER_THAN'; K(q.outputs[0], w.inputs[0]); w.inputs[1].default_value = .42
    ad = N('Mix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; K(w.outputs[0], ad.inputs[0]); K(mu.outputs[2], ad.inputs[6]); ad.inputs[7].default_value = (.10, .26, .50, 1); em = N('Emission'); K(ad.outputs[2], em.inputs[0]); o = N('OutputMaterial'); K(em.outputs[0], o.inputs[0]); return m
def TOON():
    for o in list(PF.scene().collection.objects):
        if o.name.startswith('PFL_'):
            p = o.name[4:]; m = toon(p); o.data.materials.clear(); o.data.materials.append(m); o.hide_render = False; o.hide_set(False)
            for f in o.data.polygons[:1]: pass
        elif o.name.startswith('PF_') and o.type == 'MESH': o.hide_render = True; o.hide_set(True)
