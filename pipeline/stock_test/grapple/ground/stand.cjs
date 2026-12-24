// 兩人分開站著時：抬頭看對手的臉、聳肩、脖子收短（作法取自 strike/solve.js 的 look、shrug）。在 calm1 之後跑：node stand.cjs 段名（SITE=試看頁資料夾 時直接改那裡的 takes.json）；只改 Neck、Head、肩和上臂，手肘以下不動
const fs = require('fs'), k = process.argv[2]; process.env.DEVJS = '';
require('./devr.cjs')(async g => {
  const r = await g.evaluate(k => {
    const G = __g, F = G.F, t = G.MO.takes[k], N = t.n, U = G.MO.bones, m = U.length * 4, V = (x = 0, y = 0, z = 0) => new (G.at(F[0], 'Hips').constructor)(x, y, z), QC = F[0].B.Hips.quaternion.constructor, Q = () => new QC();
    const cl = (x, a = -1, b = 1) => Math.min(b, Math.max(a, x)), SY = F[0].B.Hips.parent.matrixWorld.elements[5];
    t.f.forEach(x => delete x.st); const on = [];
    for (let n = 0; n < N; n++) { G.set(k, n / 60, 0); const h = F.map(f => G.at(f, 'Hips')), up = F.map((f, i) => G.at(f, 'Neck').sub(h[i]).normalize().y); on.push(h.every((p, i) => p.y > .6 && up[i] > Math.cos(50 / 57.3)) && h[0].distanceTo(h[1]) > .5 && G.at(F[0], 'Head').distanceTo(G.at(F[1], 'Head')) > .45 ? 1 : 0); }
    if (!on.some(x => x)) return null;
    const wide = on.map((_, n) => Math.max(...on.slice(Math.max(0, n - 9), n + 10))), W = wide.map((_, n) => { let S = 0, Z = 0; for (let j = -12; j <= 12; j++) { const e = Math.exp(-j * j / 32); S += e * wide[cl(n + j, 0, N - 1)]; Z += e; } return +(S / Z).toFixed(4); });
    t.f.forEach(x => x.st = W); const log = [];
    for (let n = 0; n < N; n++) {
      const w = W[n]; if (w < .002) continue; G.set(k, n / 60, 0);
      F.forEach(f => { const P = b => f.pos(f.B[b]), up = P('Neck').sub(P('Spine2')).normalize();
        for (const s of ['Left', 'Right']) { const a = P(s + 'Shoulder'), b = P(s + 'Arm'), h = P('Head').sub(b).dot(up) * SY, c = b.clone().sub(a), L = c.length(), rise = cl(h - .088, 0, .06) * w; if (rise < 1e-4) continue;
          const ax = c.clone().normalize().cross(up); if (ax.length() < .2) continue; const q0 = f.rq(f.B[s + 'Arm']).clone(); f.setq(f.B[s + 'Shoulder'], Q().setFromAxisAngle(ax.normalize(), Math.asin(cl(rise / SY / L, 0, .45))).multiply(f.rq(f.B[s + 'Shoulder']))); f.setq(f.B[s + 'Arm'], q0); } });
      const eye = F.map(f => f.pos(f.B.Head));
      F.forEach((f, i) => { const d = eye[1 - i].clone().sub(eye[i]).normalize(), c = V(0, 0, 1).applyQuaternion(f.rq(f.B.Head)), py = Math.asin(cl(d.y)) - .13, want = V(d.x, 0, d.z).normalize().multiplyScalar(Math.cos(py)).setY(Math.sin(py)), q = Q().setFromUnitVectors(c, want), ang = 2 * Math.acos(cl(Math.abs(q.w), 0, 1)), e = .9 * w * Math.min(1, .95 / Math.max(ang, 1e-4));
        for (const [b, z] of [['Neck', .12], ['Head', .88]]) { const q0 = f.rq(f.B[b]).clone(); f.setq(f.B[b], Q().slerp(q, e * z).multiply(q0)); }
        for (const b of ['LeftShoulder', 'LeftArm', 'RightShoulder', 'RightArm', 'Neck', 'Head']) { const o = n * m + U.indexOf('mixamorig' + b) * 4, a = f.B[b].quaternion.toArray(), A = t.f[i].q; let s = 0; for (let c = 0; c < 4; c++) s += a[c] * A[o + c]; const l = Math.hypot(...A.slice(o, o + 4)); for (let c = 0; c < 4; c++) A[o + c] = +(a[c] * (s < 0 ? -l : l)).toFixed(1); } });
    }
    return JSON.stringify([G.MO.takes[k], W.filter(x => x > .5).length]);
  }, k);
  if (!r) return console.log(k, '沒有分開站著的時候，不用改');
  const [t, c] = JSON.parse(r), o = process.env.SITE ? process.env.SITE + '/takes.json' : `t_${k}.json`, d = JSON.parse(fs.readFileSync(o)); d.takes[k] = t; fs.writeFileSync(o, JSON.stringify(d)); console.log(k, '改了', c, '格');
}, k);
