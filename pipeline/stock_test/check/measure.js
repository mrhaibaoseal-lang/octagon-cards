// 在試看頁裡執行：逐格（60fps）量一段動作，只回傳數字，不判定。門檻在 rules.cjs。
// 頁面要提供 window.__g = { F: 兩位選手, MO.takes, set(段名, 秒, 0), at(選手, 骨頭) }
window.measureTake = (take, opt) => {
  const G = window.__g, F = G.F, D = G.MO.takes[take], N = D.n, SIDES = ['Left', 'Right'], DEG = 180 / Math.PI;
  const V3 = F[0].B.Hips.position.constructor, Quat = F[0].B.Hips.quaternion.constructor;
  const at = (i, bone) => G.at(F[i], bone);
  const clamp = v => Math.max(-1, Math.min(1, v));
  G.R.render = () => {}; // 只量骨架，不用畫圖

  /* 綁定姿勢的區域旋轉，扭轉都從這裡算起 */
  let skel; F[0].o.traverse(x => { if (x.isSkinnedMesh && !skel && x.skeleton.bones.length > 20) skel = x.skeleton; });
  const bindWorld = n => skel.boneInverses[skel.bones.findIndex(b => b.name.endsWith(n))].clone().invert();
  const bindLocal = (parent, child) => { const q = new Quat(); bindWorld(parent).invert().multiply(bindWorld(child)).decompose(new V3(), q, new V3()); return q; };
  const TWIST = SIDES.flatMap(s => [[s, 'Shoulder', 'Arm', 'ForeArm'], [s, 'Arm', 'ForeArm', 'Hand'], [s, 'ForeArm', 'Hand', 'HandMiddle1'], [s, '', 'UpLeg', 'Leg']])
    .map(([s, p, c, e]) => ({ s, part: c, bone: s + c, end: s + e, rest: bindLocal(p ? s + p : 'Hips', s + c) }));
  /* 把旋轉拆成「繞骨頭自轉」和「擺動」 */
  const twistSwing = (i, t) => {
    const d = t.rest.clone().invert().multiply(F[i].B[t.bone].quaternion), a = F[i].B[t.end].position.clone().normalize();
    const along = d.x * a.x + d.y * a.y + d.z * a.z;
    return [((2 * Math.atan2(along, d.w) * DEG + 540) % 360) - 180, 2 * Math.acos(Math.min(1, Math.hypot(along, d.w))) * DEG];
  };

  /* 頭相對胸口折了幾度，綁定姿勢為 0：[側歪, 總彎] */
  const rot = m => { const q = new Quat(); m.decompose(new V3(), q, new V3()); return q; };
  const bindInv = Object.fromEntries(['Spine2', 'Head'].map(b => [b, rot(bindWorld(b)).invert()]));
  const headBend = f => {
    const moved = b => rot(f.B[b].matrixWorld).multiply(bindInv[b]);
    const up = new V3(0, 1, 0).applyQuaternion(moved('Spine2').invert().multiply(moved('Head')));
    return [Math.atan2(Math.abs(up.x), Math.hypot(up.y, up.z)) * DEG, Math.acos(clamp(up.y)) * DEG];
  };

  /* 肢體膠囊：[起點, 終點, 半徑] */
  const LIMBS = SIDES.flatMap(s => [[s + 'UpLeg', s + 'Leg', .075], [s + 'Leg', s + 'Foot', .05], [s + 'Foot', s + 'ToeBase', .04], [s + 'Arm', s + 'ForeArm', .05], [s + 'ForeArm', s + 'Hand', .04], [s + 'Hand', s + 'HandMiddle1', .045]]).concat([['Neck', 'Head', .1], ['Hips', 'Spine1', .12], ['Spine1', 'Neck', .14]]);
  const samples = (i, [a, b]) => { const p = at(i, a), q = at(i, b); return [0, .25, .5, .75, 1].map(t => p.clone().lerp(q, t)); };
  const JOINTS = ['Hips', 'Head', 'LeftHand', 'RightHand', 'LeftForeArm', 'RightForeArm', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase'];

  /* 手臂的骨頭中線離大腿、小腿中線幾公尺，太近才列。不靠外皮：短褲有內外兩層、裡面的腿切掉了，用外皮判斷會漏 */
  const ARMS = SIDES.flatMap(s => [[s + 'Arm', s + 'ForeArm'], [s + 'ForeArm', s + 'Hand'], [s + 'Hand', s + 'HandMiddle1']]), LEGS = SIDES.flatMap(s => [[s + 'UpLeg', s + 'Leg', .15], [s + 'Leg', s + 'Foot', 0]]);
  const crossings = () => {
    const found = [], legs = F.map((_, j) => LEGS.map(([a, b, skip]) => { const q = at(j, b).clone(), p = at(j, a).clone().lerp(q, skip); return [p, q.sub(p)]; }));
    F.forEach((_, i) => ARMS.forEach(([a, b]) => { const p = at(i, a).clone(), q = at(i, b).clone();
      legs.forEach((L, j) => L.forEach(([from, along], k) => { let d = 9; for (let u = 0; u <= 1; u += .125) { const x = p.clone().lerp(q, u).sub(from), w = Math.max(0, Math.min(1, x.dot(along) / along.lengthSq())); d = Math.min(d, x.addScaledVector(along, -w).length()); }
        if (d < .045) found.push([`${i}|${a}|${i == j ? '自己' : '對方'}|${LEGS[k][0]}`, d]); })); }));
    return found;
  };

  const out = { take, n: N, cross: {}, hits: [...(D.hits || []).map(h => Array.isArray(h) ? h[0] : h.t), D.floor || NaN].filter(Number.isFinite), wall: D.wall ?? null, jump: D.jump ?? null, people: F.map(() => ({ twist: {}, arms: { Left: [], Right: [] }, joints: [], toes: [], pose: [], touch: { Left: [], Right: [] } })), limbs: [] };
  for (let n = 0; n < N; n++) {
    G.set(take, n / 60, 0);
    /* 鏡頭會跟著人走、擂台在動，腳有沒有滑要換到擂台座標看 */
    let ring = null; if (G.SB?.userData?.cage) { G.SB.updateMatrixWorld(true); ring = G.SB.userData.cage.matrixWorld.clone().invert(); }
    const caps = F.map((_, i) => LIMBS.map(l => samples(i, l)));
    F.forEach((f, i) => {
      const P = out.people[i], A = b => at(i, b), chest = A('Spine2');
      for (const t of TWIST) (P.twist[t.bone] ||= []).push(twistSwing(i, t));
      P.joints.push(JOINTS.map(b => A(b).toArray()));
      if (ring) P.toes.push(SIDES.map(s => { const w = A(s + 'ToeBase'), q = w.clone().applyMatrix4(ring); return [q.x, w.y, q.z]; }));
      for (const s of SIDES) {
        const dir = (a, b) => A(s + b).sub(A(s + a)).normalize();
        const square = (v, axis) => v.addScaledVector(axis, -v.dot(axis)).normalize().toArray();
        const fore = dir('ForeArm', 'Hand'), palm = dir('Hand', 'HandMiddle1'), m = f.B[s + 'ForeArm'].matrixWorld.elements;
        P.arms[s].push({
          pos: [A(s + 'Hand').sub(chest).toArray(), A(s + 'ForeArm').sub(chest).toArray()],
          hand: [palm.toArray(), square(A(s + 'HandIndex1').sub(A(s + 'HandPinky1')), palm)],
          fore: [fore.toArray(), square(new V3(m[0], m[1], m[2]).normalize(), fore)],
          finger: [dir('HandMiddle2', 'HandMiddle3').toArray(), dir('HandIndex2', 'HandIndex3').toArray()],
        });
        /* 手貼在對方哪根骨頭上、在那根骨頭座標裡的位置（看抓住時有沒有滑） */
        const h = A(s + 'Hand').lerp(A(s + 'HandMiddle1'), .7); let best = [9, 0];
        LIMBS.forEach((l, k) => { for (const q of caps[1 - i][k]) { const d = h.distanceTo(q) - l[2]; if (d < best[0]) best = [d, k]; } });
        P.touch[s].push([best[0], best[1], ...F[1 - i].B[LIMBS[best[1]][0]].worldToLocal(h.clone()).multiplyScalar(F[1 - i].B[LIMBS[best[1]][0]].matrixWorld.getMaxScaleOnAxis()).toArray()]);
      }
      const up = A('Neck').sub(A('Hips')).normalize(), face = f.B.Head.matrixWorld.elements, to = at(1 - i, 'Head').sub(A('Head')).normalize();
      const flat = v => v.addScaledVector(up, -v.dot(up)), nu = A('Neck').sub(chest).normalize();
      P.pose.push({
        tilt: Math.acos(clamp(up.y)) * DEG, hip: A('Hips').y,
        look: (Math.asin(clamp(to.y)) - Math.asin(clamp(face[9] / Math.hypot(face[8], face[9], face[10])))) * DEG, // 正＝看太低
        neck: A('Head').sub(A('LeftArm').add(A('RightArm')).multiplyScalar(.5)).dot(nu) * 100,
        head: headBend(f),
        waist: flat(A('LeftUpLeg').sub(A('RightUpLeg'))).angleTo(flat(A('LeftArm').sub(A('RightArm')))) * DEG,
      });
    });
    const row = [];
    if (n % 2 == 0) LIMBS.forEach((a, x) => LIMBS.forEach((b, y) => { let m = 9; for (const p of caps[0][x]) for (const q of caps[1][y]) m = Math.min(m, p.distanceTo(q)); const o = (a[2] + b[2] - m) * 100; if (o > 1.5) row.push([x, y, o]); }));
    out.limbs.push(row);
    if (n % 2 == 0) crossings().forEach(([who, d]) => { const c = out.cross[who] ||= { d: 9, n: 0, t: 0 }; c.n++; if (d < c.d) { c.d = d; c.t = n; } });
  }
  out.limbNames = LIMBS.map(l => l[0]);
  if (opt.skin) out.skin = measureSkin(take, opt.skin);
  return out;
};

/* 外皮：手和前臂插進對方軀幹、大腿多深；最低點（陷進墊子）；最遠點（穿出籠面）。每 step 秒一次 */
const measureSkin = (take, step) => {
  const G = window.__g, F = G.F, D = G.MO.takes[take], V3 = F[0].B.Hips.position.constructor, p = new V3();
  const meshes = F.map(f => { const L = []; f.o.traverse(x => { if (x.isSkinnedMesh && x.visible) L.push(x); }); return L; });
  const mainBone = (x, i) => { const s = x.geometry.attributes.skinIndex, w = x.geometry.attributes.skinWeight; let b = 0, m = -1; for (let c = 0; c < 4; c++) { const v = w.getComponent(i, c); if (v > m) { m = v; b = s.getComponent(i, c); } } return x.skeleton.bones[b].name.replace('mixamorig', ''); };
  const names = meshes.map(L => L.map(x => Array.from({ length: x.geometry.attributes.position.count }, (_, i) => mainBone(x, i))));
  const thin = (L, k) => { const s = Math.max(1, Math.floor(L.length / k)); return L.filter((_, i) => i % s == 0); };
  const probes = (re, k) => names.map(L => L.map(N => thin(N.flatMap((b, i) => re.test(b) ? [i] : []), k)));
  const SETS = [['手臂', probes(/Hand|ForeArm/, 60)], ['腿', probes(/Leg$|Foot/, 60)], ['頭', probes(/^Head$/, 60)]];
  const SELF = ['Left', 'Right'].map(d => [d == 'Left' ? '左手臂' : '右手臂', probes(RegExp(`^${d}(Hand|ForeArm)`), 50)]);
  const tris = meshes.map((L, i) => L.map((x, m) => { const N = names[i][m], I = x.geometry.index ? x.geometry.index.array : N.map((_, q) => q), o = []; for (let j = 0; j < I.length; j += 3) if (/Hips|Spine|LowerBack|Neck|Shoulder|UpLeg/.test(N[I[j]])) o.push(I[j], I[j + 1], I[j + 2]); return o; }));
  const pick = re => meshes.map((L, i) => L.map((x, m) => { const N = names[i][m], I = x.geometry.index ? x.geometry.index.array : N.map((_, q) => q), o = []; for (let j = 0; j < I.length; j += 3) if (re.test(N[I[j]])) o.push(I[j], I[j + 1], I[j + 2]); return o; }));
  const whole = pick(/^(?!.*Hand)/), own = pick(/Hips|Spine|LowerBack|Neck|Head|UpLeg|Leg$/);
  // [名稱, 起點骨, 終點骨, 量自己時從哪裡開始（靠近肩膀那段本來就貼著身體）, 到哪裡]
  const CORE = ['Left', 'Right'].flatMap(s => { const z = s == 'Left' ? '左' : '右'; return [[z + '上臂', s + 'Arm', s + 'ForeArm', .6, 1], [z + '前臂', s + 'ForeArm', s + 'Hand', 0, 1], [z + '手', s + 'Hand', s + 'HandMiddle1', 0, 1], [z + '大腿', s + 'UpLeg', s + 'Leg', .3, 1], [z + '小腿', s + 'Leg', s + 'Foot', 0, 1]]; });
  const inside = (c, B, T_) => { let wind = 0; const { x, y, z } = c; B.forEach((A, q) => { const T = T_[q]; for (let j = 0; j < T.length; j += 3) {
    const u = T[j] * 3, v = T[j + 1] * 3, w = T[j + 2] * 3, ax = A[u] - x, ay = A[u + 1] - y, az = A[u + 2] - z, bx = A[v] - x, by = A[v + 1] - y, bz = A[v + 2] - z, cx = A[w] - x, cy = A[w + 1] - y, cz = A[w + 2] - z, la = Math.hypot(ax, ay, az), lb = Math.hypot(bx, by, bz), lc = Math.hypot(cx, cy, cz);
    wind += Math.atan2(ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx), la * lb * lc + (ax * bx + ay * by + az * bz) * lc + (bx * cx + by * cy + bz * cz) * la + (cx * ax + cy * ay + cz * az) * lb); } }); return Math.abs(wind) / (2 * Math.PI) > .5; };
  const out = [];
  for (let t = 0; t <= (D.n - 1) / 60 + 1e-6; t += step) {
    G.set(take, t, 0);
    const pos = meshes.map(L => L.map(x => { const n = x.geometry.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { x.getVertexPosition(i, p); p.applyMatrix4(x.matrixWorld); a[i * 3] = p.x; a[i * 3 + 1] = p.y; a[i * 3 + 2] = p.z; } return a; }));
    const row = { t: +t.toFixed(2), in: [], self: [], low: [0, ''], out: [-9, ''] };
    pos.forEach((L, i) => L.forEach((a, m) => { for (let q = 0; q < a.length / 3; q++) { const who = '紅藍'[i] + names[i][m][q]; if (a[q * 3 + 1] < row.low[0]) row.low = [a[q * 3 + 1], who]; if (D.wall != null && a[q * 3] - D.wall > row.out[0]) row.out = [a[q * 3] - D.wall, who]; } }));
    for (const [a, b] of [[0, 1], [1, 0], [0, 0], [1, 1]]) { // 最後兩組是自己的手插進自己的軀幹、大腿
      const lo = [9, 9, 9], hi = [-9, -9, -9];
      pos[b].forEach((B, q) => { for (const u of tris[b][q]) for (let c = 0; c < 3; c++) { lo[c] = Math.min(lo[c], B[u * 3 + c]); hi[c] = Math.max(hi[c], B[u * 3 + c]); } });
      for (const [name, set] of a == b ? SELF : SETS) {
        let bad = 0, all = 0, deep = 0;
        pos[a].forEach((A, m) => { for (const i of set[a][m]) {
          all++; const x = A[i * 3], y = A[i * 3 + 1], z = A[i * 3 + 2];
          if (x < lo[0] || y < lo[1] || z < lo[2] || x > hi[0] || y > hi[1] || z > hi[2]) continue;
          let wind = 0, near = 9; // 繞數：點被外皮包住時為 ±1
          pos[b].forEach((B, q) => { const T = tris[b][q]; for (let j = 0; j < T.length; j += 3) {
            const u = T[j] * 3, v = T[j + 1] * 3, w = T[j + 2] * 3, ax = B[u] - x, ay = B[u + 1] - y, az = B[u + 2] - z, bx = B[v] - x, by = B[v + 1] - y, bz = B[v + 2] - z, cx = B[w] - x, cy = B[w + 1] - y, cz = B[w + 2] - z, la = Math.hypot(ax, ay, az), lb = Math.hypot(bx, by, bz), lc = Math.hypot(cx, cy, cz);
            if (la < near) near = la;
            wind += Math.atan2(ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx), la * lb * lc + (ax * bx + ay * by + az * bz) * lc + (bx * cx + by * cy + bz * cz) * la + (cx * ax + cy * ay + cz * az) * lb);
          } });
          if (Math.abs(wind) / (2 * Math.PI) > .5) { bad++; deep = Math.max(deep, near); }
        } });
        (a == b ? row.self : row.in).push(['紅藍'[a] + name, all ? bad / all : 0, deep * 100]);
      }
    }
    /* 手腳的骨頭中線跑進身體裡：只要進去，從外面一定看得到手腳斷掉。自己插自己、插進對方都量 */
    row.core = [];
    F.forEach((f, i) => CORE.forEach(([name, from, to, start, end]) => {
      const P = G.at(f, from), Q = G.at(f, to), len = P.distanceTo(Q) * 100, S = 6;
      for (const b of [i, 1 - i]) {
        if (b == i && !/手|前臂|上臂/.test(name)) continue;
        const a0 = b == i ? start : .1; let hit = 0;
        for (let q = 0; q < S; q++) { const c = P.clone().lerp(Q, a0 + (end - a0) * (q + .5) / S); if (inside(c, pos[b], (b == i ? own : whole)[b])) hit++; }
        if (hit) row.core.push(['紅藍'[i] + name, b == i ? '自己' : '對方', hit / S * (end - a0) * len]);
      }
    }));
    out.push(row);
  }
  return out;
};
