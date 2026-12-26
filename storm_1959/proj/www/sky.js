// High-altitude sky dome: deep blue zenith, warm haze toward the sun, sea of cloud and ocean far below.
import * as THREE from 'three';
import { renderer, W, H } from './lib.js';
import { V, C, G, mesh, noise } from './world.js';
import { loadTex } from './dino.js';
import { SUN } from './vol.js';
export const SKIES = {
  high: { top: '#04102e', mid: '#2458a6', hor: '#a9c4e4', warm: '#ffb878', gnd: '#24405e', deck: 1, sun: ['#ffd9a8', 4.6], hemi: ['#86aee8', '#8f9db4', .85], fill: .25, env: .55, exp: 1.0, alt: 14.3 },
  mid: { top: '#0c2450', mid: '#3b6fae', hor: '#b9c6d6', warm: '#ffb070', gnd: '#2c4256', deck: 1, sun: ['#ffcf98', 4.0], hemi: ['#8db0e0', '#6f7c92', .9], fill: .25, env: .5, exp: 1.0, alt: 6 },
  storm: { top: '#0c1018', mid: '#141b28', hor: '#1c2636', warm: '#1c2636', gnd: '#0a0d14', deck: 0, sun: ['#a8bce0', .55], hemi: ['#6b83ac', '#1a2130', .85], fill: .7, env: .45, exp: 1.15, alt: 6 },
  dusk: { top: '#1c2434', mid: '#3d4759', hor: '#7a7f86', warm: '#d98a52', gnd: '#20261f', deck: 0, sun: ['#ffb27a', 1.5], hemi: ['#8d9ebc', '#3a3d34', 1.0], fill: .5, env: .55, exp: 1.12, alt: .02 },
};
export async function sky(kind, o = {}) {
  const K = { ...SKIES[kind], ...o }, scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(42, W / H, o.near ?? .1, o.far ?? 4000); scene.add(cam); G.noise.value ??= await loadTex('tex/noise.png', false, true); const sd = (o.sd ? V(...o.sd) : SUN.clone()).normalize();
  const su = { top: { value: C(K.top) }, mid: { value: C(K.mid) }, hor: { value: C(K.hor) }, warm: { value: C(K.warm) }, gnd: { value: C(K.gnd) }, sd: { value: sd }, n: G.noise, alt: { value: K.alt }, deck: { value: K.deck }, T: G.t, fl: { value: 0 }, flc: { value: C('#b9ccff') }, off: { value: new THREE.Vector2(0, 0) } };
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false, uniforms: su, vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 d; uniform vec3 top,mid,hor,warm,gnd,sd,flc; uniform sampler2D n; uniform float alt,deck,T,fl; uniform vec2 off;
    void main(){ vec3 q=normalize(d); float e=q.y; float mu=max(dot(q,sd),0.), az=max(dot(normalize(q.xz+1e-5),normalize(sd.xz)),0.); vec3 h=mix(hor,warm,pow(az,3.)*.75); vec3 c=mix(h,mid,1.-exp(-max(e,0.)*5.5)); c=mix(c,top,smoothstep(.12,.95,e)); c+=vec3(1.,.72,.42)*(.30*pow(mu,10.)+.6*pow(mu,90.)+14.*smoothstep(.99955,.9998,mu));
      if(e<0.){ float t=alt/max(-e,.004); vec2 p=q.xz*t+off; float far=1.-exp(-t*.0085); vec3 g=gnd*(.72+.5*texture2D(n,p*.0043).r); if(deck>0.){ float a=texture2D(n,p*.0061+.2).r*.55+texture2D(n,p*.021).g*.3+texture2D(n,p*.071).r*.15; float s=texture2D(n,(p+sd.xz*1.1)*.0061+.2).r*.55+texture2D(n,(p+sd.xz*1.1)*.021).g*.3; float k=smoothstep(.46,.60,a); vec3 cc=mix(vec3(.42,.50,.66),vec3(1.12,.95,.80),clamp((a-s*.95)*5.+.35,0.,1.)); g=mix(g*(1.-.35*smoothstep(.40,.58,s)),cc,k*.92*deck); } c=mix(g,h*.96,far); } c+=flc*fl; gl_FragColor=vec4(c,1.); }` });
  const dome = mesh(new THREE.SphereGeometry(500, 48, 32), m); dome.renderOrder = -20; dome.scale.setScalar((o.far ?? 4000) * .8 / 500); scene.add(dome);
  { const es = new THREE.Scene(); es.add(mesh(dome.geometry, m)); const pm = new THREE.PMREMGenerator(renderer), rt = pm.fromScene(es, 0, .1, 1000); scene.environment = rt.texture; scene.environmentIntensity = K.env; pm.dispose(); }
  const hemi = new THREE.HemisphereLight(...K.hemi); scene.add(hemi); const sun = new THREE.DirectionalLight(...K.sun); sun.castShadow = o.shadow ?? true; sun.shadow.mapSize.set(1536, 1536); const sh = o.shR ?? 11; Object.assign(sun.shadow.camera, { left: -sh, right: sh, top: sh, bottom: -sh, near: 1, far: 90 }); sun.shadow.bias = -.0005; sun.shadow.normalBias = o.nb ?? .05; sun.shadow.radius = 3; scene.add(sun, sun.target);
  const fill = new THREE.DirectionalLight(o.fillC ?? '#dfe8ff', K.fill); scene.add(fill, fill.target); const flash = new THREE.PointLight('#bcd0ff', 0, 0, .8); scene.add(flash);
  const w = { scene, cam, camera: cam, sun, hemi, fill, flash, K, su, sd, exposure: K.exp, h: () => 0, ups: [], bloom: o.bloom ?? { strength: .25, radius: .6, threshold: .95 } };
  w.focus = (q, d = sd) => { sun.target.position.set(...q); sun.position.set(q[0] + d.x * 40, q[1] + d.y * 40, q[2] + d.z * 40); sun.target.updateMatrixWorld(); };
  w.upd = T => { G.t.value = T; G.cam.value.copy(cam.position); dome.position.copy(cam.position); const f = V(0, 0, -1).applyQuaternion(cam.quaternion); fill.position.copy(cam.position).add(V(.7, 1.2, .2).applyQuaternion(cam.quaternion)); fill.target.position.copy(cam.position).add(f.multiplyScalar(6)); fill.target.updateMatrixWorld(); w.ups.forEach(u => u(T)); };
  return w;
}
