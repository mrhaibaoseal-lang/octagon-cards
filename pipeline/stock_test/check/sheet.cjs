// 「合不合理」看圖單：每段挑關鍵瞬間（開頭、蓄力、打中、收回、結尾；沒有打擊的平均挑六格），兩個人各從兩個角度近拍，配要逐題回答的問題。
const fs = require('fs'), path = require('path');
const ASK = `每一格、兩個人都要逐題答得出來，答不出來或答案不合理＝不過，數字全過也一樣：
1. 真人的身體做得到嗎？關節角度、扭轉、粗細、凹陷、皮膚有沒有怪的地方。
2. 真的選手這一刻會這樣擺嗎？拳頭、手肘、手腕為什麼在這裡？
3. 出力的人：用哪個拳面（或肘、膝、腳的哪裡）打？力從哪裡來（腳、髖、胸有沒有轉）？從這個姿勢使得上力嗎？
4. 另一隻手在做什麼（護臉、抓、撐、壓）？沒有目的就不對。
5. 被打、被壓的人：有沒有反應？手在防什麼？頭、胸、骨盆、腳有沒有跟著受力？
6. 跟參考影片同一瞬間、同一個鏡頭角度比：招式一樣嗎？方向、高度、距離差多少？（填影片編號和秒數）
7. 符合 UFC 規則嗎？（不抓鐵網、不打後腦、不踢膝倒地的人的頭…）`;
module.exports = async (P, takes, data, M, dir) => {
  fs.mkdirSync(dir, { recursive: true }); const W = 340, note = [];
  const moments = k => { const D = data.takes[k], end = (D.n - 2) / 60, p = M[k]._punch, H = (D.hits || []).map(h => (Array.isArray(h) ? h[0] : h.t)); let L = H.flatMap(t => [[p.find(x => x.t == t)?.windup ?? Math.max(0, t - .18), '蓄力'], [t, '打中'], [Math.min(end, t + .3), '收回']]); if (!L.length) L = [0, .2, .4, .6, .8, 1].map((q, i) => [q * end, `第${i + 1}格`]); else L = [[0, '開頭'], ...L, [end, '結尾']]; return L.slice(0, 11); };
  await P.run(takes, async (g, k) => {
    await g.setViewportSize({ width: W, height: W }); const L = moments(k);
    const b = await g.evaluate(([k, L, W, solo]) => {
      const G = __g; if (G.style) G.style(3); const c = document.createElement('canvas'), R = solo ? 2 : 4; c.width = W * L.length; c.height = W * R; const x = c.getContext('2d'); x.font = 'bold 15px sans-serif'; G.R.setSize(W, W);
      L.forEach(([t, name], i) => { for (let r = 0; r < R; r++) { G.set(k, t, 0); const w = r >> 1, a = G.at(G.F[w], 'Spine2'), l = G.at(G.F[w], 'LeftArm').sub(G.at(G.F[w], 'RightArm')), az = Math.atan2(-l.z, l.x) + (r % 2 ? 2.2 : -.6), e = a.y < .5 ? .75 : .2, d = 1.35 / Math.tan(G.cam.fov * Math.PI / 360) / 2; // 一張偏正面、一張偏背側
        G.cam.aspect = 1; G.cam.clearViewOffset(); G.cam.near = .05; G.cam.position.set(a.x + Math.sin(az) * Math.cos(e) * d, a.y + Math.sin(e) * d, a.z + Math.cos(az) * Math.cos(e) * d); G.cam.updateProjectionMatrix(); G.cam.lookAt(a); const S = G.SB?.userData?.side; if (S) S.forEach(y => { y.visible = false; });
        G.sync(); x.drawImage(G.R.domElement, i * W, r * W, W, W); x.fillStyle = '#ff0'; x.fillText(`${'紅藍'[w]} ${name} ${t.toFixed(2)}`, i * W + 6, r * W + 18); } });
      return c.toDataURL('image/jpeg', .88); }, [k, L, W, !!data.takes[k].solo]);
    fs.writeFileSync(path.join(dir, k + '.jpg'), Buffer.from(b.split(',')[1], 'base64')); note.push(`## ${k} ${data.takes[k].name || ''}\n${M[k]._punch.map(p => `- ${p.who} ${p.t.toFixed(2)} 秒：${p.text}`).join('\n')}\n- 答：`);
  });
  fs.writeFileSync(path.join(dir, '判斷題.md'), ASK + '\n\n' + note.sort().join('\n\n') + '\n'); console.log(`看圖單在 ${dir}（每段一張圖，加 判斷題.md）`);
};
