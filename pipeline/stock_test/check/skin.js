// 在試看頁裡執行：每 step 格倒出兩個人的外皮（抽稀後的點和往外的方向），給 penfix.py 找「手臂推到哪裡才不穿進去」
// arms：[[人, 'Left'|'Right'],…]，每條手臂周圍再倒一塊 5 公分一格的「在不在身體裡」（要先載入 measure.js 的 windField）
window.dumpSkin = (take, arms = [], step = 3, keep = 4000) => {
  const G = window.__g, F = G.F, D = G.MO.takes[take], p = new (F[0].B.Hips.position.constructor)(), nor = window.NOR; window.NOR = 1; if (G.style) G.style(3);
  const L = F.map(f => { const m = []; f.o.traverse(x => { if (x.isSkinnedMesh && x.visible && (x == f.nb || /^(Head$|Shorts)/.test(x.name))) m.push(x); }); return m; });
  const main = x => { const s = x.geometry.attributes.skinIndex, w = x.geometry.attributes.skinWeight; return Array.from({ length: s.count }, (_, i) => { let b = 0, m = -1; for (let c = 0; c < 4; c++) { const v = w.getComponent(i, c); if (v > m) { m = v; b = s.getComponent(i, c); } } return x.skeleton.bones[b].name.replace(/^mixamorig:?/, ''); }); };
  const names = L.map(m => m.map(main)), pick = L.map(m => { const all = m.reduce((s, x) => s + x.geometry.attributes.position.count, 0), k = Math.max(1, all / keep); return m.map(x => { const o = []; for (let i = 0; i < x.geometry.attributes.position.count; i += k) o.push(Math.floor(i)); return o; }); });
  const M = 20, GAP = .05, BOX = M * GAP, grids = arms.map(() => [[], []]), arm = /Hand|ForeArm|Arm|Shoulder/, sets = [n => !/Hand/.test(n), n => !arm.test(n)]; // 對方：手以外；自己：手臂以外
  const { groups, field } = window.windField, GR = sets.map(ok => L.map((m, i) => groups(m, m.map((x, k) => { const N = names[i][k], I = x.geometry.index.array, o = []; for (let j = 0; j < I.length; j += 3) if (ok(N[I[j]])) o.push(I[j], I[j + 1], I[j + 2]); return o; }))));
  const frames = []; for (let n = 0; n < D.n; n += step) frames.push(n); if (frames.at(-1) != D.n - 1) frames.push(D.n - 1);
  const b64 = a => { const u = new Uint8Array(a.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s); };
  const out = F.map((_, i) => ({ bone: pick[i].flatMap((o, m) => o.map(v => names[i][m][v])), shorts: pick[i].flatMap((o, m) => o.map(() => +/^Shorts/.test(L[i][m].name))), data: [] }));
  for (const n of frames) { G.set(take, n / 60, 0); const POS = []; L.forEach((m, i) => { const V = []; POS.push([]); m.forEach((x, k) => {
    const c = x.geometry.attributes.position.count, a = new Float32Array(c * 3), N = new Float32Array(c * 3), w = x.geometry.attributes.wp, I = x.geometry.index.array;
    for (let v = 0; v < c; v++) { x.getVertexPosition(v, p); if (w) { p.x += w.getX(v); p.y += w.getY(v); p.z += w.getZ(v); } p.applyMatrix4(x.matrixWorld); a[v * 3] = p.x; a[v * 3 + 1] = p.y; a[v * 3 + 2] = p.z; }
    POS[i].push(a);
    for (let j = 0; j < I.length; j += 3) { const [u, v, q] = [I[j] * 3, I[j + 1] * 3, I[j + 2] * 3], ax = a[v] - a[u], ay = a[v + 1] - a[u + 1], az = a[v + 2] - a[u + 2], bx = a[q] - a[u], by = a[q + 1] - a[u + 1], bz = a[q + 2] - a[u + 2], X = ay * bz - az * by, Y = az * bx - ax * bz, Z = ax * by - ay * bx; for (const e of [u, v, q]) { N[e] += X; N[e + 1] += Y; N[e + 2] += Z; } }
    for (const v of pick[i][k]) { const l = Math.hypot(N[v * 3], N[v * 3 + 1], N[v * 3 + 2]) || 1; V.push(a[v * 3], a[v * 3 + 1], a[v * 3 + 2], N[v * 3] / l, N[v * 3 + 1] / l, N[v * 3 + 2] / l); } }); out[i].data.push(b64(Float32Array.from(V))); });
    arms.forEach(([i, S], q) => { const c = G.at(F[i], S + 'Arm').lerp(G.at(F[i], S + 'Hand'), .6).toArray().map(v => v - BOX / 2 + GAP / 2); [1 - i, i].forEach((who, own) => {
      const f = field(POS[who], GR[own][who]), bits = new Uint8Array(M ** 3).fill(2), near = .028, at = (a, b, d) => (a * M + b) * M + d;
      POS[who].forEach((A, k) => { for (let v = 0; v < A.length; v += 3) { const u = [0, 1, 2].map(e => (A[v + e] - c[e]) / GAP); if (u.some(e => e < -1 || e > M)) continue; const lo = u.map(Math.floor); // 皮膚旁邊的格子（penfix 用法線判斷，不用格子）
        for (let e = 0; e < 8; e++) { const g = lo.map((x, h) => x + (e >> h & 1)); if (g.some(x => x < 0 || x >= M)) continue; if (Math.hypot(...g.map((x, h) => x - u[h])) * GAP < near) bits[at(...g)] = 3; } } });
      for (let k = 0; k < bits.length; k++) if (bits[k] == 2) { // 中間沒有隔著皮膚的格子，裡外一定一樣：一整塊只量一次
        const S = [k], v = f.inside(c[0] + (k / M / M | 0) * GAP, c[1] + (k / M % M | 0) * GAP, c[2] + k % M * GAP) ? 1 : 0; bits[k] = v;
        while (S.length) { const q = S.pop(), g = [q / M / M | 0, q / M % M | 0, q % M]; for (let h = 0; h < 3; h++) for (const e of [-1, 1]) { const x = [...g]; x[h] += e; if (x[h] < 0 || x[h] >= M) continue; const j = at(...x); if (bits[j] == 2) { bits[j] = v; S.push(j); } } }
      }
      grids[q][own].push([c, b64(bits)]); }); }); }
  window.NOR = nor; return { frames, people: out, arms, grids, M, GAP };
};
