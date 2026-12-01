// Small-scale props for "shrink" videos, all authored in METRES (a video scales its root by 1/k, k = metres per unit).
// Macro (mm): groundDisc, blades, grains, hair, dew. Micro (µm): rbc, pollen, rod (bacteria). Nano (nm): virus, dna, cloudAtom,
// molecule, lattice (atom surface shader). Materials: sem(color) = electron-microscope shading (detector light + bright edges),
// cloud(color) = electron cloud glow (additive). Every function returns an Object3D; options keep defaults for later videos.
import * as THREE from "three";
import { mergeVertices } from "three/addons/utils/BufferGeometryUtils.js";
const hash = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ------------------------------------------------------------------ materials
const INST = `#ifdef USE_INSTANCING
  mat4 M = modelMatrix * instanceMatrix; mat3 NM = mat3(M);
#else
  mat4 M = modelMatrix; mat3 NM = mat3(M);
#endif`;
export function sem(color = 0xc8c8c8, { edge = 1.0, amb = 0.16, opacity = 1 } = {}) {
  return new THREE.ShaderMaterial({ uniforms: { uC: { value: new THREE.Color(color) }, uEdge: { value: edge }, uAmb: { value: amb }, uOp: { value: opacity } }, transparent: opacity < 1,
    vertexShader: `varying vec3 vN, vV; void main(){
${INST}
      vec4 wp = M * vec4(position, 1.); vN = normalize(mat3(viewMatrix) * normalize(NM * normal)); vec4 mv = viewMatrix * wp; vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `varying vec3 vN, vV; uniform vec3 uC; uniform float uEdge, uAmb, uOp;
      void main(){ vec3 n = normalize(vN); if (!gl_FrontFacing) n = -n; float ndv = clamp(dot(n, vV), 0., 1.), edge = pow(1. - ndv, 2.2);
        float det = max(dot(n, normalize(vec3(-.55, .7, .45))), 0.);   /* the detector sits up-left: one soft key */
        vec3 c = uC * (uAmb + .55 * det + uEdge * .95 * edge); gl_FragColor = vec4(c, uOp); }` });
}
export function cloud(color = 0x9fc4ff, { power = 1.6, gain = 1, core = 0.6 } = {}) {   // view-facing density: bright through the middle, fading to nothing at the rim
  return new THREE.ShaderMaterial({ uniforms: { uC: { value: new THREE.Color(color) }, uP: { value: power }, uG: { value: gain }, uCore: { value: core } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `varying vec3 vN, vV; void main(){
${INST}
      vec4 wp = M * vec4(position, 1.); vN = normalize(mat3(viewMatrix) * normalize(NM * normal)); vec4 mv = viewMatrix * wp; vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `varying vec3 vN, vV; uniform vec3 uC; uniform float uP, uG, uCore;
      void main(){ float ndv = clamp(dot(normalize(vN), vV), 0., 1.), d = pow(ndv, uP); gl_FragColor = vec4(uC * uG * (d * .55 + uCore * pow(ndv, 8.)), 1.); }` });
}

// ------------------------------------------------------------------ macro (millimetres)
// soil / sand disc with a soft edge: tex = { map, normalMap, roughnessMap } (already loaded), tile = metres per texture repeat
export function groundDisc({ R = 0.6, tile = 0.5, tex = {}, color = 0xffffff, y = 0, fade = 0.25, order = 0 } = {}) {
  const g = new THREE.CircleGeometry(R, 96); g.rotateX(-Math.PI / 2); const uv = g.attributes.uv, p = g.attributes.position;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, p.getX(i) / tile, p.getZ(i) / tile);
  for (const t of Object.values(tex)) if (t) { t.wrapS = t.wrapT = THREE.RepeatWrapping; }
  const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d"), gr = x.createRadialGradient(128, 128, 128 * (1 - fade), 128, 128, 128);
  gr.addColorStop(0, "#fff"); gr.addColorStop(1, "#000"); x.fillStyle = gr; x.fillRect(0, 0, 256, 256); const am = new THREE.CanvasTexture(c);
  const m = new THREE.MeshStandardMaterial({ color, roughness: 1, ...tex, alphaMap: am, transparent: true, depthWrite: true });
  m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace("#include <uv_pars_vertex>", "#include <uv_pars_vertex>\nvarying vec2 vDisc;").replace("#include <uv_vertex>", `#include <uv_vertex>\nvDisc = position.xz / ${R.toExponential()} * .5 + .5;`);
    s.fragmentShader = s.fragmentShader.replace("#include <uv_pars_fragment>", "#include <uv_pars_fragment>\nvarying vec2 vDisc;").replace("#include <alphamap_fragment>", "diffuseColor.a *= texture2D(alphaMap, vDisc).g;"); };
  const mesh = new THREE.Mesh(g, m); mesh.position.y = y; mesh.receiveShadow = true; mesh.renderOrder = order; return mesh;
}
// realistic grass blades: folded along the midrib, tapered, curved, fine veins; placed in a ring [inner, R] around the origin
export function blades({ n = 900, R = 0.35, inner = 0.012, h = [0.05, 0.16], w = [0.003, 0.006], seed = 1, avoid = null, outward = false, colors = [0x4f8a2c, 0x76a83a, 0x9bb84a] } = {}) {
  const SEG = 10, P = [], N = [], UV = [], I = [];
  for (let s = 0; s <= SEG; s++) { const v = s / SEG, hw = 0.5 * (1 - v ** 2.2) ** 0.7, fold = 0.18 * hw;
    for (const [u, xx, zz] of [[0, -hw, 0], [0.5, 0, fold], [1, hw, 0]]) { P.push(xx, v, zz); UV.push(u, v); N.push(0, 0, 1); } }
  for (let s = 0; s < SEG; s++) for (let j = 0; j < 2; j++) { const a = s * 3 + j, b = a + 3; I.push(a, b, a + 1, a + 1, b, b + 1); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(UV, 2)); geo.setIndex(I); geo.computeVertexNormals();
  const c = document.createElement("canvas"); c.width = 128; c.height = 512; const x = c.getContext("2d"), gr = x.createLinearGradient(0, 512, 0, 0);
  gr.addColorStop(0, "#8f9c62"); gr.addColorStop(0.18, "#ffffff"); gr.addColorStop(0.9, "#f2f5e6"); gr.addColorStop(1, "#c9b98a"); x.fillStyle = gr; x.fillRect(0, 0, 128, 512);
  for (let i = 0; i < 26; i++) { const xx = 4 + i * 4.8; x.strokeStyle = i === 13 ? "rgba(255,255,230,.55)" : `rgba(40,60,20,${0.1 + hash(i) * 0.12})`; x.lineWidth = i === 13 ? 2.5 : 1; x.beginPath(); x.moveTo(xx, 512); x.lineTo(64 + (xx - 64) * 0.15, 0); x.stroke(); }
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
  const mat = new THREE.MeshStandardMaterial({ map, side: THREE.DoubleSide, roughness: 0.48, metalness: 0, emissive: 0x1d3310, emissiveIntensity: 0.35 });   // a little glow = light through the leaf
  mat.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>\n float bv = transformed.y; transformed.z += bv * bv * 0.55; transformed.y -= bv * bv * bv * 0.18;`); };   // arc over
  const im = new THREE.InstancedMesh(geo, mat, n), d = new THREE.Object3D(), col = new THREE.Color();
  for (let i = 0; i < n; i++) { const a = hash(seed + i * 3.3) * 6.283, r = inner + Math.sqrt(hash(seed + i * 5.1)) * (R - inner), hh = h[0] + hash(seed + i * 7.7) * (h[1] - h[0]);
    d.position.set(Math.cos(a) * r, avoid && avoid(Math.cos(a) * r, Math.sin(a) * r, hh) ? -1e3 : -0.002, Math.sin(a) * r); d.rotation.set(-0.15 + hash(i * 2.2) * 0.3, outward ? Math.atan2(Math.cos(a), Math.sin(a)) + (hash(seed + i * 9.1) - 0.5) * 1.2 : hash(seed + i * 9.1) * 6.283, (hash(i * 4.4) - 0.5) * 0.25, "YXZ");   /* outward: each blade arcs away from the centre */
    d.scale.set(w[0] + hash(i * 6.6) * (w[1] - w[0]), hh, hh * (0.3 + hash(i * 8.1) * 0.5)); d.updateMatrix(); im.setMatrixAt(i, d.matrix);
    im.setColorAt(i, col.set(colors[i % colors.length]).multiplyScalar(0.75 + hash(i * 1.9) * 0.4)); }
  im.castShadow = im.receiveShadow = true; im.frustumCulled = false; return im;
}
// sand / soil grains: rounded irregular stones, mixed minerals; sizes in metres, ring [inner, R]
export function grains({ n = 400, R = 0.01, inner = 0.0005, size = [0.0002, 0.0015], seed = 7, map = null, avoid = null, colors = [0xd9c7a0, 0xb99a6a, 0xeee6d6, 0x8c7a66, 0xc4a070, 0x6f6156] } = {}) {
  let g = new THREE.IcosahedronGeometry(0.5, 5); g.deleteAttribute("normal"); g.deleteAttribute("uv"); g = mergeVertices(g); const p = g.attributes.position, v = V(0, 0, 0);   /* unit DIAMETER, welded so the normals are smooth */
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const k = 1 + 0.16 * Math.sin(v.x * 2.3 + 1) * Math.sin(v.y * 2.9 + 2) + 0.08 * Math.sin(v.z * 5.1 + v.x * 3.7) + 0.03 * Math.sin(v.y * 11 + v.z * 9); v.multiplyScalar(k); p.setXYZ(i, v.x, v.y * 0.72, v.z); }
  g.computeVertexNormals(); const uv = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); uv[i * 2] = Math.atan2(v.z, v.x) / 6.283 + 0.5; uv[i * 2 + 1] = Math.acos(Math.max(-1, Math.min(1, v.y))) / 3.1416; } g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  const mat = new THREE.MeshStandardMaterial({ map, roughness: 0.62, metalness: 0.02 }), im = new THREE.InstancedMesh(g, mat, n), d = new THREE.Object3D(), col = new THREE.Color();
  for (let i = 0; i < n; i++) { const a = hash(seed + i * 1.7) * 6.283, r = inner + Math.sqrt(hash(seed + i * 2.9)) * (R - inner), s = size[0] * Math.pow(size[1] / size[0], hash(seed + i * 4.1) ** 1.6);
    d.position.set(Math.cos(a) * r, avoid && avoid(Math.cos(a) * r, Math.sin(a) * r, s) ? -1e3 : s * 0.08, Math.sin(a) * r);   /* avoid(x, z, size) = true: left out (keeps camera paths clear) */ d.rotation.set(hash(i * 3.1) * 6.3, hash(i * 5.3) * 6.3, hash(i * 7.9) * 6.3); d.scale.set(s * (0.8 + hash(i) * 0.4), s * (0.7 + hash(i * 9) * 0.3), s * (0.8 + hash(i * 11) * 0.4)); d.updateMatrix();
    im.setMatrixAt(i, d.matrix); im.setColorAt(i, col.set(colors[Math.floor(hash(seed + i * 6.7) * colors.length)])); }
  im.castShadow = im.receiveShadow = true; im.frustumCulled = false; return im;
}
// one human hair lying on the ground: diameter d, length len, from a to b, with overlapping cuticle scales
export function hair({ d = 80e-6, from = V(-0.003, 0, -0.0004), to = V(0.003, 0, -0.0012), color = 0x3a2516 } = {}) {
  const c = document.createElement("canvas"); c.width = 256; c.height = 1024; const x = c.getContext("2d"); x.fillStyle = "#808080"; x.fillRect(0, 0, 256, 1024);
  for (let y = 0; y < 1024; y += 22) { x.strokeStyle = "rgba(255,255,255,.55)"; x.lineWidth = 3; x.beginPath(); x.moveTo(0, y); for (let xx = 0; xx <= 256; xx += 16) x.lineTo(xx, y + Math.sin(xx * 0.09 + y) * 5 + (hash(xx + y) - 0.5) * 6); x.stroke();
    x.fillStyle = "rgba(0,0,0,.18)"; x.fillRect(0, y + 3, 256, 7); }
  const bump = new THREE.CanvasTexture(c); bump.wrapS = bump.wrapT = THREE.RepeatWrapping;
  const len = from.distanceTo(to), geo = new THREE.CylinderGeometry(d / 2, d / 2, len, 48, 1, false); geo.attributes.uv.array.forEach((_, i, a) => { if (i % 2) a[i] *= len / (d * 4); });
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color, roughness: 0.38, bumpMap: bump, bumpScale: 2, metalness: 0.05 }));
  m.position.copy(from).add(to).multiplyScalar(0.5); m.position.y += d / 2; m.quaternion.setFromUnitVectors(V(0, 1, 0), to.clone().sub(from).normalize()); m.castShadow = m.receiveShadow = true; return m;
}
export function dew({ r = 0.0012 } = {}) {   // a water drop sitting on a surface: flattened sphere, glassy (no transmission pass: layers have no background to refract)
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 64, 48), new THREE.MeshPhysicalMaterial({ color: 0xe8f4ff, roughness: 0.02, metalness: 0, transparent: true, opacity: 0.28, clearcoat: 1, clearcoatRoughness: 0, envMapIntensity: 2.2, ior: 1.33, specularIntensity: 1 }));
  m.scale.set(1, 0.72, 1); m.position.y = r * 0.6; return m;
}

// ------------------------------------------------------------------ micro (micrometres)
// smooth welded sphere of radius r with noise displacement along the normal: amp (fraction of r), f (bumps per radius), seed
export function lumpy(r, { amp = 0.05, f = 6, seed = 1, detail = 6, pits = 0 } = {}) {
  let g = new THREE.IcosahedronGeometry(1, detail); g.deleteAttribute("normal"); g.deleteAttribute("uv"); g = mergeVertices(g); const p = g.attributes.position, v = V(0, 0, 0), o = hash(seed) * 10;
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); const n = Math.sin(v.x * f + o) * Math.sin(v.y * f * 1.13 + o * 1.7) * Math.sin(v.z * f * 0.91 + o * 2.3) + 0.5 * Math.sin(v.x * f * 2.3 + v.z * f * 1.9 + o) * Math.sin(v.y * f * 2.1 + o);
    const pit = pits ? -Math.pow(Math.max(0, Math.sin(v.x * pits + o) * Math.sin(v.y * pits + o * 1.3) * Math.sin(v.z * pits + o * 0.7)), 4) * 2 : 0;
    v.multiplyScalar(r * (1 + amp * (n + pit))); p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); return g;
}
// red blood cell: Evans-Fung biconcave disc, diameter D
export function rbc({ D = 7.8e-6, mat = null, seed = null } = {}) {
  const R = D / 2, pts = [];
  for (let i = 0; i <= 40; i++) { const x = i / 40, z = R * Math.sqrt(Math.max(0, 1 - x * x)) * (0.207 + 2.003 * x * x - 1.123 * x ** 4) * 0.5; pts.push(new THREE.Vector2(x * R, z)); }
  for (let i = 40; i >= 0; i--) pts.push(new THREE.Vector2(pts[i].x, -pts[i].y));
  let g = new THREE.LatheGeometry(pts, 96); g.rotateX(Math.PI / 2); g.rotateX(-Math.PI / 2);
  if (seed != null) { g.deleteAttribute("normal"); g.deleteAttribute("uv"); g = mergeVertices(g, R * 1e-4); const p = g.attributes.position, o = hash(seed) * 9, sq = 0.92 + hash(seed * 3) * 0.12;   /* a little oval, a soft dent, fine membrane bumps */
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), rr = Math.hypot(x, z) / R;
      const k = 1 + 0.035 * Math.sin(a * 3 + o) + 0.02 * Math.sin(a * 7 + o * 2), bmp = 1 + 0.06 * Math.sin(x / R * 23 + o) * Math.sin(z / R * 19 + o) * Math.sin(a * 11);
      p.setXYZ(i, x * k * sq, y * bmp + R * 0.05 * Math.sin(rr * 3 + a + o) * rr, z * k / sq); }
    g.computeVertexNormals(); }
  const m = new THREE.Mesh(g, mat || sem(0xc8443a, { edge: 0.8, amb: 0.22 })); return m;
}
// sunflower-type pollen: ball with conical spines
export function pollen({ D = 30e-6, spikes = 90, mat = null, detail = false } = {}) {
  const g = new THREE.Group(), M = mat || sem(0xe6c25a, { edge: 0.9 }), R = D / 2, ball = new THREE.Mesh(detail ? lumpy(R, { amp: 0.025, f: 9, pits: 26, detail: 7 }) : new THREE.IcosahedronGeometry(R, 5), M); g.add(ball);
  const prof = [[0.16, 0], [0.13, 0.05], [0.085, 0.1], [0.05, 0.17], [0.025, 0.24], [0.004, 0.31]].map(([x, y]) => new THREE.Vector2(x * R, y * R));
  const cone = detail ? new THREE.LatheGeometry(prof, 14) : new THREE.ConeGeometry(R * 0.09, R * 0.28, 12); if (detail) cone.translate(0, R * 0.96, 0); else cone.translate(0, R * 0.14 + R * 0.96, 0); const im = new THREE.InstancedMesh(cone, M, spikes), d = new THREE.Object3D();
  for (let i = 0; i < spikes; i++) { const y = 1 - 2 * (i + 0.5) / spikes, r = Math.sqrt(1 - y * y), a = i * 2.39996; d.quaternion.setFromUnitVectors(V(0, 1, 0), V(Math.cos(a) * r, y, Math.sin(a) * r)); d.updateMatrix(); im.setMatrixAt(i, d.matrix); }
  g.add(im); return g;
}
export function rod({ L = 2e-6, D = 0.6e-6, mat = null, flagella = 0, seed = 1 } = {}) {   // rod bacterium (E. coli size); flagella = long wavy tails (~20 nm thick)
  const M = mat || sem(0x9fb7c9), m = new THREE.Mesh(new THREE.CapsuleGeometry(D / 2, L - D, 12, 32), M); m.rotation.z = Math.PI / 2; if (!flagella) return m;
  const g = new THREE.Group(); g.add(m);
  for (let i = 0; i < flagella; i++) { const a0 = hash(seed + i) * 6.28, start = V(-L / 2 + hash(seed + i * 3) * L, Math.cos(a0) * D / 2, Math.sin(a0) * D / 2), dir = V(-1, Math.cos(a0) * 0.4, Math.sin(a0) * 0.4).normalize(), pts = [];
    for (let k = 0; k <= 40; k++) { const u = k / 40, w = Math.sin(u * 14 + i) * 0.12e-6 * u; pts.push(start.clone().addScaledVector(dir, u * L * 2.6).add(V(0, w, Math.cos(u * 14 + i) * 0.12e-6 * u))); }
    g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, 0.012e-6, 6), M)); }
  return g;
}
export function fibrin({ n = 14, box = [40e-6, 14e-6, 40e-6], d = 0.12e-6, mat = null, seed = 5 } = {}) {   // the fibre mesh of a clot: thin wavy strands crossing the scene
  const g = new THREE.Group(), M = mat || sem(0xd8d2c8, { edge: 1.1 });
  for (let i = 0; i < n; i++) { const A = V((hash(seed + i) - 0.5) * box[0], hash(seed + i * 2) * box[1], (hash(seed + i * 3) - 0.6) * box[2]), B = V((hash(seed + i * 5) - 0.5) * box[0], hash(seed + i * 7) * box[1], (hash(seed + i * 11) - 0.6) * box[2]), pts = [];
    for (let k = 0; k <= 8; k++) { const u = k / 8; pts.push(A.clone().lerp(B, u).add(V(Math.sin(u * 9 + i) * 0.6e-6, Math.sin(u * 7 + i * 2) * 0.5e-6 - Math.sin(u * Math.PI) * 1.5e-6, Math.cos(u * 8 + i) * 0.6e-6))); }
    g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, d * (0.6 + hash(i) * 0.9), 8), M)); }
  return g;
}
export function wbc({ D = 12e-6, mat = null, seed = 3 } = {}) {   // white blood cell: ruffled ball covered in microvilli
  const R = D / 2, M = mat || sem(0xd9d4cb, { edge: 1.0 }), g = new THREE.Group(); g.add(new THREE.Mesh(lumpy(R, { amp: 0.06, f: 5, seed, detail: 7 }), M));
  const vil = new THREE.CapsuleGeometry(R * 0.022, R * 0.09, 4, 8); vil.translate(0, R * 1.02, 0); const im = new THREE.InstancedMesh(vil, M, 700), dd = new THREE.Object3D();
  for (let i = 0; i < 700; i++) { const y = 1 - 2 * (i + 0.5) / 700, r = Math.sqrt(1 - y * y), a = i * 2.39996; dd.quaternion.setFromUnitVectors(V(0, 1, 0), V(Math.cos(a) * r, y, Math.sin(a) * r)); dd.scale.setScalar(0.7 + hash(i * 3 + seed) * 0.6); dd.updateMatrix(); im.setMatrixAt(i, dd.matrix); }
  g.add(im); return g;
}
export function platelets({ n = 10, R = 16e-6, mat = null, seed = 9 } = {}) {   // small irregular discs, 2-3 µm
  const g = new THREE.Group(), M = mat || sem(0xcfc8bc, { edge: 1.0 });
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(lumpy(1.2e-6 * (0.8 + hash(seed + i) * 0.5), { amp: 0.15, f: 3, seed: seed + i, detail: 4 }), M); m.scale.y = 0.35; m.position.set((hash(seed + i * 3) - 0.5) * 2 * R, 0.35e-6 + hash(i) * 0.3e-6, (hash(seed + i * 5) - 0.7) * 2 * R); m.rotation.set(hash(i * 7) * 0.4, hash(i) * 6, 0); g.add(m); }
  return g;
}
export function stoma({ L = 22e-6, mat = null } = {}) {   // a leaf pore: two kidney-shaped guard cells around a slit
  const g = new THREE.Group(), M = mat || sem(0x9ea2a6, { edge: 0.9 });
  for (const s of [-1, 1]) { const t = new THREE.Mesh(new THREE.TorusGeometry(L * 0.32, L * 0.13, 20, 48, Math.PI), M); t.rotation.set(-Math.PI / 2, 0, s > 0 ? 0 : Math.PI); t.scale.set(1, 1.55, 1); t.position.z = s * L * 0.02; g.add(t); }
  return g;
}

// ------------------------------------------------------------------ nano (nanometres)
export function virus({ D = 100e-9, spikes = 80, mat = null, detail = false } = {}) {   // coronavirus-like: envelope + club-shaped spikes (detail: bumpy envelope, trimer stalks)
  const g = new THREE.Group(), M = mat || sem(0xb8c4d0, { edge: 1.1 }), R = D / 2; g.add(new THREE.Mesh(detail ? lumpy(R, { amp: 0.03, f: 14, detail: 6 }) : new THREE.IcosahedronGeometry(R, 5), M));
  let st = new THREE.CylinderGeometry(R * 0.03, R * 0.05, R * 0.2, 8); st.translate(0, R * 1.08, 0); const head = detail ? lumpy(R * 0.09, { amp: 0.2, f: 3, detail: 2 }) : new THREE.SphereGeometry(R * 0.08, 12, 10); head.translate(0, R * 1.2, 0);
  if (detail) { const parts = [0, 1, 2].map((j) => { const c = new THREE.CylinderGeometry(R * 0.012, R * 0.02, R * 0.22, 6); c.translate(Math.cos(j * 2.094) * R * 0.025, R * 1.08, Math.sin(j * 2.094) * R * 0.025); return c.toNonIndexed(); });
    st = new THREE.BufferGeometry(); for (const a of ["position", "normal"]) st.setAttribute(a, new THREE.Float32BufferAttribute(parts.flatMap((c) => [...c.attributes[a].array]), 3)); }
  for (const geo of [st, head]) { const im = new THREE.InstancedMesh(geo, M, spikes), d = new THREE.Object3D();
    for (let i = 0; i < spikes; i++) { const y = 1 - 2 * (i + 0.5) / spikes, r = Math.sqrt(1 - y * y), a = i * 2.39996 + hash(i) * 0.3; d.quaternion.setFromUnitVectors(V(0, 1, 0), V(Math.cos(a) * r, y, Math.sin(a) * r)); d.updateMatrix(); im.setMatrixAt(i, d.matrix); }
    g.add(im); }
  return g;
}
export function cloudAtom({ r = 0.152e-9, color = 0xff9c8a, gain = 1 } = {}) {   // van der Waals radius by default (oxygen)
  const g = new THREE.Group(), shell = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 32), sem(color, { edge: 1.3, amb: 0.1, opacity: 0.42 })); shell.material.depthWrite = false; g.add(shell);
  g.add(new THREE.Mesh(new THREE.SphereGeometry(r * 0.98, 48, 32), cloud(color, { gain: gain * 0.6, power: 1.2, core: 0.2 })));
  const core = new THREE.Mesh(new THREE.SphereGeometry(r * 0.55, 32, 24), cloud(0xffffff, { gain: gain * 0.5, power: 2.5, core: 0.9 })); g.add(core); return g;
}
export function molecule({ kind = "O2", gain = 1, nuclei = false } = {}) {   // O2: bond 121 pm, vdW r 152 pm; N2: bond 110 pm, r 155 pm; nuclei = a tiny bright point at each nucleus
  const [b, r, c] = kind === "N2" ? [110e-12, 155e-12, 0x8fb2ff] : [121e-12, 152e-12, 0xff9c8a], g = new THREE.Group();
  for (const s of [-1, 1]) { const a = cloudAtom({ r, color: c, gain }); a.position.x = s * b / 2; g.add(a);
    if (nuclei) { const n = new THREE.Mesh(new THREE.SphereGeometry(r * 0.07, 16, 12), cloud(0xffffff, { gain: 2.2, power: 0.6, core: 1 })); n.position.x = s * b / 2; g.add(n); } }
  return g;
}
export function dna({ turns = 3, mat = null } = {}) {   // B-DNA: 2 nm wide, 3.4 nm per turn, 10.5 base pairs per turn
  const g = new THREE.Group(), n = Math.round(turns * 10.5), R = 1e-9, P = 3.4e-9, M = mat || cloud(0xa9d0ff, { gain: 0.9 }), ball = new THREE.SphereGeometry(0.17e-9, 16, 12);
  const im = new THREE.InstancedMesh(ball, M, n * 2), rung = new THREE.CylinderGeometry(0.09e-9, 0.09e-9, 1, 8), ir = new THREE.InstancedMesh(rung, cloud(0xffd29a, { gain: 0.6 }), n), d = new THREE.Object3D();
  for (let i = 0; i < n; i++) { const a = i / 10.5 * Math.PI * 2, y = i / 10.5 * P, p1 = V(Math.cos(a) * R, y, Math.sin(a) * R), p2 = V(Math.cos(a + 2.2) * R, y, Math.sin(a + 2.2) * R);   /* minor/major groove offset */
    d.position.copy(p1); d.quaternion.identity(); d.scale.setScalar(1); d.updateMatrix(); im.setMatrixAt(i * 2, d.matrix); d.position.copy(p2); d.updateMatrix(); im.setMatrixAt(i * 2 + 1, d.matrix);
    d.position.copy(p1).add(p2).multiplyScalar(0.5); d.quaternion.setFromUnitVectors(V(0, 1, 0), p2.clone().sub(p1).normalize()); d.scale.set(1, p1.distanceTo(p2), 1); d.updateMatrix(); ir.setMatrixAt(i, d.matrix); }
  g.add(im, ir); return g;
}
// space-filling B-DNA (every atom a ball, coloured by element like PDB renders): per nucleotide a phosphate (P + 4 O), a sugar ring (4 C + O)
// and a base (C/N ring atoms reaching the axis). Rise 0.338 nm, 10.5 bp per turn, phosphates at r 0.89 nm. Returns a Group along +Y.
export function dnaAtoms({ turns = 4, seed = 2, colors = { C: 0xd9d4ca, O: 0xd9533e, N: 0x5577d6, P: 0xe9a03b } } = {}) {
  const n = Math.round(turns * 10.5), A = { C: [], O: [], N: [], P: [] }, RADII = { C: 0.17e-9, O: 0.152e-9, N: 0.155e-9, P: 0.18e-9 }, j = (i, k) => (hash(seed + i * 13.7 + k * 3.1) - 0.5) * 0.06e-9;
  const at = (el, r, a, y, i, k) => A[el].push(V(Math.cos(a) * r + j(i, k), y + j(i, k + 1), Math.sin(a) * r + j(i, k + 2)));
  for (let i = 0; i < n; i++) for (const s of [0, 1]) {
    const a = i / 10.5 * Math.PI * 2 + (s ? 2.4 : 0), y = i * 0.338e-9 + (s ? 0.12e-9 : 0), dirA = s ? -1 : 1;
    at("P", 0.89e-9, a, y, i, s * 50); for (let k = 0; k < 4; k++) at("O", 0.89e-9 + (k % 2 ? 0.14e-9 : -0.1e-9), a + (k - 1.5) * 0.11, y + (k < 2 ? 0.12e-9 : -0.1e-9), i, s * 50 + k * 4 + 1);
    for (let k = 0; k < 5; k++) at(k === 2 ? "O" : "C", 0.7e-9 + Math.sin(k * 1.26) * 0.09e-9, a + dirA * (0.18 + Math.cos(k * 1.26) * 0.08), y - 0.08e-9 + Math.cos(k * 1.26) * 0.08e-9, i, s * 50 + 20 + k);
    for (let k = 0; k < 8; k++) at(k % 3 === 1 ? "N" : "C", 0.55e-9 - k * 0.075e-9, a + dirA * (0.32 + (k % 2) * 0.12), y + (k % 2 ? 0.07e-9 : -0.05e-9), i, s * 50 + 30 + k);
  }
  const g = new THREE.Group(), d = new THREE.Object3D();
  for (const el in A) { const im = new THREE.InstancedMesh(new THREE.SphereGeometry(RADII[el], 20, 14), sem(colors[el], { edge: 0.75, amb: 0.3 }), A[el].length);
    A[el].forEach((p, i) => { d.position.copy(p); d.updateMatrix(); im.setMatrixAt(i, d.matrix); }); g.add(im); }
  return g;
}
// a crystal surface seen at atom scale: hexagonal lattice of glowing bumps, computed per pixel (fades to an even glow when the atoms are sub-pixel)
export function lattice({ R = 2e-6, a = 0.3e-9, color = 0xcdb89a, base = 0x07090f } = {}) {
  const g = new THREE.CircleGeometry(R, 128); g.rotateX(-Math.PI / 2);
  const m = new THREE.ShaderMaterial({ uniforms: { uA: { value: a }, uC: { value: new THREE.Color(color) }, uB: { value: new THREE.Color(base) }, uR: { value: R } }, extensions: { derivatives: true },
    vertexShader: `varying vec2 vP; varying vec3 vW; void main(){ vP = position.xz; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `varying vec2 vP; varying vec3 vW; uniform float uA, uR; uniform vec3 uC, uB;
      void main(){ vec2 q = vP / uA; q.y *= 1.1547; q.x += .5 * floor(q.y); vec2 f = fract(q) - .5; f.y /= 1.1547; float r2 = dot(f, f);
        float px = length(fwidth(q)); float blob = exp(-r2 * 9.), even = .42, k = smoothstep(.25, .8, px);
        float v = mix(blob, even, k); float edge = 1. - smoothstep(uR * .7, uR, length(vP));
        gl_FragColor = vec4(mix(uB, uC, v * .85) * (.35 + .65 * edge), 1.); }` });
  return new THREE.Mesh(g, m);
}
