// 把每段動作的開頭和結尾、紅藍各一人，從他正前方拍上半身，拼成一張圖，專門看手。對手先藏起來才不會擋住。
//   node ends.cjs <試看頁資料夾> <輸出.jpg> [段名…]   T=0,.3 改成看指定秒數；A=偏幾度（預設 25）
const pages = require('./page.cjs');
const [dir, out, ...takes] = process.argv.slice(2), S = +(process.env.S || 260), A = +(process.env.A || 25), at = process.env.T ? process.env.T.split(',').map(Number) : null;
(async () => {
  const rows = await pages(dir, 'index.html', takes, async (g, k) => {
    await g.setViewportSize({ width: S, height: S });
    return [k, await g.evaluate(([k, S, A, at]) => {
      const G = __g, end = (G.MO.takes[k].n - 1) / 60, T = at || [0, end], c = document.createElement('canvas'), x = c.getContext('2d');
      c.width = S * T.length * 2; c.height = S; x.font = 'bold 14px sans-serif'; G.R.setSize(S, S); G.cam.aspect = 1; G.cam.clearViewOffset(); G.cam.updateProjectionMatrix();
      T.forEach((t, a) => [0, 1].forEach(i => {
        G.set(k, t, 0); G.F.forEach((f, j) => { f.o.visible = j == i; }); if (G.SB.userData.side) G.SB.userData.side.forEach(y => { y.visible = false; });
        // 胸口正面：兩肩連線和脊椎的外積
        const p = b => G.at(G.F[i], b).clone(), up = p('Neck').sub(p('Hips')).normalize(), f = p('LeftArm').sub(p('RightArm')).cross(up).normalize();
        const v = f.clone().applyAxisAngle(up, A / 57.3), q = p('Neck').addScaledVector(f, .1), d = 1.0 / Math.tan(G.cam.fov * Math.PI / 360) / 2;
        G.cam.position.copy(q).addScaledVector(v, d); if (G.cam.position.y < .15) G.cam.position.y = .15; if (Math.abs(v.y) > .8) G.cam.up.copy(up); else G.cam.up.set(0, 1, 0); G.cam.lookAt(q); G.cam.up.set(0, 1, 0);
        G.R.render(G.SB, G.cam); const X = (a * 2 + i) * S; x.drawImage(G.R.domElement, X, 0, S, S); x.fillStyle = '#fff'; x.fillText(`${k} ${t.toFixed(2)} ${'紅藍'[i]}`, X + 5, 16);
      }));
      G.F.forEach(f => { f.o.visible = true; }); return c.toDataURL('image/jpeg', .9);
    }, [k, S, A, at])];
  });
  const b = await require('playwright').chromium.launch(), g = await b.newPage(), cols = +(process.env.C || 2);
  const r = await g.evaluate(async ([L, cols]) => {
    const I = await Promise.all(L.map(s => new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.src = s; }))), w = I[0].width, h = I[0].height, c = document.createElement('canvas');
    c.width = w * cols; c.height = h * Math.ceil(I.length / cols); I.forEach((i, n) => c.getContext('2d').drawImage(i, n % cols * w, (n / cols | 0) * h)); return c.toDataURL('image/jpeg', .9);
  }, [rows.map(r => r[1]), cols]);
  require('fs').writeFileSync(out, Buffer.from(r.split(',')[1], 'base64')); await b.close();
})();
