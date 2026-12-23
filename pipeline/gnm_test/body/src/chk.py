"""變形檢查：s5 的身體在靜止與架式之間的面積、粗細變化。"""
from boot import *
import json
from s3_pose import guard
from s6_bake import attr
bpy.ops.wm.open_mainfile(filepath=OUT + '/s5.blend'); body = bpy.data.objects['Body']; rig = bpy.data.objects['Rig']; me = body.data; sc = bpy.context.scene
P = getco(me); R = attr(me, 'rest').astype(float); print('modifiers', [(m.name, m.type) for m in body.modifiers])
me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3)
ar = lambda V: np.linalg.norm(np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]), axis=1); a = np.log2(np.maximum(ar(P), 1e-12) / np.maximum(ar(R), 1e-12))
v = np.zeros(len(P)); n = np.zeros(len(P))
for k in range(3): np.add.at(v, t[:, k], a); np.add.at(n, t[:, k], 1)
v /= np.maximum(n, 1); J = json.load(open(OUT + '/marks.json'))['joints']; guard(rig); PRE = 'mixamorig:'
rad = np.zeros(len(P))
for S, s in (('Left', 1), ('Right', -1)):
    for nm, a_, b_ in (('上臂', 'Arm', 'ForeArm'), ('前臂', 'ForeArm', 'Hand'), ('大腿', 'UpLeg', 'Leg'), ('小腿', 'Leg', 'Foot')):
        A0, B0 = np.array(rig.data.bones[PRE + S + a_].head_local), np.array(rig.data.bones[PRE + S + b_].head_local); A1, B1 = np.array(rig.pose.bones[PRE + S + a_].head), np.array(rig.pose.bones[PRE + S + b_].head)
        def rr(V, A, B): L = np.linalg.norm(B - A); d = (B - A) / L; w = V - A; tt = w @ d; return tt / L, np.linalg.norm(w - tt[:, None] * d, axis=1)
        t0, r0 = rr(R, A0, B0); lim = .13 if 'Leg' in a_ else .10; m = (t0 > .1) & (t0 < .95) & (r0 < lim) & (np.sign(R[:, 0]) == s); t1, r1 = rr(P, A1, B1); q = r1 / np.maximum(r0, .01); rad[m] = np.log2(np.maximum(q[m], .1)); out = []
        for k in range(1, 9): x = m & (np.abs(t0 - (k + .5) / 10) < .05); out.append(f'{np.median(q[x]):.2f}[{np.percentile(q[x], 5):.2f}-{np.percentile(q[x], 95):.2f}]')
        print(S, nm, 'len', round(np.linalg.norm(B1 - A1) / np.linalg.norm(B0 - A0), 2), ' '.join(out))
col = me.color_attributes.new('dbg', 'FLOAT_COLOR', 'POINT'); g = np.clip(rad / .6, -1, 1); c = np.ones((len(P), 4)); c[:, :3] = .55; c[:, 0] += .4 * np.maximum(g, 0) - .45 * np.maximum(-g, 0); c[:, 1] -= .45 * np.abs(g); c[:, 2] += .4 * np.maximum(-g, 0) - .45 * np.maximum(g, 0); col.data.foreach_set('color', c.astype(np.float32).ravel())
m = mat('dbg', (.5, .5, .5), .55); nt = m.node_tree; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'dbg'; nt.links.new(vc.outputs[0], [x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'][0].inputs['Base Color']); me.materials.clear(); me.materials.append(m)
for o in list(sc.objects):
    if o.type == 'MESH' and o != body and o.name != 'Body': o.hide_render = True
fs = []
for i, (az, tg, d) in enumerate(((-64, (0, -.1, 1.25), 1.7), (64, (0, -.1, 1.25), 1.7), (10, (0, -.1, 1.25), 1.7), (150, (0, -.1, 1.25), 1.7), (-64, (0, 0, .5), 1.9), (64, (0, 0, .5), 1.9), (180, (0, 0, .5), 1.9))): fs.append(f'{OUT}/c{i}.png'); shot(fs[-1], az, tg, d, 70, res=(560, 620), spp=4)
sheet(fs[:4], OUT + '/chk1.jpg'); sheet(fs[4:], OUT + '/chk2.jpg')
