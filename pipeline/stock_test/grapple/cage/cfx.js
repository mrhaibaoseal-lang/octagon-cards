/* 籠邊五段的力量感與扣人 */
const wrap = (f, v, w, o = {}) => { // 雙手環抱對方腰，兩手在背後交疊
  if (w <= .001) return; const c = at(v, 'Spine').lerp(at(v, 'Spine1'), o.h ?? .35), x = at(v, 'LeftArm').sub(at(v, 'RightArm')).normalize(), y = at(v, 'Spine2').sub(at(v, 'Hips')).normalize(); x.addScaledVector(y, -x.dot(y)).normalize(); const z = x.clone().cross(y).normalize(), sg = o.front ? 1 : -1;
  for (const [s, k] of [['Left', sg], ['Right', -sg]]) { if (o.only && o.only != s) continue; grab(f, s, w, c.clone().addScaledVector(x, .075 * k).addScaledVector(y, .025 * k).addScaledVector(z, -(o.z ?? .135) * (o.front ? -1 : 1)), c.clone().addScaledVector(x, .34 * k).addScaledVector(y, -.03).addScaledVector(z, o.front ? -.06 : .03)); } };
const collar = (f, s, v, w, a = .02, up = .02) => { // 一手扣住對方後頸
  if (w <= .001) return; const q = nf(v), k = s == 'Left' ? -1 : 1, p = q(a * k, up + .05, -.075), e = q(.24 * k, -.08, .20); grab(f, s, w, p, e); };
const overhook = (f, s, v, w) => { // 手臂繞過對方肩膀，手貼在肩胛
  if (w <= .001) return; const q = nf(v), k = s == 'Left' ? -1 : 1; grab(f, s, w, q(.11 * k, -.16, -.15), q(.34 * k, -.02, -.02)); };
const slam = (f, T, t0, p = 1) => { const u = T - t0; if (u < -.12) return; if (u < 0) { lean(f, .12 * p * sm(-.12, 0, u), [['Neck', .6], ['Head', .4]]); return; } const b = Math.exp(-u * 7); lean(f, (-.20 * Math.exp(-u * 11) + .10 * Math.sin(u * 14) * b) * p, [['Neck', .55], ['Head', .45]]); lean(f, .10 * Math.sin(u * 13) * b * p, [['Spine1', .5], ['Spine2', .5]]); };
const push = (f, d, l) => { f.setHip(f.pos(f.B.Hips).add(V(d / sv.x, 0, 0))); if (l) lean(f, l); };
const keepFeet = (f, fn) => { const P = SDS.map(s => at(f, s + 'Foot')); fn(); SDS.forEach((s, i) => legTo(f, s, f.local(P[i]).sub(f.pos(f.B[s + 'Foot'])))); };
/* 腳、手不穿出籠外 */
const inCage = f => { const L = D.wall - .085; for (const s of SDS) { const a = at(f, s + 'Foot'), t = at(f, s + 'ToeBase'), h = a.clone().addScaledVector(t.clone().sub(a).setY(0).normalize(), -.055), e = t.clone().addScaledVector(t.clone().sub(a).setY(0).normalize(), .06), m = Math.max(h.x, e.x, a.x) - L; if (m > 0) { const p = a.clone(); p.x -= m; legTo(f, s, f.local(p).sub(f.pos(f.B[s + 'Foot']))); }
    const w = at(f, s + 'Hand'), g = f.world(f.fist(s)), n = Math.max(w.x, g.x) - (D.wall - .01); if (n > 0) { const p = w.clone(); p.x -= n; grab(f, s, 1, p, at(f, s + 'ForeArm').add(V(-n, 0, 0))); } } };
const G2 = (t, c, w) => Math.exp(-((t - c) ** 2) / (2 * w * w));
Object.assign(FX, {
  // 壓上籠邊：抱住往前衝 → 背撞上鐵網 → 一下一下往前頂
  press(T) { const [A, B_] = F, h = .74, P = [1.42, 2.05, 2.62], pw = pulse(T, P, .22), dr = sm(.1, .5, T) * (1 - sm(h, h + .25, T)), pre = P.reduce((s, x) => s + G2(T, x - .16, .09), 0);
    keepFeet(A, () => { push(A, .05 * dr + .035 * pw - .05 * pre, .16 * dr + .10 * pw - .07 * pre); }); slam(B_, T, h, 1.1); for (const p of P) slam(B_, T, p + .05, .35); keepFeet(B_, () => push(B_, .018 * pw, 0));
    wrap(A, B_, sm(.05, .4, T)); overhook(B_, 'Left', A, sm(.75, 1.1, T)); overhook(B_, 'Right', A, sm(.95, 1.3, T)); F.forEach(inCage); },
  // 籠邊頂膝：雙手扣後頸往下拉，膝蓋收回再頂進腹部
  knee(T) { const [A, B_] = F, H = [.56, 1.27, 1.78, 2.24], hit = pulse(T, H.map(x => x - .03), .13), pre = H.reduce((s, x) => s + G2(T, x - .20, .08), 0), st = H.reduce((s, x) => s + G2(T, x, .07), 0), dn = G2(T, 1.53, .10) + .9 * G2(T, 2.01, .10);
    keepFeet(B_, () => { push(B_, .02 * hit, 0); lean(B_, .30 * hit); B_.setHip(B_.pos(B_.B.Hips).add(V(-.05 * hit, .035 * hit, 0))); }); lean(B_, .22 * hit, [['Neck', .6], ['Head', .4]]);
    const lat = A.local(at(A, 'LeftUpLeg')).sub(A.local(at(A, 'RightUpLeg'))).normalize(); A.turn(A.B.RightUpLeg, lat, .75 * dn); A.turn(A.B.RightLeg, lat, .15 * dn);
    lean(A, -.13 * st + .10 * pre); const S = T < .95 ? 'Left' : 'Right', O = T < .95 ? 'Right' : 'Left', p0 = at(A, O + 'Foot'), gap = at(B_, 'Spine').x - .13 - at(A, S + 'Leg').x; A.setHip(A.pos(A.B.Hips).add(V(cl(gap, -.12, .22) * st - .04 * pre, 0, 0))); legTo(A, O, A.local(p0).sub(A.pos(A.B[O + 'Foot'])));
    collar(A, 'Left', B_, sm(0, .2, T), .035, .03); collar(A, 'Right', B_, sm(0, .2, T), .035, -.02); F.forEach(inCage); },
  // 籠邊抱摔：蹲低扣腰 → 拔起來轉離籠子 → 砸地
  throw(T) { const [A, B_] = F, load = sm(.75, 1.15, T) * (1 - sm(1.22, 1.42, T)), up = sm(1.24, 1.6, T) * (1 - sm(1.75, 2.05, T)), u = T - 2.33, bo = u > 0 ? Math.exp(-u * 7) : 0;
    dip(A, -.11 * load + .02 * up); lean(A, .14 * load - .16 * up); B_.setHip(B_.pos(B_.B.Hips).add(V(0, (-.04 * load + .10 * up + .045 * Math.max(0, Math.sin(u * 16)) * bo) / sv.y, 0)));
    wrap(A, B_, sm(0, .25, T) * (1 - sm(1.98, 2.16, T))); overhook(B_, 'Left', A, 1 - sm(1.3, 1.6, T)); overhook(B_, 'Right', A, 1 - sm(1.3, 1.6, T));
    if (u > 0) lean(B_, .30 * Math.sin(u * 13) * bo + .26 * Math.exp(-u * 14), [['Spine1', .3], ['Neck', .4], ['Head', .5]]); F.forEach(inCage); },
  // 換位脫離：藍方頂一膝、扣住、猛轉，把紅方甩上籠子
  turn(T) { const [A, B_] = F, h = 1.60, k = .50, hk = pulse(T, [k], .14), load = G2(T, .78, .10), go = sm(.85, 1.05, T) * (1 - sm(1.55, 1.75, T)), P = [2.0], pw = pulse(T, P, .22);
    lean(A, .22 * hk); push(A, -.03 * hk, 0); keepFeet(B_, () => { B_.setHip(B_.pos(B_.B.Hips).add(V(0, -.05 * load, 0))); lean(B_, .10 * load + .12 * go + .08 * pw); }); slam(A, T, h, 1.2); slam(A, T, 2.05, .35);
    overhook(A, 'Left', B_, sm(0, .2, T)); overhook(A, 'Right', B_, sm(0, .2, T) * (1 - sm(1.35, 1.6, T))); collar(B_, 'Right', A, sm(0, .2, T), .03, .03); wrap(B_, A, sm(.45, .75, T), { only: 'Left', h: .7 }); F.forEach(inCage); },
  // 靠籠起身：背貼鐵網，腳撐住，一節一節往上滑，最後一口氣站起來
  rise(T) { const [A, B_] = F, P = [.62, 1.12, 1.95], pw = pulse(T, P, .20), pre = P.reduce((s, x) => s + G2(T, x - .15, .08), 0);
    keepFeet(A, () => { lean(A, .06 * pre); push(A, .02 * pre, 0); }); B_.setHip(B_.pos(B_.B.Hips).add(V(0, (.03 * pw - .02 * pre) / sv.y, 0))); lean(B_, -.10 * pw, [['Neck', .6], ['Head', .4]]);
    for (const f of F) { const d = .058 - Math.min(at(f, 'LeftLeg').y, at(f, 'RightLeg').y); if (d > 0) f.setHip(f.pos(f.B.Hips).add(V(0, d / sv.y, 0))); }
    wrap(A, B_, sm(0, .25, T) * (1 - sm(2.45, 2.7, T)), { front: 1, z: .15 }); slam(B_, T, 3.12, .7); wrap(A, B_, sm(2.85, 3.3, T)); overhook(B_, 'Left', A, sm(3.0, 3.3, T)); overhook(B_, 'Right', A, sm(3.1, 3.4, T));
    // 藍方不抓網（犯規）：先雙手撐墊子，起來後兩手壓住紅方環腰的手腕，準備拆手轉身
    const mat = sm(.05, .3, T) * (1 - sm(1.05, 1.3, T)), peel = sm(1.15, 1.45, T) * (1 - sm(2.5, 2.8, T)); for (const [s, k] of [['Left', -1], ['Right', 1]]) { const a = at(B_, s + 'Arm'); grab(B_, s, mat, V(Math.min(a.x + .10, D.wall - .16), .12, a.z + .06 * k), V(a.x - .05, a.y - .2, a.z + .35 * k));
      const w = at(A, s + 'Hand').lerp(at(A, s + 'ForeArm'), .15), c = at(B_, 'Spine'), o = w.clone().sub(c).setY(0).normalize(); grab(B_, s, peel, w.addScaledVector(o, .05).add(V(0, .07 + .012 * Math.sin(T * 16), 0)), V(a.x - .06, a.y - .25, a.z + .35 * k)); } F.forEach(inCage); },
});
