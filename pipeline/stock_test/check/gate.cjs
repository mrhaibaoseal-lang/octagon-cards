// 動畫總關卡：一個指令跑完全部檢查，還會自動修、出「合不合理」的看圖單。有 ✗ 就不能給使用者看。
//   node gate.cjs [段名…] [--takes 動作.json] [--add 烘好的takes.json] [--site 試看頁資料夾] [--fix 修好.json] [--old 修正前.json] [--sheet 資料夾] [--fast]
// 沒給 --site 用專案檔案裡的標準身體檢查頁；--add 把 keyed/run.py 烘好的段落（不加 _m 也可以）放進去檢查。
const fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process');
const RULES = require('./rulesbody.cjs'), BASE = require('./rules.cjs'), { report } = require('./check.cjs'), pages = require('./page.cjs'), sheet = require('./sheet.cjs');
const PAGE = '/mnt/project-files/gameplay/自動檢查關卡/標準身體檢查頁.tgz', NB = path.join(__dirname, '../newbody_takes'), R3 = v => Math.round(v * 1e4) / 1e4;
const read = f => JSON.parse(fs.readFileSync(f)), py = (f, a) => execFileSync('python3', [path.join(__dirname, f), ...a], { maxBuffer: 1 << 28, env: { ...process.env, OMP_NUM_THREADS: '1', OPENBLAS_NUM_THREADS: '1' }, stdio: ['ignore', 'pipe', 'inherit'] }).toString();
const SEEN = read(path.join(__dirname, 'seen.json'))['看過'];
for (const r of [...BASE, ...RULES]) { const j = r.judge; r.judge = T => { const L = j(T); return L && L.map(x => { const s = x.bad && SEEN.find(([k, id, who, t]) => k == T.take && id == r.id && who == x.who && Math.abs(t - x.t) < .35); return s ? { ...x, bad: false, text: x.text + `（看過：${s[4]}）` } : x; }); }; }
const opt = {}, takes = []; for (const a = process.argv.slice(2); a.length;) { const x = a.shift(); if (x == '--fast') opt.fast = 1; else if (x.startsWith('--')) { if (!/^--(takes|add|site|fix|old|sheet)$/.test(x) || !a.length) throw Error('不認得 ' + x); opt[x.slice(2)] = a.shift(); } else takes.push(x); }

/* 準備一份臨時的試看頁：原本的檔案用連結，只有動作檔是新的 */
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'gate-')), site = path.join(tmp, 'site'); fs.mkdirSync(site);
if (!opt.site) { const c = path.join(os.tmpdir(), 'gate-page-' + Math.round(fs.statSync(PAGE).mtimeMs / 1e3)); if (!fs.existsSync(c + '/index.html')) { fs.mkdirSync(c, { recursive: true }); execFileSync('tar', ['xzf', PAGE, '-C', c]); } opt.site = c; }
for (const f of fs.readdirSync(opt.site)) if (f != 'duo_takes.json') fs.symlinkSync(path.resolve(opt.site, f), path.join(site, f));
if (!fs.existsSync(site + '/nb_m.json')) throw Error('這個試看頁不是標準身體，手臂變形會量不準；不要給 --site，改用 --add 把動作放進標準身體檢查頁');
const FILE = site + '/duo_takes.json', load = d => fs.writeFileSync(FILE, JSON.stringify(d)); let data = read(opt.takes || opt.site + '/duo_takes.json');
if (opt.add) { const A = read(opt.add), names = takes.length ? takes : Object.keys(A.takes); if (String(A.bones) != String(data.bones)) throw Error('骨架不一樣'); names.forEach((k, i) => { const n = data.takes[k] || /_[mt]$/.test(k) ? k : k + '_m', T = A.takes[k] || A.takes[k.replace(/_m$/, '')]; if (!T) throw Error('烘好的檔案裡沒有 ' + k); data.takes[n] = { who: ['m', 't'], floor: 0, ...T }; names[i] = n; }); if (!takes.length) takes.push(...names); takes.splice(0, takes.length, ...names); }
load(data); const all = takes.length ? takes : Object.keys(data.takes), GLB = [site + '/m.glb', site + '/t.glb'];
execFileSync('python3', [NB + '/upright.py'], { env: { ...process.env, UP: site, OUT: tmp + '/upright.json' } });

const inject = async (g, f, name) => { if (!await g.evaluate(n => !!window[n], name)) await g.addScriptTag({ path: path.join(__dirname, f) }); };
let P; const bones = async ks => Object.fromEntries(await P.run(ks, async (g, k) => { await inject(g, 'bones.js', 'dumpBones'); return [k, JSON.parse(await g.evaluate(k => JSON.stringify(dumpBones(k)), k))]; }));
const save = (n, v) => { const f = path.join(tmp, n); fs.writeFileSync(f, JSON.stringify(v)); return f; };

const some = (d, ks) => Object.fromEntries(ks.map(k => [k, d.takes[k]]));
const measureAll = async (ks, old) => {
  const M = JSON.parse(py('motion.py', [save('bones.json', some({ takes: B }, ks)), FILE, tmp + '/upright.json', ...GLB, ...(old ? [save('old.json', old)] : [])]));
  const out = await P.run(ks, async (g, k) => {
    await inject(g, 'body.js', 'measureBody'); await inject(g, 'measure.js', 'measureTake');
    const body = await g.evaluate(k => measureBody(k, 3), k), T = await g.evaluate(([k, s]) => measureTake(k, { skin: s }), [k, opt.fast ? 0 : .05]); return { ...T, body, motion: M[k] };
  });
  for (const T of out) { T.solo = data.takes[T.take].solo; RULES.contact(T, data.takes[T.take]); }
  return Object.fromEntries(out.map(T => [T.take, T]));
};
/* 一條手臂有多糟：每條不過的規則算 10 分，再加上陷進身體的公分數。penfix 修完分數沒降就不採用 */
const armCost = (T, i, S) => {
  const who = '紅藍'[i] + (S == 'Left' ? '左' : '右'), mine = w => w.startsWith(who) && /^..(手|前臂|上臂|肩|$)/.test(w);
  let c = 0; for (const r of [...BASE, ...RULES]) for (const x of r.judge(T) || []) if (x.bad && mine(x.who)) c += 10;
  for (const row of T.skin || []) for (const [w, , cm, d] of row.core) if (mine(w) && cm > 3) c += Math.max(0, d - 1.5);
  return c;
};
const fails = T => [...BASE, ...RULES].flatMap(r => r.judge(T) || []).filter(x => x.bad).length;
const SKIP = new Set(/KEEP = set\('([^']+)'/.exec(fs.readFileSync(path.join(__dirname, 'armfix.py'), 'utf8'))[1].split(' '));
let B; (async () => {
  P = await pages.keep(site, 'index.html', 2); // 分頁再多記憶體不夠
  B = await bones(all); let old = null, T;
  if (opt.old) { const O = read(opt.old), ks = all.filter(k => O.takes[k]); if (ks.length) { await P.load(some(O, ks)); old = await bones(ks); await P.load(some(data, ks)); } } else if (opt.fix) old = { ...B };
  const put = async (f, ch) => { data = read(f); load(data); await P.load(some(data, ch)); Object.assign(B, await bones(ch)); }, changed = log => [...new Set(log.split('\n').filter(l => l.startsWith('改了')).flatMap(l => l.split(' ').slice(1)))].filter(Boolean);
  const keepBetter = async (ks, before, what) => { // 不過的項目變少才採用，不然整段退回
    const N = await measureAll(ks, old), back = []; for (const k of ks) { const a = fails(T[k]), b = fails(N[k]); console.log(`${b < a ? '採用' : '退回'} ${k} ${what}：不過的 ${a} → ${b} 項`); if (b < a) T[k] = N[k]; else { back.push(k); data.takes[k] = before.takes[k]; } }
    if (back.length) { load(data); await P.load(some(data, back)); Object.assign(B, await bones(back)); }
  };
  if (opt.fix) {
    for (let r = 1; r <= 2; r++) { // 角度：手臂 → 腳踝 → 拳頭，最多兩輪
      const a = path.join(tmp, `a${r}.json`), b = path.join(tmp, `b${r}.json`), c = path.join(tmp, `c${r}.json`), bf = save('bones.json', B), log = py('armfix.py', [FILE, bf, ...GLB, a, ...all]) + py('legfix.py', [a, bf, tmp + '/upright.json', ...GLB, c, ...all]) + py('wristfix.py', [c, bf, ...GLB, b, ...all]);
      const ch = changed(log); console.log(`角度第 ${r} 輪\n` + log.trim()); if (!ch.length) break; await put(b, ch);
    }
    T = await measureAll(all, old);
    const no = {}; for (let r = 1; r <= 4; r++) { // 穿模：手臂推出來，有變好才採用
      const L = all.filter(k => !SKIP.has(k) && !data.takes[k].solo).flatMap(k => [0, 1].flatMap(i => ['Left', 'Right'].filter(S => T[k].skin.some(row => row.core.some(([w, , cm, d]) => cm > 6 && d > 3.5 && w.startsWith('紅藍'[i] + (S == 'Left' ? '左' : '右')) && !/腿/.test(w))) || (T[k].skin.some(row => row.low[0] < -.07 && row.low[1].startsWith('紅藍'[i] + S) && /Arm|Hand/.test(row.low[1])))).map(S => [k, i, S]))).filter(x => (no[x] || 0) < 2); // 退回兩次就不再試，要手動重擺
      if (!L.length) break; const ks = [...new Set(L.map(x => x[0]))], sk = path.join(tmp, 'skin'), before = data, B0 = some({ takes: B }, ks), out = path.join(tmp, `p${r}.json`); fs.mkdirSync(sk, { recursive: true });
      await P.run(ks, async (g, k) => { await inject(g, 'measure.js', 'windField'); await inject(g, 'skin.js', 'dumpSkin'); fs.writeFileSync(`${sk}/${k}.json`, await g.evaluate(([k, a]) => JSON.stringify(dumpSkin(k, a)), [k, L.filter(x => x[0] == k).map(x => x.slice(1))])); });
      console.log(`穿模第 ${r} 輪`); const why = py('penfix.py', [FILE, save('bones.json', B), sk, ...GLB, out, L.map(x => x.join(':')).join(',')]).split('\n'); await put(out, ks); const N = await measureAll(ks, old), back = new Set(); let ok = 0;
      for (const [k, i, S] of L) { const a = armCost(T[k], i, S), b = armCost(N[k], i, S), good = b < a - 1, w = `${k} ${'紅藍'[i]}${S == 'Left' ? '左' : '右'}`; console.log(`${good ? '採用' : '退回'} ${why.find(l => l.startsWith(w)) || w}｜${a.toFixed(0)} → ${b.toFixed(0)} 分`); if (good) { ok++; continue; }
        no[[k, i, S]] = (no[[k, i, S]] || 0) + 1; back.add(k); const q = data.takes[k].f[i].q, q0 = before.takes[k].f[i].q, nb = data.bones.length; data.bones.forEach((n, j) => { if ([S + 'Shoulder', S + 'Arm', S + 'ForeArm', S + 'Hand'].includes(n.replace('mixamorig', ''))) for (let f = 0; f < data.takes[k].n; f++) for (let e = 0; e < 4; e++) q[(f * nb + j) * 4 + e] = q0[(f * nb + j) * 4 + e]; }); }
      Object.assign(T, N); if (back.size) { load(data); await P.load(some(data, [...back])); Object.assign(B, await bones([...back])); Object.assign(T, await measureAll([...back], old)); }
      if (!ok) break;
    }
    { // 手跟著對方身體走卻浮著：把手貼上去。沒貼近、或多了不過的項目就退回
      const rule = RULES.find(r => r.id == '手浮著沒貼到'), list = (T, k) => rule.judge(T[k]) || [], L = all.filter(k => !SKIP.has(k) && !data.takes[k].solo).flatMap(k => list(T, k).map(x => { const i = '紅藍'.indexOf(x.who[0]), S = x.who[1] == '左' ? 'Left' : 'Right'; return [k, i, S, x.span, T[k].body.map(f => [f.t, ...f.people[i].gap[S]])]; }));
      if (L.length) { const ks = [...new Set(L.map(x => x[0]))], out = path.join(tmp, 'touch.json'), before = data, why = py('touchfix.py', [FILE, ...GLB, out, save('gap.json', L)]).split('\n'); await put(out, ks); const N = await measureAll(ks, old), back = [];
        for (const k of ks) { const sum = T => +list(T, k).reduce((s, x) => s + x.span[1] - x.span[0], 0).toFixed(2), a = [fails(T[k]), sum(T)], b = [fails(N[k]), sum(N)], ok = b[0] <= a[0] && b[1] < a[1]; console.log(`${ok ? '採用' : '退回'} ${k} 手貼到對方：浮著 ${a[1]} → ${b[1]} 秒，不過的 ${a[0]} → ${b[0]} 項｜${why.filter(l => l.startsWith(k)).map(l => l.slice(k.length + 1)).join('、')}${ok ? '' : '｜' + list(N, k).map(x => x.who + x.text).join('、')}`); if (ok) T[k] = N[k]; else { back.push(k); data.takes[k] = before.takes[k]; } }
        if (back.length) { load(data); await P.load(some(data, back)); Object.assign(B, await bones(back)); } }
    }
    { // 手抽動：那幾格抹平一點，沒變好就退回
      const L = all.filter(k => !SKIP.has(k)).flatMap(k => (BASE.find(r => r.id == '手抽動').judge(T[k]) || []).filter(x => x.bad && !(data.takes[k].solo && x.who[0] == '藍')).map(x => [k, '紅藍'.indexOf(x.who[0]), x.who[1] == '左' ? 'Left' : 'Right', x.t.toFixed(3)]));
      if (L.length) { const ks = [...new Set(L.map(x => x[0]))], out = path.join(tmp, 's.json'), before = data; py('smooth.py', [FILE, out, L.map(x => x.join(':')).join(',')]); await put(out, ks); await keepBetter(ks, before, '抹平抽動'); }
    }
    { // 腳掌陷進墊子：抬腳踝、彎膝蓋
      const L = all.filter(k => !SKIP.has(k)).flatMap(k => [0, 1].flatMap(i => ['Left', 'Right'].map(S => [k, i, S, T[k].skin.filter(r => r.low[0] < -.045 && r.low[1].startsWith('紅藍'[i] + S) && /Foot|Toe/.test(r.low[1]))]))).filter(x => x[3].some(r => r.low[0] < -.07)).map(([k, i, S, R]) => [k, i, S, Array.from({ length: data.takes[k].n }, (_, n) => Math.max(0, ...R.filter(r => Math.abs(r.t - n / 60) < .12).map(r => -r.low[0] - .02)))]);
      if (L.length) { const ks = [...new Set(L.map(x => x[0]))], out = path.join(tmp, 'foot.json'), before = data; py('footfix.py', [FILE, ...GLB, out, save('need.json', L)]); await put(out, ks); await keepBetter(ks, before, '抬腳掌'); }
    }
    { // 陷進墊子：那個人整個抬高一點點，前後慢慢帶進去；沒變好就退回
      const deep = T => [0, 1].map(i => T.skin.filter(r => r.low[0] < -.045 && r.low[1][0] == '紅藍'[i])), ks = all.filter(k => !SKIP.has(k) && T[k].skin.some(r => r.low[0] < -.07)), was = {};
      for (const k of ks) { const D = data.takes[k]; was[k] = D.f.map(f => [...f.p]); deep(T[k]).forEach((L, i) => { if (!L.length) return; const need = Array.from({ length: D.n }, (_, n) => Math.max(0, ...L.filter(r => Math.abs(r.t - n / 60) < .16).map(r => -r.low[0] - .035))), g = 9; for (let n = 0; n < D.n; n++) { let s = 0, w = 0; for (let e = -g; e <= g; e++) { const q = Math.exp(-e * e / 32); s += q * need[Math.max(0, Math.min(D.n - 1, n + e))]; w += q; } D.f[i].p[n * 3 + 1] = R3(D.f[i].p[n * 3 + 1] + Math.min(.12, s / w)); } }); }
      if (ks.length) { load(data); await P.load(some(data, ks)); Object.assign(B, await bones(ks)); const N = await measureAll(ks, old), back = []; for (const k of ks) { const a = fails(T[k]), b = fails(N[k]); console.log(`${b < a ? '採用' : '退回'} ${k} 抬離墊子：不過的 ${a} → ${b} 項`); if (b < a) T[k] = N[k]; else { back.push(k); data.takes[k].f.forEach((f, i) => { f.p = was[k][i]; }); } } if (back.length) { load(data); await P.load(some(data, back)); Object.assign(B, await bones(back)); } }
    }
    fs.copyFileSync(FILE, opt.fix);
  } else T = await measureAll(all, old);
  const M = Object.fromEntries(all.map(k => [k, T[k].motion])), bad = report(all.map(k => T[k]), RULES);
  if (opt.sheet) await sheet(P, all, data, M, opt.sheet);
  await P.close(); process.exitCode = bad ? 1 : 0;
})().catch(async e => { await P?.close(); process.exitCode = 2; console.error('檢查沒跑成：' + (e.stack || e)); }).finally(() => fs.rmSync(tmp, { recursive: true, force: true }));
