/* 選手檢視：單人轉圈看，或跟 Topuria 面對面比體型 */
C.minAzimuthAngle = -Infinity; C.maxAzimuthAngle = Infinity; C.minPolarAngle = .9; C.maxPolarAngle = 1.6; C.minDistance = .8;
const S0 = arena(true), L = new GLTFLoader(), P = ['Shorts', 'GloveL', 'GloveR'], js = f => fetch('./' + f).then(r => r.json()), GAPX = .72, mix = [];
{ const back = new THREE.Mesh(new THREE.CylinderGeometry(12.5, 12.5, 12, 40, 1, true), new THREE.MeshBasicMaterial({ color: '#2a1740', side: 1 })); back.position.y = 3; S0.add(back); }
const RING = []; S0.traverse(o => { if (o.isMesh && Math.hypot(o.position.x, o.position.z) > 3) RING.push(o); }); const clear = () => { const dx = cam.position.x - C.target.x, dz = cam.position.z - C.target.z; RING.forEach(o => o.visible = (o.position.x - C.target.x) * dx + (o.position.z - C.target.z) * dz < 0); };   // 擋在鏡頭前的籠子先藏起來
const load = async (k, side, s, sc, x) => { const all = await Promise.all([L.loadAsync(`./${k}.glb`), js(`${k}_rest.json`), ...['BodyH', 'BodyS', 'Head' + side, ...P.flatMap(p => [p + side + 'H', p + side + 'S']), 'Eye'].map(n => tex(k + '_' + n))]);
  const [g, rest, bh, bs, hd, sh, ss, lh, ls, rh, rs, eye] = all, NB = fixNeck(g.scene, rest, [bh, bs]);
  const M = { Body: bold2(bh, bs, s, '7.'), Head: headMat(hd, s, NB), Shorts: bold2(sh, ss, s, '3.', 0), GloveL: bold2(lh, ls, s, '3.', 1), GloveR: bold2(rh, rs, s, '3.', 1), Eye_L: new THREE.MeshBasicMaterial({ map: eye }), PipingL: bold({ color: s > 0 ? 0x8e1a26 : 0x1c4494 }, s), Tufts: bold({ color: 0x241a26 }, s, 1) }; M.Eye_R = M.Eye_L; M.PipingR = M.PipingL;
  const w = new THREE.Group(); g.scene.traverse(o => { if (o.isMesh) { o.material = M[o.material.name.replace(/_$/, '')]; o.frustumCulled = false; } }); w.add(g.scene); w.scale.set(...sc); w.rotation.y = 64 * Math.PI / 180 * s; const r = new THREE.Group(); r.add(w); r.position.x = x; S0.add(r);
  const m = new THREE.AnimationMixer(g.scene); m.clipAction(g.animations[0]).play(); m.setTime(s > 0 ? 0 : 1.3); mix.push(m); return r; };
/* az：0＝鏡頭在他正前方 */
const VIEWS = [['正面', 0, .92, 2.1], ['斜前', 38, .92, 2.1], ['側面', 90, .92, 2.1], ['背面', 180, .92, 2.1], ['上半身', 22, 1.38, 1.0], ['短褲', 25, .74, .95], ['和 Topuria 比', null, .92, 2.25]];
let vi = 1, T_, M_, ready = 0;
const go = i => { vi = i; const [, az, y, h] = VIEWS[i], duo = az === null; T_.visible = duo; cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); const a = duo ? 0 : (-64 + az) * Math.PI / 180, w = duo ? 2.7 : 1.15 * h / 2.1, f = Math.tan(cam.fov * Math.PI / 360), d = Math.max(h / .8, w / cam.aspect) / 2 / f, x = duo ? 0 : GAPX;
  C.target.set(x, y - h * .05, 0); cam.position.set(x + Math.sin(a) * d, y + d * .05, Math.cos(a) * d); C.maxDistance = Math.max(12, d * 1.2); C.update(); $('views').innerHTML = VIEWS.map((v, k) => `<button data-v="${k}" aria-pressed="${k == i}">${v[0]}</button>`).join(''); };
$('views').addEventListener('click', e => { const b = e.target.closest('button'); if (b && ready) go(+b.dataset.v); });
const size = () => { R.setSize(innerWidth, innerHeight, false); if (ready) go(vi); }; addEventListener('resize', size); size();
Promise.all([load('t', 'L', 1, [.912, .929, .925], -GAPX), load('m', 'R', -1, [.94, .97, .95], GAPX)]).then(([t, m]) => { T_ = t; M_ = m; ready = 1; go(vi); $('load').remove(); window.__v = { go, draw: () => (clear(), R.render(S0, cam)) }; window.READY = 1; }).catch(e => { $('msg').textContent = '載入失敗：' + e.message; console.log(e.stack); });
const clk = new THREE.Clock(); R.setAnimationLoop(() => { const dt = Math.min(.05, clk.getDelta()); if (!ready || window.HOLD) return; if (!still) mix.forEach(m => m.update(dt)); C.update(); (clear(), R.render(S0, cam)); });
