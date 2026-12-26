// 皮膚和人體工學的規則（gate.cjs 用）。數字來自 body.js；門檻是 2026-12-26 用標準身體 89 段、使用者退回的半防守砸拳第一版、他認可的騎乘砸拳對出來的。
const Z = { Left: '左', Right: '右' };
// 每一種變形：[名稱, 取值, 警告, 不過]；數字是「剩幾成」，擠爛是「被壓扁的皮膚佔幾成」
const KIND = [
  ['上臂變細', (p, s) => p.seg[s + 'Arm'][0], .84, .79, -1], ['上臂凹陷', (p, s) => p.seg[s + 'Arm'][2], .67, .60, -1],
  ['肩頭塌掉', (p, s) => p.cap[s], .72, .66, -1], ['肩膀擠爛', (p, s) => p.tri[Z[s] + '肩'][0], .07, .10, 1],
  ['前臂變細', (p, s) => p.seg[s + 'ForeArm'][0], .92, .86, -1], ['前臂凹陷', (p, s) => p.seg[s + 'ForeArm'][2], .82, .72, -1],
  ['大腿變細', (p, s) => p.seg[s + 'UpLeg'][0], .88, .80, -1], ['小腿變細', (p, s) => p.seg[s + 'Leg'][0], .90, .82, -1],
  ['髖部擠爛', (p, s) => (p.tri[Z[s] + '髖'] || [0])[0], .16, .24, 1],
];
module.exports = [
  { id: '皮膚變形', judge(T) {
    if (!T.body) return null; const out = [];
    T.people.forEach((_, i) => { for (const s of ['Left', 'Right']) for (const [name, get, warn, bad, d] of KIND) {
      const v = T.body.map(f => [get(f.people[i], s), f.t]), w = v.reduce((m, x) => (d * x[0] > d * m[0] ? x : m)), n = v.filter(x => d * x[0] > d * bad).length;
      if (d * w[0] <= d * warn) continue; // 只閃一格不算不過，但要看
      out.push({ bad: n >= 2, who: '紅藍'[i] + Z[s], t: w[1], text: d < 0 ? `${name}，剩 ${Math.round(w[0] * 100)}%` : `${name} ${Math.round(w[0] * 100)}%` });
    } }); return out;
  } },
  // 其餘規則由 motion.py 算好放進 T.motion
  ...['手臂角度', '關節範圍', '出拳方向', '握拳折腕', '一格一格', '定住不動', '拍地', '人浮起來', '修完動作跑掉'].map(id => ({ id, judge: T => T.motion && T.motion[id] !== undefined ? T.motion[id] : null })),
];

/* 靠外皮離地高度算的兩條：拍地有沒有拍到、間隔會不會像機器；躺著的人有沒有浮起來 */
module.exports.contact = (T, D) => {
  const M = T.motion, at = (t, i, k) => Math.min(...T.body.filter(f => Math.abs(f.t - t) < .051).map(f => f.people[i].low[k])), tap = [];
  if (D.taps?.length) {
    for (const [i, s, t] of D.taps) { const h = at(t, i, s); if (h > 1.5) tap.push({ bad: h > 3, who: '紅藍'[i] + Z[s] + '手', t, text: `拍下去時手掌離墊子還有 ${h.toFixed(1)} 公分` }); }
    const g = D.taps.slice(1).map((x, n) => x[2] - D.taps[n][2]); if (g.length >= 2 && Math.max(...g) - Math.min(...g) < .03) tap.push({ bad: true, who: '紅藍'[D.taps[0][0]], t: D.taps[0][2], text: `每一下都隔 ${g[0].toFixed(2)} 秒，像機器` });
    M['拍地'] = tap;
  }
  const fl = []; T.people.forEach((p, i) => {
    let run = 0, best = [0, 0, 0]; T.body.forEach(f => { const n = Math.min(T.n - 1, Math.round(f.t * 60)), l = f.people[i].low, up = M._supine[i]?.[n] && p.joints[n][0][1] < .45, h = Math.min(l.back, l.hip), q = T.people[1 - i]?.joints[n], me = p.joints[n], on = q && q[0][1] < me[0][1] && Math.hypot(q[0][0] - me[0][0], q[0][2] - me[0][2]) < .55; if (up && !on && h > 3) { run++; if (run > best[0]) best = [run, f.t, h]; } else run = 0; });
    if (best[0] >= 4) fl.push({ bad: best[0] >= 12 && best[2] > 3.5, who: '紅藍'[i], t: best[1], text: `躺著但背和臀都離地 ${best[2].toFixed(0)} 公分以上（${(best[0] * .05).toFixed(1)} 秒）` });
  }); M['人浮起來'] = fl;
};
