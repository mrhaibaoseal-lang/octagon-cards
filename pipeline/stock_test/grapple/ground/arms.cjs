// 手臂不轉圈：手腕、手肘的位置完全不動，只重算上臂、前臂、手掌繞骨頭自轉的角度，整段一起挑最順、又在真人範圍內的一條路。
// node arms.cjs <試看頁資料夾> 輸出takes.json 段名…
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const MT = { js: 'text/javascript', json: 'application/json', html: 'text/html', webp: 'image/webp', glb: 'model/gltf-binary' }, [dir, outf, ...K] = process.argv.slice(2);
(async () => { const s = http.createServer((q, r) => { const u = q.url.split('?')[0], p = path.join(dir, u == '/' ? 'index.html' : u); if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MT[path.extname(p).slice(1)] || 'text/plain' }); r.end(fs.readFileSync(p)); }).listen(0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), g = await b.newPage({ viewport: { width: 160, height: 120 } });
  g.on('pageerror', e => console.log('頁面錯誤', e.message));
  await g.goto(`http://localhost:${s.address().port}/`); await g.waitForFunction('window.READY', null, { timeout: 90000 });
  const [takes, log] = JSON.parse(await g.evaluate(K => { const G = __g, F = G.F, U = G.MO.bones, m = U.length * 4, V = F[0].B.Hips.position.constructor, Q = F[0].B.Hips.quaternion.constructor, D = 180 / Math.PI, log = []; G.R.render = () => {};
    let sk; F[0].o.traverse(x => { if (x.isSkinnedMesh && !sk && x.skeleton.bones.length > 20) sk = x.skeleton; });
    const bw = n => { const q = new Q(); sk.boneInverses[sk.bones.findIndex(b => b.name.endsWith(n))].clone().invert().decompose(new V(), q, new V()); return q; }, inv = q => q.clone().invert(), bl = (p, c) => inv(bw(p)).multiply(bw(c)), rot = (a, d) => new Q().setFromAxisAngle(a, d / D), mul = (...q) => q.reduce((a, b) => a.multiply(b), new Q());
    const split = (d, a) => { const al = d.x * a.x + d.y * a.y + d.z * a.z, t = ((2 * Math.atan2(al, d.w) * D + 540) % 360) - 180; return [mul(d, rot(a, -t)), t, Math.hypot(al, d.w)]; };
    const soft = (x, l) => x <= l * .7 ? x : l * .7 + l * .3 * Math.tanh((x - l * .7) / (l * .3));
    // 每格的目標 [角度, 權重]…，在 [lo,hi] 裡挑一條總代價最小的路
    const path = (goal, lo, hi, stiff) => { const st = 3, M = Math.round((hi - lo) / st) + 1, W = 6, N = goal.length; let c = new Float64Array(M); const bk = []; const E = (n, i) => { let e = 0; const x = lo + i * st; for (const [t, w] of goal[n]) e += w * (1 - Math.cos((x - t) / D)); return e + .15 * (x / 90) ** 4; }; for (let i = 0; i < M; i++) c[i] = E(0, i);
      for (let n = 1; n < N; n++) { const d = new Float64Array(M), k = new Int16Array(M); for (let i = 0; i < M; i++) { let b = 1e9, bi = i; for (let j = Math.max(0, i - W); j <= Math.min(M - 1, i + W); j++) { const v = c[j] + stiff * ((i - j) * st / 10) ** 2; if (v < b) { b = v; bi = j; } } d[i] = b + E(n, i); k[i] = bi; } bk.push(k); c = d; }
      let i = c.indexOf(Math.min(...c)); const r = [i]; for (let n = N - 2; n >= 0; n--) r.unshift(i = bk[n][i]); return smooth(r.map(i => lo + i * st), 3.5); };
    const at = (a, n) => a[Math.max(0, Math.min(a.length - 1, n))], smooth = (a, s) => a.map((_, n) => { let S = 0, Z = 0; for (let j = -12; j <= 12; j++) { const w = Math.exp(-j * j / 2 / s / s); S += w * at(a, n + j); Z += w; } return S / Z; });
    const smoothQ = (a, s) => a.map((q0, n) => { const o = [0, 0, 0, 0]; for (let j = -8; j <= 8; j++) { const q = at(a, n + j), w = Math.exp(-j * j / 2 / s / s) * (q.dot(q0) < 0 ? -1 : 1); o[0] += q.x * w; o[1] += q.y * w; o[2] += q.z * w; o[3] += q.w * w; } return new Q(...o).normalize(); });
    for (const k of K) { const t = G.MO.takes[k], N = t.n; for (const i of [0, 1]) for (const s of ['Left', 'Right']) { const f = F[i], B = [s + 'Arm', s + 'ForeArm', s + 'Hand'], r = [bl(s + 'Shoulder', B[0]), bl(B[0], B[1]), bl(B[1], B[2])], O = [];
        for (let n = 0; n < N; n++) { G.set(k, n / 60, 0); O.push(B.map(b => f.B[b].quaternion.clone())); }
        const a = [B[1], B[2], s + 'HandMiddle1'].map(b => f.B[b].position.clone().normalize()), z = new V(0, 0, 1).applyQuaternion(inv(bw(B[0]))); z.addScaledVector(a[0], -z.dot(a[0])).normalize();
        const X = O.map(([A, E, H]) => { const [S, u] = split(mul(inv(r[0]), A), a[0]), v = a[1].clone().applyQuaternion(E).applyQuaternion(A), p = v.clone().applyQuaternion(inv(mul(r[0], S))), c = p.dot(a[0]); p.addScaledVector(a[0], -c); const sn = p.length(); p.normalize(); return { S, u, v, sn, us: Math.atan2(z.clone().cross(p).dot(a[0]), z.dot(p)) * D, H: mul(A, E, H) }; });
        const u2 = path(X.map(x => [[x.us, 2.5 * x.sn * x.sn], [x.u, .35]]), -120, 120, .6);
        const Y = X.map((x, n) => { const A = mul(r[0], x.S, rot(a[0], u2[n])), d = x.v.clone().applyQuaternion(inv(mul(A, r[1]))), Sf = new Q().setFromUnitVectors(a[1], d), F0 = mul(A, r[1], Sf), [Sh, tw, c] = split(mul(inv(r[2]), inv(F0), x.H), a[2]); return { A, Sf, Sh, tw, c }; });
        const t2 = path(Y.map(y => [[y.tw, 2 * y.c * y.c]]), -115, 115, .6);
        const Sh = smoothQ(Y.map(y => { const q = y.Sh; if (q.w < 0) q.set(-q.x, -q.y, -q.z, -q.w); const h = 2 * Math.acos(Math.min(1, q.w)), h2 = soft(h * D, 72) / D; return h < 1e-4 ? q : new Q().slerp(q, h2 / h); }), 2);
        let off = 0, wo = 0; for (let n = 0; n < N; n++) { const y = Y[n], fw = t2[n] * .75, E = mul(r[1], y.Sf, rot(a[1], fw)), H = mul(rot(a[1], -fw), r[2], Sh[n], rot(a[2], t2[n])), q = [y.A, E, H], e = mul(y.A, E, H).angleTo(X[n].H) * D; off += e / N; wo = Math.max(wo, e);
          B.forEach((b, j) => { const o = n * m + U.indexOf('mixamorig' + b) * 4, A = t.f[i].q, w = q[j].toArray(); let d = 0; for (let c = 0; c < 4; c++) d += w[c] * (n ? A[o + c - m] : A[o + c]); const l = Math.hypot(...A.slice(o, o + 4)); for (let c = 0; c < 4; c++) A[o + c] = +(w[c] * (d < 0 ? -l : l)).toFixed(1); }); }
        log.push(`${k} ${'紅藍'[i]}${s == 'Left' ? '左' : '右'} 上臂 ${Math.min(...u2).toFixed(0)}～${Math.max(...u2).toFixed(0)} 前臂加手腕 ${Math.min(...t2).toFixed(0)}～${Math.max(...t2).toFixed(0)} 手掌方向平均改 ${off.toFixed(0)} 最多 ${wo.toFixed(0)} 度`); } }
    return JSON.stringify([Object.fromEntries(K.map(k => [k, G.MO.takes[k]])), log]); }, K));
  const d = JSON.parse(fs.readFileSync(path.join(dir, 'takes.json'))); Object.assign(d.takes, takes); fs.writeFileSync(outf, JSON.stringify(d)); console.log(log.join('\n')); await b.close(); s.close(); })();
