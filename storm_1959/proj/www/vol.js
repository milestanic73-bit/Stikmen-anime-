// Volumetric clouds. 'cb' = baked cumulonimbus seen from outside (km), 'in' = inside the storm (metres, tiling noise). Half-res raymarch against scene depth, 3x3 denoise, depth-aware upsample.
import * as THREE from 'three';
import { W, H } from './lib.js';
const cache = {};
async function tex3(name, x, y, z, ch) { if (cache[name]) return cache[name]; const b = new Uint8Array(await (await fetch(`tex/${name}.bin`)).arrayBuffer()); const t = new THREE.Data3DTexture(b, x, y, z); t.format = ch === 4 ? THREE.RGBAFormat : THREE.RGFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = ch === 2 ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.unpackAlignment = 1; t.needsUpdate = true; t.userData.keep = true; return cache[name] = t; }
export const SUN = new THREE.Vector3(-.80, .42, .43).normalize();
const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }';
const HEAD = `precision highp float; precision highp sampler3D; varying vec2 v; uniform sampler2D tD; uniform mat4 iP, cW; uniform vec3 cam; uniform float nr, fr, T; uniform sampler3D vn; uniform vec4 L[4]; uniform vec3 LC;
 float dist(vec2 u, vec3 rv){ float d=textureLod(tD,u,0.).r; if(d>=.999999) return 1e9; float z=nr*fr/(fr-d*(fr-nr)); return z/-rv.z; }
 float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }`;
const CB = HEAD + `uniform sampler3D vc; uniform vec3 O, sunC, skyC, sunD, haze, gndC; uniform float S, er, ex, hz, wsp;
 const vec3 B0=vec3(-20.,0.,-20.), BS=vec3(40.,16.,40.);
 void main(){ vec4 q=iP*vec4(v*2.-1.,1.,1.); vec3 rv=normalize(q.xyz/q.w); vec3 rd=normalize((cW*vec4(rv,0.)).xyz); vec3 ro=O+cam*S; float zm=dist(v,rv)*S;
  vec3 iv=1./(rd+vec3(1e-6)), a=(B0-ro)*iv, b=(B0+BS-ro)*iv, mn=min(a,b), mx=max(a,b); float t0=max(max(mn.x,mn.y),max(mn.z,0.)), t1=min(min(mx.x,mx.y),min(mx.z,zm)); vec3 col=vec3(0.); float Tr=1.; if(t1<=t0){ gl_FragColor=vec4(0.,0.,0.,1.); return; }
  float mu=dot(rd,sunD), ph=.55+.55*pow(max(mu,0.),6.)*1.6+.25*pow(max(-mu,0.),2.); float t=t0, jit=ign(gl_FragCoord.xy); t+=jit*(.03+.016*t);
  for(int i=0;i<112;i++){ if(t>t1||Tr<.012) break; vec3 p=ro+rd*t; vec4 s=textureLod(vc,(p-B0)/BS,0.); float ds=.030+.0155*t; if(s.a<.004&&s.r<.004){ t+=ds*3.2; continue; } if(s.r<.01){ t+=ds*1.25; continue; }
   vec3 w=vec3(T*wsp,0.,0.); vec2 n1=textureLod(vn,p*.36+w,0.).rg, n2=textureLod(vn,p*1.31+w*2.,0.).rg; float e=(1.-n1.g)*.62+(1.-n2.g)*.38; if(t<4.){ vec2 n3=textureLod(vn,p*4.7+w*5.,0.).rg; e=mix(e,1.-n3.r,.30*smoothstep(4.,.5,t)); }
   float d=clamp((s.r-e*er*(1.15-s.r*.6))/(1.-er*.55),0.,1.); if(d<.004){ t+=ds; continue; }
   float ext=d*ex, tr=exp(-ext*ds), sT=s.g*s.g; { vec3 l1=p+sunD*.24, l2=p+sunD*.62; float o1=textureLod(vc,(l1-B0)/BS,0.).r-(1.-textureLod(vn,l1*.36+w,0.).g)*er*.8, o2=textureLod(vc,(l2-B0)/BS,0.).r; sT*=.16+.84*exp(-1.9*max(o1,0.)-1.1*o2); } float pw=1.-.5*exp(-d*5.); vec3 li=sunC*(sT*ph*(.55+.75*n1.g)+.10*s.g)*pw+skyC*(s.b*.85+.07)*(.62+.55*n2.g)+gndC*smoothstep(6.,1.,p.y)*.3;
   for(int k=0;k<4;k++) if(L[k].w>0.){ float r=length(p-L[k].xyz); li+=LC*L[k].w*exp(-r*.9)/(.10+r*r*.55); }
   float am=1.-exp(-t*hz); li=mix(li,haze,am); col+=Tr*li*(1.-tr); Tr*=tr; t+=ds*mix(1.,.72,d); }
  gl_FragColor=vec4(col,Tr); }`;
const IN = HEAD + `uniform vec3 top, bot, wind; uniform float dn, clr, ex, sc, far, lo, b0, b1;
 void main(){ vec4 q=iP*vec4(v*2.-1.,1.,1.); vec3 rv=normalize(q.xyz/q.w); vec3 rd=normalize((cW*vec4(rv,0.)).xyz); float zm=min(dist(v,rv),far); vec3 col=vec3(0.); float Tr=1., jit=ign(gl_FragCoord.xy); float t=.4+jit*.7;
  for(int i=0;i<40;i++){ if(t>zm||Tr<.012) break; float ds=.7+.115*t; vec3 p=cam+rd*t, w=p*sc-wind*T*sc; float n=textureLod(vn,w*.0065,0.).r*.62+textureLod(vn,w*.0231+.3,0.).r*.38; vec2 f=textureLod(vn,w*.083+.6,0.).rg; n+=(f.r-.5)*.20;
   float d=smoothstep(lo,lo+.26,n)*smoothstep(clr*.35,clr*1.7,t); d=max(d,dn*.10*smoothstep(0.,clr,t)); d*=smoothstep(b0,b1,p.y+(n-.5)*(b1-b0)*1.6); float ext=d*ex, sd=ds; if(t+ds>zm) sd=zm-t; float tr=exp(-ext*sd); float gy=clamp(rd.y*.55+.5+(n-.5)*.7,0.,1.); vec3 li=mix(bot,top,gy)*(.15+2.0*n*n*n+.35*f.g*f.g);
   for(int k=0;k<4;k++) if(L[k].w>0.){ vec3 dl=p-L[k].xyz; float r=length(dl); li+=LC*L[k].w*(.10+1.9*n*n*n+.5*f.g*f.g)*exp(-r*.020)/(.35+r*r*.0050); }
   col+=Tr*li*(1.-tr); Tr*=tr; t+=ds; }
  gl_FragColor=vec4(col,Tr); }`;
const BL = `varying vec2 v; uniform sampler2D tA, tD; uniform vec2 px; uniform float nr, fr; float z(vec2 u){ float d=textureLod(tD,u,0.).r; return nr*fr/(fr-d*(fr-nr)); }
 void main(){ float z0=z(v); vec4 s=vec4(0.); float w=0.; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 u=v+vec2(float(i),float(j))*px; float k=(i==0&&j==0)?1.:step(abs(z(u)-z0),z0*.08+.02); s+=textureLod(tA,u,0.)*k; w+=k; } gl_FragColor=s/w; }`;
const UP = `varying vec2 v; uniform sampler2D tA, tD; uniform vec2 px; uniform float nr, fr, gain; float z(vec2 u){ float d=textureLod(tD,u,0.).r; return nr*fr/(fr-d*(fr-nr)); }
 void main(){ float z0=z(v); vec2 q=v/px-.5, f=fract(q), b=(floor(q)+.5)*px; vec4 s=vec4(0.); float w=0.; for(int j=0;j<=1;j++) for(int i=0;i<=1;i++){ vec2 u=b+vec2(float(i),float(j))*px; float k=(i==0?1.-f.x:f.x)*(j==0?1.-f.y:f.y)+.002; k*=1./(.02+abs(z(u)-z0)/z0*8.); s+=textureLod(tA,u,0.)*k; w+=k; } gl_FragColor=s/w; }`;
export async function vol(kind, o = {}) {
  const vn = await tex3('nz', 128, 128, 128, 2), vc = kind === 'cb' ? await tex3('cb', 320, 128, 320, 4) : null; const q = o.q ?? .5, w = Math.round(W * q), h = Math.round(H * q);
  const mk = () => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); const A = mk(), Bt = mk(); const C = (c, k = 1) => new THREE.Color(c).multiplyScalar(k), v3 = () => new THREE.Vector3();
  const base = { tD: { value: null }, iP: { value: new THREE.Matrix4() }, cW: { value: new THREE.Matrix4() }, cam: { value: v3() }, nr: { value: .1 }, fr: { value: 100 }, T: { value: 0 }, vn: { value: vn }, L: { value: [0, 1, 2, 3].map(() => new THREE.Vector4()) }, LC: { value: C('#b9ccff') } };
  const U = kind === 'cb' ? { ...base, vc: { value: vc }, O: { value: new THREE.Vector3(0, 14.3, 0) }, S: { value: .001 }, sunC: { value: C('#ffd9a8', 2.35) }, skyC: { value: C('#4f7ac8', .46) }, sunD: { value: SUN }, haze: { value: C('#8fabd2', .62) }, gndC: { value: C('#4b5a78', .3) }, er: { value: .62 }, ex: { value: 9 }, hz: { value: .006 }, wsp: { value: .0 } }
    : { ...base, top: { value: C('#5a6f90', .30) }, bot: { value: C('#0c111b', .45) }, wind: { value: new THREE.Vector3(8, 30, 3) }, dn: { value: 1 }, clr: { value: 11 }, ex: { value: .13 }, sc: { value: 1 }, far: { value: 260 }, lo: { value: .40 }, b0: { value: -1e5 }, b1: { value: -9e4 } };
  const px = new THREE.Vector2(1 / w, 1 / h), g = new THREE.PlaneGeometry(2, 2), cm = new THREE.Camera(); const pass = (fs, u, x = {}) => { const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false, ...x }), s = new THREE.Scene(), me = new THREE.Mesh(g, m); me.frustumCulled = false; s.add(me); return s; };
  const u2 = { tA: { value: A.texture }, tD: base.tD, px: { value: px }, nr: base.nr, fr: base.fr }, u3 = { ...u2, tA: { value: Bt.texture }, gain: { value: 1 } };
  const sM = pass(kind === 'cb' ? CB : IN, U), sB = pass(BL, u2), sU = pass(UP, u3, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.SrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, transparent: true });
  return { U, on: true, light(i, x, y, z, k) { U.L.value[i].set(x, y, z, k); }, dark() { U.L.value.forEach(l => { l.w = 0; }); },
    render(r, dt, c, target, T) { base.tD.value = dt; base.iP.value.copy(c.projectionMatrixInverse); base.cW.value.copy(c.matrixWorld); base.cam.value.copy(c.position); base.nr.value = c.near; base.fr.value = c.far; base.T.value = T; r.setRenderTarget(A); r.render(sM, cm); r.setRenderTarget(Bt); r.render(sB, cm); r.setRenderTarget(target); r.autoClear = false; r.render(sU, cm); r.autoClear = true; } };
}
