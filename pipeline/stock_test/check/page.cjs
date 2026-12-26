// 開本機伺服器和瀏覽器，載入試看頁：pages(資料夾, 頁面檔名, 段名, 每段要做的事)。
// 載入一次要十幾秒，要連續做好幾件事就用 pages.keep(資料夾, 頁面檔名, 幾個分頁)，回來的 run 可以一直用，最後 close。
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), os = require('os');
const TYPES = { js: 'text/javascript', json: 'application/json', html: 'text/html', webp: 'image/webp', glb: 'model/gltf-binary' };
const start = async (dir, page) => {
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
  return { open, close: async () => { await browser.close(); server.close(); } };
};
const keep = async (dir, page, tabs) => {
  const B = await start(dir, page);
  try {
    const T = [await B.open()], all = await T[0].evaluate('Object.keys(__g.MO.takes)'); let more = null;
    return { all, close: B.close,
      load: async takes => { await more; await Promise.all(T.map(g => g.evaluate(t => { Object.assign(__g.MO.takes, t); }, takes))); }, // 換掉頁面裡的動作
      run: async (takes, fn) => {
        const bad = takes.filter(k => !all.includes(k)); if (bad.length) throw Error(`沒有這段：${bad}（有：${all.join(' ')}）`);
        const queue = [...(takes.length ? takes : all)], order = [...queue], done = {}, work = async g => { while (queue.length) { const k = queue.shift(); done[k] = await fn(g, k); } };
        const n = Math.min(tabs, order.length); more = Promise.all(Array.from({ length: Math.max(0, n - T.length) }, () => B.open().then(g => T.push(g)))); await more;
        await Promise.all(T.slice(0, n).map(work)); return order.map(k => done[k]);
      } };
  } catch (e) { await B.close(); throw e; }
};
module.exports = async (dir, page, takes, fn) => { const P = await keep(dir, page, os.cpus().length); try { return await P.run(takes, fn); } finally { await P.close(); } };
module.exports.keep = keep;
