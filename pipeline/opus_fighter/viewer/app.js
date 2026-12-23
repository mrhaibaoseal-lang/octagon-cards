import * as THREE from 'three';
import { GLTFLoader } from './GLTFLoader.js';
import { OrbitControls } from './OrbitControls.js';
const $ = i => document.getElementById(i), V = (...a) => new THREE.Vector3(...a);
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const R = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1; document.body.prepend(R.domElement);
const S = new THREE.Scene(); S.background = new THREE.Color(0x120d0c); S.fog = new THREE.Fog(0x120d0c, 6, 13);
const cam = new THREE.PerspectiveCamera(30, 1, .05, 40), C = new OrbitControls(cam, R.domElement);
C.enableDamping = true; C.dampingFactor = .07; C.minDistance = .45; C.maxDistance = 7; C.maxPolarAngle = 1.72; C.enablePan = false; C.autoRotateSpeed = 1.1;

/* 環境光：幾塊發光板烤成環境貼圖，給皮膚與皮革反光用 */
{ const e = new THREE.Scene(), box = (w, h, x, y, z, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 1, 0); e.add(m); };
  e.background = new THREE.Color(0x1a1513); box(3, 2, -4, 5, 4, 0xffe6cc, 9); box(1, 4, 5, 2, -3, 0xa8c8ff, 9); box(1, 4, -5, 2, -3, 0xffb080, 5); box(4, 1, 0, 6, -1, 0xffffff, 5); box(3, 3, 5, 1, 4, 0xcfd8ff, 1.2); box(12, 12, 0, -3, 0, 0x3a2620, .6);
  const p = new THREE.PMREMGenerator(R); S.environment = p.fromScene(e, .03).texture; }

const spot = (c, i, x, y, z, ty, ang, sh) => { const l = new THREE.SpotLight(c, i, 0, ang, .6, 2); l.position.set(x, y, z); l.target.position.set(0, ty, .1); S.add(l, l.target); if (sh) { l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.camera.near = 1; l.shadow.camera.far = 9; l.shadow.bias = -.00025; l.shadow.normalBias = .006; l.shadow.radius = 8; } return l; };
const key = spot(0xffeedd, 1, -1.7, 3.6, 3.3, 1.0, .42, true), rim = spot(0xa9c9ff, 1, 2.3, 2.9, -2.4, 1.1, .5, true), rim2 = spot(0xff8f5c, 1, -2.6, 1.9, -2.0, 1.1, .5), fill = spot(0xcfdcff, 1, 2.8, 1.5, 2.9, 1.1, .5);
const LIGHTS = [['賽場燈', 78, 120, 60, 9, .34], ['攝影棚', 80, 26, 12, 40, .85], ['逆光', 14, 190, 120, 3, .16]];
let li = 0; const setLight = () => { const l = LIGHTS[li]; key.intensity = l[1]; rim.intensity = l[2]; rim2.intensity = l[3]; fill.intensity = l[4]; S.environmentIntensity = l[5]; };

/* 擂台 */
{ const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d'), o = (r, f, w) => { g.beginPath(); for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + i * Math.PI / 4; g.lineTo(512 + r * Math.cos(a), 512 + r * Math.sin(a)); } g.closePath(); if (w) { g.lineWidth = w; g.strokeStyle = f; g.stroke(); } else { g.fillStyle = f; g.fill(); } };
  g.fillStyle = '#0c0908'; g.fillRect(0, 0, 1024, 1024); o(508, '#8f8579'); o(470, '#8a1820', 16); o(170, '#8a1820', 10); o(150, '#6f665c', 4);
  for (let i = 0; i < 16000; i++) { g.fillStyle = `rgba(${Math.random() < .5 ? '0,0,0' : '255,240,220'},${Math.random() * .05})`; g.fillRect(Math.random() * 1024, Math.random() * 1024, 1 + Math.random() * 5, 1 + Math.random() * 2); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const f = new THREE.Mesh(new THREE.CylinderGeometry(2.6, 2.6, .12, 8), [new THREE.MeshStandardMaterial({ color: 0x1a1210, roughness: .6 }), new THREE.MeshStandardMaterial({ map: t, roughness: .85 }), new THREE.MeshBasicMaterial({ color: 0 })]); f.rotation.y = Math.PI / 8; f.position.y = -.06; f.receiveShadow = true; S.add(f); }

/* 皮膚：光線繞射（紅光滲得比較遠），讓明暗交界偏紅而不是死黑 */
const sss = m => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', THREE.ShaderChunk.lights_physical_pars_fragment.replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', 'vec3 wr = vec3( .34, .13, .08 ); float ndl = dot( geometryNormal, directLight.direction ); vec3 sk = clamp( ( vec3( ndl ) + wr ) / ( 1. + wr ), 0., 1. ); reflectedLight.directDiffuse += sk * sk * ( 1. + .35 * wr ) * directLight.color * BRDF_Lambert( material.diffuseColor );')); }; return m; };
let got = 0; const TOTAL = window.BYTES || 15e6;
const bytes = async u => { const r = await fetch(u); if (!r.ok) throw Error(u + ' ' + r.status); const rd = r.body.getReader(), a = []; for (;;) { const { done, value } = await rd.read(); if (done) break; a.push(value); got += value.length; if ($('bar')) $('bar').style.width = Math.min(100, got / TOTAL * 100) + '%'; } return new Blob(a); };
const tex = async (n, srgb) => { const b = await bytes(`./${n}.webp`), i = await createImageBitmap(b, { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = new THREE.Texture(i); t.flipY = false; t.anisotropy = 8; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; return t; };
const pbr = async (n, o = {}, P = THREE.MeshStandardMaterial) => { const [map, normalMap, orm] = await Promise.all([tex(n + '_col', 1), tex(n + '_nrm'), tex(n + '_orm')]); return new P({ map, normalMap, roughnessMap: orm, aoMap: orm, roughness: 1, metalness: 0, ...o }); };
const clay = new THREE.MeshStandardMaterial({ color: 0x9a8f86, roughness: .62 }), wire = new THREE.MeshBasicMaterial({ color: 0xf0d8c0, wireframe: true, transparent: true, opacity: .28 }), dark = new THREE.MeshStandardMaterial({ color: 0x2a211e, roughness: .9 });
const meshes = []; let mix, mode = 0, M, body, busts, bustJob;
const dress = root => { let tri = 0; root.traverse(o => { if (!o.isMesh) return; o.userData.m = o.material = M[o.material.name] || clay; o.castShadow = !/Fade|Lashes|Brows/.test(o.name); o.receiveShadow = !/^Eye/.test(o.name); o.frustumCulled = false; meshes.push(o); tri += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; }); return tri; };
const load = async () => {
  const P = THREE.MeshPhysicalMaterial, sk = { ior: 1.42 };
  const [glb, h, b, s, gl, gr, e] = await Promise.all([bytes('./fighter.glb').then(b => b.arrayBuffer()), pbr('Head', sk, P), pbr('Body', sk, P), pbr('Shorts'), pbr('GloveL', { envMapIntensity: 1.3 }), pbr('GloveR', { envMapIntensity: 1.3 }), tex('Eye_col', 1)]);
  M = { skinHead_: sss(h), skinBody_: sss(b), shorts_: s, gloveL_: gl, gloveR_: gr, eye_: new P({ map: e, roughness: .35, clearcoat: 1, clearcoatRoughness: .02 }), hair_: new P({ color: 0x0b0706, roughness: .8, specularIntensity: .25, envMapIntensity: .4 }), braid_: new THREE.MeshStandardMaterial({ color: 0x15100d, roughness: .55, envMapIntensity: .8 }), trim_: new THREE.MeshStandardMaterial({ color: 0x9e161e, roughness: .5 }) };
  const g = await new GLTFLoader().parseAsync(glb, './'); S.add(body = g.scene); const tri = dress(g.scene);
  mix = new THREE.AnimationMixer(g.scene); if (g.animations[0]) mix.clipAction(g.animations[0]).play(); if (still) mix.timeScale = 0;
  $('info').textContent = '單指轉、雙指縮放'; console.log('tris', tri); setMode(0); await R.compileAsync(S, cam); $('load').style.opacity = 0; setTimeout(() => $('load').remove(), 600);
};
/* 並排比較的兩顆頭：第一次點才下載 */
const loadBusts = () => bustJob ||= (async () => { $('info').textContent = '載入兩顆頭…';
  const [glb, h] = await Promise.all([bytes('./busts.glb').then(b => b.arrayBuffer()), pbr('Head0', { ior: 1.42 }, THREE.MeshPhysicalMaterial)]); M.skinHead0_ = sss(h);
  const g = await new GLTFLoader().parseAsync(glb, './'); busts = g.scene; dress(busts); busts.position.set(0, -.13, .05);
  const pm = new THREE.MeshStandardMaterial({ color: 0x1c1614, roughness: .45 }); for (const x of [-.125, .125]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(.045, .085, .19, 48), pm); p.position.set(x, 1.505, .028); p.castShadow = p.receiveShadow = true; busts.add(p); }
  S.add(busts); setMode(mode); })();
const setMode = m => { mode = m; for (const o of meshes) { o.visible = m == 0 || !/Beard|Brows|Fade|Lashes/.test(o.name); o.material = m == 0 ? o.userData.m : m == 1 ? clay : dark; const w = o.children.find(c => c.userData.w); if (w) w.visible = m == 2; else if (m == 2) { const c = o.isSkinnedMesh ? new THREE.SkinnedMesh(o.geometry, wire) : new THREE.Mesh(o.geometry, wire); if (o.isSkinnedMesh) c.bind(o.skeleton, o.bindMatrix); c.userData.w = 1; c.frustumCulled = false; o.add(c); } } };

/* 視角：目標點、方位角、仰角、要看到的高度（公尺） */
const VIEWS = [['全身', [0, .90, .03], 14, 3, 2.05], ['臉', [-.03, 1.555, .20], 4, -2, .44], ['拳套', [.02, 1.45, .38], 22, 2, .62], ['背後', [0, 1.02, 0], 166, 5, 1.95], ['兩顆頭', [0, 1.545, .10], 0, 1, .50]];
let fly = null, vi = 0;
const goal = ([, t, az, el, h], i) => { const a = az * Math.PI / 180, e = el * Math.PI / 180, tt = V(...t), f = Math.tan(cam.fov * Math.PI / 360), asp = innerWidth / innerHeight, free = 1 - (innerHeight < 500 ? .22 : Math.min(.34, 190 / innerHeight)), wide = i == 4 ? .54 : h * (h > 1 ? .56 : .8); const d = Math.max(h / free, wide / asp) / 2 / f; tt.y -= h * .055; return [tt, V(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(d).add(tt)]; };
const go = async (i, now) => { vi = i; ui(); if (i == 4 && !busts) { try { await loadBusts(); } catch (e) { bustJob = 0; console.warn(e.stack); $('info').textContent = '載入失敗，再點一次試試'; return; } if (vi != 4) return; } if (body) body.visible = i != 4; if (busts) busts.visible = i == 4; $('tagA').hidden = $('tagB').hidden = i != 4; if (body) $('info').textContent = i == 4 ? '同樣的頭髮、鬍子和畫皮膚的方法，只有頭型來源不同' : '單指轉、雙指縮放'; const [t, p] = goal(VIEWS[i], i); if (now || still) { C.target.copy(t); cam.position.copy(p); } else fly = { k: 0, t0: C.target.clone(), t1: t, s0: new THREE.Spherical().setFromVector3(cam.position.clone().sub(C.target)), s1: new THREE.Spherical().setFromVector3(p.sub(t)) }; if (fly) { let d = fly.s1.theta - fly.s0.theta; d = ((d + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; fly.s1.theta = fly.s0.theta + d; } ui(); };
const ui = () => { $('views').innerHTML = VIEWS.map((v, i) => `<button data-v="${i}" aria-pressed="${i == vi}">${v[0]}</button>`).join(''); $('opts').innerHTML = [['m', ['成品', '灰模', '線框'][mode]], ['l', LIGHTS[li][0]], ['r', C.autoRotate ? '停止旋轉' : '自動旋轉']].map(([k, t]) => `<button data-o="${k}"${k == 'r' ? ` aria-pressed="${C.autoRotate}"` : ''}>${t}</button>`).join(''); };
document.querySelector('nav').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.v) go(+b.dataset.v); const o = b.dataset.o; if (o == 'm') setMode((mode + 1) % 3); if (o == 'l') { li = (li + 1) % LIGHTS.length; setLight(); } if (o == 'r') C.autoRotate = !C.autoRotate; ui(); });
C.addEventListener('start', () => { fly = null; });
const size = () => { R.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; addEventListener('resize', () => { size(); go(vi, true); });
size(); setLight(); go(0, true); window.__v = { go, setMode, C, cam, set light(i) { li = i; setLight(); } };
load().then(() => { window.READY = 1; }).catch(e => { $('msg').textContent = '載入失敗：' + e.message; });
const clk = new THREE.Clock(); R.setAnimationLoop(() => { const dt = Math.min(.05, clk.getDelta()); mix?.update(dt); if (fly) { fly.k = Math.min(1, fly.k + dt / .9); const k = fly.k * fly.k * (3 - 2 * fly.k), L = (a, b) => a + (b - a) * k; C.target.lerpVectors(fly.t0, fly.t1, k); cam.position.setFromSpherical(new THREE.Spherical(L(fly.s0.radius, fly.s1.radius), L(fly.s0.phi, fly.s1.phi), L(fly.s0.theta, fly.s1.theta))).add(C.target); if (fly.k == 1) fly = null; } C.update(dt); if (vi == 4) for (const [n, x] of [['tagB', -.125], ['tagA', .125]]) { const p = V(x, 1.335, .1).project(cam); $(n).style.transform = `translate(-50%,0) translate(${(p.x + 1) / 2 * innerWidth}px,${(1 - p.y) / 2 * innerHeight}px)`; } R.render(S, cam); });
