// 在試看頁裡執行：逐格倒出每根骨頭的位置和方向，給 motion.py、rom.py 用（人體座標，和場地同向）
window.dumpBones = take => {
  window.NOR = 1; const G = window.__g, draw = G.R.render, D = G.MO.takes[take], EXTRA = ['Left', 'Right'].flatMap(s => ['Index1', 'Pinky1', 'Middle1', 'Middle3'].map(f => s + 'Hand' + f)), B = [...G.MO.bones.map(b => b.replace('mixamorig', '')), ...EXTRA], r4 = v => Math.round(v * 1e4) / 1e4;
  G.R.render = () => {}; if (G.style) G.style(3); const f = [0, 1].map(() => ({ q: [], p: [] })); let who;
  for (let n = 0; n < D.n; n++) { G.set(take, n / 60, 0); who = G.F.map((x, i) => x.k || 'ab'[i]); G.F.forEach((x, i) => { for (const b of B) { f[i].q.push(...x.rq(x.B[b]).toArray().map(r4)); f[i].p.push(...G.at(x, b).toArray().map(r4)); } }); }
  // 皮膚綁定時每根骨頭的方向和位置（扭轉要從這裡算起）
  const bind = G.F.map(x => { let s; x.w.traverse(o => { if (o.isSkinnedMesh && (!s || o.name === 'BodyNew')) s = o; }); s = x.nb || s; const o = {}; s.skeleton.bones.forEach((b, i) => { const m = s.skeleton.boneInverses[i].clone().invert(), p = m.elements.slice(12, 15), q = b.quaternion.clone().setFromRotationMatrix(m.extractRotation(m.clone())), n = b.name.replace(/^mixamorig:?/, ''); if (n) o[n] = [...q.toArray(), ...p].map(r4); }); return o; });
  window.NOR = 0; G.R.render = draw; return { bind, bones: B, n: D.n, who, solo: D.solo, hits: D.hits || [], fall: D.fall, wall: D.wall, name: D.name, f };
};
