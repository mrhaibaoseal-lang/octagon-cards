import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
const $ = i => document.getElementById(i), V = (...a) => new THREE.Vector3(...a), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const R = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.NoToneMapping; document.body.prepend(R.domElement);
const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, .05, 40), C = new OrbitControls(cam, R.domElement);
C.enableDamping = true; C.dampingFactor = .07; C.minDistance = .5; C.maxDistance = 7; C.maxPolarAngle = 1.62; C.enablePan = false; C.autoRotateSpeed = 1.2;

/* 三階卡通光：只有一盞主光，陰影邊緣用雜訊推成筆觸；陰影是冷紫色乘進貼圖，不是變黑 */
const U = { uKey: { value: V(-1.5, 2.2, 2.4).normalize() }, uSh: { value: new THREE.Color() }, uMid: { value: new THREE.Color() }, uLi: { value: new THREE.Color() }, uRim: { value: new THREE.Color() }, uRimSide: { value: 1 }, uClay: { value: 0 } };
const vs = `#include <common>
#include <shadowmap_pars_vertex>
varying vec3 vN, vP; varying vec2 vU;
void main(){ vU = uv; vec3 objectNormal = normal, transformedNormal = normalMatrix * normal; vec4 worldPosition = modelMatrix * vec4(position, 1.); vP = worldPosition.xyz; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * worldPosition;
#include <shadowmap_vertex>
}`;
const fs = `#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
varying vec3 vN, vP; varying vec2 vU; uniform sampler2D map; uniform vec3 uKey, uSh, uMid, uLi, uRim; uniform float uRimSide, uClay, uEye, uFlat;
float h3(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float ns(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
void main(){
  vec3 n = normalize(vN), v = normalize(cameraPosition - vP); float b = ns(vP * vec3(90., 20., 90.)) - .5; b *= 1. - uFlat; float l = dot(n, uKey) * .5 + .5 + b * .10, sh = getShadowMask();
  float w = fwidth(l) + .004, a = smoothstep(.47 - w, .47 + w, l) * smoothstep(.35, .65, sh + b * .25), c = smoothstep(.76 - w, .76 + w, l) * a; vec3 k = mix(mix(uSh, uMid, a), uLi, c); if (uEye > .5) k = mix(uMid * .8, uMid, a);
  vec3 t = mix(texture2D(map, vU).rgb, vec3(.42, .36, .33), uClay), o = t * k;
  float side = dot(n, normalize(cross(vec3(0., 1., 0.), v))) * uRimSide, r = (1. - max(dot(n, v), 0.)) * smoothstep(.1, .5, side + max(n.y, 0.) * .4) + b * .06; o += uRim * smoothstep(.60, .63, r) * (1. - uEye) * (.35 + t);
  gl_FragColor = vec4(o, 1.);
  #include <colorspace_fragment>
}`;
const toon = (map, eye, flat) => new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: fs, lights: true, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), ...U, map: { value: map }, uEye: { value: +!!eye }, uFlat: { value: +!!flat } } });
const key = new THREE.DirectionalLight(0xffffff, 1); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -1.1, right: 1.1, top: 1.2, bottom: -1.2, near: .5, far: 9 }); key.shadow.normalBias = .012; key.shadow.bias = -.0004; key.shadow.radius = 2; key.target.position.set(0, .9, 0); S.add(key, key.target);

/* 背景與擂台：畫布上手刷的色塊 */
const rnd = (s => () => (s = Math.imul(s ^ s >>> 15, 1 | s) + 0x6D2B79F5 | 0, ((s ^ s >>> 13) >>> 0) / 4294967296))(7);
const canvas = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const dab = (g, x, y, l, w, a, c) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = c; for (let i = 0; i < 6; i++) { const e = rnd() * l * .3; g.fillRect(-l / 2 + e, -w / 2 + i * w / 6, l - e - rnd() * l * .3, w / 6 + .6); } g.restore(); };
const floorT = canvas(1024, 1024, g => { const oct = r => { g.beginPath(); for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + i * Math.PI / 4; g.lineTo(512 + r * Math.cos(a), 512 + r * Math.sin(a)); } g.closePath(); }; g.fillStyle = '#8c7f8e'; g.fillRect(0, 0, 1024, 1024); for (let i = 0; i < 2600; i++) dab(g, rnd() * 1024, rnd() * 1024, 50 + rnd() * 90, 10 + rnd() * 16, .3 + rnd() * .5, `hsla(${300 + rnd() * 70},${8 + rnd() * 8}%,${46 + rnd() * 16}%,.55)`); g.lineWidth = 20; g.strokeStyle = '#a8332f'; oct(468); g.stroke(); g.lineWidth = 12; oct(200); g.stroke(); });
const fm = toon(floorT, 0, 1); const fl = new THREE.Mesh(new THREE.CylinderGeometry(2.4, 2.4, .1, 8), [new THREE.MeshBasicMaterial({ color: 0x2a2540 }), fm, new THREE.MeshBasicMaterial({ color: 0x1b1a2e })]); fl.rotation.y = Math.PI / 8; fl.position.y = -.05; fl.receiveShadow = true; S.add(fl);
const sky = new THREE.Mesh(new THREE.SphereGeometry(14, 32, 20), new THREE.MeshBasicMaterial({ side: THREE.BackSide, map: canvas(2048, 1024, g => { const q = g.createLinearGradient(0, 0, 0, 1024); q.addColorStop(0, '#14132a'); q.addColorStop(.45, '#3c3558'); q.addColorStop(.56, '#5a4560'); q.addColorStop(.62, '#1b1a2e'); g.fillStyle = q; g.fillRect(0, 0, 2048, 1024); for (let i = 0; i < 1500; i++) { const y = rnd() * 640, m = y / 640; dab(g, rnd() * 2048, y, 60 + rnd() * 120, 14 + rnd() * 26, -.5 + rnd() * .4, `hsla(${245 + m * 60 + rnd() * 20},26%,${11 + m * 17 + rnd() * 7}%,.5)`); } }) })); S.add(sky);

const LIGHTS = [['賽場燈', [-1.5, 2.2, 2.4], 0x7a6fa8, 0xd2bfc6, 0xfff4e4, 0x4a86d8, 1], ['夕陽', [2.6, 1.2, 1.6], 0x6a5aa0, 0xd8a890, 0xffe2b0, 0x5a78d0, -1], ['逆光', [-1.8, 2.4, -1.6], 0x7078b8, 0xc8b8d0, 0xffeedd, 0x66a8ff, 1]];
let li = 0, clay = 0, vi = 0, fly = null; const setLight = () => { const [, k, a, b, c, r, s] = LIGHTS[li]; U.uKey.value.set(...k).normalize(); key.position.copy(U.uKey.value).multiplyScalar(4).add(key.target.position); U.uSh.value.set(a); U.uMid.value.set(b); U.uLi.value.set(c).multiplyScalar(1.12); U.uRim.value.set(r); U.uRimSide.value = s; };
const VIEWS = [['全身', [0, .90, .03], 6, 3, 2.05], ['臉', [-.065, 1.585, .15], -8, 0, .50], ['拳套', [0, 1.45, .32], 14, 4, .74], ['背後', [0, 1.02, 0], 165, 5, 1.95]];
const goal = ([, t, az, el, h]) => { const a = az * Math.PI / 180, e = el * Math.PI / 180, tt = V(...t), f = Math.tan(cam.fov * Math.PI / 360), free = 1 - (innerHeight < 500 ? .22 : Math.min(.34, 190 / innerHeight)), d = Math.max(h / free, h * (h > 1 ? .56 : .72) / (innerWidth / innerHeight)) / 2 / f; tt.y = tt.y * FIGHTERS[fi][3] - h * .05; return [tt, V(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(d).add(tt)]; };
const go = (i, now) => { vi = i; const [t, p] = goal(VIEWS[i]); if (now || still) { fly = null; C.target.copy(t); cam.position.copy(p); } else { const s0 = new THREE.Spherical().setFromVector3(cam.position.clone().sub(C.target)), s1 = new THREE.Spherical().setFromVector3(p.sub(t)); s1.theta = s0.theta + Math.atan2(Math.sin(s1.theta - s0.theta), Math.cos(s1.theta - s0.theta)); fly = { k: 0, t0: C.target.clone(), t1: t, s0, s1 }; } ui(); };
const btn = (k, v, t, on) => `<button data-${k}="${v}" aria-pressed="${!!on}">${t}</button>`;
const ui = () => { $('name').textContent = FIGHTERS[fi][0]; $('views').innerHTML = VIEWS.map((v, i) => btn('v', i, v[0], i == vi)).join(''); $('opts').innerHTML = btn('o', 'f', '換選手') + btn('o', 'l', LIGHTS[li][0]) + btn('o', 'c', '灰模', clay) + btn('o', 'r', '自動旋轉', C.autoRotate); };
document.querySelector('nav').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.v) return go(+b.dataset.v); const o = b.dataset.o; if (o == 'f') return pick((fi + 1) % FIGHTERS.length); if (o == 'l') { li = (li + 1) % LIGHTS.length; setLight(); } if (o == 'c') U.uClay.value = clay = 1 - clay; if (o == 'r') C.autoRotate = !C.autoRotate; ui(); });
C.addEventListener('start', () => { fly = null; });
const size = () => { R.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; addEventListener('resize', () => { size(); go(vi, true); });
/* 選手：第一次點才下載 */
const FIGHTERS = __FIGHTERS__; let fi = 0; const cache = {};
const get = i => cache[i] ||= (async () => { $('load').hidden = false; $('bar').style.width = 0; $('msg').textContent = '載入' + FIGHTERS[i][0] + '…';
  const r = await fetch(`./${FIGHTERS[i][1]}.glb`); if (!r.ok) throw Error(r.status); const rd = r.body.getReader(), a = []; let got = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; a.push(value); got += value.length; $('bar').style.width = Math.min(100, got / FIGHTERS[i][2] * 100) + '%'; }
  const g = await new GLTFLoader().parseAsync(await new Blob(a).arrayBuffer(), './'); g.scene.traverse(o => { if (!o.isMesh) return; const m = o.material.map; m.anisotropy = 8; o.material = toon(m, o.name == 'eyes'); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; }); S.add(g.scene); $('load').hidden = true; return g.scene; })();
const pick = async i => { fi = i; ui(); try { await get(i); } catch (e) { cache[i] = null; $('load').hidden = false; $('msg').textContent = '載入失敗：' + e.message; return; } for (const k in cache) if (cache[k]) cache[k].then(o => o.visible = k == fi, () => 0); go(vi); window.READY = 1; };
const clk = new THREE.Clock(); R.setAnimationLoop(() => { const dt = Math.min(.05, clk.getDelta()); if (fly) { fly.k = Math.min(1, fly.k + dt / .9); const k = fly.k * fly.k * (3 - 2 * fly.k), L = (a, b) => a + (b - a) * k; C.target.lerpVectors(fly.t0, fly.t1, k); cam.position.setFromSpherical(new THREE.Spherical(L(fly.s0.radius, fly.s1.radius), L(fly.s0.phi, fly.s1.phi), L(fly.s0.theta, fly.s1.theta))).add(C.target); if (fly.k == 1) fly = null; } C.update(dt); R.render(S, cam); });
size(); setLight(); go(0, true); pick(0); window.__v = { go, R, U, pick };
