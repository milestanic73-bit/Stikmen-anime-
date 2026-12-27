// Texture recipes (procedural colour + height + roughness, all tileable). export_tex.mjs turns them into PNG maps for Blender.
import * as THREE from 'three';
import { renderer, rng, clamp, lerp } from './lib.js';
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), C = c => new THREE.Color(c), TAU = Math.PI * 2;
export const sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const keep = t => { t.userData.keep = true; return t; };
export const mesh = (g, m, sh = true) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = sh; return o; };
export const G = { t: { value: 0 }, sun: { value: V(.4, .8, .4).normalize() }, sunC: { value: C('#fff1d8') }, wind: { value: 1 }, waterY: { value: 0 } };

// The 16 techniques. ON.x.value = 0 shows the plain version (for before/after checks), 1 = detail.
export const TECH = {
  displacement: 'Displacement Mapping', procedural: 'Procedural Texture', alpha: 'Alpha Mask', tree: 'Fractal Tree', shadow: 'Soft Shadows', reflection: 'Planar Reflection', flow: 'Flow Map', particles: 'Particle System',
  ao: 'Ambient Occlusion', volumetric: 'Volumetric Lighting', poisson: 'Poisson Disk Sampling', splat: 'Texture Splatting', turbulence: 'Turbulence', wear: 'Edge Wear', sss: 'Subsurface Scattering', gi: 'Global Illumination' };
export const ON = Object.fromEntries(Object.keys(TECH).map(k => [k, { value: 1 }]));
const swaps = []; // geometry techniques: [key, detailed object, plain object | null]
export const swap = (key, full, plain = null) => { swaps.push([key, full, plain]); return full; };
export const setTech = (on = null) => { for (const k in ON) ON[k].value = on === null || on === true ? 1 : on === false ? 0 : (on[k] ?? 1); for (const [k, f, p] of swaps) { const q = ON[k].value > .5; if (f) f.visible = q; if (p) p.visible = !q; } };

// ---------- noise (CPU) ----------
const P = new Uint8Array(512); { const r = rng(77), p = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) P[i] = p[i & 255]; }
const fd = t => t * t * t * (t * (t * 6 - 15) + 10), gr = (h, x, y, z) => { h &= 15; const u = h < 8 ? x : y, v = h < 4 ? y : h === 12 || h === 14 ? x : z; return ((h & 1) ? -u : u) + ((h & 2) ? -v : v); };
export function noise(x, y = 0, z = 0) { const X = Math.floor(x) & 255, Y = Math.floor(y) & 255, Z = Math.floor(z) & 255; x -= Math.floor(x); y -= Math.floor(y); z -= Math.floor(z); const u = fd(x), v = fd(y), w = fd(z), A = P[X] + Y, AA = P[A] + Z, AB = P[A + 1] + Z, B = P[X + 1] + Y, BA = P[B] + Z, BB = P[B + 1] + Z, L = lerp;
  return L(L(L(gr(P[AA], x, y, z), gr(P[BA], x - 1, y, z), u), L(gr(P[AB], x, y - 1, z), gr(P[BB], x - 1, y - 1, z), u), v), L(L(gr(P[AA + 1], x, y, z - 1), gr(P[BA + 1], x - 1, y, z - 1), u), L(gr(P[AB + 1], x, y - 1, z - 1), gr(P[BB + 1], x - 1, y - 1, z - 1), u), v), w); }
export const fbm = (x, y, z = 0, o = 4) => { let s = 0, a = .5; for (let i = 0; i < o; i++) { s += noise(x, y, z) * a; x *= 2.03; y *= 2.03; z *= 2.03; a *= .5; } return s; };
export const ridge = (x, y, z = 0, o = 4) => { let s = 0, a = .5; for (let i = 0; i < o; i++) { s += (1 - Math.abs(noise(x, y, z)) * 2) * a; x *= 2.1; y *= 2.1; z *= 2.1; a *= .5; } return s; };
const h3 = (x, y, z) => { let h = P[(P[(P[x & 255] + y) & 255] + z) & 255]; return [P[h] / 255, P[h + 1] / 255, P[h + 2] / 255]; };
export function voronoi(x, y, z) { const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z); let a = 9, b = 9; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (let k = -1; k < 2; k++) { const q = h3(X + i, Y + j, Z + k), d = (X + i + q[0] - x) ** 2 + (Y + j + q[1] - y) ** 2 + (Z + k + q[2] - z) ** 2; if (d < a) { b = a; a = d; } else if (d < b) b = d; } return [Math.sqrt(a), Math.sqrt(b)]; }

// ---------- texture baker ----------
// recipe(vec2 uv 0..1, out vec3 col, out float h, out float ro, out float mt): everything tiles. Result A = colour (gamma 2) + height, B = normal.xy, roughness, cavity
const TN = `
float hs(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 hs2(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float gn(vec2 p,vec2 r){ vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.); vec2 a=mod(i,r),b=mod(i+vec2(1,0),r),c=mod(i+vec2(0,1),r),d=mod(i+1.,r);
  #define GG(q,o) dot(normalize(hs2(q+17.3)*2.-1.),f-o)
  return mix(mix(GG(a,vec2(0)),GG(b,vec2(1,0)),u.x),mix(GG(c,vec2(0,1)),GG(d,vec2(1)),u.x),u.y); }
float fb(vec2 uv,vec2 r,int o){ float s=0.,a=.5; for(int i=0;i<9;i++){ if(i>=o)break; s+=a*gn(uv*r+float(i)*5.,r); r*=2.; a*=.5; } return s; }
float rg(vec2 uv,vec2 r,int o){ float s=0.,a=.5; for(int i=0;i<9;i++){ if(i>=o)break; s+=a*(1.-abs(gn(uv*r+float(i)*5.,r))*2.); r*=2.; a*=.5; } return s; }
vec3 vr(vec2 p,vec2 r){ vec2 i=floor(p),f=fract(p); float a=9.,b=9.,id=0.; for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){ vec2 g=vec2(x,y),q=mod(i+g,r),o=g+hs2(q+3.1)-f; float d=dot(o,o); if(d<a){b=a;a=d;id=hs(q+9.7);} else if(d<b)b=d; } return vec3(sqrt(a),sqrt(b),id); }
float ss(float a,float b,float x){ return smoothstep(a,b,x); }
`;
const fsq = (() => { const sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); m.frustumCulled = false; sc.add(m); return (mat, rt, clear = false) => { m.material = mat; const ac = renderer.autoClear, sa = renderer.shadowMap.autoUpdate; renderer.autoClear = clear; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(rt); renderer.render(sc, cam); renderer.autoClear = ac; renderer.shadowMap.autoUpdate = sa; renderer.setRenderTarget(null); }; })();
export { fsq };
export const FV = 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }';
const baked = {};
export function bake(name, recipe, { size = 1024, relief = 6, cav = 1.6 } = {}) {
  if (baked[name]) return baked[name];
  const rt = (o = {}) => new THREE.WebGLRenderTarget(size, size, { depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, ...o });
  const tmp = rt({ type: THREE.HalfFloatType, count: 2, minFilter: THREE.LinearFilter }), A = rt({ generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 4 }), B = rt({ generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 4 });
  const m1 = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, vertexShader: 'out vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `in vec2 vUv; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; ${TN}\n${recipe}\nvoid main(){ vec3 c=vec3(.5); float h=.5,r=.8,mt=0.; recipe(vUv,c,h,r,mt); o0=vec4(c,h); o1=vec4(r,mt,0.,1.); }` });
  fsq(m1, tmp);
  const u = { a: { value: tmp.textures[0] }, b: { value: tmp.textures[1] }, px: { value: 1 / size }, k: { value: relief * size / 1024 }, cv: { value: cav } };
  fsq(new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: u, vertexShader: FV, fragmentShader: 'varying vec2 vUv; uniform sampler2D a; void main(){ vec4 q=texture2D(a,vUv); gl_FragColor=vec4(sqrt(clamp(q.rgb,0.,1.)),clamp(q.a,0.,1.)); }' }), A);
  fsq(new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: u, vertexShader: FV, fragmentShader: `varying vec2 vUv; uniform sampler2D a,b; uniform float px,k,cv; float H(float x,float y){ return texture2D(a,vUv+vec2(x,y)*px).a; }
    void main(){ float h=H(0.,0.),dx=(H(1.,0.)-H(-1.,0.))*k*8.,dy=(H(0.,1.)-H(0.,-1.))*k*8.; vec2 n=-vec2(dx,dy)/sqrt(1.+dx*dx+dy*dy); float s=0.; for(int i=0;i<12;i++){ float an=float(i)*2.4,r=2.+float(i)*2.2; s+=H(cos(an)*r,sin(an)*r); } float c=clamp(1.-max(0.,s/12.-h)*cv*4.,.15,1.); gl_FragColor=vec4(n*.5+.5,texture2D(b,vUv).r,c); }` }), B);
  tmp.dispose(); m1.dispose(); keep(A.texture); keep(B.texture);
  return baked[name] = { a: A.texture, b: B.texture, name };
}

// ---------- ready recipes ----------
const R = (body, o) => [`void recipe(vec2 uv,out vec3 col,out float h,out float ro,out float mt){ mt=0.; ${body} }`, o];
export const MAT = {
  rock: R(`vec2 w=vec2(fb(uv,vec2(4),4),fb(uv+.37,vec2(4),4))*.10; float r=rg(uv+w,vec2(4),7),f=fb(uv,vec2(16),6),v=vr((uv+w*.6)*7.,vec2(7)).y-vr((uv+w*.6)*7.,vec2(7)).x; float cr=ss(.10,.0,v); h=.35+.45*r+.25*f-.35*cr; float t=fb(uv+.2,vec2(3),5);
    col=mix(vec3(.20,.19,.175),vec3(.43,.40,.35),clamp(.5+t*1.3+f*.9,0.,1.)); col=mix(col,vec3(.30,.24,.17),ss(.05,.35,fb(uv+.6,vec2(5),4))*.6); col*=.55+.7*h; col=mix(col,vec3(.09,.08,.07),cr*.7); col=mix(col,vec3(.55,.56,.50),ss(.26,.36,fb(uv+.8,vec2(9),5))*.45); ro=.86-.12*h;`, { relief: 5 }),
  bark: R(`vec2 w=vec2(fb(uv,vec2(5,3),4),0.)*.09; vec2 q=uv+w; float a=rg(q,vec2(9,2),6),v=vr(q*vec2(11,3.),vec2(11,3)).y-vr(q*vec2(11,3.),vec2(11,3)).x; h=.2+.55*a+.3*ss(0.,.35,v)-.12+.15*fb(uv,vec2(40,20),3); float t=fb(uv+.3,vec2(4,3),5); col=mix(vec3(.085,.062,.045),vec3(.34,.27,.20),clamp(h*1.05+t*.5,0.,1.)); col=mix(col,vec3(.36,.38,.32),ss(.14,.32,fb(uv+.7,vec2(6,4),5))*.45); ro=.93;`, { relief: 7 }),
  wood: R(`float n=6.; float i=floor(uv.x*n),x=fract(uv.x*n); float s=hs(vec2(i,3.)); vec2 g=vec2(uv.x*n*3.+s*9.,uv.y); float y=fract(uv.y+s); float en=ss(.006,.0,min(y,1.-y)); float gr=fb(vec2(uv.x,uv.y+s),vec2(96,3),5),kn=vr(vec2(uv.x*n,uv.y*3.+s*7.),vec2(6,3)).x; float ring=sin((gr*9.+kn*14.)*3.); float gap=ss(.04,.0,min(x,1.-x)); h=.6+.22*gr+.05*ring-.6*gap-.5*en; col=mix(vec3(.17,.105,.06),vec3(.46,.33,.215),clamp(.5+gr*1.1+.12*ring+(s-.5)*.45,0.,1.)); col*=mix(.75,1.05,ss(.05,.25,kn)); col=mix(col,vec3(.03,.02,.015),max(gap,en)); ro=.74+.12*gr;`, { relief: 4 }),
  soil: R(`float f=fb(uv,vec2(6),7),p=vr(uv*26.,vec2(26)).x,g=vr(uv*60.,vec2(60)).x; float st=ss(.34,.16,p)*step(.62,vr(uv*26.,vec2(26)).z); h=.4+.45*f+.32*st+.10*(1.-g); col=mix(vec3(.080,.055,.036),vec3(.235,.165,.105),clamp(.5+f*1.2,0.,1.)); col=mix(col,vec3(.28,.25,.21),st*.7); col*=.75+.45*(1.-g); ro=.92;`, { relief: 5 }),
  litter: R(`h=.22+.2*fb(uv,vec2(8),5); col=mix(vec3(.050,.035,.022),vec3(.12,.080,.048),clamp(.5+h,0.,1.)); for(int L=0;L<4;L++){ float n=9.+float(L)*3.; vec2 p=uv*n+float(L)*3.7,i=floor(p),f=fract(p); for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){ vec2 q=mod(i+vec2(x,y),n); vec2 o=vec2(x,y)+hs2(q+float(L)*31.)-f; float an=hs(q+float(L)*13.+5.)*6.283; vec2 e=mat2(cos(an),-sin(an),sin(an),cos(an))*o; float id=hs(q+float(L)*7.+1.); e/=.38+.36*id; float w=.34*(1.-e.x*e.x)*(1.-.35*e.x); float d=w-abs(e.y); if(abs(e.x)<1.&&d>0.){ float vein=ss(.03,.0,abs(e.y))+.5*ss(.05,.0,abs(fract(e.x*5.+abs(e.y)*3.)-.5)-.02); vec3 c=mix(vec3(.155,.080,.032),vec3(.36,.225,.095),id); c=mix(c,vec3(.27,.23,.085),step(.86,fract(id*7.))); c*=.7+.5*ss(0.,.14,d); c=mix(c,c*1.35,vein*.5); col=c; h=.34+.13*float(L)+.16*ss(0.,.2,d)+.05*vein; } } } ro=.80;`, { relief: 4 }),
  moss: R(`float f=fb(uv,vec2(7),6),t=vr(uv*70.,vec2(70)).x,c=vr(uv*17.,vec2(17)).x; h=.45+.4*f+.28*(1.-t)*(1.-c*.5); col=mix(vec3(.030,.052,.012),vec3(.165,.215,.045),clamp(h*1.25-.28+f*.35,0.,1.)); col=mix(col,vec3(.25,.24,.07),ss(.16,.34,fb(uv+.4,vec2(5),4))*.55); ro=.97;`, { relief: 6 }),
  mud: R(`float f=fb(uv,vec2(4),7),v=vr((uv+f*.03)*9.,vec2(9)).y-vr((uv+f*.03)*9.,vec2(9)).x; h=.5+.42*f+.05*fb(uv,vec2(50),3)-.10*ss(.06,.0,v); col=mix(vec3(.095,.066,.043),vec3(.22,.158,.104),clamp(.5+f*1.3,0.,1.)); ro=.52+.35*clamp(.5+f,0.,1.);`, { relief: 4 }),
  metal: R(`float s=fb(uv,vec2(3,90),4),f=fb(uv,vec2(5),6),sc=ss(.985,1.,1.-abs(fb(uv+f*.02,vec2(3,14),3))*1.2); h=.6+.05*s+.03*f-.12*sc; col=mix(vec3(.46,.475,.49),vec3(.66,.67,.68),clamp(.5+s*.7+f*.6,0.,1.)); col=mix(col,vec3(.34,.33,.31),ss(.1,.4,f)*.45); ro=.36+.22*clamp(.5+f,0.,1.)+.08*s; mt=1.;`, { relief: 2 }),
  rust: R(`float f=fb(uv,vec2(6),7),p=vr(uv*30.,vec2(30)).x; h=.45+.45*f+.16*(1.-p); col=mix(vec3(.105,.043,.020),vec3(.40,.185,.070),clamp(.45+f*1.5,0.,1.)); col=mix(col,vec3(.07,.045,.035),ss(.1,.35,fb(uv+.5,vec2(9),5))); ro=.93;`, { relief: 5 }),
  paint: R(`float f=fb(uv,vec2(5),6),o=fb(uv,vec2(60),3); h=.6+.05*f+.05*o; col=vec3(.86)*(1.+.12*f); ro=.42+.2*clamp(.5+f,0.,1.);`, { relief: 1.2 }),
  concrete: R(`float f=fb(uv,vec2(4),7),p=ss(.13,.06,vr(uv*34.,vec2(34)).x),cr=ss(.02,.0,abs(fb(uv+.3,vec2(3),6))-.004); h=.6+.2*f-.35*p-.35*cr; col=mix(vec3(.30,.295,.28),vec3(.52,.51,.485),clamp(.5+f*1.1,0.,1.)); col*=1.-.55*cr-.3*p; ro=.9;`, { relief: 3 }),
  brick: R(`vec2 n=vec2(5,12); vec2 p=uv*n; p.x+=.5*mod(floor(p.y),2.); vec2 i=vec2(mod(floor(p.x),n.x),floor(p.y)),f=fract(p); vec2 e=min(f,1.-f)/n*vec2(1.,1.); float w=fb(uv,vec2(30),4)*.004,d=min(e.x,e.y)+w; float b=ss(.004,.011,d),id=hs(i+4.),g=fb(uv,vec2(24),5); h=.25+.5*b+.18*g*b+.1*(id-.5); col=mix(vec3(.36,.335,.30),mix(vec3(.30,.115,.070),vec3(.50,.235,.150),id)*(1.+g*.8),b); ro=.92;`, { relief: 4 }),
  stone: R(`vec2 w=vec2(fb(uv,vec2(5),3),fb(uv+.4,vec2(5),3))*.03; vec2 n=vec2(5,9); vec2 p=(uv+w)*n; p.x+=.5*mod(floor(p.y),2.)+.22*hs(vec2(floor(p.y),2.)); vec2 i=vec2(mod(floor(p.x),n.x),mod(floor(p.y),n.y)),f=fract(p); vec2 e=min(f,1.-f)/n; float d=min(e.x,e.y),b=ss(.003,.018,d+fb(uv,vec2(20),4)*.008),id=hs(i+4.),g=rg(uv,vec2(9),6); h=.18+.42*b+.34*g*b+.18*(id-.5); col=mix(vec3(.24,.22,.19),mix(vec3(.30,.275,.235),vec3(.55,.50,.42),id)*(.65+.6*g),b); ro=.9;`, { relief: 6 }),
  cloth: R(`float x=sin(uv.x*6.283*128.),y=sin(uv.y*6.283*128.); float f=fb(uv,vec2(4),6); h=.5+.10*max(x,y)+.3*f; col=vec3(.75)*(1.+.25*f+.06*x*y); ro=.95;`, { relief: 2 }),
};
export const tex = n => bake(n, ...MAT[n]);
export { rng, clamp, lerp, TN };
