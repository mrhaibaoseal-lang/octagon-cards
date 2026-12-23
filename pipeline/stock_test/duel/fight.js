/* 對打：兩人從頭到腳都是同一場真人對打的動作；程式只負責腳踩穩、拳頭碰到人、被打中的震動 */
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t); }, AX = V(0, 1, 0), X1 = V(1, 0, 0), Z1 = V(0, 0, 1);
const FPS = 60;
// 真人動作裡每一拳：t＝伸到最長的時間；who 0 左（紅）1 右（藍）；h 哪隻手；k＝力道；at 打哪
const HITS = [
  { t: .33, who: 0, h: 'L', k: .45 }, { t: 1.40, who: 0, h: 'L', k: .6 }, { t: 1.78, who: 1, h: 'L', k: .6 }, { t: 3.55, who: 1, h: 'L', k: .4 }, { t: 3.78, who: 1, h: 'R', k: .8, body: 1 }, { t: 4.05, who: 1, h: 'L', k: .55 },
  { t: 5.15, who: 0, h: 'L', k: .5 }, { t: 5.43, who: 0, h: 'R', k: .95 }, { t: 6.40, who: 1, h: 'L', k: .5 }, { t: 6.80, who: 1, h: 'R', k: .85, body: 1 }, { t: 8.32, who: 0, h: 'L', k: .55, body: 1 }, { t: 10.35, who: 0, h: 'L', k: 1.2, big: 1 }, { t: 11.87, who: 0, h: 'L', k: .6 }, { t: 12.08, who: 1, h: 'L', k: .75 } ];
const LEN = 12.68;
// 彈簧：一開始瞬間彈出去，再晃回來
const spr = (u, f, z) => { if (u <= 0) return 0; const w = 6.2832 * f; return Math.exp(-z * w * u) * Math.sin(w * Math.sqrt(1 - z * z) * u) * Math.exp(z * 1.1); };
const fighter = (S, g, s, M, clip, foot, k, rest) => { const o = clone(g.scene), w = new THREE.Group(), B = {}, mor = [];
  o.traverse(x => { if (x.isMesh) { x.material = M(x.material.name.replace(/_$/, '')); x.frustumCulled = false; if (x.morphTargetInfluences) mor.push(x); } if (x.isBone) B[x.name.replace('mixamorig', '')] = x; });
  w.add(o); w.scale.set(...SC); S.add(w);
  const tr = clip.tracks.map(t => { const i = t.name.lastIndexOf('.'), n = t.name.slice(0, i).replace('mixamorig', ''); return { b: B[n], q: t.name.slice(i + 1) == 'quaternion', f: t.createInterpolant() }; });
  const q1 = Q(), v1 = V(), v2 = V(), inv = new THREE.Matrix4(), m1 = new THREE.Matrix4();
  const upd = () => { B.Hips.parent.updateWorldMatrix(true, false); B.Hips.updateMatrixWorld(true); inv.copy(o.matrixWorld).invert(); };
  const pos = b => V().setFromMatrixPosition(b.matrixWorld).applyMatrix4(inv), rq = b => { m1.multiplyMatrices(inv, b.matrixWorld); const q = Q(); m1.decompose(v1, q, v2); return q; };
  const setq = (b, q) => { b.quaternion.copy(rq(b.parent).invert().multiply(q)); b.updateMatrixWorld(true); }, turn = (b, ax, a) => { if (Math.abs(a) > 1e-4) setq(b, Q().setFromAxisAngle(ax, a).multiply(rq(b))); };
  const setHip = p => { m1.multiplyMatrices(inv, B.Hips.parent.matrixWorld).invert(); B.Hips.position.copy(p.applyMatrix4(m1)); B.Hips.updateMatrixWorld(true); };
  const ik = (a, b, c, t, pole) => { const A = pos(a), l1 = pos(b).distanceTo(A), l2 = pos(c).distanceTo(pos(b)), d = t.clone().sub(A), L = cl(d.length(), .05, (l1 + l2) * .997); d.normalize(); const p = pole.clone().addScaledVector(d, -pole.dot(d)).normalize(), x = (L * L + l1 * l1 - l2 * l2) / (2 * L), y = Math.sqrt(Math.max(0, l1 * l1 - x * x)), K = A.clone().addScaledVector(d, x).addScaledVector(p, y);
    setq(a, Q().setFromUnitVectors(pos(b).sub(A).normalize(), K.clone().sub(A).normalize()).multiply(rq(a))); const Kp = pos(b); setq(b, Q().setFromUnitVectors(pos(c).sub(Kp).normalize(), A.clone().addScaledVector(d, L).sub(Kp).normalize()).multiply(rq(b))); };
  const samp = (T, L) => { for (const t of L) { const v = t.f.evaluate(T); if (t.q) t.b.quaternion.set(v[0], v[1], v[2], v[3]).normalize(); else t.b.position.set(v[0], v[1], v[2]); } };
  // 站直姿勢的腿：朝前方向、腳掌角度、長度
  w.updateMatrixWorld(true); upd(); const LR = {}; for (const n of ['Left', 'Right']) { const hv = r => V(...rest[n + r].h), tp = r => Q(...rest[n + r].g).invert().multiply(rq(B[n + r])), fl = r => V(0, 0, 1).applyQuaternion(tp(r).invert()); LR[n] = { up: fl('UpLeg'), lo: fl('Leg'), fq: tp('Foot'), tq: tp('ToeBase'), toe: hv('ToeBase').sub(hv('Foot')), toeY: hv('ToeBase').y, len: hv('UpLeg').distanceTo(hv('Leg')) + hv('Leg').distanceTo(hv('Foot')) }; }
  // 架式（綁定姿勢）的彎曲角：手腳打直時用的修正形狀
  w.updateMatrixWorld(true); samp(0, g.animations[0].tracks.map(t => { const i = t.name.lastIndexOf('.'), n = t.name.slice(0, i).replace('mixamorig', ''), p = t.name.slice(i + 1); return B[n] && p != 'scale' && { b: B[n], q: p == 'quaternion', f: t.createInterpolant() }; }).filter(Boolean)); upd();
  const bend = (a, b, c) => pos(b).sub(pos(a)).angleTo(pos(c).sub(pos(b))), J = { armL: ['LeftArm', 'LeftForeArm', 'LeftHand'], armR: ['RightArm', 'RightForeArm', 'RightHand'], legL: ['LeftUpLeg', 'LeftLeg', 'LeftFoot'], legR: ['RightUpLeg', 'RightLeg', 'RightFoot'] }, G0 = {}; for (const j in J) G0[j] = bend(...J[j].map(n => B[n]));
  const SD = ['Left', 'Right'];
  const F = { s, w, B, o, pos, aim: [], hurt: [] }, fwd = V(s, 0, 0);
  F.world = p => p.clone().applyMatrix4(o.matrixWorld); F.local = p => p.clone().applyMatrix4(inv);
  F.fist = h => { const a = pos(B[h + 'ForeArm']), b = pos(B[h + 'Hand']); return b.clone().addScaledVector(b.clone().sub(a).normalize(), .085); };
  F.skull = () => { const h = B.Head; return pos(h).addScaledVector(V(0, 1, 0).applyQuaternion(rq(h)), .035).addScaledVector(fwd, .02); };
  F.chest = () => pos(B.Spine2).addScaledVector(AX, -.02);
  F.tracks = tr; F.hipM = (upd(), new THREE.Matrix4().multiplyMatrices(inv, B.Hips.parent.matrixWorld));
  F.base = (T, Tc = T) => { if (F.over) F.over(); else samp(cl(T, 0, clip.duration), tr); w.updateMatrixWorld(true); upd(); if (F.hipAdd) setHip(pos(B.Hips).add(F.hipAdd()));
    let bk = 0, dn = 0; const A = [];
    for (const e of F.hurt) { const u = T - e.t; if (u <= 0 || u > 1.6) continue; const K = e.k, side = e.h == 'L' ? 1 : -1;
      if (e.body) { bk += .10 * K * spr(u, .9, .75); dn += .05 * K * spr(u, 1.3, .7); A.push([Z1, -s * .34 * K * spr(u - .01, 1.6, .55) * -1, 'S'], [Z1, -s * .22 * K * spr(u - .03, 2.2, .5), 'H']); }
      else { bk += .085 * K * spr(u - .02, .85, .8); dn += .045 * K * spr(u - .05, 1.1, .7); A.push([Z1, s * .62 * K * spr(u, 2.6, .42), 'H'], [AX, side * .62 * K * spr(u, 2.4, .45), 'H'], [Z1, s * .22 * K * spr(u - .025, 1.7, .5), 'S'], [AX, side * .30 * K * spr(u - .02, 1.5, .55), 'S']); } }
    // 出拳的人：打中那一刻身體再往前送一點
    let fw = 0; for (const e of F.aim) { const u = T - e.t; fw += .045 * e.k * sm(-.16, .0, u) * (1 - sm(.03, .34, u)); }
    const h = pos(B.Hips); h.x += s * (fw - bk); h.y -= dn; setHip(h);
    for (const [ax, a, p] of A) for (const [n, m] of p == 'S' ? [['Spine', .3], ['Spine1', .35], ['Spine2', .35]] : [['Neck', .4], ['Head', .6]]) turn(B[n], ax, a * m);
    // 腳：前腳掌踩死、腳跟視需要抬高、腳趾貼地，膝蓋對準腳尖
    const i = cl(T * FPS, 0, foot.length / 10 - 1.001), f = Math.floor(i), z = i - f;
    const L = SD.map((n, j) => { const at = c => F.footAt ? F.footAt(j, c) : foot[(f * 2 + j) * 5 + c] * (1 - z) + foot[(f * 2 + j) * 5 + 10 + c] * z, yaw = at(3), qy = Q().setFromAxisAngle(AX, yaw); return { n, j, R: LR[n], ball: V(at(0) * k, LR[n].toeY + at(1) * k, at(2) * k), qy, lat: V(1, 0, 0).applyQuaternion(qy), fw: V(0, 0, 1).applyQuaternion(qy), pit: at(4), lift: at(1) }; });
    const ankle = (l, p) => { const q = Q().setFromAxisAngle(l.lat, p).multiply(l.qy); return { q, t: l.ball.clone().sub(l.R.toe.clone().applyQuaternion(q)) }; }, need = l => { const h = pos(B[l.n + 'UpLeg']), R = l.R.len * .985; let p = l.pit; for (let m = 0; m < 24 && ankle(l, p).t.distanceTo(h) > R && p < .87; m++) p += .025; return p; };
    // 腳跟抬到底還搆不到，就把臀部放低
    let low = 0; for (const l of L) { const h = pos(B[l.n + 'UpLeg']), t = ankle(l, need(l)).t, R = l.R.len * .985, dx = Math.hypot(h.x - t.x, h.z - t.z); if (h.distanceTo(t) > R) low = Math.max(low, h.y - t.y - Math.sqrt(Math.max(.01, R * R - dx * dx))); } if (low > 0) { const h = pos(B.Hips); h.y -= Math.min(low, .15); setHip(h); }
    for (const l of L) { const { n, R } = l, { q, t } = ankle(l, need(l)), up = B[n + 'UpLeg'], lo = B[n + 'Leg'], an = B[n + 'Foot'];
      const src = pos(lo).sub(pos(up).add(pos(an)).multiplyScalar(.5)).setY(0), pole = l.fw.clone().multiplyScalar(.16).addScaledVector(src, .35); if (pole.dot(l.fw) < .08) pole.addScaledVector(l.fw, .08); pole.normalize();
      ik(up, lo, an, t, pole);
      // 大腿、小腿繞自己的軸轉到膝蓋的方向
      for (const [b, c, r] of [[up, lo, R.up], [lo, an, R.lo]]) { const g = rq(b), ax = pos(c).sub(pos(b)).normalize(), u = r.clone().applyQuaternion(g), w_ = b == up ? pole.clone() : pole.clone().lerp(l.fw, .4); u.addScaledVector(ax, -u.dot(ax)).normalize(); w_.addScaledVector(ax, -w_.dot(ax)).normalize(); const an_ = Math.atan2(V().crossVectors(u, w_).dot(ax), u.dot(w_)); setq(b, Q().setFromAxisAngle(ax, an_).multiply(g)); if (b == up) { const K = pos(lo); setq(lo, Q().setFromUnitVectors(pos(an).sub(K).normalize(), t.clone().sub(K).normalize()).multiply(rq(lo))); } }
      setq(an, q.clone().multiply(R.fq)); setq(B[n + 'ToeBase'], Q().setFromAxisAngle(l.lat, Math.min(.35, l.lift * 5)).multiply(l.qy).multiply(R.tq)); }
  };
  // 拳頭位移 d（選手座標），手腕角度跟著前臂
  F.push = (h, d) => { if (d.lengthSq() < 1e-7) return; const a = B[h + 'Arm'], b = B[h + 'ForeArm'], c = B[h + 'Hand'], P = pos(b).sub(pos(a).add(pos(c)).multiplyScalar(.5)); P.normalize().multiplyScalar(.1); P.y -= .07; P.z += (h == 'Left') == (s > 0) ? -.03 : .03; const hq = rq(c), f0 = pos(c).sub(pos(b)).normalize(); ik(a, b, c, pos(c).add(d), P); setq(c, Q().setFromUnitVectors(f0, pos(c).sub(pos(b)).normalize()).multiply(hq)); };
  F.fin = () => { for (const j in J) { const x = cl(1 - bend(...J[j].map(n => B[n])) / G0[j]); mor.forEach(m => { const i = m.morphTargetDictionary?.[j]; if (i !== undefined) m.morphTargetInfluences[i] = x; }); } };
  return F; };
const RH = .135;   // 拳頭中心到頭中心的最近距離
const stage = (S, F, isB, D) => { const at = (f, n) => V().setFromMatrixPosition(f.B[n].matrixWorld), H = { L: 'Left', R: 'Right' };
  const tgt = (e, f, g) => { const p = f.world(f.fist(H[e.h])), c = g.world(e.body ? g.chest() : g.skull()); const d = p.clone().sub(c); d.y = e.body ? d.y * .6 : cl(d.y, -.05, .02); d.x = -f.s * Math.max(e.body ? .05 : .0, -d.x * f.s); d.normalize(); return c.addScaledVector(d, e.body ? .19 : RH); };
  const ev = HITS.map(e => ({ ...e })), log = [];
  // 找出真正最接近的那一刻
  for (const e of ev) { const f = F[e.who], g = F[1 - e.who]; let b = [9]; for (let u = -.12; u <= .121; u += 1 / 60) { f.base(e.t + u); g.base(e.t + u); const d = f.world(f.fist(H[e.h])).distanceTo(tgt(e, f, g)) + Math.abs(u) * .3; if (d < b[0]) b = [d, u]; } e.t += b[1]; }
  for (const e of ev) { F[e.who].aim.push(e); F[1 - e.who].hurt.push(e); }
  for (const e of ev) { const f = F[e.who], g = F[1 - e.who]; f.base(e.t); g.base(e.t); const p = f.world(f.fist(H[e.h])), t = tgt(e, f, g); e.d = t.clone().sub(p).applyQuaternion(Q()).divide(V(...SC)); const l = e.d.length(); e.d.multiplyScalar(Math.min(1, .30 / l)); e.p = t; e.s = f.s; log.push([+e.t.toFixed(2), +l.toFixed(2)]); }
  console.log(isB ? 'LOG bold' : 'LOG y2k', JSON.stringify(log));
  // 每一格拳頭要修正多少：先算完整段，再磨順，才不會有一格亂跳
  const HK = [[0, 'L'], [0, 'R'], [1, 'L'], [1, 'R']], NF = D.n;
  if (!D.off) { const raw = HK.map(() => new Float32Array(NF * 3)), sv = V(...SC);
    for (let n = 0; n < NF; n++) { const T = n / FPS; F.forEach(f => f.base(T)); HK.forEach(([i, h], q) => { const f = F[i], g = F[1 - i], d = V(); for (const e of f.aim) if (e.h == h) { const x = sm(e.t - .15, e.t, T) * (1 - sm(e.t + .02, e.t + .24, T)); d.addScaledVector(e.d, x); } const p = f.world(f.fist(H[h])).add(d.clone().multiply(sv));
        for (const [o, r] of [[f, .128], [g, RH - .004]]) { const m = p.clone().sub(o.world(o.skull())), l = m.length(); if (l < r) { m.multiplyScalar((r - l) / Math.max(l, .02)); if (o == g) m.multiplyScalar(.8); p.add(m); d.add(m.divide(sv)); } }
        raw[q].set([d.x, d.y, d.z], n * 3); }); }
    const G = [-4, -3, -2, -1, 0, 1, 2, 3, 4].map(k => [k, Math.exp(-k * k / 4.5)]), W = G.reduce((a, x) => a + x[1], 0); D.off = raw.map(r => r.map((_, i) => { const c = i % 3, n = (i - c) / 3; let v = 0; for (const [k, w] of G) v += r[cl(n + k, 0, NF - 1) * 3 + c] * w; return v / W; })); }
  const poseAll = T => { F.forEach(f => f.base(T)); const x = cl(T * FPS, 0, NF - 1.001), a = Math.floor(x), z = x - a; HK.forEach(([i, h], q) => { const o = D.off[q], g = c => o[a * 3 + c] * (1 - z) + o[a * 3 + 3 + c] * z; F[i].push(H[h], V(g(0), g(1), g(2))); }); F.forEach(f => f.fin()); };
  const spark = ctex(isB ? 256 : 32, isB ? 256 : 32, (g, W) => { g.translate(W / 2, W / 2); const n = isB ? 15 : 8; for (let i = 0; i < n; i++) { g.save(); g.rotate(i / n * 6.283 + rnd() * .25); const L = W * .48 * (i % 2 ? .62 : 1) * (.8 + rnd() * .2), w = W * (isB ? .03 : .05); g.fillStyle = isB ? ['#fff3cf', '#ffb457', '#ff6a4d'][i % 3] : '#ffe9b0'; g.beginPath(); g.moveTo(W * .12, -w); g.quadraticCurveTo(L * .5, -w * .7, L, 0); g.quadraticCurveTo(L * .5, w * .9, W * .12, w); g.fill(); g.restore(); } const a = g.createRadialGradient(0, 0, 0, 0, 0, W * .17); a.addColorStop(0, '#fffdf2'); a.addColorStop(.6, '#ffe2a0'); a.addColorStop(1, '#ffc46a00'); g.fillStyle = a; g.fillRect(-W / 2, -W / 2, W, W); });
  const sp = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: spark, transparent: true, depthTest: false, depthWrite: false, blending: isB ? THREE.NormalBlending : THREE.AdditiveBlending })); sp.renderOrder = 9; S.add(sp);
  const dg = new THREE.CircleGeometry(.009, 7), dm = new THREE.MeshBasicMaterial({ color: isB ? 0xffe2b8 : 0xcfe0ff, transparent: true, depthWrite: false }), dr = Array.from({ length: 22 }, () => { const x = new THREE.Mesh(dg, dm); S.add(x); return x; }), rr = dr.map(() => [rnd(), rnd(), rnd()]);
  const fs = F.flatMap(() => [0, 1].map(() => { const x = new THREE.Mesh(new THREE.PlaneGeometry(.36, .26), S.userData.sh[0].material); x.rotation.x = -Math.PI / 2; S.add(x); return x; }));
  const upd = T => { poseAll(T); F.forEach((f, i) => { const c = at(f, 'Hips'); S.userData.sh[i].position.set(c.x, .006 + i * .001, c.z); ['LeftToeBase', 'RightToeBase'].forEach((n, k) => { const q = at(f, n), x = fs[i * 2 + k]; x.position.set(q.x - f.s * .03, .009 + (i * 2 + k) * .0006, q.z); x.scale.setScalar(cl(1.08 - q.y * 2, .3, 1)); }); });
    // 籠子跟著繞：鏡頭永遠在兩人側面
    const i = cl(T * FPS, 0, D.n - 1.001), a = Math.floor(i), z = i - a, L = (A, j, m = 1) => A[a * m + j] * (1 - z) + A[(a + 1) * m + j] * z, th = L(D.th, 0), cx = L(D.c, 0, 2) * D.k, cz = L(D.c, 1, 2) * D.k, G = S.userData.cage; G.rotation.y = th; G.position.set(-(Math.cos(th) * cx + Math.sin(th) * cz), 0, -(-Math.sin(th) * cx + Math.cos(th) * cz)); G.updateMatrixWorld(true);
    for (const x of S.userData.side) { const p = x.getWorldPosition(V()); x.visible = p.z < 1.6; }
    let on = null; for (const h of ev) if (T >= h.t - .001 && T < h.t + .6) on = h; const u = on ? T - on.t : 9; sp.visible = u < .10; if (sp.visible) { sp.position.copy(on.p); sp.position.z += .1; sp.quaternion.copy(cam.quaternion); sp.rotateZ(on.t * 7); sp.scale.setScalar((isB ? .30 : .26) * (.6 + .6 * sm(0, .05, u)) * (.6 + .5 * on.k)); sp.material.opacity = 1 - sm(.03, .10, u); }
    dr.forEach((x, i) => { x.visible = u < .55 && i < 3 + 15 * on.k && !on.body; if (!x.visible) return; const [p, q, z] = rr[i], v = 1.0 + 2.2 * p; x.position.set(on.p.x + on.s * (.08 + v * u * .8), on.p.y + .04 + (1.7 * q - .1) * u - 3.4 * u * u, on.p.z + (z - .5) * u * 1.4); x.quaternion.copy(cam.quaternion); x.scale.setScalar((.4 + p) * (1 - u / .55)); }); };
  // 踩地的時刻（給腳步聲）
  const steps = []; { const pr = {}; for (let T = 0; T < LEN; T += 1 / 30) F.forEach((f, i) => { const o = D.foot[i], a = Math.floor(T * FPS); [0, 1].forEach(j => { const y = o[(a * 2 + j) * 5 + 1], k = i * 2 + j, up = y > .03; if (pr[k] && !up) (T - (steps.at(-1) ?? -1) > .16) && steps.push(T); pr[k] = up || (pr[k] && y > .008); }); }); }
  return { upd, hits: ev, F, steps }; };
