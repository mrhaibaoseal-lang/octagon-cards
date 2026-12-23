"""從零雕的頭：不用任何人體模型，全部由數學曲面（SDF）平滑融合而成，再用 marching cubes 取出網格。
只有五官位置沿用同一個角色的設計尺寸，這樣辮子、鬍子、貼圖可以共用，兩顆頭才好比。"""
from boot import *
from s2_sculpt import ss, facial, rod, smooth
VX = float(os.environ.get('VX', .0011))
LO, HI = np.array([-.004, -.205, 1.50]), np.array([.108, .072, 1.856])
class Field:
    def __init__(s):
        s.n = np.ceil((HI - LO) / VX).astype(int) + 1; s.ax = [LO[i] + VX * np.arange(s.n[i]) for i in range(3)]; s.d = np.full(s.n, .5, np.float32)
    def box(s, lo, hi):
        a = [max(0, int((lo[i] - LO[i]) / VX)) for i in range(3)]; b = [min(s.n[i], int((hi[i] - LO[i]) / VX) + 2) for i in range(3)]; sl = tuple(slice(i, j) for i, j in zip(a, b))
        return sl, [s.ax[i][sl[i]].reshape([-1 if k == i else 1 for k in range(3)]) for i in range(3)]
    def add(s, f, lo, hi, k, op='u'):
        """k 是融合半徑；op：u 聯集、s 挖掉"""
        m = 2 * k + .012; sl, X = s.box(np.array(lo) - m, np.array(hi) + m); e = f(*X).astype(np.float32); a = s.d[sl]
        if op == 's': a, e = -a, e
        h = np.maximum(k - np.abs(a - e), 0) / k; r = np.minimum(a, e) - h * h * h * k / 6; s.d[sl] = r if op == 'u' else -r
    def ell(s, c, r, k, op='u', rot=(0, 0, 0)):
        c, r = np.array(c, float), np.array(r, float); from mathutils import Euler
        M = np.array(Euler([math.radians(q) for q in rot]).to_matrix()).T; R = r.max()
        def f(x, y, z):
            x, y, z = x - c[0], y - c[1], z - c[2]; q = [(M[i, 0] * x + M[i, 1] * y + M[i, 2] * z) for i in range(3)]
            a = np.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3))); b = np.sqrt(sum((q[i] / r[i] ** 2) ** 2 for i in range(3))); return a * (a - 1) / np.maximum(b, 1e-6)
        s.add(f, c - R, c + R, k, op)
    def tube(s, P, k, op='u', n=14, sq=(1, 1, 1)):
        """P：[(x,y,z,半徑)]，用平滑曲線串起來的漸變膠囊。"""
        from s2_sculpt import spline
        Q = spline(P, n) if len(P) > 2 else np.array(P, float); r = Q[:, 3].max(); q3 = np.array(sq, float)
        def f(x, y, z):
            o = None
            for a, b in zip(Q[:-1], Q[1:]):
                e = (b - a)[:3] / q3; L = (e * e).sum() + 1e-12; p = [(v - a[i]) / q3[i] for i, v in enumerate((x, y, z))]; t = np.clip((p[0] * e[0] + p[1] * e[1] + p[2] * e[2]) / L, 0, 1)
                d = np.sqrt(sum((p[i] - t * e[i]) ** 2 for i in range(3))) - (a[3] + t * (b[3] - a[3])); o = d if o is None else np.minimum(o, d)
            return o * q3.min()
        s.add(f, Q[:, :3].min(0) - r * q3.max(), Q[:, :3].max(0) + r * q3.max(), k, op)
EYE = np.array([.03186, -.13794, 1.71566]); ER = .01735
def build():
    F = Field(); E, T = F.ell, F.tube
    # 大形：腦殼、額頭、臉、頸
    E((0, -.046, 1.757), (.0770, .1010, .0835), .02); E((0, -.092, 1.765), (.0660, .0705, .0620), .035); E((0, -.084, 1.692), (.0690, .0735, .0760), .035); E((0, -.089, 1.636), (.0600, .0670, .0440), .035)
    T([(0, -.018, 1.48, .060), (0, -.020, 1.56, .0575), (0, -.022, 1.66, .056)], .025, sq=(1.06, 1, 1)); E((0, -.004, 1.52), (.075, .055, .05), .03); E((0, -.075, 1.606), (.045, .060, .018), .025)
    # 下顎、下巴、咬肌、顴骨、太陽穴
    T([(.0600, -.056, 1.668, .009), (.0565, -.062, 1.634, .0110), (.0490, -.084, 1.6125, .0105), (.0310, -.124, 1.6030, .0105), (.0120, -.1440, 1.6010, .0120), (0, -.1470, 1.6010, .0130)], .026)
    E((0, -.1510, 1.6050), (.0190, .0125, .0120), .016); E((.0085, -.1545, 1.6045), (.0100, .0075, .0090), .010); E((.0560, -.074, 1.642), (.0130, .021, .028), .022)
    E((.0440, -.1180, 1.6920), (.0215, .0235, .0140), .028, rot=(0, 0, 35)); T([(.050, -.108, 1.696, .008), (.0645, -.080, 1.700, .0060), (.0700, -.055, 1.701, .005)], .026)
    E((.0920, -.108, 1.752), (.0190, .030, .024), .024, 's'); E((.0700, -.044, 1.690), (.0130, .0220, .0300), .016)
    # 眉骨、眼窩
    T([(0, -.1545, 1.7360, .0075), (.014, -.1560, 1.7350, .0080), (.034, -.1515, 1.7385, .0080), (.052, -.1330, 1.7370, .0075), (.062, -.1130, 1.730, .006)], .020)
    E((.0315, -.1700, 1.7140), (.0200, .0150, .0120), .014, 's'); E((.0150, -.1660, 1.7160), (.0060, .0085, .0100), .012, 's')
    # 口鼻部
    E((0, -.1310, 1.6410), (.0400, .0390, .0270), .024); E((.0330, -.1280, 1.6680), (.0220, .0225, .0230), .024); E((.0200, -.1470, 1.6640), (.0120, .0120, .0150), .016)
    # 鼻
    T([(0, -.1560, 1.7260, .0070), (-.0004, -.1635, 1.7130, .0068), (-.0010, -.1730, 1.6970, .0078), (0, -.1800, 1.6800, .0088), (0, -.1815, 1.6725, .0102)], .015)
    E((0, -.1700, 1.6850), (.0150, .0110, .0180), .014); E((.0045, -.1850, 1.6720), (.0062, .0068, .0066), .006); E((.0128, -.1675, 1.6690), (.0068, .0115, .0080), .0100, rot=(0, 0, 18)); T([(0, -.178, 1.6655, .0042), (0, -.169, 1.6600, .0036)], .004)
    E((.0074, -.1735, 1.6610), (.0036, .0066, .0050), .0025, 's', rot=(0, 0, 18))
    # 嘴
    T([(0, -.1692, 1.6420, .0046), (.0055, -.1700, 1.6431, .0048), (.0150, -.1668, 1.6410, .0040), (.0255, -.1590, 1.6372, .0018)], .0070); T([(0, -.1675, 1.6312, .0062), (.0080, -.1678, 1.6312, .0064), (.0170, -.1635, 1.6330, .0046), (.0250, -.1585, 1.6356, .0018)], .0075)
    T([(0, -.1770, 1.6374, .0010), (.0090, -.1755, 1.6378, .0010), (.0190, -.1690, 1.6370, .0010), (.0270, -.1605, 1.6358, .0009)], .0022, 's', sq=(1, 3.2, 1)); E((.0290, -.1610, 1.6350), (.0030, .0030, .0030), .006, 's')
    T([(0, -.1735, 1.6560, .0010), (0, -.1770, 1.6495, .0018)], .004, 's'); T([(0, -.166, 1.6195, .0036), (.014, -.1610, 1.6200, .003)], .008, 's')
    # 眼皮：包著眼球的殼，再切出杏仁形的眼裂
    F.ell(EYE, (ER + .0016,) * 3, .0050); T([(.0170, -.1500, 1.7120, .0030), (.0140, -.1530, 1.7115, .0026)], .004)
    T([(.0175, -.1535, 1.7185, .0016), (.0250, -.1580, 1.7222, .0021), (.0340, -.1583, 1.7230, .0022), (.0430, -.1535, 1.7205, .0020), (.0500, -.1450, 1.7155, .0016)], .0035)
    def slit(x, y, z):
        u = x - (.0315); cu = 1.7128 + u * .10; up = z - (cu + .0062 * np.sqrt(np.clip(1 - (np.abs(u + .0025) / .0165) ** 2, 0, 1)) - .0004); dn = (cu - .0047 * np.sqrt(np.clip(1 - (np.abs(u - .002) / .0165) ** 2, 0, 1)) + .0004) - z
        w = np.abs(u) - .0152; return np.maximum(np.maximum(np.maximum(up, dn), w), y + .135)
    F.add(slit, (.014, -.175, 1.705), (.050, -.135, 1.722), .0012, 's'); F.ell(EYE, (ER,) * 3, .0008, 's')
    # 耳
    E((.0815, -.0470, 1.6930), (.0050, .0170, .0270), .006, rot=(0, -12, -24)); T([(.0790, -.0600, 1.6990, .0026), (.0825, -.0615, 1.7120, .0030), (.0880, -.0520, 1.7235, .0034), (.0925, -.0380, 1.7190, .0034), (.0935, -.0320, 1.7050, .0032), (.0900, -.0360, 1.6860, .0030), (.0840, -.0480, 1.6700, .0030)], .0030)
    E((.0880, -.0530, 1.6920), (.0065, .0085, .0120), .003, 's', rot=(0, 0, -20)); T([(.0885, -.0480, 1.7160, .0024), (.0885, -.0410, 1.7040, .0030), (.0870, -.0410, 1.6900, .0030), (.0845, -.0490, 1.6790, .0028)], .003); E((.0815, -.0620, 1.6920), (.0035, .0035, .0055), .003); E((.0810, -.0540, 1.6660), (.0040, .0070, .0075), .005)
    T([(.0905, -.0455, 1.7140, .0018), (.0915, -.0375, 1.7030, .0018), (.0890, -.0385, 1.6880, .0016)], .002, 's')
    return F
def mesh(F):
    from skimage.measure import marching_cubes
    d = F.d; i0 = int(round((0 - LO[0]) / VX)); half = d[i0:]; full = np.concatenate([half[:0:-1], half], 0); full[:, :, 0] = np.maximum(full[:, :, 0], 1e-4) * 1
    V, f, _, _ = marching_cubes(full, 0, spacing=(VX,) * 3); V[:, 0] -= (half.shape[0] - 1) * VX; V[:, 1] += LO[1]; V[:, 2] += LO[2]; return V, f[:, ::-1]
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); V, f = mesh(build()); me = bpy.data.meshes.new('Head0'); me.from_pydata(V.tolist(), [], f.tolist()); me.update(); me.validate()
    o = bpy.data.objects.new('Head0', me); bpy.context.scene.collection.objects.link(o)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[x for x in bm.faces if x.calc_center_median().z < 1.503], context='FACES'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    c = getco(me); E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); dg = np.bincount(E.ravel(), minlength=len(c)).astype(float)
    c = smooth(c, E, dg, 8); setco(me, c); n = getno(me); 
    if (n[c[:, 2] > 1.84][:, 2].mean()) < 0: me.flip_normals(); n = -n
    D = smooth(facial(c, n)[:, None], E, dg, 6)[:, 0] * .65; X = c.copy(); X[:, 0] = np.abs(X[:, 0])
    D += rod(X, [(.012, -.080, 1.500), (.030, -.078, 1.54), (.052, -.055, 1.60), (.066, -.022, 1.655)], .0125, .0070, .18, n=500) + rod(X, [(0, -.078, 1.55), (0, -.082, 1.572)], .009, .005, 0); setco(me, c + n * D[:, None]); print('verts', len(c))
    for x in (1, -1): bpy.ops.mesh.primitive_uv_sphere_add(radius=ER * .985, location=EYE * [x, 1, 1], segments=32, ring_count=16)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + '/h1.blend')
    me.materials.append(mat('clay', (.42, .30, .24), .5)); fs = []
    for i, a in enumerate((0, 38, 90)): fs.append(f'{OUT}/h{i}.png'); shot(fs[-1], a, (0, -.06, 1.70), 1.05, 85, res=(700, 800), spp=12)
    sheet(fs, OUT + '/h1.jpg')
