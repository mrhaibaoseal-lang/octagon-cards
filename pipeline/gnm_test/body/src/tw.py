from boot import *
from s3_pose import guard, PRE
def meas(rig):
    b, r = rig.pose.bones, rig.data.bones; o = {}
    for S in ('Left', 'Right'):
        F, H = b[PRE + S + 'ForeArm'], b[PRE + S + 'Hand']; A = b[PRE + S + 'Arm']
        rf = F.matrix.to_3x3() @ r[F.name].matrix_local.to_3x3().inverted(); rh = H.matrix.to_3x3() @ r[H.name].matrix_local.to_3x3().inverted(); ra = A.matrix.to_3x3() @ r[A.name].matrix_local.to_3x3().inverted()
        q = (rh @ rf.inverted()).to_quaternion(); ax = (H.head - F.head).normalized(); tw = math.degrees(2 * math.atan2(Vector((q.x, q.y, q.z)).dot(ax), q.w)); tw = (tw + 180) % 360 - 180
        a0 = (rf @ (r[H.name].head_local - r[F.name].head_local).normalized()); m = r[PRE + S + 'HandMiddle1'].head_local - r[H.name].head_local; hd = (rh @ m).normalized()
        o[S] = (round(tw, 1), round(math.degrees(a0.angle(hd)), 1))
    return o
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=OUT + '/s4.blend'); rig = bpy.data.objects['Rig']; guard(rig); print('手腕扭轉、折角', meas(rig))
