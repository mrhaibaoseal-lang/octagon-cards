"""3. 擺格鬥架式（正架：左腳左手在前）。解析式兩段 IK，肘膝只彎曲不亂扭。"""
from boot import *
import json
def N(v): v = Vector(v); return v.normalized()
def frame(d, n):
    d = N(d); n = N(n - n.dot(d) * d); return Matrix((d, n, d.cross(n))).transposed()
PRE = 'mixamorig:'
class Poser:
    def __init__(s, rig):
        s.rig = rig; s.b = rig.pose.bones; s.r = rig.data.bones
        for p in s.b: p.rotation_mode = 'QUATERNION'
    def up(s): bpy.context.view_layer.update()
    def h(s, n): s.up(); return s.b[PRE + n].head.copy()
    def rest(s, n): return s.r[PRE + n].head_local.copy()
    def setrot(s, n, R):
        """R：3x3，把靜止姿勢方向轉到世界方向。"""
        s.up(); p = s.b[PRE + n]; m = (R @ s.r[PRE + n].matrix_local.to_3x3()).to_4x4(); m.translation = p.head.copy(); p.matrix = m; s.up()
    def rot(s, n, axis, deg):
        s.up(); p = s.b[PRE + n]; h = p.head.copy(); p.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h) @ p.matrix; s.up()
    def ik(s, a, b, c, tgt, pole, n0=None, twist=0):
        A, B, C = s.rest(a), s.rest(b), s.rest(c); l1, l2 = (B - A).length, (C - B).length; S = s.h(a); T = Vector(tgt); D = T - S; d = min(D.length, (l1 + l2) * .999); u = D.normalized()
        x = (l1 * l1 - l2 * l2 + d * d) / (2 * d); y = math.sqrt(max(0, l1 * l1 - x * x)); pl = Vector(pole) - S; pl = (pl - pl.dot(u) * u).normalized(); K = S + u * x + pl * y; T = S + u * d
        n0 = n0 or (B - A).cross(C - B); n1 = (K - S).cross(T - K)
        s.setrot(a, frame(K - S, n1) @ frame(B - A, n0).transposed())
        R = frame(T - K, n1) @ frame(C - B, n0).transposed()
        s.setrot(b, Matrix.Rotation(math.radians(twist), 3, N(T - K)) @ R)

G_ = CFG.get('guard', {})   # 站姿：髖部位移、前傾、兩腳腳踝位置（以正架描述）
HIP, TILT, FL_, FR_ = G_.get('hip', [-.015, .085, -.135]), G_.get('tilt', 15), G_.get('lead_foot', [.11, -.300, .083]), G_.get('rear_foot', [-.165, .305, .112])
YAW, POLES = G_.get('yaw', 48), G_.get('knees', [[.25, -1.5, .5], [-.9, -1.2, .5]])   # 骨盆側轉角度（轉太多兩腿會往旁邊劈開；少轉的部分由脊椎補，肩膀方向不變）、兩膝朝向
REAR, LEAD = (-.078, .054, -.082), (.095, -.190, -.075)   # 手腕相對下巴尖；拳頭在手腕前上方約 9 公分
def guard(rig, t=None):
    """t：0～1 待機循環的相位；None = 定格。"""
    f = (lambda k, ph=0.: math.sin(2 * math.pi * (k * t + ph))) if t is not None else (lambda k, ph=0.: 0.)
    P = Poser(rig); Z = Vector((0, 0, 1)); X = Vector((1, 0, 0)); Y = Vector((0, 1, 0))
    for p in P.b: p.matrix_basis.identity()
    P.up(); H = P.b[PRE + 'Hips']; m = H.matrix.copy(); m.translation += Vector((HIP[0] + .008 * f(1), HIP[1] + .005 * f(1, .2), HIP[2] + .0075 * f(2))); H.matrix = m
    P.rot('Hips', Z, -YAW)
    side = Matrix.Rotation(math.radians(-YAW), 3, 'Z') @ X
    P.rot('Hips', side, TILT + .6 * f(1, .1))
    cr_ = G_.get('crunch', 0); P.rot('Spine', side, 4 + cr_); P.rot('Spine1', side, 4 + cr_); P.rot('Spine2', side, 3 + cr_ - 1.1 * f(1, .35)); tw_ = (YAW - 48) / 3; P.rot('Spine', Z, tw_); P.rot('Spine1', Z, 4 + tw_); P.rot('Spine2', Z, 6 + tw_)
    P.rot('LeftShoulder', Z, -12); P.rot('LeftShoulder', Y, -5 - 1.3 * f(1, .35)); P.rot('RightShoulder', Z, 9); P.rot('RightShoulder', Y, -5 + 1.3 * f(1, .35))
    P.rot('Neck', Z, 15); P.rot('Head', Z, 14); P.rot('Neck', X, 2); P.rot('Head', X, -9 + .7 * f(1, .5)); P.rot('Head', Z, .9 * f(1, .8))
    fw = Vector((0, -1, 0))
    for s_, ft, yaw, pole in (('Left', FL_, G_.get('lead_toe', -20), POLES[0]), ('Right', FR_, G_.get('rear_toe', -62), POLES[1])):
        A, B = P.rest(s_ + 'UpLeg'), P.rest(s_ + 'Leg'); P.ik(s_ + 'UpLeg', s_ + 'Leg', s_ + 'Foot', ft, pole, fw.cross(B - A))
        base = 6 if s_ == 'Left' else -6
        R = Matrix.Rotation(math.radians(yaw - base), 3, 'Z'); P.setrot(s_ + 'Foot', R)
        if s_ == 'Right':
            ax = R @ X; P.rot('RightFoot', ax, 13); P.rot('RightToeBase', ax, -13)
    for s_, hd, pole, d1, pn, tw in (('Left', (.105, -.490, 1.285), (.24, -.22, .3), (-.12, -.62, .78), (-.70, .70, .0), -14), ('Right', (-.070, -.325, 1.265), (-.26, -.16, .3), (.16, -.60, .80), (.70, .70, .0), -20)):
        # 兩手都跟著下巴走：後手貼著下巴右側護臉，前手在下巴高度往前探
        if 1:
            P.up(); chin = P.b[PRE + 'Head'].matrix @ P.r[PRE + 'Head'].matrix_local.inverted() @ Vector((0, -.165, 1.575)); hd = chin + Vector(REAR if s_ == 'Right' else LEAD)
        hd = Vector(hd) + (Vector((.006 * f(1, .1), .010 * f(2, .3), .009 * f(2, .12))) if s_ == 'Left' else Vector((.004 * f(1, .3), .006 * f(2, .55), .007 * f(2, .2))))
        P.ik(s_ + 'Arm', s_ + 'ForeArm', s_ + 'Hand', hd, pole, None, tw if s_ == 'Left' else -tw)
        d1 = N(P.h(s_ + 'Hand') - P.h(s_ + 'ForeArm')) + Vector((0, 0, .04))   # 手腕打直：拳頭順著前臂
        W0 = P.rest(s_ + 'Hand'); I, M, K, Th = (P.rest(s_ + 'Hand' + q + '1') for q in ('Index', 'Middle', 'Pinky', 'Thumb'))
        d0 = N(M - W0); p0 = N((I - K).cross(d0)); p0 = p0 if p0.dot(P.rest(s_ + 'HandThumb3') - I) > 0 else -p0
        RH = frame(Vector(d1), Vector(pn)) @ frame(d0, p0).transposed(); P.setrot(s_ + 'Hand', RH)
        for q, c in (('Index', (78, 98, 58)), ('Middle', (82, 100, 60)), ('Ring', (85, 100, 60)), ('Pinky', (88, 98, 58))):
            fn = f'{s_}Hand{q}'; dd = N(P.rest(fn + '2') - P.rest(fn + '1')); ax = N(RH @ N(dd.cross(p0)))
            for i, a in enumerate(c): P.rot(fn + str(i + 1), ax, a)
        # 拇指壓在食指、中指前面
        th = f'{s_}HandThumb'; acr = N(RH @ (K - I)); pal = N(RH @ p0); dn = N(RH @ d0)
        for q, tgt in (('1', dn * .80 + pal * .55 + acr * .05), ('2', dn * .55 + pal * .35 + acr * .60), ('3', acr * .92 + dn * .10 - pal * .02)):
            tail = P.h(th + str(int(q) + 1)) if q != '3' else P.b[PRE + th + '3'].tail.copy()
            cur = N(tail - P.h(th + q)); tgt = N(tgt); P.rot(th + q, N(cur.cross(tgt)), math.degrees(cur.angle(tgt)))
    if CFG.get('stance') == 'southpaw': mirror(rig)
    P.up(); return P

def mirror(rig):
    """左架：把目前姿勢左右對調（只換姿勢，模型、褲子上的字不會反過來）。"""
    b, r = rig.pose.bones, rig.data.bones; bpy.context.view_layer.update(); M = Matrix.Diagonal((-1, 1, 1, 1))
    sw = lambda n: n.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')
    D = {p.name: p.matrix @ r[p.name].matrix_local.inverted() for p in b}; st = [p for p in b if not p.parent]
    while st:
        p = st.pop(0); m = M @ D[sw(p.name)] @ M @ r[p.name].matrix_local
        if p.parent: m.translation = (p.parent.matrix @ r[p.parent.name].matrix_local.inverted()) @ r[p.name].head_local
        p.matrix = m; bpy.context.view_layer.update(); st += list(p.children)

def stand(rig):
    P = Poser(rig)
    for p in P.b: p.matrix_basis.identity()
    P.up()
    for s_, x in (('Left', 1), ('Right', -1)): P.ik(s_ + 'Arm', s_ + 'ForeArm', s_ + 'Hand', (.33 * x, -.10, .93), (.6 * x, .6, 1.2), None, 0)
    P.up(); return P

if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=OUT + '/s2.blend'); b = bpy.data.objects['Body']; rig = bpy.data.objects['Rig']
    guard(rig)
    for m in b.modifiers:
        if m.type == 'ARMATURE': m.use_deform_preserve_volume = True
    m = b.modifiers.new('cs', 'CORRECTIVE_SMOOTH'); m.iterations = 12; m.factor = .5; m.use_only_smooth = False
    bpy.ops.wm.save_as_mainfile(filepath=OUT + '/s3.blend')
    b.data.materials.clear(); b.data.materials.append(mat('clay', (.42, .27, .2), .42)); fs = []
    for i, a in enumerate((0, 45, -60, 180)): fs.append(f'{OUT}/a{i}.png'); shot(fs[-1], a, (0, 0, .9), 4.0, 75, res=(640, 860), spp=8)
    sheet(fs, OUT + '/s3_body.jpg'); fs = []
    for i, (a, t) in enumerate(((0, (0, -.12, 1.58)), (30, (0, -.12, 1.58)), (-40, (0, -.4, 1.5)), (60, (.1, -.45, 1.5)))): fs.append(f'{OUT}/f{i}.png'); shot(fs[-1], a, t, 1.1 if i < 2 else .7, 85, res=(640, 760), spp=10)
    sheet(fs, OUT + '/s3_face.jpg')
