/* 動作套用：來源骨頭的世界旋轉差 → 目標骨架 */
const Q = (...a) => new THREE.Quaternion(...a), side = (f) => ['Left', 'Right'].map(f), ROLE = { Hips: 'Hips', LowerBack: 'Spine', Spine: 'Spine1', Spine1: 'Spine2', Neck: 'Neck', Head: 'Head' };
const LIMB = ['Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase'], NEXT = { Arm: 'ForeArm', ForeArm: 'Hand', UpLeg: 'Leg', Leg: 'Foot' };
const SRC = { Arm: [.9903, -.139, 0], ForeArm: [.9903, -.139, 0], UpLeg: [0, -1, 0], Leg: [0, -1, 0] };
side(s => LIMB.forEach(l => ROLE[s + l] = s + l));
const OURS = n => 'mixamorig' + n;
const STOCK = n => { const T = { Hips: 'Pelvis', Spine: 'Spine', Spine1: 'Spine1', Spine2: 'Spine2', Neck: 'Neck', Head: 'Head' }, P = { Shoulder: 'Clavicle', Arm: 'UpperArm', ForeArm: 'Forearm', Hand: 'Hand', UpLeg: 'Thigh', Leg: 'Calf', Foot: 'Foot', ToeBase: 'Toe0' }; if (T[n]) return 'Bip01_' + T[n]; const m = n.match(/^(Left|Right)(.+)$/); return `Bip01_${m[1][0]}_${P[m[2]]}`; };
const retarget = (root, mo, name, rest) => { root.updateMatrixWorld(true); const inv = root.matrixWorld.clone().invert(), B = {}, all = [], tmp = new THREE.Matrix4(), sv = V();
  root.traverse(o => { if (o.isBone) { const e = { o, p: V(), q: Q() }; tmp.multiplyMatrices(inv, o.matrixWorld).decompose(e.p, e.q, sv); B[o.name] = e; all.push(e); } });
  const bone = r => B[name(r)], hd = r => rest ? V(...rest[r].h) : bone(r).p, fix = {};
  for (const [s, r] of Object.entries(ROLE)) { const e = bone(r); if (!e) throw Error('缺骨頭 ' + r); const A = Q(), m = r.match(/^(Left|Right)(.+)$/); if (m && NEXT[m[2]]) { const v = V(...SRC[m[2]]); if (m[1] == 'Right') v.x *= -1; A.setFromUnitVectors(hd(m[1] + NEXT[m[2]]).clone().sub(hd(r)).normalize(), v.normalize()); }
    if (m && m[2] == 'Hand') A.copy(fix[m[1] + 'ForeArm'].A); fix[s] = { e, A, r, C: A.clone().multiply(rest ? Q(...rest[r].g).invert() : Q()).multiply(e.q) }; }
  const byBone = new Map(Object.entries(fix).map(([s, f]) => [f.e.o, s])), curl = new Map();
  if (!rest) for (const s of ['L', 'R']) { const h = B[`Bip01_${s}_Hand`], i = B[`Bip01_${s}_Finger1`], k = B[`Bip01_${s}_Finger4`], palm = i.p.clone().sub(h.p).cross(k.p.clone().sub(h.p)).normalize().multiplyScalar(s == 'L' ? -1 : 1);
    for (let f = 0; f < 5; f++) { let acc = Q(); const a = B[`Bip01_${s}_Finger${f}`], b = B[`Bip01_${s}_Finger${f}1`], d = b.p.clone().sub(a.p).normalize(), to = f ? palm : palm.clone().multiplyScalar(.5).add(k.p.clone().sub(i.p).normalize()).normalize(), ax = d.clone().cross(to).normalize();
      ['', '1', '2'].forEach((x, n) => { acc = Q().setFromAxisAngle(ax, (f ? [1.25, 1.65, 1.0] : [.35, .45, .75])[n]).multiply(acc); const e = B[`Bip01_${s}_Finger${f}${x}`]; curl.set(e.o, { h: h.o, q: acc.clone().multiply(e.q), hq: h.q }); }); } }
  const feet = side(s => [bone(s + 'Foot'), bone(s + 'ToeBase')]).flat(), hip = bone('Hips'), legH = hd('Hips').y - (rest ? rest.LeftToeBase.h[1] : bone('LeftToeBase').p.y), clips = {}, floor = feet.map(e => rest ? rest[e.o.name.replace('mixamorig', '')].h[1] : e.p.y);
  const order = all.map(e => e.o), par = new Map(order.map(o => [o, tmp.multiplyMatrices(inv, o.parent.matrixWorld).clone()]));
  for (const [cn, c] of Object.entries(mo.clips)) { const tr = new Map(order.filter(o => byBone.has(o) || curl.has(o)).map(o => [o, []])), pos = [], T = [], low = []; const raw = [];
    for (let f = 0; f < c.n; f++) { T.push(f / 30); const G = new Map(), D = {}; mo.bones.forEach((b, i) => { const k = (f * mo.bones.length + i) * 4; D[b] = Q(c.q[k], c.q[k + 1], c.q[k + 2], c.q[k + 3]); });
      for (const s of ['Left', 'Right']) { const F = D[s + 'ForeArm'], a = V(s == 'Left' ? .9903 : -.9903, -.139, 0), r = F.clone().invert().multiply(D[s + 'Hand']), w = a.x * r.x + a.y * r.y + a.z * r.z, tw = Q(a.x * w, a.y * w, a.z * w, r.w).normalize(); if (tw.w < 0) tw.set(-tw.x, -tw.y, -tw.z, -tw.w); D[s + 'Hand'] = F.clone().multiply(tw); D[s + 'ForeArm'] = F.clone().multiply(Q().slerp(tw, .6)); }
      const W = new Map(); const wq = V();
      for (const o of order) { const pm = W.get(o.parent) || par.get(o), pq = Q(), pp = V(); pm.decompose(pp, pq, sv); let g; const s = byBone.get(o), k = curl.get(o); if (s) g = D[s].clone().multiply(fix[s].C); else if (k) { const hq = Q(); W.get(k.h).decompose(wq, hq, V()); g = hq.multiply(k.hq.clone().invert()).multiply(k.q); }
        const lq = g ? pq.clone().invert().multiply(g) : o.quaternion.clone(); let lp = o.position.clone(); if (o == hip.o) { lp = V(c.p[f * 3] * legH, c.p[f * 3 + 1] * legH, c.p[f * 3 + 2] * legH); raw.push(lp.clone()); lp.applyMatrix4(par.get(o).clone().invert()); }
        if (tr.has(o)) { const a = tr.get(o), n = a.length; if (n && a[n - 4] * lq.x + a[n - 3] * lq.y + a[n - 2] * lq.z + a[n - 1] * lq.w < 0) lq.set(-lq.x, -lq.y, -lq.z, -lq.w); a.push(lq.x, lq.y, lq.z, lq.w); }
        W.set(o, new THREE.Matrix4().multiplyMatrices(pm, new THREE.Matrix4().compose(lp, lq, o.scale))); }
      low.push(Math.min(...feet.map((e, i) => W.get(e.o).elements[13] - floor[i]))); }
    raw.forEach((p, f) => { let s = 0, n = 0; for (let k = -2; k <= 2; k++) if (low[f + k] !== undefined) { s += low[f + k]; n++; } p.y -= s / n; p.applyMatrix4(par.get(hip.o).clone().invert()); pos.push(p.x, p.y, p.z); });
    clips[cn] = new THREE.AnimationClip(cn, -1, [new THREE.VectorKeyframeTrack(hip.o.name + '.position', T, pos), ...[...tr].map(([o, a]) => new THREE.QuaternionKeyframeTrack(o.name + '.quaternion', T, a))]); }
  return clips; };
const YAWM = 78 * Math.PI / 180;
const put = (S, g, s, M, clips, sc_) => { const o = clone(g.scene), w = new THREE.Group(); o.traverse(x => { if (x.isMesh) { x.material = M(x.material.name.replace(/_$/, '')); x.frustumCulled = false; } }); w.add(o); w.scale.set(...sc_); w.rotation.y = YAWM * s; const r = new THREE.Group(); r.add(w); r.position.x = -GAP * s; S.add(r);
  const m = new THREE.AnimationMixer(o), A = {}; for (const k in clips) { A[k] = m.clipAction(clips[k]); if (k != 'idle' && k != 'shadow') { A[k].setLoop(THREE.LoopOnce); A[k].clampWhenFinished = true; } }
  let cur = null, want = 'idle', wait = 0; const to = (k, t) => { const a = A[k]; a.reset().setEffectiveWeight(1).play(); if (cur && cur != a) cur.crossFadeTo(a, t, false); cur = a; };
  m.addEventListener('finished', e => { if (e.action == cur) { to('idle', .3); wait = .75; } });
  mixers.push({ S, start(k) { m.stopAllAction(); cur = null; want = k; wait = 0; if (k == 'idle' || k == 'shadow') { to(k, 0); cur.time = s > 0 ? 0 : cur.getClip().duration * .4; } else if (s > 0) to(k, 0); else { to('idle', 0); wait = .7; } m.update(0); }, tick(d) { m.update(d); if (wait > 0 && (wait -= d) <= 0) to(want, .2); }, seek(t) { m.stopAllAction(); cur = null; to(want, 0); cur.time = t; m.update(0); } }); };
const setAct = k => { act = k; window.PAUSE = 0; mixers.forEach(m => m.start(k)); ui(); };
