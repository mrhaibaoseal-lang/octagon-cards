// 讓試看頁自己從頭播到尾（不是跳到某一秒），用假時鐘每格 1/60 秒，列出每段實際播多久。node live.cjs <試看頁資料夾> [段名…]
// 播不完、倒退、撞擊停頓超過 0.15 秒會標 ✗，結束碼 1。頁面要提供 TICK_(秒) 和 NOW_()，見 grap.js 最後幾行
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const MT = { js: 'text/javascript', json: 'application/json', html: 'text/html', webp: 'image/webp', glb: 'model/gltf-binary' };
const [dir, ...K] = process.argv.slice(2);
(async () => {
  const s = http.createServer((q, r) => { const u = q.url.split('?')[0], p = path.join(dir, u == '/' ? 'index.html' : u); if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MT[path.extname(p).slice(1)] || 'text/plain' }); r.end(fs.readFileSync(p)); }).listen(0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), g = await b.newPage({ viewport: { width: 200, height: 160 } }); let bad = 0;
  g.on('pageerror', e => { bad = 1; console.log('✗ 頁面錯誤', e.message); });
  await g.goto(`http://localhost:${s.address().port}/`); await g.waitForFunction('window.READY', null, { timeout: 90000 });
  for (const k of K.length ? K : await g.evaluate(() => Object.keys(__g.MO.takes))) {
    const o = await g.evaluate(k => {
      window.STEP_ = 1; window.HOLD_ = 0; const L = (__g.MO.takes[k].n - 1) / 60 + 1.1; document.querySelector(`[data-t="${k}"]`).click();
      let n = 0, p = 0, end = 0, back = 0, run = 0, worst = 0; const at = [];
      while (n < 60 * 15) { TICK_(1 / 60); n++; const v = NOW_(); if (v < p - .5) { end = 1; break; } if (v < p - 1e-6) back++; if (v - p < .012) { run++; if (run == 1) at.push(p.toFixed(2)); worst = Math.max(worst, run); } else run = 0; p = v; }
      return { L, T: n / 60, end, back, at, worst: worst / 60 };
    }, k), e = !o.end || o.back || o.worst > .15; bad |= e;
    console.log(e ? '✗' : '✓', k, `動作含收尾 ${o.L.toFixed(2)} 秒，實際播 ${o.T.toFixed(2)} 秒，最長停頓 ${o.worst.toFixed(2)} 秒`, o.end ? '' : '播不完', o.back ? `倒退 ${o.back} 格` : '', o.at.length ? '停頓在 ' + o.at.join('、') : '');
  }
  await b.close(); s.close(); process.exit(bad ? 1 : 0);
})();
