import * as THREE from 'three';
import { GLTFLoader } from './GLTFLoader.js';
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(600,720);R.toneMapping=THREE.NoToneMapping;document.body.appendChild(R.domElement);const cam=new THREE.PerspectiveCamera(20,600/720,.05,20),S=new THREE.Scene();S.background=new THREE.Color('#2a2244');
const tex = async (n, near) => { const r = await fetch(`./${n}.webp`); if (!r.ok) throw Error(n); const i = await createImageBitmap(await r.blob(), { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = new THREE.Texture(i); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; if (near) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; } else t.anisotropy = 8; t.needsUpdate = true; return t; };
const bold = (o, hair) => { const m = new THREE.MeshBasicMaterial({ ...o, side: 2 }); m.onBeforeCompile = s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vN,vP;').replace('#include <project_vertex>', '#include <project_vertex>\nvN=normalize(mat3(modelMatrix)*normal);vP=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vN,vP;').replace('#include <opaque_fragment>', `vec3 n=normalize(vN),e=normalize(cameraPosition-vP);float lum=dot(diffuseColor.rgb,vec3(.3,.59,.11)),f=1.-abs(dot(n,e))+.10*(lum-.2);
  float r=smoothstep(.66,.72,f)*smoothstep(.0,.2,dot(n,normalize(vec3(.8,.25,-.35)))),q=smoothstep(.82,.87,f)*smoothstep(.1,.35,dot(n,normalize(vec3(-.8,.1,-.5))));
  float cv=length(fwidth(n))/max(length(fwidth(vP)),1e-6),ks=1.-smoothstep(180.,420.,cv);r*=ks;q*=ks; // 眼皮、唇縫這種很尖的邊不要發光，不然像刮痕
  outgoingLight=mix(outgoingLight,vec3(.10,.62,.72),r*${hair ? '.6' : '.85'});outgoingLight=mix(outgoingLight,vec3(.80,.16,.34),q*${hair ? '.4' : '.7'});
  #include <opaque_fragment>`); }; return m; };
const ramp = (a, b) => { const c = document.createElement('canvas'); c.width = c.height = 32; const g = c.getContext('2d'), p = new THREE.Color(), q = new THREE.Color(a), r = new THREE.Color(b); for (let i = 0; i < 32; i++) for (let j = 0; j < 32; j++) { p.copy(q).lerp(r, Math.min(1, .6 * (i * 7 % 32) / 32 + .4 * j / 32)); g.fillStyle = p.getStyle(); g.fillRect(i, j, 1, 1); } const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; };
const [b,bc,be]=await Promise.all([new GLTFLoader().loadAsync('./bold.glb'),tex('Bold_col'),tex('EyeBold')]);
const eb=new THREE.MeshBasicMaterial({map:be}),M={Skin_:bold({map:bc}),Tufts_:bold({map:ramp('#150f20','#38262f')},true),Eye_L_:eb,Eye_R_:eb};
b.scene.traverse(o=>{if(o.isMesh){o.material=M[o.material.name];o.frustumCulled=false}});S.add(b.scene);
window.shot=(az,el)=>{const a=az*Math.PI/180,e=el*Math.PI/180,t=new THREE.Vector3(0,window.Y||.272,.045),d=window.D||1.15;cam.position.set(Math.sin(a)*Math.cos(e),Math.sin(e),Math.cos(a)*Math.cos(e)).multiplyScalar(d).add(t);cam.lookAt(t);R.render(S,cam);return R.domElement.toDataURL('image/jpeg',.92)};window.READY=1;

window.cam_=k=>fetch('./pose.json').then(r=>r.json()).then(P=>{R.setSize(768,960);const c=new THREE.PerspectiveCamera(2*Math.atan(480/5760)*180/Math.PI,.8,.05,20);b.scene.matrixAutoUpdate=false;b.scene.matrix.fromArray(P[k]);S.updateMatrixWorld(true);R.render(S,c);const u=R.domElement.toDataURL('image/png');b.scene.matrix.identity();R.setSize(600,720);return u});
