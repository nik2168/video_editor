// giant-light worlds: city (near scene, metres), earth (own scene, Earth radii), solar (own scene, scene units computed per frame).
// The girl is fixed at 1.7 units; main.js scales the city/earth roots by unit / k. See CONTRACT.md "How the scale works".
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { Sky } from "three/addons/objects/Sky.js";
import { STLLoader } from "three/addons/loaders/STLLoader.js";
import { OBJLoader } from "three/addons/loaders/OBJLoader.js";
import { mergeVertices, toCreasedNormals } from "three/addons/utils/BufferGeometryUtils.js";
import { SUN, AU, R_EARTH, R_SUN, R_MOON, D_MOON } from "./beats.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const cl = (x) => Math.min(1, Math.max(0, x));
const sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const h = (n) => { const s = Math.sin(n * 91.7 + 0.3) * 43758.5453; return s - Math.floor(s); };
const SUNN = V(...SUN).normalize();
const TL = new THREE.TextureLoader();
const tex = (f, srgb = true, rep = 0) => { const t = TL.load(`assets/${f}`); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); } return t; };
function canvasTex(w, hh, draw) { const c = document.createElement("canvas"); c.width = w; c.height = hh; draw(c.getContext("2d"), w, hh); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const exists = async (u) => { try { return (await fetch(u, { method: "HEAD" })).ok; } catch { return false; } };
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
function shadows(o) { o.traverse((m) => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); return o; }

// ------------------------------------------------------------------ city
export const ISLAND = V(-60, 0, -150), STATUE = V(-110, 0, -20), WHALE = V(35, 0, 78);
export async function buildCity({ scene }) {
  const root = new THREE.Group(); scene.add(root);
  // water: one 90 km disc, real normal map at two scales
  const wn = tex("tex/waternormals.jpg", false, 700), water = new THREE.Mesh(new THREE.CircleGeometry(90000, 96), new THREE.MeshStandardMaterial({ color: 0x1b4a5e, roughness: 0.16, metalness: 0.0, normalMap: wn, normalScale: new THREE.Vector2(0.9, 0.9), envMapIntensity: 1.1 }));
  water.rotation.x = -Math.PI / 2; water.receiveShadow = true; root.add(water);
  // Liberty Island: lawn on a sea wall
  const lawnT = canvasTex(512, 512, (g, w) => { g.fillStyle = "#648f43"; g.fillRect(0, 0, w, w); for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${40 + h(i) * 60},${90 + h(i + 1e4) * 70},${30 + h(i + 2e4) * 30},.35)`; g.fillRect(h(i + 3e4) * w, h(i + 4e4) * w, 2 + h(i) * 5, 2 + h(i + 7) * 5); }
    g.strokeStyle = "#b9b3a4"; g.lineWidth = 9; g.beginPath(); g.ellipse(w / 2, w / 2, w * 0.36, w * 0.4, 0, 0, 7); g.stroke(); g.beginPath(); g.moveTo(w / 2, w * 0.1); g.lineTo(w / 2, w * 0.9); g.stroke(); });
  const isl = new THREE.Group(); isl.position.copy(ISLAND); root.add(isl);
  const wallT = tex("tex/street/Concrete049_c.jpg", true), wallN = tex("tex/street/Concrete049_n.jpg", false); for (const t of [wallT, wallN]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(90, 1.2); }
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(1, 1.02, 5, 96), std(0xbab2a2, { map: wallT, normalMap: wallN, roughness: 0.95 })); wall.scale.set(136, 1, 196); wall.position.y = 0.5; isl.add(wall);   // granite sea wall
  { const rg = mergeVertices(new THREE.IcosahedronGeometry(1, 1).deleteAttribute("normal").deleteAttribute("uv")), rp = rg.attributes.position; for (let i = 0; i < rp.count; i++) { const k = 0.75 + 0.5 * h(i * 3.1); rp.setXYZ(i, rp.getX(i) * k, rp.getY(i) * k * 0.7, rp.getZ(i) * k); } rg.computeVertexNormals();   // riprap boulders along the waterline
    const N = 900, rk = new THREE.InstancedMesh(rg, std(0xffffff, { roughness: 1, flatShading: true }), N), m = new THREE.Matrix4(), c = new THREE.Color();
    for (let i = 0; i < N; i++) { const a = (i / N) * 6.2832 + h(i) * 0.01, rr = 1.03 + 0.04 * h(i + 7), s = 1.2 + 2.6 * h(i + 3); m.compose(V(Math.cos(a) * 136 * rr, -0.6 + 1.2 * h(i + 9), Math.sin(a) * 196 * rr), new THREE.Quaternion().setFromEuler(new THREE.Euler(h(i + 1) * 3, h(i + 2) * 6, h(i + 4) * 3)), V(s, s, s)); rk.setMatrixAt(i, m); rk.setColorAt(i, c.setHSL(0.08, 0.06, 0.32 + 0.22 * h(i + 5))); }
    rk.castShadow = rk.receiveShadow = true; isl.add(rk); }
  { const pole = new THREE.CylinderGeometry(0.09, 0.12, 4.2, 6).translate(0, 2.1, 0), lampG = new THREE.SphereGeometry(0.28, 8, 6).translate(0, 4.3, 0), N = 60, lp = new THREE.InstancedMesh(pole, std(0x24272a, { metalness: 0.6, roughness: 0.5 }), N), lg = new THREE.InstancedMesh(lampG, std(0xfff4d8, { emissive: 0xffe6b0, emissiveIntensity: 0.6 }), N), bench = new THREE.InstancedMesh(new THREE.BoxGeometry(1.8, 0.45, 0.6).translate(0, 0.45, 0), std(0x6b5238), N), m = new THREE.Matrix4();
    for (let i = 0; i < N; i++) { const a = (i / N) * 6.2832, x = Math.cos(a) * 130 * 0.74, z = Math.sin(a) * 190 * 0.8; m.makeTranslation(x, 2.8 + 0.5, z); lp.setMatrixAt(i, m); lg.setMatrixAt(i, m); m.compose(V(x * 0.97, 3.3, z * 0.97), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), -a), V(1, 1, 1)); bench.setMatrixAt(i, m); }   // lamps + benches along the ring path
    isl.add(lp, lg, bench); }
  const lawn = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 72), std(0xffffff, { map: lawnT })); lawn.scale.set(130, 1, 190); lawn.position.y = 2.8; isl.add(lawn);
  const GY = 3.3;   // lawn top; she stands on it (root is shifted down by GY so her feet are y = 0)
  root.position.y = 0; isl.position.y = -GY; water.position.y = -GY;
  { // real trees (Quaternius CommonTree_2 + PineTree_1, CC0), instanced; trunk and leaves keep their own materials, per-tree tint
    const OL = new OBJLoader(), kinds = await Promise.all(["CommonTree_2.obj", "PineTree_1.obj"].map((f) => OL.loadAsync(`assets/models/${f}`).then((o) => { let g = null; o.traverse((m) => { if (m.isMesh && !g) g = m.geometry; }); g.computeBoundingBox(); const bb = g.boundingBox; g.translate(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2); g.computeVertexNormals(); return { g, hgt: bb.max.y - bb.min.y }; })));
    const wood = std(0x5b4430, { roughness: 1 }), mats = [[wood, std(0x4f8a3a, { roughness: 0.95 })], [wood, std(0x2f5e34, { roughness: 0.95 })]];
    const n = 700, ims = kinds.map((k, ki) => new THREE.InstancedMesh(k.g, mats[ki], n)), cnt = [0, 0], m = new THREE.Matrix4(), tc = new THREE.Color();
    for (let i = 0; i < n; i++) { const a = 3.4 + h(i) * 2.9, r = 0.3 + 0.65 * h(i + 50), x = Math.cos(a) * 130 * r, z = Math.sin(a) * 190 * r, ki = h(i + 333) < 0.68 ? 0 : 1, H = (ki ? 13 : 9) + 8 * h(i + 99);
      if (Math.hypot(x + ISLAND.x - STATUE.x, z + ISLAND.z - STATUE.z) < 60 || Math.hypot(x + ISLAND.x, z + ISLAND.z) < 45 || Math.hypot(x - 95, z - 40) < 28) continue;
      const s = H / kinds[ki].hgt; m.compose(V(x, GY - 0.1, z), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), h(i + 3) * 6.28), V(s * (0.85 + 0.3 * h(i + 7)), s, s * (0.85 + 0.3 * h(i + 8))));
      const im = ims[ki], c = cnt[ki]++; im.setMatrixAt(c, m); im.setColorAt(c, tc.setHSL(0.25 + 0.08 * h(i + 5), 0.35, 0.75 + 0.25 * h(i + 9))); }
    ims.forEach((im, ki) => { im.count = cnt[ki]; im.castShadow = im.receiveShadow = true; isl.add(im); }); }
  // Statue of Liberty: real model if assets/models/liberty.glb exists, else a stand-in (fort star, pedestal, robed figure, torch)
  const statue = new THREE.Group(); statue.position.copy(STATUE); root.add(statue);
  { const star = new THREE.Shape(); for (let i = 0; i < 22; i++) { const a = (i / 22) * 6.283, r = i % 2 ? 34 : 52; star[i ? "lineTo" : "moveTo"](Math.cos(a) * r, Math.sin(a) * r); }
    const fort = new THREE.Mesh(new THREE.ExtrudeGeometry(star, { depth: 9, bevelEnabled: false }), std(0xa59f92)); fort.rotation.x = -Math.PI / 2; statue.add(fort);
    for (const [w0, w1, y0, hh] of [[20, 20, 9, 6], [15, 17, 15, 9], [11.5, 13, 24, 16], [13.5, 12.5, 40, 3], [10, 11, 43, 4]]) { const ped = new THREE.Mesh(new THREE.CylinderGeometry(w1 * 0.707, w0 * 0.707, hh, 4, 1), std(0x9c9484, { roughness: 0.9 })); ped.position.y = y0 + hh / 2; ped.rotation.y = Math.PI / 4; ped.userData.tier = 1; statue.add(ped); } }
  if (await exists("assets/models/liberty.glb")) {   // "Lady Liberty" by Anna M (Poly Pizza, CC-BY 3.0): statue + pedestal in one mesh; recoloured to weathered copper on granite
    const g = await new GLTFLoader().loadAsync("assets/models/liberty.glb"), o = g.scene; statue.children.filter((c) => c.userData.tier).forEach((c) => statue.remove(c));
    o.traverse((m) => { if (!m.isMesh) return; m.geometry = toCreasedNormals(m.geometry, 0.9); [].concat(m.material).forEach((mt) => { const c = mt.color, hsl = c.getHSL({}); mt.map = null;
      if (hsl.h > 0.35 && hsl.h < 0.6) { c.set(0x7fb5a4); mt.roughness = 0.6; mt.metalness = 0.25; } else if (hsl.h < 0.115) { c.set(0xa39a88); mt.roughness = 0.92; mt.metalness = 0; } else { c.set(0xe2b23a); mt.roughness = 0.3; mt.metalness = 0.9; } }); });
    const b = new THREE.Box3().setFromObject(o), s = 84 / (b.max.y - b.min.y);
    o.scale.setScalar(s); o.position.set(-(b.min.x + b.max.x) / 2 * s, 9 - b.min.y * s, -(b.min.z + b.max.z) / 2 * s); o.rotation.y = +(new URLSearchParams(location.search).get("lry") ?? -1.0); statue.add(o);
  } else {
    const cu = std(0x74ab9c, { roughness: 0.65, metalness: 0.15 }), fig = new THREE.Group(); fig.position.y = 47; statue.add(fig);
    const robe = new THREE.Mesh(new THREE.LatheGeometry([[5.2, 0], [5.6, 2], [4.6, 12], [4.0, 22], [4.4, 28], [3.6, 31.5], [1.6, 33.5], [1.5, 35]].map(([r, y]) => new THREE.Vector2(r, y)), 24), cu); fig.add(robe);
    const head = new THREE.Mesh(new THREE.SphereGeometry(2.2, 20, 16), cu); head.position.y = 37; head.scale.y = 1.2; fig.add(head);
    for (let i = 0; i < 7; i++) { const sp = new THREE.Mesh(new THREE.ConeGeometry(0.35, 3.6, 6), cu), a = (i - 3) * 0.42; sp.position.set(Math.sin(a) * 3.2, 39.2 + Math.cos(a) * 2.2, 0.3); sp.rotation.z = -a; fig.add(sp); }
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.3, 13, 10), cu); arm.position.set(-4.2, 38.5, 0); arm.rotation.z = 0.2; fig.add(arm);
    const cup = new THREE.Mesh(new THREE.CylinderGeometry(1.7, 0.7, 1.6, 12), cu); cup.position.set(-5.5, 45.3, 0); fig.add(cup);
    const flame = new THREE.Mesh(new THREE.SphereGeometry(1.3, 12, 10), new THREE.MeshStandardMaterial({ color: 0xd9a531, metalness: 0.9, roughness: 0.25, emissive: 0x6a4a08 })); flame.position.set(-5.5, 47.4, 0); flame.scale.set(0.8, 1.5, 0.8); fig.add(flame);
    const tab = new THREE.Mesh(new THREE.BoxGeometry(2.6, 4.6, 0.7), cu); tab.position.set(4.3, 27.5, 2.2); tab.rotation.set(0.2, -0.4, -0.25); fig.add(tab);
  }
  // Manhattan + shores: instanced towers with a window texture
  const winT = canvasTex(128, 512, (g, w, hh) => { g.fillStyle = "#9aa3ad"; g.fillRect(0, 0, w, hh); for (let y = 0; y < 64; y++) for (let x = 0; x < 8; x++) { g.fillStyle = h(x * 13 + y * 7) > 0.35 ? "#2d3b4d" : "#6e8195"; g.fillRect(x * 16 + 3, y * 8 + 2, 10, 5); } });
  const bm = std(0xffffff, { map: winT, roughness: 0.35, metalness: 0.35 }), NB = 1500, towers = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0), bm, NB), m4 = new THREE.Matrix4(), col = new THREE.Color();
  const TIP = V(950, 0, -2350), AXd = V(0.42, 0, -0.91).normalize(), AXs = V(0.91, 0, 0.42);
  for (let i = 0; i < NB; i++) {
    let p, ht, fw;
    if (i < 900) { const d = Math.pow(h(i), 0.8) * 7000, lat = (h(i + 500) - 0.5) * 2 * Math.min(1400, 180 + 0.42 * d); p = TIP.clone().addScaledVector(AXd, d).addScaledVector(AXs, lat);
      const core = Math.exp(-(((d - 700) / 600) ** 2)) + 0.9 * Math.exp(-(((d - 5200) / 1100) ** 2)); ht = 30 + 60 * h(i + 900) + 330 * core * h(i + 1300) ** 1.5; fw = 30 + 45 * h(i + 1700); if (i === 0) { p = TIP.clone().addScaledVector(AXd, 620).addScaledVector(AXs, -250); ht = 541; fw = 60; } }
    else if (i < 1200) { p = V(-1700 - 2600 * h(i), 0, 1500 - 9000 * h(i + 33)); ht = 15 + 110 * h(i + 71) ** 3; fw = 40 + 60 * h(i + 5); }      // New Jersey
    else { p = V(2900 + 3500 * h(i), 0, 2500 - 8000 * h(i + 33)); ht = 12 + 90 * h(i + 71) ** 3; fw = 40 + 60 * h(i + 5); }                    // Brooklyn
    m4.compose(V(p.x, -1, p.z), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), 0.43 + (h(i + 77) > 0.8 ? 0.5 : 0)), V(fw, ht, fw * (0.7 + 0.6 * h(i + 3)))); towers.setMatrixAt(i, m4);
    towers.setColorAt(i, col.setHSL(0.58, 0.06 + 0.1 * h(i + 11), 0.55 + 0.3 * h(i + 21)));
  }
  towers.castShadow = true; root.add(towers);
  const blockT = canvasTex(1024, 1024, (g, w) => { g.fillStyle = "#3e423f"; g.fillRect(0, 0, w, w); for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++) { const r = h(x * 17 + y * 31), v = 58 + r * 46, park = h(x * 7 + y * 3 + 0.5 * Math.floor(x / 9) + Math.floor(y / 7)) > 0.9; g.fillStyle = park ? `rgb(${52 + r * 20},${78 + r * 25},${44 + r * 10})` : `rgb(${v + 6},${v + 4},${v})`; g.fillRect(x * 16 + 2, y * 16 + 2, 12 + (r > 0.7 ? 2 : 0), 12); } });   // dense city blocks seen from far: small cells, a few parks, dark streets blockT.wrapS = blockT.wrapT = THREE.RepeatWrapping;
  const land = (x, z, w, d, ry) => { const tx = blockT.clone(); tx.needsUpdate = true; tx.repeat.set(w / 1100, d / 1100); const lm = std(0xffffff, { map: tx }), m = new THREE.Mesh(new THREE.BoxGeometry(w, 4, d), [std(0x6b6e66), std(0x6b6e66), lm, lm, std(0x6b6e66), std(0x6b6e66)]); m.position.set(x, -GY + 0.5, z); m.rotation.y = ry; m.receiveShadow = true; root.add(m); };
  { const c = TIP.clone().addScaledVector(AXd, 9000); land(c.x, c.z, 3400, 18600, Math.atan2(AXd.x, AXd.z)); land(-9000, -3000, 15000, 30000, 0); land(11000, -2000, 16500, 30000, 0); }
  // clouds: billboard puffs between 1.5 and 4 km
  const puffT = canvasTex(256, 256, (g, w) => { for (let i = 0; i < 60; i++) { const x = w / 2 + (h(i) - 0.5) * w * 0.5, y = w / 2 + (h(i + 60) - 0.5) * w * 0.32, r = w * (0.1 + 0.16 * h(i + 120)); const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, "rgba(255,255,255,.22)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, w); } });
  const NC = 1400, cg = new THREE.InstancedBufferGeometry().copy(new THREE.PlaneGeometry(1, 1)), cpos = new Float32Array(NC * 4);
  for (let i = 0; i < NC; i++) { const c = Math.floor(i / 7), a = h(c) * 6.283, r = 2500 + Math.sqrt(h(c + 400)) * 75000, s = 700 + 1500 * h(i + 800);
    cpos.set([Math.cos(a) * r + (h(i + 1) - 0.5) * 2600, 1700 + 1900 * h(c + 900) + (h(i + 2) - 0.5) * 500, Math.sin(a) * r + (h(i + 3) - 0.5) * 2600, s], i * 4); }
  cg.setAttribute("aC", new THREE.InstancedBufferAttribute(cpos, 4)); cg.instanceCount = NC;
  const clouds = new THREE.Mesh(cg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { map: { value: puffT }, uOp: { value: 1 }, uS: { value: 1 } },
    vertexShader: `attribute vec4 aC; uniform float uS; varying vec2 vUv; void main(){ vUv = uv; vec4 mv = modelViewMatrix * vec4(aC.xyz, 1.); mv.xy += position.xy * aC.w * uS * vec2(1.5, 1.); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform sampler2D map; uniform float uOp; varying vec2 vUv; void main(){ float a = texture2D(map, vUv).a; gl_FragColor = vec4(vec3(1.0, 1.0, 1.02) * (0.86 + 0.14 * vUv.y), a * uOp); }` }));
  clouds.frustumCulled = false; clouds.renderOrder = 5; root.add(clouds);
  // blue whale: real model if assets/models/whale.glb exists, else a stand-in body + flukes
  const whale = new THREE.Group(); root.add(whale); let wBody;
  if (await exists("assets/models/whale.glb")) { const g = await new GLTFLoader().loadAsync("assets/models/whale.glb"); wBody = g.scene; const b = new THREE.Box3().setFromObject(wBody), sz = b.getSize(V(0, 0, 0)), s = 27 / Math.max(sz.x, sz.z); wBody.scale.setScalar(s); wBody.position.copy(b.getCenter(V(0, 0, 0))).multiplyScalar(-s); if (sz.z > sz.x) { const p = new THREE.Group(); p.add(wBody); p.rotation.y = Math.PI / 2; wBody = p; } }
  else if (await exists("assets/models/whale.stl")) {   // 0 A.D. fin whale (Wildfire Games, CC BY-SA 3.0): X = length, Z = up
    let g = await new STLLoader().loadAsync("assets/models/whale.stl"); g.deleteAttribute("normal"); g = mergeVertices(g, 0.5); g.rotateX(-Math.PI / 2); g.computeBoundingBox();
    const b = g.boundingBox, s = 27 / (b.max.x - b.min.x), FLIP = +(new URLSearchParams(location.search).get("wflip") ?? 1); g.translate(-(b.min.x + b.max.x) / 2, -(b.min.y + b.max.y) / 2 - (b.max.y - b.min.y) * 0.18, -(b.min.z + b.max.z) / 2); g.scale(s * FLIP, s, s * FLIP); g.computeVertexNormals();
    const pos = g.attributes.position, colA = new Float32Array(pos.count * 3); for (let i = 0; i < pos.count; i++) { const k = sm(-1.2, 0.6, pos.getY(i)), n = 0.9 + 0.2 * h(i); colA.set([(0.45 - 0.4 * k) * n, (0.5 - 0.42 * k) * n, (0.55 - 0.42 * k) * n], i * 3); }   // pale belly, slate-blue back
    g.setAttribute("color", new THREE.BufferAttribute(colA, 3));
    wBody = new THREE.Group(); wBody.userData.glb = 1; wBody.add(new THREE.Mesh(g, std(0xffffff, { vertexColors: true, roughness: 0.3, metalness: 0.0, side: THREE.DoubleSide }))); }
  else { wBody = new THREE.Group(); const wm = std(0x3d5669, { roughness: 0.35 });
    const body = new THREE.Mesh(new THREE.LatheGeometry([[0, -13.5], [0.9, -12.6], [1.5, -10], [2.0, -5], [2.15, 0], [1.9, 5], [1.1, 9.5], [0.45, 12.2], [0.25, 13.2]].map(([r, y]) => new THREE.Vector2(r, y)), 28), wm); body.rotation.z = Math.PI / 2; body.scale.z = 1.15; wBody.add(body);   // head at +X
    const fl = new THREE.Shape(); fl.moveTo(0, 0); fl.quadraticCurveTo(-1.2, 2.2, -2.6, 3.4); fl.quadraticCurveTo(-0.6, 1.4, 0.6, 0.3); fl.quadraticCurveTo(-0.6, -1.4, -2.6, -3.4); fl.quadraticCurveTo(-1.2, -2.2, 0, 0);
    const fluke = new THREE.Mesh(new THREE.ExtrudeGeometry(fl, { depth: 0.25, bevelEnabled: false }), wm); fluke.rotation.x = Math.PI / 2; fluke.position.set(-13, 0.12, 0); wBody.add(fluke);
    for (const s of [1, -1]) { const fin = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8), wm); fin.scale.set(1.6, 0.12, 0.5); fin.position.set(6.5, -0.9, s * 2.2); fin.rotation.set(s * 0.5, s * -0.5, 0); wBody.add(fin); } }
  whale.add(shadows(wBody)); whale.position.copy(WHALE); whale.rotation.y = 0.9;   // head toward +X/-Z, flank to the camera
  { const df = new THREE.Mesh(new THREE.ConeGeometry(0.45, 0.9, 8), std(0x3d5669, { roughness: 0.35 })); df.position.set(-7.5, 1.85, 0); df.scale.z = 0.25; df.rotation.z = 0.5; if (wBody.isGroup && !wBody.userData.glb) wBody.add(df); }
  const spout = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffT, transparent: true, opacity: 0, depthWrite: false })); spout.scale.set(2.6, 5.5, 1); root.add(spout);
  const foam = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshBasicMaterial({ map: puffT, color: 0xffffff, transparent: true, opacity: 0, depthWrite: false })); foam.rotation.x = -Math.PI / 2; foam.position.set(WHALE.x, -GY + 0.15, WHALE.z); foam.scale.set(19, 9, 1); foam.rotation.z = -0.9; root.add(foam);
  // ---- harbour life: visitor pavilion + pier on the island, ferries, sailboats and gulls (fade with the city; no Math.random)
  const harbour = (() => {
    const wood = std(0x6b5238, { roughness: 1 }), cream = std(0xe9dfc8), roof = std(0x9a4a35, { roughness: 0.8 }), white = std(0xf3f3f0, { roughness: 0.45 }), navy = std(0x17324f, { roughness: 0.5 }), glassM = std(0x1f2c38, { roughness: 0.1, metalness: 0.6 });
    const bx = (g, w, hh, d, m, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, hh, d), m); b.position.set(x, y + hh / 2, z); g.add(b); return b; };
    const pv = new THREE.Group(); pv.position.set(95, GY, 40); isl.add(pv);   // visitor centre: two wings with hip roofs
    for (const [x, z, w, d, hh] of [[0, 0, 30, 16, 7], [26, 8, 16, 12, 5.5], [-24, 6, 14, 10, 5]]) { bx(pv, w, hh, d, cream, x, 0, z); const r = new THREE.Mesh(new THREE.ConeGeometry(Math.hypot(w, d) * 0.55, 3.2, 4), roof); r.rotation.y = Math.PI / 4; r.scale.set(w / Math.hypot(w, d) * 1.45, 1, d / Math.hypot(w, d) * 1.45); r.position.set(x, hh + 1.6, z); pv.add(r); bx(pv, w * 0.8, 1.6, d + 0.1, glassM, x, 1.2, z); }
    const pier = new THREE.Group(); pier.position.set(128, GY, 52); isl.add(pier); bx(pier, 58, 0.7, 7, wood, 30, -0.9, 0);
    for (let i = 0; i < 15; i++) for (const z of [-3.2, 3.2]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 5, 6), wood); p.position.set(i * 4, -2.4, z); pier.add(p); }
    const L2 = [], ferry = (len) => { const g = new THREE.Group(), W = len * 0.24, out = (l, w) => { const sh = new THREE.Shape(); sh.moveTo(-l / 2, -w / 2); sh.lineTo(l / 2 - w, -w / 2); sh.lineTo(l / 2, 0); sh.lineTo(l / 2 - w, w / 2); sh.lineTo(-l / 2, w / 2); return sh; };
      const lo = new THREE.Mesh(new THREE.ExtrudeGeometry(out(len, W), { depth: 1.6, bevelEnabled: false }), navy), up = new THREE.Mesh(new THREE.ExtrudeGeometry(out(len * 0.98, W * 0.98), { depth: 2.2, bevelEnabled: false }), white); for (const m of [lo, up]) m.rotation.x = -Math.PI / 2; lo.position.y = -0.4; up.position.y = 1.2; g.add(lo, up);
      bx(g, len * 0.6, 2.6, W * 0.82, white, -len * 0.06, 3.4, 0); bx(g, len * 0.6 + 0.1, 1.0, W * 0.82 + 0.1, glassM, -len * 0.06, 4.2, 0); bx(g, len * 0.36, 2.2, W * 0.62, white, -len * 0.1, 6, 0); bx(g, len * 0.36 + 0.1, 0.9, W * 0.62 + 0.1, glassM, -len * 0.1, 6.7, 0);
      const f = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.1, 3.5, 10), std(0xc2382f)); f.position.set(-len * 0.2, 9.9, 0); g.add(f); return g; };
    const sail = (len) => { const g = new THREE.Group(), W = len * 0.3, sh = new THREE.Shape(); sh.moveTo(-len / 2, -W / 2); sh.lineTo(len / 2 - W, -W / 2); sh.lineTo(len / 2, 0); sh.lineTo(len / 2 - W, W / 2); sh.lineTo(-len / 2, W / 2);
      const hull = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 1.3, bevelEnabled: false }), white); hull.rotation.x = -Math.PI / 2; g.add(hull); const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, len * 1.3, 6), std(0xcccccc)); mast.position.set(len * 0.05, len * 0.65, 0); g.add(mast);
      const mk = (a, b, c) => { const t = new THREE.Shape(); t.moveTo(...a); t.lineTo(...b); t.lineTo(...c); const m = new THREE.Mesh(new THREE.ShapeGeometry(t), new THREE.MeshStandardMaterial({ color: 0xfafaf5, roughness: 0.9, side: THREE.DoubleSide })); m.position.set(0, 1.0, 0); g.add(m); return m; };
      mk([len * 0.02, 0.4], [len * 0.02, len * 1.2], [-len * 0.45, 0.6]); mk([len * 0.1, 0.4], [len * 0.1, len * 1.05], [len * 0.5, 0.5]); return g; };
    const wakeMat = new THREE.MeshBasicMaterial({ map: puffT, color: 0xffffff, transparent: true, opacity: 0.5, depthWrite: false }), wake = (len, w) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(len * 2.6, w * 2.6), wakeMat); m.rotation.x = -Math.PI / 2; m.position.set(-len * 1.3 - len * 0.2, 0.12, 0); return m; };
    const add = (obj, len, x0, x1, z, v, ph) => { const g = new THREE.Group(); g.add(obj, wake(len, len * 0.3)); g.userData = { x0, x1, z, v, ph, len }; root.add(g); L2.push(g); };
    const ship = (len, kind) => { const g = new THREE.Group(), W = len * 0.14, sh = new THREE.Shape(); sh.moveTo(-len / 2, -W / 2); sh.lineTo(len / 2 - W * 1.4, -W / 2); sh.quadraticCurveTo(len / 2, -W * 0.2, len / 2 + W * 0.3, 0); sh.quadraticCurveTo(len / 2, W * 0.2, len / 2 - W * 1.4, W / 2); sh.lineTo(-len / 2, W / 2);
      const hullH = len * 0.06, hull = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: hullH, bevelEnabled: false }), std(kind ? 0xf2f2f0 : 0x8a2a24, { roughness: 0.6 })); hull.rotation.x = -Math.PI / 2; hull.position.y = -hullH * 0.45; g.add(hull);
      const band = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: hullH * 0.25, bevelEnabled: false }), std(kind ? 0x1b3f6b : 0x22252a)); band.rotation.x = -Math.PI / 2; band.position.y = -hullH * 0.5; band.scale.set(1.002, 1.002, 1); g.add(band);
      if (!kind) { const cc = [0xb3402f, 0x2a5f8f, 0x3c7a45, 0xd8a12b, 0x6b6e72, 0xc8c8c8]; for (let i = 0; i < 14; i++) for (let r = 0; r < 4; r++) for (let st = 0; st < 2 + (h(i * 4 + r) * 3 | 0); st++) bx(g, len * 0.042, len * 0.018, W * 0.22, std(cc[(h(i * 9 + r * 3 + st) * 6) | 0]), -len * 0.36 + i * len * 0.048, hullH * 0.55 + st * len * 0.019, -W * 0.36 + r * W * 0.24);   // container stacks
        bx(g, len * 0.06, len * 0.09, W * 0.9, white, -len * 0.43, hullH * 0.55, 0); bx(g, len * 0.065, len * 0.012, W * 0.95, glassM, -len * 0.43, hullH * 0.55 + len * 0.07, 0); }
      else { for (let d = 0; d < 6; d++) { bx(g, len * (0.78 - d * 0.06), len * 0.026, W * (0.92 - d * 0.04), white, -len * 0.06, hullH * 0.55 + d * len * 0.026, 0); bx(g, len * (0.78 - d * 0.06) + 0.2, len * 0.009, W * (0.92 - d * 0.04) + 0.2, glassM, -len * 0.06, hullH * 0.55 + d * len * 0.026 + len * 0.01, 0); }   // cruise ship decks
        const fn = new THREE.Mesh(new THREE.CylinderGeometry(W * 0.16, W * 0.2, len * 0.07, 12), std(0x1b3f6b)); fn.position.set(-len * 0.28, hullH * 0.55 + 6 * len * 0.026 + len * 0.03, 0); g.add(fn); }
      return g; };
    add(ship(240, 0), 240, -3000, 3000, -900, 3.5, 0.15); add(ship(290, 1), 290, -3200, 3200, 760, -4.2, 0.55); add(ship(180, 0), 180, -2600, 2600, 1300, 3.0, 0.8);
    add(ferry(42), 42, -900, -150, 125, 8, 0.2); add(ferry(34), 34, -900, 900, -470, -6.5, 0.6); add(ferry(26), 26, -700, 700, 520, 5, 0.9);
    [[12, -430, -150, 68, 2.2, 0.1], [9, -380, -170, 92, 1.8, 0.5], [14, -520, 500, -410, -2.6, 0.3], [10, -360, 400, -350, 2.0, 0.7]].forEach(([len, a, b, z, v, ph]) => add(sail(len), len, a, b, z, v, ph));
    const gulls = [], gm = new THREE.MeshBasicMaterial({ color: 0xf4f4f0, side: THREE.DoubleSide, fog: false });
    for (let i = 0; i < 12; i++) { const b = new THREE.Group(); for (const sd of [-1, 1]) { const w = new THREE.Mesh(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute([0, 0, 0, sd * 1.5, 0.1, -0.3, 0.05, 0, -0.7], 3)), gm); w.userData.sd = sd; b.add(w); } b.scale.setScalar(2.8); root.add(b); gulls.push([b, i]); }
    return { wakeMat, update(t) {
      for (const g of L2) { const { x0, x1, z, v, ph, len } = g.userData, span = x1 - x0, u = ((((Math.abs(v) * t + ph * span) % span) + span) % span), x = v > 0 ? x0 + u : x1 - u;
        g.position.set(x, -GY + 0.5 + 0.18 * Math.sin(t * 0.9 + ph * 9), z); g.rotation.y = v > 0 ? 0 : Math.PI; g.rotation.z = 0.01 * Math.sin(t * 0.7 + ph * 5); }
      for (const [b, i] of gulls) { const a = t * (0.12 + 0.015 * (i % 4)) + i * 0.9, r = 50 + 12 * (i % 5) + 30 * (i % 3), cx = STATUE.x + 60 * Math.sin(i), cz = STATUE.z + 40 * Math.cos(i * 1.7);
        b.position.set(cx + Math.cos(a) * r, 45 + 14 * (i % 4) + 4 * Math.sin(a * 2.3), cz + Math.sin(a) * r * 0.7); b.rotation.y = -a - Math.PI / 2; b.children.forEach((w) => { w.rotation.z = w.userData.sd * Math.sin(t * 6 + i * 2) * 0.5; }); } } };
  })();
  shadows(isl); shadows(statue);
  const mats = []; root.traverse((o) => { if (o.material && o !== clouds && o !== foam && o.material !== harbour.wakeMat) [].concat(o.material).forEach((m) => { m.transparent = true; mats.push(m); }); });
  const wl = (lx) => whale.localToWorld(V(lx, 0.6, 0));
  return { root, unit: 1, GY, anchors: { statueTop: STATUE.clone().setY(93), whale: WHALE, whaleHead: () => wl(12.5), whaleTail: () => wl(-12.5) },
    update(st) {   // st: k, t, vis, cloud, whale
      const vis = st.vis ?? 1; root.visible = vis > 0.002; if (!root.visible) return;
      for (const m of mats) m.opacity = vis;
      statue.visible = towers.visible = !st.real;   // LONG: ruler.js draws the real statue and skyline
      wn.offset.set(st.t * 0.004, st.t * 0.0027); harbour.update(st.t); harbour.wakeMat.opacity = 0.45 * vis;
      clouds.material.uniforms.uOp.value = (st.cloud ?? 1) * 0.9; clouds.material.uniforms.uS.value = root.scale.x;
      const w = st.whale ?? 0; whale.visible = w > 0.001 || true; whale.position.y = -GY - 4.6 + 5.0 * w + 0.25 * Math.sin(st.t * 1.1); whale.rotation.z = 0.05 * Math.sin(st.t * 0.8); whale.rotation.x = 0.06 * Math.sin(st.t * 0.6 + 1);
      foam.material.opacity = 0.4 * w * vis; foam.scale.set(16 + Math.sin(st.t * 1.3), 4.5 + 0.5 * Math.sin(st.t * 1.3), 1);
      { const sp = sm(0.75, 0.95, w), hd = whale.localToWorld(V(9.5, 2.2, 0)); root.worldToLocal(hd); spout.position.set(hd.x, hd.y + 2 + 1.5 * sp, hd.z); spout.material.opacity = 0.7 * sp * (1 - sm(0.985, 1, w)) * vis + 0.25 * sm(0.985, 1, w) * (0.5 + 0.5 * Math.sin(st.t * 2.2)) * vis; }
    } };
}

// ------------------------------------------------------------------ earth + moon (unit = Earth radius; origin = where she stands)
export async function buildEarth() {
  const scene = new THREE.Scene(), root = new THREE.Group(); scene.add(root);
  const globe = new THREE.Group(); globe.position.set(0, -1, 0); root.add(globe);
  const earth = new THREE.Mesh(new THREE.SphereGeometry(1, 160, 120), new THREE.MeshPhongMaterial({ map: tex("tex/earth_day_4096.jpg"), specularMap: tex("earth/earth_specular_2048.jpg", false), normalMap: tex("earth/earth_normal_2048.jpg", false), normalScale: new THREE.Vector2(0.8, 0.8), specular: new THREE.Color(0x2a3a55), shininess: 18, transparent: true }));
  const clouds = new THREE.Mesh(new THREE.SphereGeometry(1.004, 128, 96), new THREE.MeshLambertMaterial({ map: tex("earth/earth_clouds_1024.png"), transparent: true, opacity: 0.9, depthWrite: false }));
  const vsh = `varying vec3 vN, vP; void main(){ vN = normalize(normalMatrix * normal); vP = (modelViewMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * vec4(vP, 1.); }`;
  const atm = new THREE.Mesh(new THREE.SphereGeometry(1.06, 96, 72), new THREE.ShaderMaterial({ transparent: true, side: THREE.BackSide, blending: THREE.AdditiveBlending, depthWrite: false, uniforms: { uOp: { value: 1 } }, vertexShader: vsh,
    fragmentShader: `varying vec3 vN, vP; uniform float uOp; void main(){ float f = pow(clamp(dot(normalize(-vP), -vN), 0., 1.), 2.2); gl_FragColor = vec4(vec3(.35, .6, 1.) * f * 1.4 * uOp, f * uOp); }` }));
  const inner = new THREE.Mesh(new THREE.SphereGeometry(1.002, 96, 72), new THREE.ShaderMaterial({ transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, uniforms: { uOp: { value: 1 } }, vertexShader: vsh,
    fragmentShader: `varying vec3 vN, vP; uniform float uOp; void main(){ float f = pow(1. - clamp(dot(normalize(-vP), vN), 0., 1.), 3.); gl_FragColor = vec4(vec3(.3, .55, 1.) * f * .9 * uOp, f * .8 * uOp); }` }));
  const spin = new THREE.Group(); spin.add(earth, clouds); globe.add(spin, atm, inner);
  // New York (40.69 N, 74.04 W) to the top. three.js sphere uv: lon 0 on +x, lon +90 on -z
  const la = THREE.MathUtils.degToRad(40.69), lo = THREE.MathUtils.degToRad(-74.04), nyc = V(Math.cos(la) * Math.cos(lo), Math.sin(la), -Math.cos(la) * Math.sin(lo));
  spin.quaternion.setFromUnitVectors(nyc, V(0, 1, 0)); spin.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), 0.6));
  const MOON_DIR = V(0.75, 0.42, -0.5).normalize(), moon = new THREE.Mesh(new THREE.SphereGeometry(R_MOON / R_EARTH, 64, 48), new THREE.MeshStandardMaterial({ map: tex("tex/moon_1024.jpg"), roughness: 1, transparent: true }));
  moon.position.copy(globe.position).addScaledVector(MOON_DIR, D_MOON / R_EARTH); root.add(moon);
  const sun = new THREE.DirectionalLight(0xfff4e6, 3.4); sun.position.copy(SUNN).multiplyScalar(10); const amb = new THREE.AmbientLight(0x9fb4d8, 0.12); scene.add(sun, amb);
  return { scene, root, unit: R_EARTH, anchors: { moon: moon.position, moonDir: MOON_DIR },
    update(st) { const vis = st.vis ?? 1; root.visible = vis > 0.002; if (!root.visible) return; clouds.rotation.y = st.t * 0.004;
      earth.material.opacity = vis; clouds.material.opacity = 0.9 * vis; moon.material.opacity = vis * (st.moon ?? 1); moon.visible = (st.moon ?? 1) > 0.01; if (st.sunDir) sun.position.copy(st.sunDir).multiplyScalar(10); amb.intensity = st.amb != null ? +st.amb : 0.12 + 1.5 * (st.near ?? 0);
      if (st.lights != null && !earth.material.emissiveMap) { earth.material.emissiveMap = tex("tex/earth_lights_2048.png"); earth.material.emissive.set(0xffc77a); earth.material.needsUpdate = true; }   // thumbnails: city lights on the night side
      earth.material.emissiveIntensity = st.lights != null ? +st.lights : 0; if (st.spin != null) globe.rotation.y = +st.spin; if (st.sunv) sun.position.set(...String(st.sunv).split(",").map(Number)).normalize().multiplyScalar(10);   /* thumbnails: own light direction for the globe */
      if (st.moonAt) { root.updateMatrixWorld(true); moon.position.copy(root.worldToLocal(V(...String(st.moonAt).split(",").map(Number)))); moon.scale.setScalar(+st.moonR / (root.scale.x * R_MOON / R_EARTH)); moon.visible = true; moon.material.opacity = 1; moon.rotation.y = +(st.moonSpin ?? 0);
        if (st.moonTex && !moon.userData.lroc) { moon.userData.lroc = 1; moon.material.map = tex("tex/moon_lroc_2k.jpg"); moon.material.emissiveMap = moon.material.map; moon.material.needsUpdate = true; }   /* NASA SVS 4720 LROC colour map (public domain) */
        moon.material.emissive.setScalar(1); moon.material.emissiveIntensity = +(st.moonFill ?? 0); }   /* thumbnails: put the Moon anywhere (scene units) */
      atm.material.uniforms.uOp.value = inner.material.uniforms.uOp.value = vis; } };
}

// ------------------------------------------------------------------ solar: Sun, sky scattering, stars, marker dots. All in scene units, per frame.
export async function buildSolar() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x000004);
  const N = 5200, sp = new Float32Array(N * 3), sc = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) { const u = h(i) * 2 - 1, a = h(i + 9000) * 6.283, r = Math.sqrt(1 - u * u), b = 0.25 + 0.75 * h(i + 333) ** 3, band = Math.exp(-(((u * 0.8 + 0.5 * r * Math.cos(a)) / 0.22) ** 2));   // denser, dimmer stars along one great circle
    const uu = i % 3 === 0 ? u : u, tint = h(i + 77); sp.set([r * Math.cos(a), uu, r * Math.sin(a)], i * 3); const bb = b * (0.6 + 0.4 * band); sc.set([bb * (0.85 + 0.15 * tint), bb * 0.92, bb * (1 - 0.15 * tint)], i * 3); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute("position", new THREE.BufferAttribute(sp, 3)); sg.setAttribute("color", new THREE.BufferAttribute(sc, 3));
  const stars = new THREE.Points(sg, new THREE.PointsMaterial({ size: 2.6, sizeAttenuation: false, vertexColors: true, transparent: true, depthWrite: false, depthTest: false })); stars.frustumCulled = false; scene.add(stars);
  const sky = new Sky(); sky.material.transparent = true; sky.material.blending = THREE.AdditiveBlending; sky.material.depthTest = false; sky.renderOrder = 2; sky.frustumCulled = false; scene.add(sky);
  sky.material.uniforms.uFade = { value: 1 }; sky.material.fragmentShader = sky.material.fragmentShader.replace("uniform float showSunDisc;", "uniform float showSunDisc; uniform float uFade;").replace("gl_FragColor = vec4( texColor, 1.0 );", "gl_FragColor = vec4( texColor * uFade, 1.0 );");
  const su = sky.material.uniforms; su.showSunDisc.value = 0; if (su.cloudCoverage) su.cloudCoverage.value = 0; su.turbidity.value = 2.2; su.rayleigh.value = 1.4; su.mieCoefficient.value = 0.004; su.mieDirectionalG.value = 0.82; su.sunPosition.value.copy(SUNN);
  const sunM = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 48), new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 }, uB: { value: 1 }, map: { value: tex("tex/sun_2k.jpg") } },   // real surface map (Solar System Scope, CC BY 4.0)
    vertexShader: `varying vec3 vN, vP; varying vec2 vUv; void main(){ vUv = uv; vN = normalize(normalMatrix * normal); vP = (modelViewMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * vec4(vP, 1.); }`,
    fragmentShader: `varying vec3 vN, vP; varying vec2 vUv; uniform float uT, uB; uniform sampler2D map;
      void main(){ float mu = clamp(dot(normalize(-vP), vN), 0., 1.); vec2 w = vec2(sin(vUv.y * 40. + uT * .6), cos(vUv.x * 50. + uT * .5)) * .0018;   // slow boil
        vec3 c = texture2D(map, vUv + w + vec2(uT * .002, 0.)).rgb; c = pow(c, vec3(1.25)) * vec3(1.25, 1.05, .85);
        c *= (.42 + .58 * pow(mu, .5)); c += vec3(1., .55, .15) * pow(1. - mu, 3.) * .5;   // limb darkening + a hot rim
        gl_FragColor = vec4(c * mix(2.2, 12., uB), 1.); }` })); sunM.rotation.z = 0.12; sunM.renderOrder = 3; scene.add(sunM);
  const glowT = canvasTex(256, 256, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, "rgba(255,246,225,1)"); r.addColorStop(0.12, "rgba(255,232,190,.55)"); r.addColorStop(0.4, "rgba(255,210,150,.12)"); r.addColorStop(1, "rgba(255,200,140,0)"); g.fillStyle = r; g.fillRect(0, 0, w, w); });
  const corona = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowT, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, transparent: true })); corona.renderOrder = 4; scene.add(corona);
  const dotT = canvasTex(64, 64, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.35, "rgba(190,220,255,.9)"); r.addColorStop(1, "rgba(120,170,255,0)"); g.fillStyle = r; g.fillRect(0, 0, w, w); });
  const dot = () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dotT, depthTest: false, depthWrite: false, transparent: true })); s.renderOrder = 6; scene.add(s); return s; };
  return { scene, sunPos: V(0, 0, 0),
    update(st) {   // st: k, t, cam (Vector3), sunPos (scene), sunR (scene), sunDir, far, sky 0..1, stars 0..1, near 0..1 (Sun close: show its surface)
      const sunPos = this.sunPos.copy(st.sunPos), r = st.sunR, dist = sunPos.distanceTo(st.cam); sunM.material.uniforms.uT.value = st.t; sunM.material.uniforms.uB.value = 1 - 0.78 * (st.near ?? 0);
      stars.quaternion.setFromUnitVectors(SUNN, st.sunDir); su.sunPosition.value.copy(st.sunDir);
      sunM.position.copy(sunPos); sunM.scale.setScalar(r);
      corona.position.copy(sunPos); corona.scale.setScalar(Math.max(r * 5.5, dist * (0.05 + 0.05 * (st.stars ?? 0)))); corona.material.color.setScalar(1 - 0.45 * (st.near ?? 0)); corona.material.opacity = (0.18 + 0.82 * (st.stars ?? 0)) * (st.glow ?? 1);
      stars.position.copy(st.cam); stars.scale.setScalar(st.far * 0.5); stars.material.opacity = st.stars ?? 0;
      sky.position.copy(st.cam); sky.scale.setScalar(st.far * 0.4); sky.visible = (st.sky ?? 1) > 0.002; su.uFade.value = 0.36 * (st.sky ?? 1); su.rayleigh.value = 1.4 * (st.sky ?? 1); su.mieCoefficient.value = 0.004 * (st.sky ?? 1); su.turbidity.value = 2.2 * (st.sky ?? 1);
    } };
}
