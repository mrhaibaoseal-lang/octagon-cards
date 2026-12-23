"""把籠邊需要的功能加進 grap.js / fix_dev.js（只在 D.wall 有值時作用）"""
g=open('grap.js').read(); f=open('fix_dev.js').read()
def r(s,a,b):
    assert s.count(a)==1,(a[:60],s.count(a)); return s.replace(a,b)
g=r(g,"const show = T => { poseAll(T); const x","""/* 籠邊：籠面固定在 x＝D.wall，鐵網被身體壓凹、撞擊後晃動 */
let FN = null; const wallUp = () => { const G = SB.userData.cage, p = G.children.find(x => x.geometry && x.geometry.type == 'PlaneGeometry' && x.position.x > 4 && Math.abs(x.position.z) < .1), q = p.geometry.parameters; p.geometry = new THREE.PlaneGeometry(q.width, q.height, 72, 36); FN = { p, x: p.position.x, s: Math.sign(Math.sin(p.rotation.y)), b: p.geometry.attributes.position.array.slice() }; };
const BP = [['Hips', .15], ['Spine', .14], ['Spine1', .145], ['Spine2', .15], ['Neck', .10], ['LeftArm', .085], ['RightArm', .085], ['Head', .12], ['LeftUpLeg', .13], ['RightUpLeg', .13], ['LeftForeArm', .055], ['RightForeArm', .055], ['LeftLeg', .06], ['RightLeg', .06], ['LeftFoot', .055], ['RightFoot', .055], ['LeftHand', .07], ['RightHand', .07]];
const wallShow = T => { if (!FN) wallUp(); const G = SB.userData.cage, W = D.wall; G.rotation.y = 0; G.position.set(W - FN.x, 0, 0); G.updateMatrixWorld(true); const S = []; for (const f of F) for (const [n, r] of BP) { const p = at(f, n), o = p.x + r - W; if (o > 0) S.push([p.y, p.z, Math.min(.19, o), 1 / (2 * (r * 1.25) ** 2)]); }
  let rp = 0; for (const [h, p] of D.rattle || []) { const u = T - h; if (u > 0 && u < 1.2) rp += p * Math.exp(-u * 5) * Math.sin(u * 38); }
  const a = FN.p.geometry.attributes.position, A = a.array, B = FN.b, H = FN.p.position.y; for (let i = 0; i < A.length; i += 3) { const y = B[i + 1] + H, z = -FN.s * B[i]; let d = 0; for (const [sy, sz, o, k] of S) { const e = o * Math.exp(-((y - sy) ** 2 + (z - sz) ** 2) * k); if (e > d) d = e; } const ed = Math.min(1, Math.max(0, Math.min(y - .15, 1.68 - y) / .25)) * Math.min(1, (1.76 - Math.abs(z)) / .4); A[i + 2] = FN.s * (d + ed * rp * .035 * Math.cos(z * 3 + y * 2)); } a.needsUpdate = true; };
const show = T => { poseAll(T); if (D.wall) { wallShow(T); feetSh(); return; } const x""")
g=r(g,"  for (const y of SB.userData.side) { const p","  feetSh(); };\nconst feetSh = () => { for (const y of SB.userData.side) { const p")
g=r(g,"y.visible = p.z < 1.6; }","y.visible = p.z < 1.6 && !(D.wall && p.x < -1.5 && p.z > -1.6); }")
g=r(g,"cam.position.set(x1 + Math.sin(orb) * d, y + d * .075, Math.cos(orb) * d)","const o = cl(orb + (D.orb || 0), -1.25, 1.1); cam.position.set(x1 + Math.sin(o) * d, y + d * .075, Math.cos(o) * d)")
f=r(f,"  ground();\n  // 踩地的腳鎖在墊子上","  const wall = () => { if (!D.wall) return; const M = [0, 1].map(() => new Float32Array(N_)), KN = new Float32Array(N_); for (let n = 0; n < N_; n++) { poseAll(n / 60); KN[n] = Math.max(...F.flatMap(f => SDS.map(s => at(f, s + 'Leg').x + .075))); F.forEach((f, i) => { M[i][n] = Math.max(...CAP.slice(0, 3).flatMap(([a, b, r]) => [pt(f, a).x + r * 1.06, pt(f, b).x + r * 1.06])); }); } const s = new Float32Array(N_), K = []; for (const [a, b, i] of D.pin) for (let n = a; n <= b; n++) K[n] = D.wall + .01 - M[i][n]; let p = -1; for (let n = 0; n < N_; n++) if (K[n] !== undefined) { for (let m = p + 1; m < n; m++) K[m] = p < 0 ? K[n] : K[p] + (K[n] - K[p]) * (m - p) / (n - p); p = n; } for (let n = p + 1; n < N_; n++) K[n] = K[p]; for (let n = 0; n < N_; n++) s[n] = Math.min(K[n], D.wall + .025 - Math.max(M[0][n], M[1][n]), D.wall - .02 - KN[n]); const g = gs(s, 1, 3); for (let n = 0; n < N_; n++) for (const i of [0, 1]) A.hip[i][n * 3] += g[n]; };\n  wall(); ground(); wall();\n  // 踩地的腳鎖在墊子上")
f=r(f,"const { gm, n, marks, th, c, hit, snd, name, zoom } = D;","const { gm, n, marks, th, c, hit, snd, name, zoom, wall, pin } = D;")
f=r(f,"snd, name, zoom, f };","snd, name, zoom, wall, pin, f };")
i=f.index("const poseAll = T"); 
f=f[:i]+open('cfx.js').read()+f[i:]
f=r(f,"if (FX[TK]) FX[TK](T); F.forEach(f => f.fin()); };","if (FX[TK]) FX[TK](T); if (D.wall) { clearArms(); F.forEach(inCage); } F.forEach(f => f.fin()); };")
f=r(f,"const solve = k => { TK = k;","const solve = k => { if (!SHP) shape(); TK = k;")
f=r(f,'window.__dev = { stat,','window.__dev = { trunk, onTrunk, deep, stat,'); open('cgrap.js','w').write(g); open('cfix_dev.js','w').write(f)
