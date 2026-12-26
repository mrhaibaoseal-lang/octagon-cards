// 判定規則：每條吃 measure.js 量到的數字，回傳問題清單 { bad: 不過 / 要人眼看, who, t, text }。
// 門檻是拿使用者挑過錯的舊版和他認可的版本對出來的（見 README）。改門檻後一定要重跑 README 的對照組。
const SIDE = { Left: '左', Right: '右' }, PART = { Arm: '上臂', ForeArm: '前臂', Hand: '手腕', UpLeg: '大腿' };
const DEG = 180 / Math.PI, sec = n => n / 60;
const sub = (a, b) => a.map((v, i) => v - b[i]), len = v => Math.hypot(...v);
const nearHit = (T, t, before = .12, after = .35) => T.hits.some(h => t > h - before && t < h + after);
const people = T => T.people.map((p, i) => [p, '紅藍'[i], i]);
/* 連續符合條件的區段：[起, 迄]（格） */
const runs = (n, test) => { const R = []; let a = -1; for (let i = 0; i <= n; i++) { const ok = i < n && test(i); if (ok && a < 0) a = i; if (!ok && a >= 0) { R.push([a, i - 1]); a = -1; } } return R; };
const longest = R => R.reduce((m, r) => (!m || r[1] - r[0] > m[1] - m[0] ? r : m), null);
const span = r => `${sec(r[0]).toFixed(2)}–${sec(r[1]).toFixed(2)} 秒`;
const peak = list => list.reduce((m, x) => (!m || x[0] > m[0] ? x : m), null);

const standing = p => p.tilt < 50 && p.hip > .6;
/* 兩人都站著、軀幹沒有貼在一起 */
const apart = (T, n) => T.people.every(p => standing(p.pose[n])) && len(sub(T.people[0].joints[n][1], T.people[1].joints[n][1])) > .5
  && !T.people.some(p => ['Left', 'Right'].some(s => p.touch[s][n][0] < .03 && /Hips|Spine|Neck/.test(T.limbNames[p.touch[s][n][1]])));

/* 把角度接成連續值。擺動接近 180 度時自轉量不準，跳過那幾格 */
const unwrap = list => { let last = null; return list.map(([t, swing]) => { if (swing > 150) return last; if (last != null) { while (t - last > 180) t -= 360; while (t - last < -180) t += 360; } return last = t; }); };
const range = u => { let lo = 1e9, hi = -1e9, a = 0, b = 0; u.forEach((v, n) => { if (v == null) return; if (v < lo) { lo = v; a = n; } if (v > hi) { hi = v; b = n; } }); return { lo, hi, from: Math.min(a, b), to: Math.max(a, b), size: hi - lo }; };

module.exports = [
  { id: '手臂轉圈', judge(T) {
    const out = [];
    for (const [p, who] of people(T)) for (const s of ['Left', 'Right']) for (const part of ['Arm', 'ForeArm', 'Hand']) {
      const r = range(unwrap(p.twist[s + part])), where = who + SIDE[s] + PART[part];
      if (r.size > 160) out.push({ bad: r.size > 200, who: where, t: sec(r.from), text: `前後共轉了 ${r.size.toFixed(0)} 度（${span([r.from, r.to])}）` });
    }
    return out;
  } },
  { id: '手腕折壞', judge(T) {
    const out = [];
    for (const [p, who] of people(T)) for (const s of ['Left', 'Right']) {
      const L = p.twist[s + 'Hand'], t = peak(L.map(([a], n) => [Math.abs(a), n])), b = peak(L.map(([, a], n) => [a, n]));
      if (t[0] > 75) out.push({ bad: t[0] > 90, who: who + SIDE[s] + '手腕', t: sec(t[1]), text: `扭了 ${t[0].toFixed(0)} 度` });
      if (b[0] > 88) out.push({ bad: b[0] > 95, who: who + SIDE[s] + '手腕', t: sec(b[1]), text: `彎了 ${b[0].toFixed(0)} 度` });
    }
    return out;
  } },
  { id: '手抽動', judge(T) {
    const out = [], LIM = { pos: 1.2, hand: 6, fore: 6, finger: 8 };
    for (const [p, who] of people(T)) for (const s of ['Left', 'Right']) {
      const A = p.arms[s], hot = [];
      for (let n = 1; n < A.length - 1; n++) {
        if (nearHit(T, sec(n))) continue;
        const acc = (k, scale) => Math.max(...A[n][k].map((v, j) => len(v.map((c, x) => A[n + 1][k][j][x] - 2 * c + A[n - 1][k][j][x])) * scale));
        for (const [k, scale, name] of [['pos', 100, '位置'], ['hand', DEG, '手掌轉向'], ['fore', DEG, '前臂轉向'], ['finger', DEG, '手指']]) { const m = acc(k, scale) / LIM[k]; if (m > 1) hot.push([m / (k == 'pos' ? 5 : 3), n, name, m]); }
      }
      // 出拳、踢腿發力時手本來就會快速移動，位置的容許量放寬到 5 倍；轉向和手指 3 倍就不過
      const m = peak(hot); if (m && m[0] > .6) out.push({ bad: m[0] > 1, who: who + SIDE[s] + '手', t: sec(m[1]), text: `${m[2]}突然抽動，是容許值的 ${m[3].toFixed(1)} 倍（共 ${new Set(hot.map(h => h[1])).size} 格）` });
    }
    return out;
  } },
  { id: '身體抽動', judge(T) {
    const out = [], NAMES = ['骨盆', '頭', , , , , '左膝', '右膝', '左腳', '右腳', '左腳尖', '右腳尖'];
    for (const [p, who] of people(T)) {
      const J = p.joints, all = [];
      for (let n = 2; n < J.length - 1; n++) if (!nearHit(T, sec(n), .2)) NAMES.forEach((name, j) => all.push([len([0, 1, 2].map(c => J[n + 1][j][c] - 3 * J[n][j][c] + 3 * J[n - 1][j][c] - J[n - 2][j][c])) * 100, n, name]));
      const m = peak(all); if (m && m[0] > 3) out.push({ bad: m[0] > 8, who: who + m[2], t: sec(m[1]), text: `一格跳了 ${m[0].toFixed(1)} 公分` });
    }
    return out;
  } },
  { id: '頭歪太多', judge(T) {
    const out = [];
    for (const [p, who] of people(T)) {
      if (!p.pose[0].head) continue; // 舊的量測檔沒有這一項
      for (const [k, name, warn, bad] of [[0, '往旁邊歪', 38, 55], [1, '整顆折', 52, 68]]) {
        const m = peak(p.pose.map((q, n) => [q.head[k], n]));
        if (m[0] > warn) out.push({ bad: m[0] > bad, who: who + '方', t: sec(m[1]), text: `${name} ${m[0].toFixed(0)} 度` });
      }
    }
    return out;
  } },
  { id: '低頭', judge(T) {
    const out = [];
    for (const [p, who, i] of people(T)) {
      const r = longest(runs(T.n, n => apart(T, n) && p.pose[n].look > 25 && !nearHit(T, sec(n), .1, .6)));
      if (r && r[1] - r[0] >= 12) out.push({ bad: r[1] - r[0] >= 20, who: who + '方', t: sec(r[0]), text: `沒看對手，低了 ${Math.max(...p.pose.slice(r[0], r[1] + 1).map(q => q.look)).toFixed(0)} 度（${span(r)}）` });
    }
    return out;
  } },
  { id: '護臉姿勢', judge(T) {
    // 站著、手沒貼到對方：兩個手腕都舉到頭骨（下巴後面）那個高度、又都在頭旁邊＝拳頭在額頭高，會遮住眼睛。
    // 舊版手腕只低 0～4 公分，使用者認可的站立招式低 15～30 公分
    const out = [];
    for (const [p, who, i] of people(T)) {
      const near = n => [2, 3].every(j => T.people[1 - i].joints[n].every(q => len(sub(q, p.joints[n][j])) > .12));
      const r = longest(runs(T.n, n => standing(p.pose[n]) && near(n) && [2, 3].every(j => { const d = sub(p.joints[n][j], p.joints[n][1]); return d[1] > -.08 && len(d) < .32; })));
      if (r && r[1] - r[0] >= 9) out.push({ bad: r[1] - r[0] >= 15, who: who + '方', t: sec(r[0]), text: `兩拳舉到額頭高、遮住眼睛（${span(r)}）` });
    }
    return out;
  } },
  { id: '下位沒動', judge(T) {
    // 躺著的人骨盆和兩腳連續不動太久＝沒在管下位的人。只提醒，要看畫面決定
    const out = [];
    for (const [p, who] of people(T)) {
      const J = p.joints, low = n => J[n][0][1] < .4 && J[n][1][1] < .65;
      const r = longest(runs(T.n, n => { const a = Math.max(0, n - 6), b = Math.min(T.n - 1, n + 6); return low(n) && [0, 8, 9].every(j => len(sub(J[b][j], J[a][j])) < .008); }));
      if (r && r[1] - r[0] >= 72) out.push({ bad: false, who: who + '方', t: sec(r[0]), text: `躺著，骨盆和兩腳都沒動 ${sec(r[1] - r[0]).toFixed(1)} 秒（${span(r)}）` });
    }
    return out;
  } },
  { id: '脖子太長', judge(T) {
    const out = [], max = T.body ? 13.5 : 11.5; // 標準身體站直時就有 12.5 公分（2026-12-25 看過，自然）；舊身體是 9～10
    for (const [p, who] of people(T)) {
      const r = longest(runs(T.n, n => apart(T, n) && p.pose[n].neck > max && !nearHit(T, sec(n), .1, .6)));
      if (r && r[1] - r[0] >= 12) out.push({ bad: true, who: who + '方', t: sec(r[0]), text: `頭到肩線 ${Math.max(...p.pose.slice(r[0], r[1] + 1).map(q => q.neck)).toFixed(1)} 公分，標準 ${T.body ? '12.5' : '9～10'}（${span(r)}）` });
    }
    return out;
  } },
  { id: '兩腳離地', judge(T) {
    const out = [];
    for (const [p, who] of people(T)) {
      const r = longest(runs(T.n, n => apart(T, n) && !(T.jump && who == '紅' && sec(n) > T.jump[0] - .12 && sec(n) < T.jump[1] + .1) && Math.min(p.joints[n][10][1], p.joints[n][11][1]) > .05));
      if (r && r[1] - r[0] >= 4) out.push({ bad: r[1] - r[0] >= 8, who: who + '方', t: sec(r[0]), text: `兩腳都沒踩到地（${span(r)}）` });
    }
    return out;
  } },
  { id: '腳滑', judge(T) {
    if (!T.people.every(p => p.toes?.length)) return null; // 頁面沒有擂台座標就量不準
    const out = [], WARN = 10, BAD = 25;
    for (const [p, who] of people(T)) ['左腳', '右腳'].forEach((name, j) => {
      const at = n => p.toes[n][j], up = n => p.pose[n].hip > .5; // 躺著、坐著時腳本來就會挪，不算
      const v = n => n > 0 && up(n) && at(n)[1] < .045 && at(n - 1)[1] < .045 ? Math.hypot(at(n)[0] - at(n - 1)[0], at(n)[2] - at(n - 1)[2]) * 100 : 0;
      const worst = peak(runs(T.n, n => v(n) > .8).map(r => { let d = 0; for (let n = r[0]; n <= r[1]; n++) d += v(n); return [d, r]; }));
      if (worst && worst[0] > WARN) out.push({ bad: worst[0] > BAD, who: who + name, t: sec(worst[1][0]), text: `貼著地滑了 ${worst[0].toFixed(0)} 公分（${span(worst[1])}）` });
    });
    return out;
  } },
  { id: '大腿絞住', judge(T) {
    const out = [];
    for (const [p, who] of people(T)) for (const s of ['Left', 'Right']) {
      const m = peak(p.twist[s + 'UpLeg'].flatMap(([t, swing], n) => swing > 150 ? [] : [[Math.abs(t), n]]));
      if (m && m[0] > 60) out.push({ bad: m[0] > 130, who: who + SIDE[s] + '大腿', t: sec(m[1]), text: `自轉 ${m[0].toFixed(0)} 度，近拍看髖部有沒有縮成一點` });
    }
    return out;
  } },
  { id: '腰扭壞', judge(T) {
    const out = [];
    for (const [p, who] of people(T)) { const m = peak(p.pose.map((q, n) => [q.waist, n])); if (m[0] > 60) out.push({ bad: m[0] > 80, who: who + '方腰', t: sec(m[1]), text: `肩膀和骨盆差 ${m[0].toFixed(0)} 度` }); }
    return out;
  } },
  { id: '手沒抓牢', judge(T) {
    const out = [];
    for (const [p, who] of people(T)) for (const s of ['Left', 'Right']) {
      const C = p.touch[s], slip = n => n >= 6 && Array.from({ length: 7 }, (_, k) => C[n - k]).every(c => c[0] < .03 && c[1] == C[n][1]) ? Array.from({ length: 6 }, (_, k) => len(sub(C[n - k].slice(2), C[n - k - 1].slice(2)))).reduce((a, b) => a + b) * 1000 : 0;
      const r = longest(runs(T.n, n => slip(n) > 60)); if (r && r[1] - r[0] >= 12) out.push({ bad: false, who: who + SIDE[s] + '手', t: sec(r[0]), text: `貼著對方卻在滑，最快每秒 ${Math.max(...Array.from({ length: r[1] - r[0] + 1 }, (_, k) => slip(r[0] + k))).toFixed(0)} 公分（${span(r)}）` });
    }
    return out;
  } },
  { id: '穿進對方', judge(T) {
    if (!T.skin) return null; const worst = {};
    for (const row of T.skin) for (const [who, part, deep] of row.in) if (deep > 4.5 && part * deep > (worst[who]?.score || 0)) worst[who] = { score: part * deep, part, deep, t: row.t };
    return Object.entries(worst).filter(([, w]) => w.part > .08).map(([who, w]) => ({ bad: /頭/.test(who) ? w.deep > 8.5 && w.part > .5 : w.deep > 10 && w.part > .3, who, t: w.t, text: `有 ${(w.part * 100).toFixed(0)}% 在對方身體裡，最深 ${w.deep.toFixed(0)} 公分` }));
  } },
  { id: '插進自己', judge(T) {
    if (!T.skin?.[0]?.self) return null; const worst = {}; // 自己的手插進自己的肚子、胸口、大腿
    for (const row of T.skin) for (const [who, part, deep] of row.self) if (part > .08 && deep > 2.5) { const w = worst[who] ||= { n: 0, score: 0 }; w.n++; if (part * deep > w.score) Object.assign(w, { score: part * deep, part, deep, t: row.t }); }
    return Object.entries(worst).map(([who, w]) => ({ bad: w.part > .2 && w.deep > 4, who, t: w.t, text: `有 ${(w.part * 100).toFixed(0)}% 插進自己身體，最深 ${w.deep.toFixed(0)} 公分（${w.n} 個時間點）` }));
  } },
  { id: '手腳插進身體', judge(T) {
    if (!T.skin?.[0]?.core) return null; const worst = {}; // 骨頭中線在身體裡的長度，和離外皮多深（公分）。貼身纏鬥時肉會互相壓進去，近拍看過 24 處：中線陷 3.5 公分以內看不出來
    for (const row of T.skin) for (const [who, into, cm, d] of row.core) { const w = worst[who + '|' + into] ||= { n: 0, cm: 0, deep: 0 }; w.n++; if (cm > 6 && d >= w.deep || cm > w.cm && !w.deep) { w.cm = cm; w.t = row.t; w.deep = cm > 6 ? d ?? 9 : 0; } }
    return Object.entries(worst).map(([k, w]) => ({ bad: w.cm > 6 && w.deep > 3.5, who: k.split('|')[0], t: w.t, text: `插進${k.split('|')[1]}身體 ${w.cm.toFixed(0)} 公分長${w.deep ? `、中線離外皮 ${w.deep.toFixed(1)} 公分` : ''}（${w.n} 個時間點）` }));
  } },
  { id: '手臂穿過腿', judge(T) {
    if (!T.cross) return null; // 兩根骨頭的中線幾乎碰到，就是整隻手臂穿過去
    return Object.entries(T.cross).map(([k, c]) => { const [i, arm, whose, leg] = k.split('|'); return { bad: c.d < .025, who: '紅藍'[i] + zh(arm), t: sec(c.t), text: `和${whose}的${zh(leg)}中線只差 ${(c.d * 100).toFixed(1)} 公分（${(c.n / 30).toFixed(2)} 秒）` }; });
  } },
  { id: '手腳互穿', judge(T) {
    const worst = {}, trunk = /Hips|Spine|Neck/;
    T.limbs.forEach((row, n) => row.forEach(([x, y, o]) => { const a = T.limbNames[x], b = T.limbNames[y]; if (trunk.test(a) || trunk.test(b)) return; const k = `紅${zh(a)}和藍${zh(b)}`; if (o > (worst[k]?.[0] || 6)) worst[k] = [o, n]; }));
    return Object.entries(worst).sort((a, b) => b[1][0] - a[1][0]).slice(0, 2).map(([who, [o, n]]) => ({ bad: false, who, t: sec(n), text: `重疊約 ${o.toFixed(0)} 公分` }));
  } },
  { id: '手臂穿過頭', judge(T) {
    // 兩人都站著時，上臂和對方頭頸重疊超過 6 公分的格數；前臂繞住脖子是正常纏抱，只提醒。躺著的裸絞、三角絞不算
    const count = {}, both = n => T.people.every(p => p.pose[n].hip > .5);
    T.limbs.forEach((row, n) => { if (both(n)) row.forEach(([x, y, o]) => {
      const a = T.limbNames[x], b = T.limbNames[y], arm = b == 'Neck' ? a : a == 'Neck' ? b : ''; if (o <= 6 || !/Arm$/.test(arm)) return;
      const c = count[`${b == 'Neck' ? '紅' : '藍'}${zh(arm)}`] ||= { n: 0, t: n, max: 0, upper: !/ForeArm/.test(arm) }; c.n++; c.max = Math.max(c.max, o);
    }); });
    return Object.entries(count).filter(([, c]) => c.n >= 12).map(([who, c]) => ({ bad: c.upper && c.n >= 24, who, t: sec(c.t), text: `和對方的頭重疊 ${(c.n / 60).toFixed(2)} 秒，最深約 ${c.max.toFixed(0)} 公分` }));
  } },
  { id: '陷進墊子', judge(T) {
    if (!T.skin) return null; const m = peak(T.skin.map(r => [-r.low[0] * 100, r.t, r.low[1]]));
    return m[0] > 4 ? [{ bad: m[0] > 7, who: zhWho(m[2]), t: m[1], text: `陷進墊子 ${m[0].toFixed(1)} 公分` }] : [];
  } },
  { id: '穿出籠面', judge(T) {
    if (!T.skin || T.wall == null) return null; const m = peak(T.skin.map(r => [r.out[0] * 100, r.t, r.out[1]])); // 鐵網最多凹 16 公分
    return m[0] > 14 ? [{ bad: m[0] > 16, who: zhWho(m[2]), t: m[1], text: `超出籠面 ${m[0].toFixed(0)} 公分` }] : [];
  } },
];
const BONE = { UpLeg: '大腿', Leg: '小腿', Foot: '腳', ToeBase: '腳尖', ForeArm: '前臂', Arm: '上臂', Shoulder: '肩', Hand: '手', Hips: '骨盆', Head: '頭', Neck: '脖子' };
function zh(b) { const s = /^Left/.test(b) ? '左' : /^Right/.test(b) ? '右' : '', r = b.replace(/^(Left|Right)/, ''); return s + (BONE[r] || (/^Hand/.test(r) ? '手指' : /Spine|LowerBack/.test(r) ? '軀幹' : r)); }
function zhWho(w) { return w ? w[0] + zh(w.slice(1)) : ''; }
