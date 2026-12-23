// 開本機伺服器和瀏覽器，載入試看頁：withPages(資料夾, 頁面檔名, 段名, 每段要做的事)
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), os = require('os');
const TYPES = { js: 'text/javascript', json: 'application/json', html: 'text/html', webp: 'image/webp', glb: 'model/gltf-binary' };
module.exports = async (dir, page, takes, fn) => {
  const root = path.resolve(dir);
  const server = http.createServer((q, r) => {
    const p = path.join(root, decodeURIComponent(q.url.split('?')[0]));
    if (!p.startsWith(root) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'content-type': TYPES[path.extname(p).slice(1)] || 'text/plain' }); r.end(fs.readFileSync(p));
  });
  await new Promise(ok => server.listen(0, '127.0.0.1', ok));
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const open = async () => {
    const g = await browser.newPage({ viewport: { width: 200, height: 200 } }); let err = '';
    g.on('pageerror', e => { err ||= e.message; });
    await g.goto(`http://127.0.0.1:${server.address().port}/${page}#clean`);
    await g.waitForFunction('window.READY', null, { timeout: 60000 }).catch(() => { throw Error(`${page} 載入失敗 ${err}`); });
    await g.evaluate('window.HOLD_ = 1'); return g;
  };
  try {
    const first = await open(), all = await first.evaluate('Object.keys(__g.MO.takes)');
    const bad = takes.filter(k => !all.includes(k)); if (bad.length) throw Error(`沒有這段：${bad}（有：${all.join(' ')}）`);
    const queue = [...(takes.length ? takes : all)], order = [...queue], done = {};
    const work = async g => { while (queue.length) { const k = queue.shift(); done[k] = await fn(g, k); } };
    const extra = Math.min(os.cpus().length, order.length) - 1;
    await Promise.all([work(first), ...Array.from({ length: extra }, () => open().then(work))]);
    return order.map(k => done[k]);
  } finally { await browser.close(); server.close(); }
};
