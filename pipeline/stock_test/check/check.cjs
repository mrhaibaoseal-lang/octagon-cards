// 動畫交件檢查，一個指令跑完全部項目，每段列出過或不過。
//   node check.cjs <試看頁資料夾> [段名…] [--page r.html] [--fast] [--save 量測.json]
// 有任何一條不過，結束碼是 1；跑不起來是 2。
const path = require('path'), fs = require('fs'), RULES = require('./rules.cjs');
const mine = (T, L) => (T.solo && L ? L.filter(x => x.who[0] != '藍' && x.who != '兩人' && !/對方|對手/.test(x.text)) : L); // 單人段：頁面裡藏著的第二個人不算
const report = (data, more = []) => { // more：gate.cjs 加的規則
  let failed = 0;
  for (const T of data) {
    const rows = [...RULES, ...more].map(r => [r.id, mine(T, r.judge(T))]), bad = rows.filter(([, L]) => L && L.some(x => x.bad)).length, look = rows.flatMap(([, L]) => L || []).filter(x => !x.bad).length;
    if (bad) failed++;
    console.log(`\n${bad ? '✗ 不過' : '✓ 過'}  ${T.take}（${(T.n / 60).toFixed(1)} 秒）${bad ? `：${bad} 項不過` : ''}${look ? `，${look} 處要近拍看` : ''}`);
    for (const [id, L] of rows) for (const x of L || []) if (x.bad) console.log(`  ✗ ${id}｜${x.who} ${x.t.toFixed(2)} 秒｜${x.text}`);
    for (const [id, L] of rows) { const M = (L || []).filter(x => !x.bad); if (M.length) console.log(`  △ ${id}：${M.map(x => `${x.who} ${x.t.toFixed(2)} 秒 ${x.text}`).join('；')}`); }
    const skipped = rows.filter(([, L]) => !L).map(([id]) => id); if (skipped.length) console.log(`  － 沒檢查：${skipped.join('、')}`);
  }
  console.log(`\n${data.length} 段，${data.length - failed} 段過，${failed} 段不過。`);
  console.log('工具看不出來的還是要用眼睛看：手型、力量感、降伏有沒有真的扣住、拳腳有沒有打到、抓鐵網、模型是不是定案版。');
  return failed;
};
const main = async () => {
  const args = process.argv.slice(2), opt = { page: 'index.html' }, rest = [];
  while (args.length) { const a = args.shift(); if (a == '--page') opt.page = args.shift(); else if (a == '--save') opt.save = args.shift(); else if (a == '--fast') opt.fast = 1; else if (a.startsWith('--')) throw Error('不認得 ' + a); else rest.push(a); }
  const [dir, ...takes] = rest; if (!dir) throw Error('用法：node check.cjs <試看頁資料夾或量測.json> [段名…] [--page r.html] [--fast] [--save 量測.json]');
  let data;
  if (dir.endsWith('.json')) { data = JSON.parse(fs.readFileSync(dir)); if (takes.length) data = data.filter(T => takes.includes(T.take)); if (!data.length) throw Error('量測檔裡沒有這些段'); }
  else data = await require('./page.cjs')(dir, opt.page, takes, async (g, k) => {
    if (!await g.evaluate('!!window.measureTake')) await g.addScriptTag({ path: path.join(__dirname, 'measure.js') });
    return g.evaluate(([k, skin]) => window.measureTake(k, { skin }), [k, opt.fast ? 0 : .2]);
  });
  // 算出 NaN 時每條規則都會默默放過，所以先擋下來
  for (const T of data) if (!T.people.every(p => p.joints.flat(2).every(Number.isFinite))) throw Error(T.take + ' 的骨架位置算不出來（NaN），頁面或動作檔有錯');
  if (opt.save) fs.writeFileSync(opt.save, JSON.stringify(data));
  return report(data);
};
module.exports = { report };
if (require.main === module) main().then(n => process.exit(n ? 1 : 0), e => { console.error('檢查沒跑成：' + e.message); process.exit(2); });
