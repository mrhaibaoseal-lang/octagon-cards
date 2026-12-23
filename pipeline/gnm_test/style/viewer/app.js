import * as THREE from 'three';
import { GLTFLoader } from './GLTFLoader.js';
import { OrbitControls } from './OrbitControls.js';
const $ = i => document.getElementById(i), V = (...a) => new THREE.Vector3(...a);
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const R = new THREE.WebGLRenderer({ antialias: true }); R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.toneMapping = THREE.NoToneMapping; document.body.prepend(R.domElement);
const cam = new THREE.PerspectiveCamera(20, 1, .05, 20), C = new OrbitControls(cam, R.domElement); C.enableDamping = true; C.dampingFactor = .08; C.minDistance = .4; C.maxDistance = 4; C.enablePan = false; C.autoRotateSpeed = 1.4;
const LINES = 448;                                   // 2000 年代主機的畫面高度
/* 背景：大膽版是筆刷色塊，2000 版是場館聚光 */
const bg = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
const bgBold = bg(512, 512, (g, w, h) => { g.fillStyle = '#1a1430'; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { const x = rnd() * w, y = rnd() * h, d = Math.hypot(x - w * .62, y - h * .42) / w, k = Math.max(0, 1 - d * 1.7); g.save(); g.translate(x, y); g.rotate(-.7 + (rnd() - .5) * .5); g.globalAlpha = .28; g.fillStyle = `hsl(${k > .45 ? 330 - k * 25 : 262 - k * 60} ${38 + k * 25}% ${9 + k * 30 + rnd() * 5}%)`; g.fillRect(-40, -7, 50 + rnd() * 70, 8 + rnd() * 16); g.restore(); } });
const bgY = bg(128, 128, (g, w, h) => { let a = g.createLinearGradient(0, 0, 0, h); a.addColorStop(0, '#0b1220'); a.addColorStop(.6, '#22324c'); a.addColorStop(1, '#0a0e16'); g.fillStyle = a; g.fillRect(0, 0, w, h); for (const x of [22, 64, 106]) { a = g.createLinearGradient(0, 0, 0, h * .8); a.addColorStop(0, '#a9c4ff70'); a.addColorStop(1, '#a9c4ff00'); g.fillStyle = a; g.beginPath(); g.moveTo(x - 3, 0); g.lineTo(x + 3, 0); g.lineTo(x + 24, h * .8); g.lineTo(x - 24, h * .8); g.fill(); } });
const SB = new THREE.Scene(), SY = new THREE.Scene(); SB.background = bgBold; SY.background = bgY;
const tex = async (n, near) => { const r = await fetch(`./${n}.webp`); if (!r.ok) throw Error(n); const i = await createImageBitmap(await r.blob(), { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = new THREE.Texture(i); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; if (near) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; } else t.anisotropy = 8; t.needsUpdate = true; return t; };
/* 大膽版：光影在貼圖裡，這裡只加邊緣的藍綠光和洋紅光 */
const bold = (o, hair) => { const m = new THREE.MeshBasicMaterial({ ...o, side: 2 }); m.onBeforeCompile = s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vN,vP;').replace('#include <project_vertex>', '#include <project_vertex>\nvN=normalize(mat3(modelMatrix)*normal);vP=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vN,vP;').replace('#include <opaque_fragment>', `vec3 n=normalize(vN),e=normalize(cameraPosition-vP);float lum=dot(diffuseColor.rgb,vec3(.3,.59,.11)),f=1.-abs(dot(n,e))+.10*(lum-.2);
  float r=smoothstep(.66,.72,f)*smoothstep(.0,.2,dot(n,normalize(vec3(.8,.25,-.35)))),q=smoothstep(.82,.87,f)*smoothstep(.1,.35,dot(n,normalize(vec3(-.8,.1,-.5))));
  outgoingLight=mix(outgoingLight,vec3(.10,.62,.72),r*${hair ? '.6' : '.85'});outgoingLight=mix(outgoingLight,vec3(.80,.16,.34),q*${hair ? '.4' : '.7'});
  #include <opaque_fragment>`); }; return m; };
/* 2000 版：逐頂點打光，和當年的硬體一樣 */
const y2k = (o, gloss) => { const m = new THREE.MeshBasicMaterial({ ...o, side: 2 }); m.onBeforeCompile = s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vL;varying float vS;').replace('#include <project_vertex>', `#include <project_vertex>
  vec3 n=normalize(mat3(modelMatrix)*normal),e=normalize(cameraPosition-(modelMatrix*vec4(transformed,1.)).xyz),a=normalize(vec3(-.5,.7,.75)),b=normalize(vec3(.9,.3,-.5));
  vL=vec3(.46,.46,.52)+vec3(.70,.65,.57)*max(dot(n,a),0.)+vec3(.30,.42,.75)*max(dot(n,b),0.);vS=pow(max(dot(n,normalize(a+e)),0.),14.)*${gloss};`);
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vL;varying float vS;').replace('#include <opaque_fragment>', 'outgoingLight=outgoingLight*vL+vec3(1.,.93,.82)*vS*smoothstep(.02,.30,dot(outgoingLight,vec3(.33)));\n#include <opaque_fragment>'); }; return m; };
const ramp = (a, b) => { const c = document.createElement('canvas'); c.width = c.height = 32; const g = c.getContext('2d'), p = new THREE.Color(), q = new THREE.Color(a), r = new THREE.Color(b); for (let i = 0; i < 32; i++) for (let j = 0; j < 32; j++) { p.copy(q).lerp(r, Math.min(1, .6 * (i * 7 % 32) / 32 + .4 * j / 32)); g.fillStyle = p.getStyle(); g.fillRect(i, j, 1, 1); } const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; };
const MODES = ['大膽手繪', '2000 年', '並排'], INFO = ['大膽手繪：臉型誇張、切面光影、彩色邊光', '2000 年代：1,900 個三角面、256 貼圖、低解析度畫面', '左邊大膽手繪，右邊 2000 年代'], VIEWS = [['正面', 0, 5, .335], ['斜側', -38, 4, .335], ['側面', -90, 2, .335], ['背面', 180, 6, .335], ['特寫', 22, 3, .20]];
let mode = 2, vi = 0, fly, ready = 0;
const put = (S, g, M) => { g.traverse(o => { if (o.isMesh) { o.material = M[o.material.name]; o.frustumCulled = false; } }); S.add(g); };
/* 低解析度畫面 → 放大 */
const RT = new THREE.WebGLRenderTarget(4, 4, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, samples: 0 }); RT.texture.colorSpace = THREE.LinearSRGBColorSpace;
const qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), qm = new THREE.ShaderMaterial({ uniforms: { t: { value: RT.texture }, h: { value: LINES } }, depthTest: false, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader: `uniform sampler2D t;uniform float h;varying vec2 u;void main(){vec3 c=texture2D(t,u).rgb;c=pow(clamp(c,0.,1.),vec3(1./2.2));float d=mod(floor(gl_FragCoord.x*.5)+floor(gl_FragCoord.y*.5),2.);c=floor(c*31.+.25+.5*d)/31.;gl_FragColor=vec4(c,1.);}` }); qs.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), qm));
const drawY = (x, w, h) => { const rw = Math.round(LINES * w / h); if (RT.width != rw) RT.setSize(rw, LINES); R.setScissorTest(false); R.setRenderTarget(RT); R.render(SY, cam); R.setRenderTarget(null); R.setScissorTest(true); R.setViewport(x, 0, w, h); R.setScissor(x, 0, w, h); R.render(qs, qc); };
const drawB = (x, w, h) => { R.setScissorTest(true); R.setViewport(x, 0, w, h); R.setScissor(x, 0, w, h); R.render(SB, cam); };
const lay = () => { const a = cam.aspect = innerWidth / innerHeight / (mode == 2 ? 2 : 1); cam.updateProjectionMatrix(); bgBold.repeat.set(Math.min(1, a), Math.min(1, 1 / a)); bgBold.offset.set((1 - bgBold.repeat.x) / 2, (1 - bgBold.repeat.y) / 2); };
const go = (i, now) => { vi = i; lay(); const [, az, el, h] = VIEWS[i], d2 = mode == 2, wide = i == 4 ? .16 : d2 ? .24 : h * .80, free = 1 - Math.min(.32, 175 / innerHeight), f = Math.tan(cam.fov * Math.PI / 360), d = Math.max(h / free, wide / cam.aspect) / 2 / f, a = az * Math.PI / 180, e = el * Math.PI / 180, t = V(0, .272 - h * .03, .045), p = V(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(d).add(t);
  if (now || still) { C.target.copy(t); cam.position.copy(p); fly = null; } else fly = { k: 0, t0: C.target.clone(), t1: t, s0: new THREE.Spherical().setFromVector3(cam.position.clone().sub(C.target)), s1: new THREE.Spherical().setFromVector3(p.sub(t)) }; ui(); };
const ui = () => { $('info').textContent = INFO[mode]; $('modes').innerHTML = MODES.map((v, i) => `<button data-m="${i}" aria-pressed="${i == mode}">${v}</button>`).join(''); $('views').innerHTML = VIEWS.map((v, i) => `<button data-v="${i}" aria-pressed="${i == vi}">${v[0]}</button>`).join('') + `<button data-r="1" aria-pressed="${C.autoRotate}">旋轉</button>`; };
document.querySelector('nav').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || !ready) return; if (b.dataset.m) { mode = +b.dataset.m; go(vi, true); } if (b.dataset.v) go(+b.dataset.v); if (b.dataset.r) { C.autoRotate = !C.autoRotate; ui(); } });
C.addEventListener('start', () => { fly = null; });
const size = () => { R.setSize(innerWidth, innerHeight, false); lay(); }; addEventListener('resize', () => { size(); go(vi, true); });
size(); ui(); window.__v = { view: (a, e) => { VIEWS.push(['', a, e, .30]); go(VIEWS.length - 1, true); VIEWS.pop(); vi = 0; ui(); }, go, setMode: m => { mode = m; go(vi, true); } };
Promise.all([new GLTFLoader().loadAsync('./bold.glb'), new GLTFLoader().loadAsync('./y2k.glb'), tex('Bold_col'), tex('EyeBold'), tex('Y2k_col', 1), tex('EyeY2k', 1)]).then(([b, y, bc, be, yc, ye]) => {
  const eb = new THREE.MeshBasicMaterial({ map: be }), ey = y2k({ map: ye }, '.5');
  put(SB, b.scene, { Skin_: bold({ map: bc }), Tufts_: bold({ map: ramp('#150f20', '#38262f') }, true), Eye_L_: eb, Eye_R_: eb });
  put(SY, y.scene, { Skin_: y2k({ map: yc }, '.16'), Eye_L_: ey, Eye_R_: ey });
  ready = 1; go(0, true); $('load').style.opacity = 0; setTimeout(() => $('load').remove(), 500); window.READY = 1; }).catch(e => { $('msg').textContent = '載入失敗：' + e.message; console.log(e.stack); });
const clk = new THREE.Clock(); R.setAnimationLoop(() => { const dt = Math.min(.05, clk.getDelta()); if (fly) { fly.k = Math.min(1, fly.k + dt / .7); const k = fly.k * fly.k * (3 - 2 * fly.k), L = (a, b) => a + (b - a) * k; C.target.lerpVectors(fly.t0, fly.t1, k); cam.position.setFromSpherical(new THREE.Spherical(L(fly.s0.radius, fly.s1.radius), L(fly.s0.phi, fly.s1.phi), L(fly.s0.theta, fly.s1.theta))).add(C.target); if (fly.k == 1) fly = null; }
  C.update(dt); if (!ready) return; const w = innerWidth, h = innerHeight; if (mode == 0) drawB(0, w, h); if (mode == 1) drawY(0, w, h); if (mode == 2) { drawB(0, w / 2, h); drawY(w / 2, w / 2, h); } });
