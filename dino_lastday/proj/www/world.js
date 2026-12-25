// Late Cretaceous set: picture sky, wet ground, water, billboard forest, particles, fire. One world() per location.
import * as THREE from 'three';
import { Water } from 'three/addons/objects/Water.js';
import { canvasTex, rng, renderer, clamp, lerp, smooth } from './lib.js';
import { loadTex, U } from './dino.js';
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), C = c => new THREE.Color(c), TAU = Math.PI * 2;
export const sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const G = { t: { value: 0 }, cam: { value: V() }, wind: { value: 1 }, noise: { value: null } };
// ---------- noise ----------
const P = new Uint8Array(512); { const r = rng(77), p = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) P[i] = p[i & 255]; }
const fd = t => t * t * t * (t * (t * 6 - 15) + 10), gr = (h, x, y, z) => { h &= 15; const u = h < 8 ? x : y, v = h < 4 ? y : h === 12 || h === 14 ? x : z; return ((h & 1) ? -u : u) + ((h & 2) ? -v : v); };
export function noise(x, y = 0, z = 0) { const X = Math.floor(x) & 255, Y = Math.floor(y) & 255, Z = Math.floor(z) & 255; x -= Math.floor(x); y -= Math.floor(y); z -= Math.floor(z); const u = fd(x), v = fd(y), w = fd(z), A = P[X] + Y, AA = P[A] + Z, AB = P[A + 1] + Z, B = P[X + 1] + Y, BA = P[B] + Z, BB = P[B + 1] + Z, L = lerp;
  return L(L(L(gr(P[AA], x, y, z), gr(P[BA], x - 1, y, z), u), L(gr(P[AB], x, y - 1, z), gr(P[BB], x - 1, y - 1, z), u), v), L(L(gr(P[AA + 1], x, y, z - 1), gr(P[BA + 1], x - 1, y, z - 1), u), L(gr(P[AB + 1], x, y - 1, z - 1), gr(P[BB + 1], x - 1, y - 1, z - 1), u), v), w); }
export const fbm = (x, y, z = 0, o = 4) => { let s = 0, a = .5; for (let i = 0; i < o; i++) { s += noise(x, y, z) * a; x *= 2.03; y *= 2.03; z *= 2.03; a *= .5; } return s; };
export const ridge = (x, y, z = 0, o = 4) => { let s = 0, a = .5; for (let i = 0; i < o; i++) { s += (1 - Math.abs(noise(x, y, z)) * 2) * a; x *= 2.1; y *= 2.1; z *= 2.1; a *= .5; } return s; };
const keep = t => { t.userData.keep = true; return t; };
let _soft; export const soft = () => _soft ??= keep(canvasTex(128, 128, (g, w) => { const id = g.createImageData(w, w); for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) { const d = Math.hypot(x - 63.5, y - 63.5) / 64, i = (y * w + x) * 4; id.data[i] = id.data[i + 1] = id.data[i + 2] = 255; id.data[i + 3] = 255 * Math.pow(clamp(1 - d), 2.2); } g.putImageData(id, 0, 0); }));
export const mesh = (g, m) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; return o; };
// ---------- presets ----------
export const SKY = {
  dawn:  { map: 'sky_dawn', rot: 0, br: 1.1, sat: 1, tint: '#ffffff', top: '#7fb4dc', fog: '#c8b898', fogk: .4, d: .0058, sun: ['#ffeccc', 3.9, [.35, .55, .75]], hemi: ['#d8ecff', '#5e6238', 1.0], env: .6, exp: 1.1 },
  day:   { map: 'sky_dawn', rot: .23, br: 1.15, sat: .6, tint: '#dcecff', top: '#74aee0', fog: '#a9bcc0', fogk: .4, d: .0062, sun: ['#fff4dc', 4.0, [.4, .85, .55]], hemi: ['#d4e8ff', '#66663e', 1.1], env: .6, exp: 1.1 },
  gold:  { map: 'sky_dawn', rot: .03, br: 1.0, sat: 1.1, tint: '#ffe6c4', top: '#8a6a58', fog: '#e0a060', fogk: .6, d: .014, sun: ['#ffc070', 3.4, [-.6, .42, .6]], hemi: ['#ffd8a0', '#4c4230', .65], env: .6, exp: 1.0 },
  night: { map: 'sky_dawn', rot: .13, br: .34, sat: 0, tint: '#6f97e0', top: '#050b1c', fog: '#1a2f58', fogk: .5, d: .010, sun: ['#a9c4ff', 3.0, [-.4, .8, .5]], hemi: ['#7a9fe8', '#18233c', 1.0], env: .8, exp: 1.25, stars: 1 },
  flash: { map: 'sky_dawn', rot: .13, br: .55, sat: .25, tint: '#ffe9cf', top: '#6b7486', fog: '#fff0d6', fogk: .9, d: .012, sun: ['#fff4e0', 5, [.0, .28, -1]], hemi: ['#ffeccc', '#6a5a48', 1.0], env: .8, exp: 1.0 },
  after: { map: 'sky_dawn', rot: .13, br: .62, sat: .35, tint: '#e8b48a', top: '#4a3a38', fog: '#6a4a3a', fogk: .6, d: .011, sun: ['#ffc890', 2.3, [.5, .6, .6]], hemi: ['#f0ccb0', '#4a3e32', 1.0], env: .65, exp: 1.22 },
  red:   { map: 'sky_fire', rot: 0, br: 1.0, sat: 1, tint: '#ffffff', top: '#2a0806', fog: '#5a1a0c', fogk: .3, d: .012, sun: ['#ff8a4a', 2.6, [-.5, .5, -.6]], hemi: ['#ff7a4a', '#2a0e08', .8], env: .9, exp: 1.05 },
  dark:  { map: 'sky_fire', rot: .1, br: .34, sat: .12, tint: '#a9b2c4', top: '#0c0e13', fog: '#23262e', fogk: .75, d: .020, sun: ['#c4d0e6', 3.0, [-.4, .75, .5]], hemi: ['#94a0b8', '#1c1e24', 1.0], env: .55, exp: 1.12 },
  hope:  { map: 'sky_dawn', rot: 0, br: .95, sat: .85, tint: '#ffe4c8', top: '#6a7c98', fog: '#8a6a5e', fogk: .5, d: .012, sun: ['#ffd8a0', 3.2, [.3, .45, .8]], hemi: ['#ffe0c0', '#4a4438', .8], env: .6, exp: 1.05 },
};
export async function world(kind, o = {}) {
  const K = { ...SKY[kind], ...o }, scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(42, 9 / 16, .02, 900); scene.add(cam);
  G.noise.value ??= await loadTex('tex/noise.png', false, true); U.noise.value = G.noise.value; U.wet.value = o.wet ?? .15; U.ash.value = o.ash ?? 0;
  const fogC = C(K.fog); scene.fog = new THREE.FogExp2(fogC, K.d);
  const map = await loadTex(`tex/${K.map}.jpg`); setBark(await loadTex('tex/bark.jpg', true, true));
  const su = { map: { value: map }, rot: { value: K.rot }, br: { value: K.br }, sat: { value: K.sat }, tint: { value: C(K.tint) }, top: { value: C(K.top) }, fogc: { value: fogC }, fogk: { value: K.fogk }, fl: { value: new THREE.Vector4(0, .05, -1, 0) }, stars: { value: K.stars ?? 0 }, low: { value: K.low ?? 1 }, v0: { value: K.v0 ?? .262 }, fcol: { value: C('#fff3da') } };
  const skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false, uniforms: su, vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 d; uniform sampler2D map; uniform float rot,br,sat,fogk,stars,low,v0; uniform vec3 tint,top,fogc,fcol; uniform vec4 fl;
    float hh(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
    void main(){ vec3 q=normalize(d); float x=(atan(q.z,q.x)/6.28318+rot)*4.; float m=mod(x,2.); float u=m<1.?m:2.-m; float el=q.y/max(length(q.xz),.02); float v=el>0.?v0+(.982-v0)*(1.-exp(-el/.5)):v0+el/.654; float v2=v;
      vec3 c=textureLod(map,vec2(clamp(u,.002,.998),clamp(v2,.01,.99)),0.).rgb; float db=smoothstep(.22,.62,el); if(db>0.){ float rr=length(q.xz)/(q.y+.34)*1.9+.25*sin(x*1.57); float mm=abs(mod(rr,2.)-1.); vec3 cc=textureLod(map,vec2(mix(.27,.82,u),mix(.66,.97,mm)),0.).rgb; if(el>1.){ vec2 pz=abs(mod(q.xz/(q.y+.3)*vec2(.30,1.3)+vec2(.4,.7),2.)-1.); cc=mix(cc,textureLod(map,vec2(mix(.27,.82,pz.x),mix(.66,.97,pz.y)),0.).rgb,smoothstep(1.,1.9,el)); } c=mix(c,cc,db); } float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,sat)*tint*br;
      c=mix(c,top*max(.2,br),smoothstep(.7,3.,el)*.55); c=mix(c,fogc,fogk*exp(-abs(el)*11.)); if(el<0.) c=mix(c,fogc*low,smoothstep(-.02,-.16,el));
      if(stars>0.&&el>.03){ vec3 g=floor(q*150.); float s=hh(g); vec3 f=fract(q*150.)-.5; c+=stars*step(.9945,s)*smoothstep(.42,.0,length(f))*(.35+1.4*fract(s*917.))*vec3(.85,.92,1.)*smoothstep(.03,.25,el); }
      if(fl.w>0.){ float a=max(0.,dot(q,normalize(fl.xyz))); c+=fcol*fl.w*(.06+.42*pow(a,5.)*vec3(1.,.82,.6)+1.5*pow(a,50.)*vec3(1.,.92,.8)+7.*pow(a,1200.)); }
      gl_FragColor=vec4(c,1.); }` });
  const sky = mesh(new THREE.SphereGeometry(500, 48, 32), skyM); sky.renderOrder = -20; scene.add(sky);
  { const es = new THREE.Scene(), s2 = mesh(sky.geometry, skyM); es.add(s2); const pm = new THREE.PMREMGenerator(renderer), rt = pm.fromScene(es, 0, .1, 1000); scene.environment = rt.texture; scene.environmentIntensity = K.env; rt.texture.userData = { keep: false }; pm.dispose(); }
  const hemi = new THREE.HemisphereLight(...K.hemi); scene.add(hemi);
  const sun = new THREE.DirectionalLight(K.sun[0], K.sun[1]); const sd = V(...K.sun[2]).normalize(); sun.castShadow = o.shadow ?? true; sun.shadow.mapSize.set(1536, 1536); const sh = o.shR ?? 11; Object.assign(sun.shadow.camera, { left: -sh, right: sh, top: sh, bottom: -sh, near: 1, far: 90 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; sun.shadow.radius = 4; scene.add(sun, sun.target);
  const fill = new THREE.DirectionalLight(o.fillC ?? K.sun[0], o.fill ?? .6); scene.add(fill, fill.target);
  const w = { scene, cam, camera: cam, sun, hemi, fill, K, su, sd, fogC, exposure: K.exp, h: () => 0, ups: [], bloom: o.bloom ?? { strength: .22, radius: .6, threshold: .92 } };
  // light follows the subject at q
  w.focus = (q, d = sd) => { sun.target.position.set(...q); sun.position.set(q[0] + d.x * 40, q[1] + d.y * 40, q[2] + d.z * 40); sun.target.updateMatrixWorld(); };
  w.upd = T => { G.t.value = T; G.cam.value.copy(cam.position); sky.position.copy(cam.position); const f = V(0, 0, -1).applyQuaternion(cam.quaternion); fill.position.copy(cam.position).add(V(.6, 1.2, .2).applyQuaternion(cam.quaternion)); fill.target.position.copy(cam.position).add(f.multiplyScalar(6)); fill.target.updateMatrixWorld(); w.ups.forEach(u => u(T)); };
  return w;
}
// camera with breathing drift; shake = quake/footstep strength
export function shoot(w, T, p, q, fov = 42, roll = 0, sh = .006, shake = 0) { const c = w.cam, d = V(...p).distanceTo(V(...q)); const n = (k, f) => noise(T * f + k * 9.1, k * 3.7) * shake;
  c.position.set(p[0] + Math.sin(T * 1.7) * sh * d + n(1, 11), p[1] + Math.sin(T * 2.3 + 1) * sh * d + n(2, 13), p[2] + n(3, 11)); c.up.set(Math.sin(roll), Math.cos(roll), 0); c.lookAt(q[0] + n(4, 12) * 1.6, q[1] + n(5, 14) * 1.6, q[2]); c.fov = fov; c.updateProjectionMatrix(); c.updateMatrixWorld(true); }
// ---------- ground ----------
export async function ground(w, o = {}) {
  const S = o.size ?? 260, N = o.n ?? 190, h = o.h ?? ((x, z) => fbm(x * .07, z * .07, 3, 4) * .9); w.h = h;
  const pos = [], uv = [], idx = []; const q = u => { const s = u * 2 - 1; return Math.sign(s) * Math.pow(Math.abs(s), 1.9) * S / 2; }; // dense in the middle
  for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const x = q(i / N) + (o.cx ?? 0), z = q(j / N) + (o.cz ?? 0); pos.push(x, h(x, z), z); uv.push(x, z); }
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const a = j * (N + 1) + i, b = a + N + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ map: await loadTex('tex/mud.jpg', true, true), roughness: .95, metalness: 0, color: o.col ?? 0xffffff });
  const u = w.gu = { uN: G.noise, uCr: { value: 0 }, uAsh: U.ash, uPud: { value: o.pud ?? .5 }, uTile: { value: o.tile ?? .28 }, uT: G.t, uHeat: { value: 0 } };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vW=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = `varying vec3 vW; uniform sampler2D uN; uniform float uCr,uAsh,uPud,uTile,uT,uHeat; float hgt, pud, crk;
      vec2 h2(vec2 p){ return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453); }
      float vor(vec2 x){ vec2 n=floor(x), f=fract(x), mg, mr; float md=8.; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 g=vec2(float(i),float(j)), r=g+h2(n+g)-f; float d=dot(r,r); if(d<md){ md=d; mr=r; mg=g; } } md=8.; for(int j=-2;j<=2;j++) for(int i=-2;i<=2;i++){ vec2 g=mg+vec2(float(i),float(j)), r=g+h2(n+g)-f; if(dot(mr-r,mr-r)>1e-5) md=min(md,dot(.5*(mr+r),normalize(r-mr))); } return md; }
      vec3 bumpN(vec3 p, vec3 n, float h, float k){ vec3 sx=dFdx(p), sy=dFdy(p); vec3 r1=cross(sy,n), r2=cross(n,sx); float d=dot(sx,r1); vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2); return normalize(abs(d)*n-k*g); }\n` + s.fragmentShader
      .replace('#include <map_fragment>', `vec2 q=vW.xz; vec3 n1=texture2D(uN,q*.021).rgb, n2=texture2D(uN,q*.11+.3).rgb; vec3 a=texture2D(map,q*uTile).rgb, b=texture2D(map,mat2(.8,.6,-.6,.8)*q*uTile*.47+.37).rgb; float k=smoothstep(.35,.65,n1.r*.6+n2.r*.4); vec3 c=mix(a,b,k*.75)*(.62+.8*n1.g);
        float base=vW.y; pud=smoothstep(.56,.66,n1.b*.62+n2.b*.38+ (uPud-.5)); hgt=dot(c,vec3(.33))*(1.-pud);
        c=mix(c,c*.32,pud);
        crk=0.; if(uCr>.001){ vec2 e=q*.42+(textureLod(uN,q*.13,4.).rg-.5)*1.1+(textureLod(uN,q*.45,3.5).rb-.5)*.32; float r=vor(e), wd=uCr*(.050+.15*smoothstep(.35,.7,texture2D(uN,q*.05+.2).r)); float r2=vor(e*2.3+4.), w2=uCr*.022*smoothstep(.45,.62,n2.r); crk=max(smoothstep(wd,wd*.55,r),smoothstep(w2,w2*.4,r2)*step(.001,w2)); float lip=smoothstep(wd*2.6,wd,r)*(1.-crk); c*=1.+lip*.55; hgt=mix(hgt+lip*.5,-1.6,crk); c=mix(c,vec3(.010,.006,.004),crk); }
        c=mix(c,vec3(.23,.225,.22)*(.6+.8*n2.b),uAsh*.92); diffuseColor.rgb*=c;`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor=mix(roughnessFactor,.07,pud*(1.-uAsh));')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n float fw=length(fwidth(vW)); normal=bumpN(-vViewPosition,normal,hgt,.06*(1.-smoothstep(.02,.12,fw))*(1.-pud));')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance+=vec3(1.,.22,.03)*crk*uHeat;'); };
  const me = mesh(g, m); me.receiveShadow = true; w.scene.add(me); w.ground = me; return me;
}
// ---------- water with planar reflection ----------
export async function water(w, o = {}) {
  const n = await loadTex('tex/wnorm.png', false, true); const W = new Water(new THREE.PlaneGeometry(o.sx ?? 260, o.sz ?? 260), { textureWidth: o.res ?? 540, textureHeight: Math.round((o.res ?? 540) * 1.6), waterNormals: n, sunDirection: w.sd.clone(), sunColor: C(w.K.sun[0]).multiplyScalar(o.sunk ?? .5), waterColor: C(o.col ?? '#2c3320'), distortionScale: o.dist ?? 1.1, fog: true, alpha: 1 });
  W.material.fragmentShader = W.material.fragmentShader.replace('vec3( 0.1 ) + reflectionSample * 0.9', 'reflectionSample').replace('float rf0 = 0.3', 'float rf0 = 0.38'); W.rotation.x = -Math.PI / 2; W.position.set(o.x ?? 0, o.y ?? 0, o.z ?? 0); W.material.uniforms.size.value = o.size ?? 2.2; W.frustumCulled = false; w.scene.add(W); w.ups.push(T => { W.material.uniforms.time.value = T * (o.spd ?? .35); }); w.water = W; return W;
}
// ---------- billboard plants ----------
const swayGL = 'uniform float uT,uWind; uniform vec3 uCam; varying vec2 vQ; vec3 bbR;';
export async function plants(w, k, list, o = {}) { // list: [x,y,z,height,flip,shade]
  const t = await loadTex(`tex/${k}.png`), as = t.image.width / t.image.height; const g = new THREE.PlaneGeometry(1, 1, 1, 6); g.translate(0, .5, 0);
  const m = new THREE.MeshStandardMaterial({ map: t, alphaTest: .5, side: THREE.DoubleSide, roughness: .9, alphaToCoverage: true, color: o.col ?? 0xffffff }), tree = o.tree ?? /cypress|redwood|palm/.test(k);
  const u = { uT: G.t, uWind: G.wind, uCam: G.cam, uTr: { value: o.trans ?? .1 }, uSC: { value: C(w.K.sun[0]) }, uChar: { value: o.char ?? 0 }, uAsh: U.ash };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = swayGL + '\n' + s.vertexShader
      .replace('#include <beginnormal_vertex>', `vec3 ic=(modelMatrix*vec4(instanceMatrix[3].xyz,1.)).xyz; vec3 tc=normalize(vec3(uCam.x-ic.x,0.0001,uCam.z-ic.z)); bbR=normalize(cross(vec3(0.,1.,0.),tc)); vec3 objectNormal=normalize(tc*.55+vec3(0.,.55,0.)+bbR*position.x*1.3+vec3(0.,1.,0.)*(position.y-.5)*.5);`)
      .replace('#include <defaultnormal_vertex>', 'vec3 transformedNormal=normalize((viewMatrix*vec4(objectNormal,0.)).xyz);')
      .replace('#include <project_vertex>', `float ww=instanceMatrix[0][0], hh=instanceMatrix[1][1]; float ph=ic.x*1.3+ic.z*.7; float sw=(sin(uT*1.7+ph)+.5*sin(uT*3.9+ph*2.))*uWind*${tree ? '.018' : '.05'}*position.y*position.y*abs(hh); vec3 wp=ic+bbR*(position.x*ww+sw)+vec3(0.,position.y*hh,0.); vQ=position.xy; vec4 mvPosition=viewMatrix*vec4(wp,1.); gl_Position=projectionMatrix*mvPosition;`)
      .replace('#include <worldpos_vertex>', 'vec4 worldPosition=vec4(wp,1.);');
    s.fragmentShader = 'varying vec2 vQ; uniform float uTr,uChar,uAsh; uniform vec3 uSC;\n' + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>\n diffuseColor.rgb*=mix(.35,1.05,smoothstep(0.,.45,vQ.y+.08)); vec3 pc=diffuseColor.rgb; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(pc,vec3(.33)))*vec3(.32,.27,.24),uChar); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.2)*(.4+1.6*dot(pc,vec3(.33))*3.),uAsh*.8);`)
      .replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance+=diffuseColor.rgb*uSC*uTr*(1.-uChar);'); };
  const im = new THREE.InstancedMesh(g, m, list.length), M = new THREE.Matrix4(); im.frustumCulled = false; const c = C('#fff'); list.forEach((q, i) => { const [x, y, z, h, f = 1, sh = 1] = q; M.makeScale(h * as * f, h, 1).setPosition(x, y, z); im.setMatrixAt(i, M); im.setColorAt(i, c.setScalar(sh)); }); im.receiveShadow = true; w.scene.add(im); im.userData.u = u; return im;
}
// ring forest around a clearing. clear(x,z) -> true keeps the spot empty
export async function forest(w, o = {}) {
  const r = rng(o.seed ?? 5), clear = o.clear ?? ((x, z) => Math.hypot(x, z) < 9), out = {}; const R = o.R ?? 95;
  const put = (k, n, r0, r1, h0, h1) => { const L = []; let g = 0; while (L.length < n && g++ < n * 14) { const a = r() * TAU, d = r0 + Math.pow(r(), .62) * (r1 - r0), x = Math.cos(a) * d, z = Math.sin(a) * d; if (clear(x, z)) continue; L.push([x, w.h(x, z) - .05, z, h0 + r() * (h1 - h0), r() < .5 ? 1 : -1, .62 + r() * .5]); } out[k] = L; };
  const q = o.dens ?? 1, lo = o.low ?? 1, r0 = o.r0 ?? 7;
  put('cypress', 26 * q | 0, r0 + 9, R, 17, 27); put('redwood', 46 * q | 0, r0 + 12, R, 20, 36); put('palm', 26 * q | 0, r0 + 4, R * .8, 8, 15);
  put('fern', 170 * lo | 0, r0, 46, .8, 1.9); put('cycad', 60 * lo | 0, r0 + 1, 55, 1.6, 3.6); put('fan', 60 * lo | 0, r0, 50, 1.2, 2.6); put('horse', 60 * lo | 0, r0, 40, 1.4, 3.0); put('bush', 90 * lo | 0, r0, 45, .7, 1.7); put('reed', 60 * lo | 0, r0, 40, 1.2, 2.2);
  w.pl = {}; for (const k in out) if (out[k].length) w.pl[k] = await plants(w, k, out[k], o.pl ?? {}); return w.pl;
}
// foreground leaves pinned near the lens: spots [k, sx, sy, dist, h] in camera space
export async function fore(w, spots) { const im = []; for (const [k, x, y, d, h, f = 1] of spots) { const p = await plants(w, k, [[0, 0, 0, h, f, .35]], { trans: .05 }); im.push([p, x, y, d, h]); } return { set(on = true) { im.forEach(([p, x, y, d]) => { p.visible = on; if (!on) return; const q = V(x * d * .5, y * d * .5, -d).applyQuaternion(w.cam.quaternion).add(w.cam.position); p.position.copy(q); p.updateMatrixWorld(); }); } }; }
// ---------- streak / dot particles in a box around the camera ----------
export function bits(w, n, o = {}) {
  const r = rng(o.seed ?? 9), a = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) a[i] = r(); const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, -1, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 1, 3, 2]); g.setAttribute('r', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = n;
  const u = { t: G.t, cam: G.cam, B: { value: V(...(o.box ?? [16, 10, 16])) }, vel: { value: V(...(o.vel ?? [0, -1, 0])) }, len: { value: o.len ?? 0 }, wd: { value: o.w ?? .01 }, c1: { value: C(o.c1 ?? '#fff').multiplyScalar(o.k ?? 1) }, c2: { value: C(o.c2 ?? o.c1 ?? '#fff').multiplyScalar(o.k ?? 1) }, op: { value: o.op ?? 1 }, tw: { value: o.tw ?? 0 }, off: { value: V(...(o.off ?? [0, 0, 0])) }, fl: { value: o.flick ?? 0 }, y0: { value: o.floor ?? -1e3 } };
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: o.add === false ? THREE.NormalBlending : THREE.AdditiveBlending, uniforms: u, vertexShader: `attribute vec4 r; uniform float t,len,wd,tw,y0; uniform vec3 cam,B,vel,off; varying vec2 q; varying float a,k,s; void main(){ vec3 c=cam+off; float sp=.7+.6*r.w; vec3 p=r.xyz*B+vel*t*sp; p.x+=sin(t*(1.+r.x*2.)+r.y*40.)*tw; p.z+=cos(t*(1.2+r.z*2.)+r.x*40.)*tw; p=mod(p-c+B*.5,B)-B*.5+c;
      vec3 d=length(vel)>0.?normalize(vel):vec3(0.,-1.,0.); vec3 vw=normalize(p-cam); vec3 sd=normalize(cross(d,vw)); float sz=wd*(.5+1.3*r.w*r.w); vec3 up=len>0.?-d:cross(sd,vw); float L=len>0.?len*(.6+.8*r.x):sz*2.; vec3 wp=p+sd*position.x*sz+up*(position.y*L-(len>0.?0.:sz)); q=vec2(position.x,position.y); float D=distance(p,cam); a=smoothstep(.25,.9,D)*(len>0.?1.:min(1.,D*.45))*smoothstep(B.x*.55,B.x*.3,D)*step(y0,p.y); k=r.y; s=r.w; gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.); }`,
    fragmentShader: `varying vec2 q; varying float a,k,s; uniform vec3 c1,c2; uniform float op,len,t,fl; void main(){ float f; if(len>0.) f=(1.-q.x*q.x)*pow(1.-q.y,1.8)+smoothstep(.12,.0,length(vec2(q.x*.12,q.y-.06)))*.8; else f=pow(max(0.,1.-length(vec2(q.x,q.y*2.-1.))),1.3); f*=mix(1.,.45+.55*sin(t*(9.+k*20.)+k*60.),fl); gl_FragColor=vec4(mix(c1,c2,k),f*a*op); }` });
  const me = mesh(g, m); me.renderOrder = 6; w.scene.add(me); me.userData.u = u; return me;
}
// flashes where beads hit the ground (or rings on water)
export function hits(w, n, o = {}) {
  const r = rng(o.seed ?? 19), a = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) a[i] = r(); const g = new THREE.InstancedBufferGeometry(), b = new THREE.PlaneGeometry(1, 1); g.index = b.index; g.setAttribute('position', b.attributes.position); g.setAttribute('r', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = n;
  const u = { t: G.t, c: { value: V(...(o.c ?? [0, 0, 0])) }, R: { value: o.R ?? 8 }, col: { value: C(o.col ?? '#ffb14a').multiplyScalar(o.k ?? 3) }, sz: { value: o.s ?? .12 }, op: { value: o.op ?? 1 }, rate: { value: o.rate ?? 2 } };
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: u, vertexShader: `attribute vec4 r; uniform float t,R,sz,rate; uniform vec3 c; varying vec2 q; varying float f; void main(){ float ph=t*rate*(.6+.8*r.w)+r.z; float n=floor(ph); f=fract(ph); float a=fract(r.x+n*.618)*6.283, d=sqrt(fract(r.y+n*.754))*R; vec3 p=c+vec3(cos(a)*d,.03,sin(a)*d); q=position.xy*2.; vec4 mv=viewMatrix*vec4(p,1.); float s=sz*(.4+r.w)*(.3+f*2.2); mv.xy+=position.xy*vec2(s*1.8,s*1.2)+vec2(0.,s*.35); gl_Position=projectionMatrix*mv; }`,
    fragmentShader: 'varying vec2 q; varying float f; uniform vec3 col; uniform float op; void main(){ float d=length(q); float a=atan(q.y,q.x); float ray=.55+.45*sin(a*9.+f*3.); float v=pow(max(0.,1.-d),1.4)*mix(1.,ray,f)*pow(1.-f,2.2); gl_FragColor=vec4(col,v*op); }' });
  const me = mesh(g, m); me.renderOrder = 5; w.scene.add(me); me.userData.u = u; return me;
}
// procedural flames
export function fire(w, list0, o = {}) { // [x,y,z,height,width]
  const fr = rng(77), list = []; for (const f of list0) for (let i = 0; i < (o.m ?? 4); i++) { const k = i ? .35 + fr() * .5 : 1; list.push([f[0] + (fr() - .5) * f[4] * (i ? 1.3 : 0), f[1] - .05 * f[3], f[2] + (fr() - .5) * f[4] * .5, f[3] * k * 1.15, f[4] * (i ? .45 + fr() * .35 : .95)]); }
  const g = new THREE.InstancedBufferGeometry(), b = new THREE.PlaneGeometry(1, 1); b.translate(0, .5, 0); g.index = b.index; g.setAttribute('position', b.attributes.position); 
  const A = new Float32Array(list.length * 3), S = new Float32Array(list.length * 2); list.forEach((q, i) => { A.set(q.slice(0, 3), i * 3); S.set([q[3], q[4] ?? q[3] * .7], i * 2); }); g.setAttribute('c', new THREE.InstancedBufferAttribute(A, 3)); g.setAttribute('s', new THREE.InstancedBufferAttribute(S, 2)); g.instanceCount = list.length;
  const u = { t: G.t, n: G.noise, cam: G.cam, k: { value: o.k ?? 1 } };
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: u, vertexShader: 'attribute vec3 c; attribute vec2 s; uniform vec3 cam; varying vec2 q; varying float e; void main(){ vec3 tc=normalize(vec3(cam.x-c.x,0.0001,cam.z-c.z)); vec3 r=cross(vec3(0.,1.,0.),tc); vec3 p=c+r*position.x*s.y+vec3(0.,position.y*s.x,0.); q=vec2(position.x*2.,position.y); e=c.x*.37+c.z*.71; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }',
    fragmentShader: 'uniform sampler2D n; uniform float t,k; varying vec2 q; varying float e; void main(){ float y=q.y; vec2 p=vec2(q.x*.22+e,y*.3-t*.55+e); float a=texture2D(n,p).r, b=texture2D(n,p*2.3+vec2(.3,-t*.45)).r, g=texture2D(n,p*5.1+vec2(.1,-t*.7)).g; float w=(a*.55+b*.45-.5)*2.; float x=abs(q.x+w*(.15+y*1.1)*.75); float f=smoothstep(.80*(1.-y*.78)*(.55+.45*smoothstep(0.,.25,y)),.0,x)*smoothstep(1.,.18,y+w*.9+abs(q.x)*.25)*smoothstep(0.,.20,y-.05*q.x*q.x)*smoothstep(1.,.72,y); f*=.62+.75*g; f=clamp(pow(f,1.15),0.,1.); vec3 c=mix(vec3(1.,.10,.01),vec3(1.,.52,.08),smoothstep(.15,.6,f)); c=mix(c,vec3(1.,.9,.5),smoothstep(.65,1.,f)); gl_FragColor=vec4(c*f*k*.85,1.); }' });
  const me = mesh(g, m); me.renderOrder = 4; w.scene.add(me); me.userData.u = u; return me;
}
export function glow(col, size = 1, k = 1, o = {}) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft(), color: C(col).multiplyScalar(k), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false, ...o })); s.scale.setScalar(size); s.renderOrder = 7; return s; }
// soft smoke / dust puffs: n sprites, set(fn(i)->[x,y,z,size,opacity])
export function puffs(w, n, col = '#8a7a66', o = {}) { const g = new THREE.Group(), r = rng(o.seed ?? 3), t = (puffs.t ??= keep(canvasTex(256, 256, (c, W) => { const id = c.createImageData(W, W); for (let y = 0; y < W; y++) for (let x = 0; x < W; x++) { const d = Math.hypot(x - 128, y - 128) / 128, i = (y * W + x) * 4, f = clamp((1 - d) * 1.5) * clamp(.55 + fbm(x * .02, y * .02, 1, 5) * 1.5); const l = 190 + 60 * fbm(x * .03, y * .03, 7, 4) - (y / W) * 50; id.data[i] = id.data[i + 1] = id.data[i + 2] = l; id.data[i + 3] = 255 * f * f * (3 - 2 * f); } c.putImageData(id, 0, 0); })));
  const d = []; for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, color: C(col), transparent: true, depthWrite: false, opacity: 0, rotation: r() * TAU, fog: o.fog ?? true })); s.renderOrder = 3; g.add(s); d.push([r(), r(), r(), r()]); } w.scene.add(g); g.userData.set = f => g.children.forEach((s, i) => { const q = f(i, d[i]); if (!q || q[4] <= .003) { s.visible = false; return; } s.visible = true; s.position.set(q[0], q[1], q[2]); s.scale.setScalar(q[3]); s.material.opacity = q[4]; if (q[5] != null) s.material.rotation = q[5]; }); return g; }
export const project = (w, p) => { const q = V(...p).project(w.cam); return [(q.x * .5 + .5) * (window.RW || 1080), (-q.y * .5 + .5) * (window.RH || 1920), q.z]; };
export function log(L = 6, R = .35, seed = 1) { const g = new THREE.CylinderGeometry(R * .85, R, L, 22, 24); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), k = 1 + .10 * ridge(a * 2.2, y * .5, seed, 3) + .06 * noise(a * 9, y * .8, seed); p.setXYZ(i, x * k, y, z * k); } const uv = g.attributes.uv, U0 = Math.max(2, Math.round(TAU * R / 1.1)) , V0 = L / (TAU * R / U0) * .5; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * U0, uv.getY(i) * V0 + seed * .37); g.rotateZ(Math.PI / 2); g.computeVertexNormals(); return g; }
let _bark; export const setBark = t => { _bark = t; }; export const barkTex = () => _bark ??= keep(canvasTex(256, 512, (g, w, h) => { const id = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const u = x / w, v = y / h, k = clamp(.25 + .75 * ridge(Math.cos(u * TAU) * 3.2, Math.sin(u * TAU) * 3.2, v * 3, 5) * .9), i = (y * w + x) * 4; id.data[i] = 30 + k * 112; id.data[i + 1] = 22 + k * 86; id.data[i + 2] = 16 + k * 62; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); }));
export const bark = ({ fine, ...o0 } = {}) => { const o = { fine }; return new THREE.MeshStandardMaterial({ map: barkTex(), bumpMap: barkTex(), bumpScale: 3, roughness: .95, ...o0, customProgramCacheKey: () => 'bark' + !!fine, onBeforeCompile: s => { s.uniforms.bn = G.noise; s.fragmentShader = 'uniform sampler2D bn;\n' + s.fragmentShader.replace('#include <map_fragment>', `vec4 b1=texture2D(map,vMapUv), b2=texture2D(map,vMapUv*vec2(${o.fine ? '1.63,1.41' : '.61,.57'})+.31); float bk=textureLod(bn,vMapUv*vec2(.11,.16),2.).r; diffuseColor.rgb*=mix(b1.rgb,b2.rgb,smoothstep(.38,.60,bk))*(.75+.5*textureLod(bn,vMapUv*.07+.4,1.).r);`); } }); };
