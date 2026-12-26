// 在試看頁裡執行：量皮膚有沒有變形（變細、凹陷、擠爛），每 step 格量一次。只回傳數字，門檻在 rules.cjs。
// 做法：每個皮膚點記住綁定姿勢時離骨頭多遠、在骨頭的哪一段、哪一面；動作中再量一次，相除就是「剩幾成」。
const BODYREF = new Map();
window.measureBody = (take, step = 3) => {
  const G = window.__g, F = G.F, D = G.MO.takes[take], V3 = F[0].B.Hips.position.constructor, M4 = F[0].B.Hips.matrixWorld.constructor;
  const draw = G.R.render; G.R.render = () => {};
  if (G.style) G.style(3); // 寫實頁：確定用標準身體
  const name = b => b.name.replace(/^mixamorig:?/, ''), SIDES = ['Left', 'Right'];
  const NB = 5, NS = 8; // 每段切 5 節、每節 8 個方向
  const SEG = SIDES.flatMap(s => [[s + 'Arm', s + 'ForeArm', .28, .88], [s + 'ForeArm', s + 'Hand', .15, .8], [s + 'UpLeg', s + 'Leg', .35, .9], [s + 'Leg', s + 'Foot', .12, .85]]);
  const skinOf = f => { if (f.nb) return f.nb; let m; f.o.traverse(x => { if (x.isSkinnedMesh && x.visible && x.name == 'Body') m = x; }); return m; };
  const prep = f => {
    const s = skinOf(f); if (BODYREF.has(s)) return BODYREF.get(s);
    const N = s.skeleton.bones.map(name);
    let extra = 0; N.forEach((x, i) => { if (!x) N[i] = SIDES[Math.floor(extra++ / 3)] + 'ArmHelper'; }); // 標準身體的肩胛、上臂輔助骨沒有名字，先左三根再右三根
    const P = s.geometry.attributes.position, si = s.geometry.attributes.skinIndex, sw = s.geometry.attributes.skinWeight, J = n => new V3().setFromMatrixPosition(s.skeleton.boneInverses[N.indexOf(n)].clone().invert());
    const weight = (i, re) => { let w = 0; for (let c = 0; c < 4; c++) if (re.test(N[si.getComponent(i, c)] || '')) w += sw.getComponent(i, c); return w; };
    const R = { s, N, segs: [], caps: [], tris: {} }, q = new V3();
    const frame = (A, B, ref) => { const d = B.clone().sub(A).normalize(), u = ref.clone().addScaledVector(d, -ref.dot(d)).normalize(); return [d, u, d.clone().cross(u)]; };
    for (const [a, b, lo, hi] of SEG) {
      const A = J(a), B = J(b), L = A.distanceTo(B), [d, u, v] = frame(A, B, new V3(0, 0, 1)), pts = [], S = a.match(/Left|Right/)[0], part = a.slice(S.length), re = RegExp('^' + S + (part == 'ForeArm' ? '(ForeArm|Hand)' : part == 'Arm' ? 'Arm' : part));
      for (let i = 0; i < P.count; i++) { q.fromBufferAttribute(P, i).sub(A); const t = q.dot(d) / L; if (t < lo || t > hi || weight(i, re) < .5) continue; q.addScaledVector(d, -q.dot(d)); pts.push([i, Math.min(NB - 1, Math.floor((t - lo) / (hi - lo) * NB)), Math.floor((Math.atan2(q.dot(v), q.dot(u)) / Math.PI / 2 + 1) * NS) % NS, q.length()]); }
      R.segs.push({ a, b, pts, ref: a });
    }
    /* 肩頭：離肩關節 4～11 公分、在外側的皮膚。凹掉或塌掉時離關節變近 */
    for (const S of SIDES) { const A = J(S + 'Arm'), out = J(S + 'Arm').sub(J((S == 'Left' ? 'Right' : 'Left') + 'Arm')).normalize(), pts = []; const up = new V3(0, 1, 0), fw = out.clone().cross(up);
      for (let i = 0; i < P.count; i++) { q.fromBufferAttribute(P, i).sub(A); const r = q.length(); if (r < .035 || r > .12 || weight(i, RegExp('^' + S + '(Arm|Shoulder|Scap|Clav)')) < .6) continue; if (q.dot(out) < -.02) continue; pts.push([i, Math.floor((Math.atan2(q.dot(fw), q.dot(up)) / Math.PI / 2 + 1) * NS) % NS, r]); }
      R.caps.push({ S, pts }); }
    /* 三角形面積：擠爛（縮到不到三成）、扯開（超過兩倍半） */
    const I = s.geometry.index.array, zone = i => { for (const S of SIDES) { const k = S == 'Left' ? '左' : '右'; q.fromBufferAttribute(P, i); const sh = J(S + 'Arm'), el = J(S + 'ForeArm'), hp = J(S + 'UpLeg'), kn = J(S + 'Leg'), sp = J('Spine2'); if (q.distanceTo(sh) < .15) return k + '肩'; if (q.distanceTo(el) < .07) return k + '手肘'; if (q.distanceTo(hp) < .15) return k + '髖'; if (q.distanceTo(kn) < .08) return k + '膝'; } return ''; };
    const Z = Array.from({ length: P.count }, (_, i) => zone(i)), a = new V3(), b = new V3(), c = new V3(), ar = (x, y, z) => { a.fromBufferAttribute(P, x); b.fromBufferAttribute(P, y).sub(a); c.fromBufferAttribute(P, z).sub(a); return b.cross(c).length() / 2; };
    for (let t = 0; t < I.length; t += 3) { const z = Z[I[t]]; if (!z || Z[I[t + 1]] != z || Z[I[t + 2]] != z) continue; const w = ar(I[t], I[t + 1], I[t + 2]); if (w > 1e-9) (R.tris[z] ||= []).push(I[t], I[t + 1], I[t + 2], w); }
    /* 離地高度：手掌、上背、臀 */
    R.low = { Left: [], Right: [], back: [], hip: [] }; for (let i = 0; i < P.count; i++) { for (const S of SIDES) if (weight(i, RegExp('^' + S + 'Hand')) > .6) R.low[S].push(i); if (weight(i, /^(Spine2|LeftShoulder|RightShoulder)$/) > .6) R.low.back.push(i); else if (weight(i, /^Hips$/) > .6) R.low.hip.push(i); }
    R.all = Array.from({ length: Math.ceil(P.count / 3) }, (_, i) => i * 3); // 抽三分之一，量對方的手離皮膚多遠
    R.need = [...new Set([...R.all, ...Object.values(R.low).flat(), ...R.segs.flatMap(x => x.pts.map(p => p[0])), ...R.caps.flatMap(x => x.pts.map(p => p[0])), ...Object.values(R.tris).flatMap(T => T.filter((_, i) => i % 4 < 3))])];
    BODYREF.set(s, R); return R;
  };
  const out = [];
  for (let n = 0; n < D.n; n += step) {
    G.set(take, n / 60, 0);
    const row = { t: n / 60, people: F.map(f => {
      const R = prep(f), s = R.s, wp = s.geometry.attributes.wp, X = R.buf ||= new Float32Array(s.geometry.attributes.position.count * 3), q = new V3(), iv = s.matrixWorld.clone().invert();
      for (const i of R.need) { s.getVertexPosition(i, q); if (wp) { q.x += wp.getX(i); q.y += wp.getY(i); q.z += wp.getZ(i); } X[i * 3] = q.x; X[i * 3 + 1] = q.y; X[i * 3 + 2] = q.z; }
      const J = b => new V3().setFromMatrixPosition(s.skeleton.bones[R.N.indexOf(b)].matrixWorld).applyMatrix4(iv), at = i => q.set(X[i * 3], X[i * 3 + 1], X[i * 3 + 2]), res = { seg: {}, cap: {}, tri: {}, low: {} };
      { const e = s.matrixWorld.elements; for (const k in R.low) { let m = 9; for (const i of R.low[k]) { const y = e[1] * X[i * 3] + e[5] * X[i * 3 + 1] + e[9] * X[i * 3 + 2] + e[13]; if (y < m) m = y; } res.low[k] = +(m * 100).toFixed(1); } }
      for (const g of R.segs) { const A = J(g.a), d = J(g.b).sub(A).normalize(), sum = Array.from({ length: NB }, () => [0, 0]), sec = Array.from({ length: NB * NS }, () => [0, 0]);
        for (const [i, k, z, r] of g.pts) { at(i).sub(A); q.addScaledVector(d, -q.dot(d)); const x = q.length(); sum[k][0] += x; sum[k][1] += r; sec[k * NS + z][0] += x; sec[k * NS + z][1] += r; }
        const m = sum.filter(x => x[1] > .1).map(x => x[0] / x[1]), e = sec.filter(x => x[1] > .02).map(x => x[0] / x[1]); res.seg[g.a] = [Math.min(...m), Math.max(...m), Math.min(...e)].map(x => +x.toFixed(3)); }
      for (const c of R.caps) { const A = J(c.S + 'Arm'), sec = Array.from({ length: NS }, () => [0, 0]); for (const [i, z, r] of c.pts) { const x = at(i).distanceTo(A); sec[z][0] += x; sec[z][1] += r; } const e = sec.filter(x => x[1] > .3).map(x => x[0] / x[1]); res.cap[c.S] = +Math.min(...e).toFixed(3); }
      for (const z in R.tris) { const T = R.tris[z]; let small = 0, big = 0, all = 0; for (let t = 0; t < T.length; t += 4) { const a = T[t] * 3, b = T[t + 1] * 3, c = T[t + 2] * 3, ux = X[b] - X[a], uy = X[b + 1] - X[a + 1], uz = X[b + 2] - X[a + 2], vx = X[c] - X[a], vy = X[c + 1] - X[a + 1], vz = X[c + 2] - X[a + 2], k = Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) / 2 / T[t + 3]; all += T[t + 3]; if (k < .3) small += T[t + 3]; if (k > 2.5) big += T[t + 3]; } res.tri[z] = [small / all, big / all].map(x => +x.toFixed(3)); }
      return res; }) };
    /* 手掌離對方皮膚最近幾公分（身體和頭；短褲不算） */
    const W = F.map(f => { const R = prep(f), e = R.s.matrixWorld.elements, X = R.buf; return (list, k = 1) => { const o = []; for (let j = 0; j < list.length; j += k) { const i = list[j] * 3, x = X[i], y = X[i + 1], z = X[i + 2]; o.push(e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]); } return o; }; });
    if (F.length > 1) F.forEach((f, i) => { const B = W[1 - i](prep(F[1 - i]).all), O = F[1 - i], v = new V3();
      if (O.headMesh === undefined) { O.headMesh = null; O.o.traverse(x => { if (x.isSkinnedMesh && x.visible && /^Head$/.test(x.name)) O.headMesh = x; }); }
      if (O.headMesh) { const c = O.headMesh.geometry.attributes.position.count, k = Math.max(1, c / 500), w = O.headMesh.geometry.attributes.wp; for (let j = 0; j < c; j += k) { const a = Math.floor(j); O.headMesh.getVertexPosition(a, v); if (w) { v.x += w.getX(a); v.y += w.getY(a); v.z += w.getZ(a); } v.applyMatrix4(O.headMesh.matrixWorld); B.push(v.x, v.y, v.z); } }
      row.people[i].gap = {};
      for (const S of SIDES) { const H = W[i](prep(f).low[S], 6); let m = 9, w = [0, 0, 0]; for (let a = 0; a < H.length; a += 3) for (let b = 0; b < B.length; b += 3) { const x = H[a] - B[b], y = H[a + 1] - B[b + 1], z = H[a + 2] - B[b + 2], d = x * x + y * y + z * z; if (d < m) { m = d; w = [-x, -y, -z]; } }
      const h = f.B[S + 'Hand'].matrixWorld.elements, u = [0, 4, 8].map(c => { const l = Math.hypot(h[c], h[c + 1], h[c + 2]); return (h[c] * w[0] + h[c + 1] * w[1] + h[c + 2] * w[2]) / l; }); row.people[i].gap[S] = [+(Math.sqrt(m) * 100).toFixed(1), ...u.map(x => +x.toFixed(4))]; } // 後三個：從手到皮膚的方向（手骨座標），touchfix.py 用
    });
    out.push(row);
  }
  G.R.render = draw; return out;
};
