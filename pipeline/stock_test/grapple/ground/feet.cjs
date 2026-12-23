// 腳不滑：踩實的那幾格把腳釘在原地，換位置時抬高跨過去，不貼著地拖。只改大腿、小腿、腳，骨盆和上身不動。
// node feet.cjs <試看頁資料夾> 段名…　直接改資料夾裡的 takes.json；骨盆低於 0.3 公尺（躺著）不管，HIP=0.1 可調
const fs = require('fs'), [dir, ...K] = process.argv.slice(2); process.env.SITE = dir;
require('./devr.cjs')(async g => {
  const r = JSON.parse(await g.evaluate(([K, HIP]) => { const G = __g, F = G.F, U = G.MO.bones, m = U.length * 4, V = F[0].B.Hips.position.constructor, Q = F[0].B.Hips.quaternion.constructor, log = []; G.R.render = () => {};
    // 鏡頭跟著人走，動的是擂台，所以腳有沒有滑要用擂台座標看
    const C0 = G.SB.userData.cage, ring = () => { G.SB.updateMatrixWorld(true); return C0.matrixWorld.clone(); }, onMat = (p, M) => { const q = p.clone().applyMatrix4(M.clone().invert()); return new V(q.x, p.y, q.z); }, turnOut = (x, z, M) => { const e = M.elements; return [e[0] * x + e[8] * z, e[2] * x + e[10] * z]; };
    const cl = (x, a, b) => Math.min(b, Math.max(a, x)), sm = (a, s) => a.map((_, n) => { let S = 0, Z = 0; for (let j = -Math.ceil(3 * s); j <= 3 * s; j++) { const w = Math.exp(-j * j / 2 / s / s); S += w * a[cl(n + j, 0, a.length - 1)]; Z += w; } return S / Z; }), ease = x => x * x * (3 - 2 * x);
    for (const k of K) { const t = G.MO.takes[k], N = t.n; F.forEach((f, i) => ['Left', 'Right'].forEach(s => {
      const A = [], T = [], H = [], L = [], R = []; for (let n = 0; n < N; n++) { G.set(k, n / 60, 0); R.push(ring()); A.push(G.at(f, s + 'Foot').clone()); T.push(onMat(G.at(f, s + 'ToeBase'), R[n])); H.push(G.at(f, 'Hips').clone()); L.push(G.at(f, s + 'UpLeg').clone()); }
      const legL = Math.max(...A.map((_, n) => 0)) || (() => { G.set(k, 0, 0); return G.at(f, s + 'UpLeg').distanceTo(G.at(f, s + 'Leg')) + G.at(f, s + 'Leg').distanceTo(G.at(f, s + 'Foot')); })();
      const up = H.map(h => h.y > HIP), tx = sm(T.map(p => p.x), 1.5), tz = sm(T.map(p => p.z), 1.5), v = T.map((_, n) => { const a = cl(n - 1, 0, N - 1), b = cl(n + 1, 0, N - 1); return Math.hypot(tx[b] - tx[a], tz[b] - tz[a]) / (b - a) * 100; }), low = T.map(p => p.y < .055);
      // 踩實：腳尖低、每格移動不到 1 公分，連續 5 格以上；很近的兩段（位置差 5 公分內）併成一段
      let P = []; for (let n = 0, a = -1; n <= N; n++) { const ok = n < N && low[n] && up[n] && v[n] < 1.0; if (ok && a < 0) a = n; if (!ok && a >= 0) { if (n - a >= 5) P.push([a, n - 1]); a = -1; } }
      const mean = ([a, b]) => { let x = 0, z = 0; for (let n = a; n <= b; n++) { x += T[n].x; z += T[n].z; } return [x / (b - a + 1), z / (b - a + 1)]; };
      P = P.reduce((R, p) => { const q = R.at(-1); if (q) { const a = mean(q), b = mean(p); if (p[0] - q[1] < 12 && Math.hypot(a[0] - b[0], a[1] - b[1]) < .06) { q[1] = p[1]; return R; } } R.push([...p]); return R; }, []);
      const C = P.map(mean), dx = Array(N).fill(0), dz = Array(N).fill(0), dy = Array(N).fill(0), pin = Array(N).fill(0);
      P.forEach(([a, b], j) => { for (let n = a; n <= b; n++) { dx[n] = C[j][0] - T[n].x; dz[n] = C[j][1] - T[n].z; pin[n] = 1; } });
      // 沒踩實的一段：位移接上前後兩段；貼地拖的距離越長抬越高
      for (let n = 0; n < N; n++) if (!pin[n]) { let b = n; while (b < N && !pin[b]) b++; const a = n - 1, e = b; let drag = 0; for (let q = n; q < b; q++) if (low[q] && up[q]) drag += Math.min(12, v[q]);
        const x0 = a >= 0 ? dx[a] : e < N ? 0 : 0, z0 = a >= 0 ? dz[a] : 0, x1 = e < N ? dx[e] : 0, z1 = e < N ? dz[e] : 0, lift = drag > 7 ? cl(.03 + drag * .0012, .04, .10) : 0;
        for (let q = n; q < b; q++) { const u = (q - a) / (e - a), w = ease(u); dx[q] = x0 * (1 - w) + x1 * w; dz[q] = z0 * (1 - w) + z1 * w; const free = up[q] ? 1 : 0, u2 = a < 0 ? .5 + u / 2 : e >= N ? u / 2 : u; dy[q] = free * lift * Math.sin(Math.PI * (a < 0 && e >= N ? .5 : u2)); if (T[q].y > .055) dy[q] *= cl(1 - (T[q].y - .055) / .08, 0, 1); }
        n = b - 1; }
      const X = sm(dx, 1), Y = sm(dy, 1.5), Z = sm(dz, 1); let ch = 0, far = 0;
      for (let n = 0; n < N; n++) { if (Math.hypot(X[n], Y[n], Z[n]) < .001) continue; ch++; G.set(k, n / 60, 0); const B = f.B, hip = L[n], [wx, wz] = turnOut(X[n], Z[n], R[n]), tgt = A[n].clone().add(new V(wx, Y[n], wz)), d = tgt.clone().sub(hip); if (d.length() > legL * .997) { far = Math.max(far, d.length() - legL * .997); tgt.copy(hip).addScaledVector(d.normalize(), legL * .997); }
        const qF = f.rq(B[s + 'Foot']).clone(), l = p => f.local(p), h = f.pos(B[s + 'UpLeg']), kn = f.pos(B[s + 'Leg']), an = f.pos(B[s + 'Foot']), w = l(tgt), a = h.distanceTo(kn), b = kn.distanceTo(an);
        const turnTo = (bn, p, from, to) => { const q = new Q().setFromUnitVectors(from.clone().sub(p).normalize(), to.clone().sub(p).normalize()); f.setq(B[bn], q.multiply(f.rq(B[bn]))); };
        const D = cl(h.distanceTo(w), Math.abs(a - b) + 1e-4, a + b - 1e-5), dir = w.clone().sub(h).normalize(), x = (a * a - b * b + D * D) / (2 * D), y = Math.sqrt(Math.max(0, a * a - x * x));
        // 膝蓋：先把原本的膝蓋方向跟著腳踝一起轉，再投影
        const pole = kn.clone().sub(h).applyQuaternion(new Q().setFromUnitVectors(an.clone().sub(h).normalize(), dir)); pole.addScaledVector(dir, -pole.dot(dir)); if (pole.length() < .01) { pole.copy(new V(0, 0, 1).applyQuaternion(f.rq(B.Hips))); pole.addScaledVector(dir, -pole.dot(dir)); } pole.normalize();
        const k2 = h.clone().addScaledVector(dir, x).addScaledVector(pole, y); turnTo(s + 'UpLeg', h, kn, k2); turnTo(s + 'Leg', f.pos(B[s + 'Leg']), f.pos(B[s + 'Foot']), w); f.setq(B[s + 'Foot'], qF);
        for (const b of ['UpLeg', 'Leg', 'Foot']) { const o = n * m + U.indexOf('mixamorig' + s + b) * 4, a = f.B[s + b].quaternion.toArray(), W = t.f[i].q; let S = 0; for (let c = 0; c < 4; c++) S += a[c] * W[o + c]; const l = Math.hypot(...W.slice(o, o + 4)); for (let c = 0; c < 4; c++) W[o + c] = +(a[c] * (S < 0 ? -l : l)).toFixed(1); } }
      let s0 = 0, s1 = 0, p = null; for (let n = 0; n < N; n++) { G.set(k, n / 60, 0); const q = onMat(G.at(f, s + 'ToeBase'), R[n]); if (n && up[n]) { if (low[n] && T[n - 1].y < .045) s0 += Math.hypot(T[n].x - T[n - 1].x, T[n].z - T[n - 1].z); if (q.y < .045 && p.y < .045) s1 += Math.hypot(q.x - p.x, q.z - p.z); } p = q; }
      if (ch) log.push(`${k} ${'紅藍'[i]}${s == 'Left' ? '左' : '右'}腳 改 ${ch} 格；貼地移動 ${(s0 * 100).toFixed(0)} → ${(s1 * 100).toFixed(0)} 公分；腳最多移 ${(Math.max(...X.map((x, n) => Math.hypot(x, Z[n]))) * 100).toFixed(0)}、抬 ${(Math.max(...Y) * 100).toFixed(0)} 公分${far > .005 ? `；腿不夠長 ${(far * 100).toFixed(1)}` : ''}`); })); }
    return JSON.stringify([Object.fromEntries(K.map(k => [k, G.MO.takes[k]])), log]); }, [K, +(process.env.HIP || .3)]));
  const o = dir + '/takes.json', d = JSON.parse(fs.readFileSync(o)); Object.assign(d.takes, r[0]); fs.writeFileSync(o, JSON.stringify(d)); console.log(r[1].join('\n'));
});
