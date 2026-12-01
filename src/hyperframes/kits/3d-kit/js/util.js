import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const cl = (x) => Math.min(1, Math.max(0, x)), L = (a, b, k) => a + (b - a) * k;
export const sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
export const ramp = (a, b, x) => cl((x - a) / (b - a));
export const bump = (a, b, c, d, t) => sm(a, b, t) * (1 - sm(c, d, t));
export const hash = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
const dl = new DRACOLoader(); dl.setDecoderPath("assets/lib/three/jsm/libs/draco/gltf/");
const gl = new GLTFLoader(); gl.setDRACOLoader(dl); gl.setMeshoptDecoder(MeshoptDecoder);
export const glb = (f) => gl.loadAsync(f);
const tl = new THREE.TextureLoader();
export async function tex(f, o = {}) { const t = await tl.loadAsync(f); t.colorSpace = o.data ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 16; if (o.rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(o.rep[0], o.rep[1]); } if (o.noflip) t.flipY = false; t.needsUpdate = true; return t; }

// tiled 3D value noise (R = base fbm, seed-stable)
let N3 = null;
export function noise3() {
  if (N3) return N3; const n = 48, d = new Uint8Array(n * n * n);
  const lat = (p) => { const a = new Float32Array(p * p * p); for (let i = 0; i < a.length; i++) a[i] = hash(i * 1.37 + p * 91); return a; };
  const G = [4, 8, 16, 24].map((p) => [p, lat(p)]); const s = (x) => x * x * (3 - 2 * x);
  for (let z = 0, q = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++, q++) { let v = 0, w = 0.5;
    for (const [p, a] of G) { const X = x / n * p, Y = y / n * p, Z = z / n * p, i = X | 0, j = Y | 0, k = Z | 0, f = s(X - i), g = s(Y - j), h = s(Z - k), at = (b, c, e) => a[((b % p) * p + (c % p)) * p + (e % p)];
      const l = (A, B, K) => A + (B - A) * K; v += w * l(l(l(at(i, j, k), at(i + 1, j, k), f), l(at(i, j + 1, k), at(i + 1, j + 1, k), f), g), l(l(at(i, j, k + 1), at(i + 1, j, k + 1), f), l(at(i, j + 1, k + 1), at(i + 1, j + 1, k + 1), f), g), h); w *= 0.5; }
    d[q] = Math.min(255, v / 0.9375 * 255); }
  N3 = new THREE.Data3DTexture(d, n, n, n); N3.format = THREE.RedFormat; N3.minFilter = N3.magFilter = THREE.LinearFilter; N3.wrapS = N3.wrapT = N3.wrapR = THREE.RepeatWrapping; N3.unpackAlignment = 1; N3.needsUpdate = true; return N3;
}
const VOLV = `varying vec3 vP; void main(){ vP = (modelMatrix * vec4(position,1.)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(vP,1.); }`;
// ray-marched cloud box (world axis aligned). glow = two point lights inside (fire in the cloud)
export function cloud({ c, s, scale, cover = 0.5, dens = 1, steps = 44, slab = false, soft = 0.5 }) {
  const u = { uN: { value: noise3() }, uC: { value: c.clone() }, uS: { value: s.clone() }, uK: { value: 1 / scale }, uCov: { value: cover }, uD: { value: dens }, uOff: { value: V(0, 0, 0) }, uSun: { value: V(0.3, 0.6, 0.4).normalize() }, uSunC: { value: new THREE.Color(1, 1, 1) }, uAmb: { value: new THREE.Color(0.3, 0.35, 0.45) }, uG1: { value: V(0, 0, 0) }, uG2: { value: V(0, 0, 0) }, uGC: { value: new THREE.Color(0, 0, 0) }, uGR: { value: 60 }, uOp: { value: 1 }, uSoft: { value: soft } };
  const m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.ShaderMaterial({ uniforms: u, side: THREE.BackSide, transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: VOLV, fragmentShader: `precision highp sampler3D; varying vec3 vP; uniform sampler3D uN; uniform vec3 uC,uS,uOff,uSun,uSunC,uAmb,uG1,uG2,uGC; uniform float uK,uCov,uD,uGR,uOp,uSoft;
    float den(vec3 p){ vec3 q = (p - uC) / (uS * .5); vec3 a = abs(q);
      float e = ${slab ? "smoothstep(1., .55, a.y) * smoothstep(1., .7, max(a.x, a.z))" : "smoothstep(1., .25, dot(q, q))"};
      if (e <= 0.) return 0.; vec3 w = (p + uOff) * uK; float n = texture(uN, w).r * .62 + texture(uN, w * 2.7 + .3).r * .26 + texture(uN, w * 7.3 + .7).r * .12;
      return clamp((n - (1. - uCov * mix(1. - uSoft, 1., e))) / .16, 0., 1.) * e; }
    float jit(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
    void main(){ vec3 ro = cameraPosition, rd = normalize(vP - ro), b0 = (uC - uS * .5 - ro) / rd, b1 = (uC + uS * .5 - ro) / rd, lo = min(b0, b1), hi = max(b0, b1);
      float t0 = max(max(lo.x, max(lo.y, lo.z)), 0.), t1 = min(hi.x, min(hi.y, hi.z)); if (t1 <= t0) discard;
      float st = (t1 - t0) / float(${steps}), t = t0 + st * jit(gl_FragCoord.xy), T = 1.; vec3 col = vec3(0.); float mu = dot(rd, uSun), ph = .55 + .9 * pow(max(mu, 0.), 6.); float ls = min(uS.y * .16, 1.0 / uK * .12);
      for (int i = 0; i < ${steps}; i++){ vec3 p = ro + rd * t; float d = den(p);
        if (d > .004){ float sh = den(p + uSun * ls) + den(p + uSun * ls * 2.3); float li = exp(-sh * 1.7); float hh = clamp((p.y - uC.y) / uS.y + .5, 0., 1.);
          vec3 g1 = p - uG1, g2 = p - uG2; float gl = exp(-length(g1) / uGR) + exp(-length(g2) / uGR);
          vec3 c = uSunC * li * ph + uAmb * (.55 + .6 * hh) + uGC * gl;
          float a = 1. - exp(-d * uD * st * uK * 9.); col += T * a * c; T *= 1. - a; if (T < .01) break; }
        t += st; }
      gl_FragColor = vec4(col * uOp, (1. - T) * uOp); }` }));
  m.position.copy(c); m.scale.copy(s); m.frustumCulled = false; m.renderOrder = 5; m.u = u; return m;
}
// fire / smoke ball (ray-marched sphere)
export function fire(steps = 34) {
  const u = { uN: { value: noise3() }, uC: { value: V(0, 0, 0) }, uR: { value: 1 }, uT: { value: 0 }, uHot: { value: 1 }, uOp: { value: 1 }, uSmoke: { value: 0.5 }, uSeed: { value: 0 } };
  const m = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2), new THREE.ShaderMaterial({ uniforms: u, side: THREE.BackSide, transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, vertexShader: VOLV,
    fragmentShader: `precision highp sampler3D; varying vec3 vP; uniform sampler3D uN; uniform vec3 uC; uniform float uR,uT,uHot,uOp,uSmoke,uSeed;
    void main(){ vec3 ro = (cameraPosition - uC) / uR, rd = normalize((vP - uC) / uR - ro); float b = dot(ro, rd), c = dot(ro, ro) - 1., h = b * b - c; if (h < 0.) discard; h = sqrt(h); float t0 = max(-b - h, 0.), t1 = -b + h; if (t1 <= t0) discard;
      float st = (t1 - t0) / ${steps}., T = 1.; vec3 col = vec3(0.); float t = t0 + st * fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(.0671, .00584))));
      for (int i = 0; i < ${steps}; i++){ vec3 p = ro + rd * t; float r = length(p); vec3 q = p * .32 + vec3(uSeed, uSeed * 1.7 - uT * .16, uSeed * .6);
        float n = texture(uN, q).r * .6 + texture(uN, q * 2.6 + .4).r * .28 + texture(uN, q * 6.5).r * .14; float d = clamp((n - .30 - r * .34) * 7., 0., 1.);
        if (d > .01){ float heat = clamp((n - .36 - r * .22) * 5.2, 0., 1.) * uHot; vec3 f = mix(vec3(.9, .1, .012), vec3(1., .42, .08), smoothstep(0., .5, heat)); f = mix(f, vec3(1., .86, .5), smoothstep(.5, 1., heat)); vec3 smk = vec3(.05, .042, .04) * uSmoke;
          vec3 e = f * heat * 2.3 + smk; float a = 1. - exp(-d * st * 11.); col += T * a * e; T *= 1. - a; if (T < .01) break; } t += st; }
      gl_FragColor = vec4(col, 1. - T) * uOp; }` }));
  m.frustumCulled = false; m.renderOrder = 8; m.u = u; m.set = (p, r, t, hot = 1, op = 1, seed = 0) => { m.visible = op > 0.01 && r > 0; m.position.copy(p); m.scale.setScalar(r); u.uC.value.copy(p); u.uR.value = r; u.uT.value = t; u.uHot.value = hot; u.uOp.value = op; u.uSeed.value = seed; }; return m;
}
export function sky() {
  const u = { uTop: { value: new THREE.Color() }, uMid: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uBot: { value: new THREE.Color() }, uSun: { value: V(-1, 0.02, 0).normalize() }, uSunC: { value: new THREE.Color() }, uStar: { value: 0 } };
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), new THREE.ShaderMaterial({ uniforms: u, side: THREE.BackSide, depthWrite: false, depthTest: false, vertexShader: `varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position * 10., 1.); gl_Position = p.xyww; }`,
    fragmentShader: `varying vec3 vD; uniform vec3 uTop,uMid,uHor,uBot,uSun,uSunC; uniform float uStar; float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,37.719))) * 43758.5453); }
    void main(){ vec3 d = normalize(vD); float y = d.y; vec3 c = y > 0. ? mix(mix(uHor, uMid, smoothstep(0., .22, y)), uTop, smoothstep(.15, .75, y)) : mix(uHor, uBot, smoothstep(0., -.25, y));
      float s = max(dot(d, uSun), 0.); c += uSunC * (pow(s, 6.) * .25 + pow(s, 60.) * .6 + pow(s, 900.) * 6.);
      if (uStar > 0. && y > 0.){ vec3 q = d * 190.; vec3 i = floor(q), f = fract(q) - .5; float r = h(i); if (r > .985) c += uStar * vec3(.9,.95,1.) * smoothstep(.22, .0, length(f + (vec3(h(i+1.),h(i+2.),h(i+3.)) - .5) * .5)) * (r - .985) * 90. * smoothstep(0., .2, y); }
      gl_FragColor = vec4(c, 1.); }` }));
  m.frustumCulled = false; m.renderOrder = -10; m.u = u; m.preset = (k) => { const P = SKY[k]; for (const n of ["uTop", "uMid", "uHor", "uBot", "uSunC"]) u[n].value.setRGB(...P[n]); u.uStar.value = P.star; u.uSun.value.set(...P.sun).normalize(); }; return m;
}
export const SKY = {
  eve4: { uTop: [0.012, 0.028, 0.075], uMid: [0.045, 0.075, 0.15], uHor: [0.20, 0.19, 0.22], uBot: [0.10, 0.115, 0.13], uSunC: [0.42, 0.24, 0.12], star: 0.12, sun: [-0.62, 0.12, 0.52] },
  eve3: { uTop: [0.035, 0.085, 0.24], uMid: [0.14, 0.23, 0.44], uHor: [0.72, 0.5, 0.36], uBot: [0.22, 0.25, 0.28], uSunC: [0.9, 0.6, 0.32], star: 0, sun: [-0.62, 0.3, 0.52] },
  eve2: { uTop: [0.055, 0.16, 0.42], uMid: [0.2, 0.39, 0.68], uHor: [0.72, 0.72, 0.72], uBot: [0.42, 0.5, 0.56], uSunC: [0.9, 0.7, 0.45], star: 0, sun: [-0.62, 0.5, 0.52] },
  night: { uTop: [0.008, 0.016, 0.05], uMid: [0.02, 0.04, 0.105], uHor: [0.075, 0.085, 0.14], uBot: [0.02, 0.025, 0.04], uSunC: [0.35, 0.12, 0.03], star: 1, sun: [-1, -0.04, 0] },
  dusk: { uTop: [0.03, 0.055, 0.15], uMid: [0.11, 0.14, 0.27], uHor: [0.5, 0.22, 0.12], uBot: [0.07, 0.07, 0.11], uSunC: [0.9, 0.36, 0.1], star: 0.35, sun: [-1, -0.03, 0] },
  late: { uTop: [0.008, 0.018, 0.06], uMid: [0.022, 0.042, 0.115], uHor: [0.10, 0.11, 0.18], uBot: [0.02, 0.026, 0.05], uSunC: [0.25, 0.1, 0.04], star: 0.8, sun: [-1, -0.1, 0] },
  day: { uTop: [0.03, 0.13, 0.42], uMid: [0.10, 0.28, 0.62], uHor: [0.36, 0.52, 0.72], uBot: [0.45, 0.55, 0.66], uSunC: [1, 0.9, 0.7], star: 0, sun: [-0.5, 0.45, 0.4] },
  dawn: { uTop: [0.13, 0.2, 0.36], uMid: [0.38, 0.4, 0.5], uHor: [0.95, 0.6, 0.36], uBot: [0.2, 0.18, 0.17], uSunC: [0.35, 0.17, 0.06], star: 0, sun: [0.35, 0.05, -1] },
};
let GT = null;
export function glowTex() { if (GT) return GT; const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, "#fff"); q.addColorStop(0.16, "rgba(255,255,255,.7)"); q.addColorStop(0.45, "rgba(255,255,255,.13)"); q.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return (GT = new THREE.CanvasTexture(c)); }
export const glow = (col, s = 1, op = 1) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: col, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false })); m.scale.setScalar(s); m.renderOrder = 9; return m; };

// Poly Haven (CC0) assets in assets/ph2/<slug>/: phModel("SchoolChair_01") -> cloned scene (real metres, shadows on);
// phMat("laminate_floor_02", [rx, ry]) -> PBR material from <slug>_{diff,nor_gl,rough,ao}_2k.jpg tiled rx x ry times.
const phCache = {};
export async function phModel(slug, res = null) {
  if (!phCache[slug]) phCache[slug] = (async () => { for (const r of res ? [res] : ["2k", "1k"]) { try { return await gl.loadAsync(`assets/ph2/${slug}/${slug}_${r}.gltf`); } catch (e) { /* try the next resolution */ } } throw new Error("phModel " + slug); })();
  const s = (await phCache[slug]).scene.clone(true); s.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } }); return s;
}
export function phMat(slug, rep = [1, 1], o = {}) {
  const T = (n, data) => { const t = tl.load(`assets/ph2/${slug}/${slug}_${n}_2k.jpg`); t.colorSpace = data ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.anisotropy = 16; return t; };
  return new THREE.MeshStandardMaterial({ map: T("diff"), normalMap: T("nor_gl", 1), roughnessMap: T("rough", 1), roughness: o.rough ?? 1, color: o.color ?? 0xffffff, side: o.side ?? THREE.FrontSide, envMapIntensity: o.env ?? 1 });
}

// Sit a prop ON a surface: cast a ray down at the prop's footprint centre (from fromY) against `targets` and move the prop so its lowest
// point rests on the hit (+ gap). Fixes models whose origin is not at their base. Returns the surface y (or null if nothing is below).
const _rc = new THREE.Raycaster();
export function dropOnto(obj, targets, fromY, gap = 0) {
  for (const t of [].concat(targets)) t.updateMatrixWorld(true); obj.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(obj), c = b.getCenter(new THREE.Vector3());
  _rc.set(new THREE.Vector3(c.x, fromY, c.z), new THREE.Vector3(0, -1, 0)); _rc.far = fromY + 1;
  const hit = _rc.intersectObjects([].concat(targets), true).find((h) => h.object.visible !== false); if (!hit) return null;
  obj.position.y += hit.point.y + gap - b.min.y; obj.updateMatrixWorld(true); return hit.point.y;
}
export function removeWhere(root, test) { const del = []; root.traverse((o) => { if (o !== root && test(o)) del.push(o); }); for (const o of del) o.parent?.remove(o); return root; }
