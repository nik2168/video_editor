// giant-light LONG: a Manhattan avenue in metres (CONTRACT-LONG.md "Sonnet: assets/street.js").
// Origin = her feet in the middle of the avenue running along Z; she is 40 m tall here. Root scaled 1/k by main.js.
// st: vis (0..1 fade), push[i] (0..1, car i shoved sideways; cars 0 and 1 are the two she hits, car 1 tips onto its side).
// anchors.wall = point on a glass tower face at (-13, 26, 6), outward normal +X (anchors.wallN).
// Textures: ambientCG CC0 (Facade001/005/006/018A/019A/020A, Asphalt031, Concrete049), see CREDITS.md. Cars: Poly by Google (CC-BY 3.0) + the van from car-lightning.
import * as THREE from "three";
import { buildPeople } from "./people.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const cl = (x) => Math.min(1, Math.max(0, x));
const sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const hash = (n) => { const s = Math.sin(n * 91.7 + 0.3) * 43758.5453; return s - Math.floor(s); };
const ROAD = 9, SIDE = 13, ZE = 170;   // road half-width, building line, half length of the avenue

const TL = new THREE.TextureLoader();
export function tex(f, srgb, rx = 1, ry = 1) { const t = TL.load(`assets/tex/street/${f}`); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.repeat.set(rx, ry); return t; }
export function pbr(id, { metal = false, rough = 1, env = 1 } = {}) {
  const m = new THREE.MeshStandardMaterial({ map: tex(`${id}_c.jpg`, true), normalMap: tex(`${id}_n.jpg`, false), roughnessMap: tex(`${id}_r.jpg`, false), roughness: rough, metalness: metal ? 1 : 0, envMapIntensity: env });
  if (metal) m.metalnessMap = tex(`${id}_m.jpg`, false);
  return m;
}
export function boxUV(w, h, d, tw, th) {   // BoxGeometry whose uv repeats per metre, so one shared texture tiles at its real size
  const g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv, n = g.attributes.normal;
  for (let i = 0; i < uv.count; i++) { const nx = Math.abs(n.getX(i)), ny = Math.abs(n.getY(i)), nz = Math.abs(n.getZ(i)), u = uv.getX(i), v = uv.getY(i);
    if (ny > 0.5) uv.setXY(i, u * w / tw, v * d / tw); else if (nx > 0.5) uv.setXY(i, u * d / tw, v * h / th); else uv.setXY(i, u * w / tw, v * h / th); }
  return g;
}
export function shopTex(variant) {   // street-level shopfront strip: dark glass, warm interior, sign band, door; 8 m wide x 5 m tall
  const c = document.createElement("canvas"); c.width = 512; c.height = 320; const g = c.getContext("2d"), cols = ["#b3262d", "#1f4e7a", "#2f6b3e", "#c78a1a", "#5b3a7a", "#222222"], col = cols[variant % cols.length];
  g.fillStyle = "#2b2b2e"; g.fillRect(0, 0, 512, 320); g.fillStyle = col; g.fillRect(0, 0, 512, 62); g.fillStyle = "rgba(255,255,255,.88)"; for (let i = 0; i < 5; i++) g.fillRect(40 + i * 80 + hash(variant * 7 + i) * 20, 20, 48 + hash(variant + i) * 20, 18);
  const glass = g.createLinearGradient(0, 80, 0, 300); glass.addColorStop(0, "#6f8da3"); glass.addColorStop(1, "#c8a96b");
  g.fillStyle = glass; g.fillRect(20, 80, 200, 220); g.fillRect(292, 80, 200, 220); g.fillStyle = "#1c1c1f"; g.fillRect(232, 90, 48, 210);
  g.fillStyle = "rgba(255,230,170,.55)"; for (let i = 0; i < 6; i++) g.fillRect(30 + hash(variant * 3 + i) * 170, 150 + hash(variant + 4 * i) * 120, 22, 40); g.fillStyle = "#101012"; g.fillRect(0, 306, 512, 14);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
export function markings() {   // road paint: double yellow centre line, solid white edge lines, dashes between lanes. 18 m x 36 m tile.
  const c = document.createElement("canvas"); c.width = 512; c.height = 1024; const g = c.getContext("2d"), X = (m) => (m + 9) / 18 * 512;
  g.clearRect(0, 0, 512, 1024); g.fillStyle = "#e6b422"; g.fillRect(X(-0.28) - 4, 0, 8, 1024); g.fillRect(X(0.28) - 4, 0, 8, 1024);
  g.fillStyle = "#eeeeee"; g.fillRect(X(-8.4) - 5, 0, 10, 1024); g.fillRect(X(8.4) - 5, 0, 10, 1024); for (let i = 0; i < 6; i++) { g.fillRect(X(-4.2) - 4, i * 170 + 10, 8, 80); g.fillRect(X(4.2) - 4, i * 170 + 10, 8, 80); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}

// curtain wall: one 24 m x 28 m tile = 8 bays x 8 floors (3.5 m floors, 3 m bays). Spandrel band at each floor, mullions, tinted panes with blinds and a few lit rooms.
const CW = [   // glass tint, spandrel, mullion, spandrel height (m of 3.5), pier every N bays (0 = none), pier colour
  { glass: [58, 98, 138], span: [40, 46, 52], mull: [70, 76, 82], sp: 1.1, pier: 0 },            // blue-green office glass, dark spandrels
  { glass: [92, 78, 62], span: [30, 28, 26], mull: [52, 46, 40], sp: 0.8, pier: 0 },              // bronze glass, thin spandrels, strong mullions
  { glass: [130, 150, 165], span: [214, 218, 222], mull: [190, 196, 200], sp: 1.3, pier: 0 },     // silver glass between white bands
  { glass: [60, 84, 104], span: [48, 52, 56], mull: [60, 64, 68], sp: 1.0, pier: 4, stone: [168, 158, 140] },   // stone piers + glass
];
const cwCache = [];
export function curtain(i) {
  if (cwCache[i]) return cwCache[i];
  const P = CW[i], S = 1024, B = S / 8, mk = () => { const c = document.createElement("canvas"); c.width = c.height = S; return c; }, cc = mk(), cr = mk(), cb = mk(), g = cc.getContext("2d"), r = cr.getContext("2d"), b = cb.getContext("2d");
  const rgb = (a, k = 1) => `rgb(${Math.min(255, a[0] * k) | 0},${Math.min(255, a[1] * k) | 0},${Math.min(255, a[2] * k) | 0})`, sp = P.sp / 3.5 * B;
  g.fillStyle = rgb(P.span); g.fillRect(0, 0, S, S); r.fillStyle = "rgb(150,150,150)"; r.fillRect(0, 0, S, S); b.fillStyle = "#fff"; b.fillRect(0, 0, S, S);
  for (let f = 0; f < 8; f++) for (let c = 0; c < 8; c++) {
    const x0 = c * B, y0 = S - (f + 1) * B, seed = i * 977 + f * 31 + c * 7, rr = (k) => hash(seed + k), pier = P.pier && c % P.pier === 0;
    if (pier) { g.fillStyle = rgb(P.stone, 0.9 + rr(1) * 0.2); g.fillRect(x0, y0, B, B); r.fillStyle = "rgb(235,235,235)"; r.fillRect(x0, y0, B, B); continue; }
    const k = 0.78 + rr(2) * 0.5, gx = x0 + 5, gw = B - 10, gy = y0 + 4, gh = B - sp - 4, gr = g.createLinearGradient(0, gy, 0, gy + gh);   // pane: sky reflection brighter at the top
    gr.addColorStop(0, rgb(P.glass, k * 1.5)); gr.addColorStop(1, rgb(P.glass, k * 0.75)); g.fillStyle = gr; g.fillRect(gx, gy, gw, gh); r.fillStyle = "rgb(24,24,24)"; r.fillRect(gx, gy, gw, gh); b.fillStyle = "#000"; b.fillRect(gx, gy, gw, gh);
    if (rr(3) < 0.34) { const h = (0.2 + rr(4) * 0.7) * gh; g.fillStyle = `rgba(${200 + rr(5) * 40 | 0},${190 + rr(6) * 30 | 0},${170 + rr(7) * 30 | 0},0.78)`; g.fillRect(gx, gy, gw, h); }   // blind
    else if (rr(8) < 0.07) { g.fillStyle = "rgba(255,214,150,0.8)"; g.fillRect(gx, gy, gw, gh); }   // lit room
    g.fillStyle = rgb(P.mull); g.fillRect(x0, y0, 5, B); g.fillRect(x0 + B - 5, y0, 5, B);   // mullions
  }
  const mkT = (c, srgb) => { const t = new THREE.CanvasTexture(c); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
  const m = new THREE.MeshStandardMaterial({ map: mkT(cc, true), roughnessMap: mkT(cr, false), roughness: 1, bumpMap: mkT(cb, false), bumpScale: 1.2, metalness: 0.35, envMapIntensity: 2.2 });
  return (cwCache[i] = m);
}

export async function buildStreet(ctx) {
  const { near } = ctx, root = new THREE.Group(); near.add(root);
  const mats = [], reg = (m) => { mats.push(m); return m; };
  // ---------------- ground
  const asph = reg(pbr("Asphalt031", { rough: 1 })); for (const k of ["map", "normalMap", "roughnessMap"]) asph[k].repeat.set(ROAD * 2 / 5, 2 * ZE / 5);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(ROAD * 2, ZE * 2), asph); road.rotation.x = -Math.PI / 2; root.add(road);
  const mk = markings(); mk.repeat.set(1, 2 * ZE / 36); const paint = new THREE.Mesh(new THREE.PlaneGeometry(ROAD * 2, ZE * 2), reg(new THREE.MeshStandardMaterial({ map: mk, transparent: true, roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false })));
  paint.rotation.x = -Math.PI / 2; paint.position.y = 0.01; root.add(paint);
  for (const zc of [-32, 44]) for (let i = -7; i <= 7; i++) { const s = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 4), reg(new THREE.MeshStandardMaterial({ color: 0xeeeeee, roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -3 }))); s.rotation.x = -Math.PI / 2; s.position.set(i * 1.2, 0.012, zc); root.add(s); }   // zebra crossings
  const conc = reg(pbr("Concrete049", { rough: 1 })); for (const k of ["map", "normalMap", "roughnessMap"]) conc[k].repeat.set(4 / 4, 2 * ZE / 4);
  for (const sx of [-1, 1]) { const w = SIDE - ROAD, sw = new THREE.Mesh(new THREE.BoxGeometry(w, 0.16, ZE * 2), conc); sw.position.set(sx * (ROAD + w / 2), 0.08, 0); root.add(sw);
    const curb = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.18, ZE * 2), reg(new THREE.MeshStandardMaterial({ color: 0x9b9a95, roughness: 0.95 }))); curb.position.set(sx * (ROAD + 0.12), 0.09, 0); root.add(curb); }
  // ---------------- towers
  const brick = ["Facade018A", "Facade019A", "Facade020A"].map((id) => reg(pbr(id, { metal: true, rough: 1, env: 0.9 }))), glass = [0, 1, 2, 3].map((i) => reg(curtain(i)));
  brick.forEach((m) => m.color.setScalar(1.25));    // the scans are dark; lift them to daylight
  const roofM = reg(new THREE.MeshStandardMaterial({ color: 0x6d6f73, roughness: 0.9 })), shopMats = Array.from({ length: 6 }, (_, i) => reg(new THREE.MeshStandardMaterial({ map: shopTex(i), roughness: 0.55, metalness: 0.1, emissive: 0xffffff, emissiveMap: null, emissiveIntensity: 0 })));
  shopMats.forEach((m, i) => { m.emissiveMap = m.map; m.emissiveIntensity = 0.25; });
  let seed = 11; const R = () => hash(seed++);
  const tower = (side, z0, z1, h, forceGlass) => {
    const w = z1 - z0, depth = 30, isGlass = forceGlass || R() < 0.32, m = isGlass ? glass[forceGlass ? 0 : Math.floor(R() * 4)] : brick[Math.floor(R() * 3)], tw = isGlass ? 24 : 14, th = isGlass ? 28 : 14;
    const b = new THREE.Mesh(boxUV(depth, h, w, tw, th), [m, m, roofM, roofM, m, m]); b.position.set(side * (SIDE + depth / 2), h / 2, (z0 + z1) / 2); root.add(b);
    if (h > 150) { const h2 = h * (0.12 + 0.1 * R()), up = new THREE.Mesh(boxUV(20, h2, w - 12, tw, th), m); up.position.set(side * (SIDE + 13), h + h2 / 2, (z0 + z1) / 2); root.add(up); }
    // shopfronts on the street face, 5 m tall, one 8 m unit per repeat
    const sp = new THREE.Mesh(new THREE.PlaneGeometry(w, 5), shopMats[Math.floor(R() * 6)]); sp.material = sp.material.clone(); reg(sp.material); sp.material.map = sp.material.map.clone(); sp.material.map.repeat.set(w / 8, 1); sp.material.emissiveMap = sp.material.map; sp.material.map.needsUpdate = true;
    sp.material.polygonOffset = true; sp.material.polygonOffsetFactor = -2; sp.material.polygonOffsetUnits = -2; sp.position.set(side * (SIDE - 0.25), 2.65, (z0 + z1) / 2); sp.rotation.y = side > 0 ? -Math.PI / 2 : Math.PI / 2; root.add(sp);   // faces the road
    const aw = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, w), reg(new THREE.MeshStandardMaterial({ color: [0x7a1d1d, 0x1d3d5a, 0x24482d, 0x5a4a1d][Math.floor(R() * 4)], roughness: 0.9 }))); aw.position.set(side * (SIDE - 1.0), 5.1, (z0 + z1) / 2); root.add(aw);
  };
  for (const side of [-1, 1]) { let z = -ZE; while (z < ZE) { const w = 24 + R() * 24; const z1 = Math.min(ZE, z + w); const h = 55 + Math.pow(R(), 1.4) * 200;
      if (side === -1 && z < 36 && z1 > -18) { z = z1; continue; } tower(side, z, z1, h, false); z = z1; } }
  tower(-1, -18, 36, 135, true);   // the glass tower whose face she touches at (-13, 26, 6)
  // ---------------- lamp posts + traffic lights
  const steel = reg(new THREE.MeshStandardMaterial({ color: 0x3a3d40, metalness: 0.6, roughness: 0.5 })), lampG = reg(new THREE.MeshStandardMaterial({ color: 0xfff1cc, emissive: 0xffe2a0, emissiveIntensity: 1.2 }));
  for (const sx of [-1, 1]) for (let z = -ZE + 10; z < ZE; z += 26) { const g = new THREE.Group(), pole = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.15, 9, 8), steel); pole.position.y = 4.5; const arm = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.12, 0.12), steel); arm.position.set(-sx * 1.1, 9, 0);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.28, 10, 8), lampG); head.position.set(-sx * 2.2, 8.9, 0); g.add(pole, arm, head); g.position.set(sx * (ROAD + 1.2), 0.16, z + (sx > 0 ? 13 : 0)); root.add(g); }
  const lightCols = [0xff2a1a, 0xffb000, 0x20e060];
  for (const zc of [-34, 46]) for (const sx of [-1, 1]) { const g = new THREE.Group(), pole = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.14, 6, 8), steel); pole.position.y = 3; const arm = new THREE.Mesh(new THREE.BoxGeometry(5, 0.12, 0.12), steel); arm.position.set(-sx * 2.5, 5.8, 0);
    const box = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.4, 0.4), reg(new THREE.MeshStandardMaterial({ color: 0x151517, roughness: 0.5 }))); box.position.set(-sx * 4.5, 5.2, 0); g.add(pole, arm, box);
    lightCols.forEach((c, i) => { const l = new THREE.Mesh(new THREE.CircleGeometry(0.16, 14), reg(new THREE.MeshBasicMaterial({ color: i === 2 ? c : new THREE.Color(c).multiplyScalar(0.15) }))); l.position.set(-sx * 4.5, 5.6 - i * 0.4, 0.21); g.add(l); });
    g.position.set(sx * (ROAD + 0.8), 0.16, zc); root.add(g); }
  // ---------------- cars: Ferrari (car 0, the only one she touches) + parked Fortuner / Figo / Aspire / van along both kerbs
  const gl = new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath("assets/lib/three/jsm/libs/draco/gltf/")), load = (f) => gl.loadAsync(`assets/models/${f}`).then((x) => x.scene);
  const [ferr, fort, figoS] = await Promise.all(["ferrari.glb", "fortuner.glb", "figo.glb"].map(load));
  const pick = (scene, keep) => { const c = scene.clone(true); const drop = []; c.traverse((o) => { if (/^figo(aspire)?_\d$/.test(o.name) && o.name !== keep) drop.push(o); }); drop.forEach((o) => o.removeFromParent()); return c; };
  const base = [[ferr, 4.7, 0], [fort, 4.8, 0], [pick(figoS, "figo_0"), 3.9, Math.PI / 2], [pick(figoS, "figoaspire_1"), 4.4, Math.PI / 2]];   // [model, length, yaw fix]: the Figo bbox test turns them broadside, so turn them back along the road
  // fitCar ignores flat ground/shadow planes inside the car models so the tyres sit on the road
  const fitCar = (obj, len, yaw) => { obj.updateMatrixWorld(true); const s = new THREE.Box3().setFromObject(obj).getSize(new THREE.Vector3()); if (s.x > s.z) obj.rotation.y = Math.PI / 2; obj.updateMatrixWorld(true); const s2 = new THREE.Box3().setFromObject(obj).getSize(new THREE.Vector3()); obj.scale.setScalar(len / s2.z); obj.updateMatrixWorld(true);
    const all = new THREE.Box3().setFromObject(obj), H = all.max.y - all.min.y, b3 = new THREE.Box3(); obj.traverse((m) => { if (!m.isMesh || !m.visible) return; const mb = new THREE.Box3().setFromObject(m), sz = mb.getSize(new THREE.Vector3()); if (sz.y < 0.015 * H || sz.x > 1.3 * s2.x * len / s2.z || sz.z > 1.3 * len) return; b3.union(mb); }); if (b3.isEmpty()) b3.copy(all); const c = b3.getCenter(new THREE.Vector3()); let yMin = Infinity; obj.traverse((m) => { if (!m.isMesh || !m.visible) return; const mb = new THREE.Box3().setFromObject(m), hy = mb.max.y - mb.min.y; if (hy > 0.015 * H && hy < 0.8 * H) yMin = Math.min(yMin, mb.min.y); }); if (!isFinite(yMin)) yMin = b3.min.y; obj.position.set(-c.x, -yMin, -c.z); const g = new THREE.Group(); g.add(obj); g.rotation.y = yaw; return g; };
  const spec = [[3.5, 7, 0]];   // x, z, model; the Ferrari first, nose toward -Z
  for (let i = 1, z = -150; z < 150; i++) { const side = i % 2 ? 1 : -1; z += 7 + hash(i * 5.3) * 9 + (i % 3 === 0 ? 8 : 0); if (z > 150) break; if (Math.abs(z) < 14) continue; spec.push([side * 7.9, z + (side > 0 ? 0 : 3), 1 + Math.floor(hash(i * 2.7) * 3)]); }
  const tints = [0xffffff, 0xd8e4ff, 0xffe0e0, 0xe8ffe8, 0xfff0c0, 0xcfcfcf, 0xffd0a0, 0xc0d0e0];
  const aoT = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"), r = g.createRadialGradient(64, 64, 4, 64, 64, 64); r.addColorStop(0, "rgba(0,0,0,.85)"); r.addColorStop(0.55, "rgba(0,0,0,.55)"); r.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); return t; })();
  const aoMat = reg(new THREE.MeshBasicMaterial({ map: aoT, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 }));
  const contact = (g, len) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(len * 0.5, len * 1.18), aoMat); m.rotation.x = -Math.PI / 2; m.position.y = 0.02; m.renderOrder = 1; g.add(m); };   // grounds the car (no real shadow at this scale)
  const pushers = [];
  spec.forEach(([x, z, mi], i) => {
    const obj = base[mi][0].clone(true), car = fitCar(obj, base[mi][1], (x > 0 ? Math.PI : 0) + base[mi][2]);
    obj.traverse((m) => { if (m.isMesh) { m.castShadow = false; m.material = [].concat(m.material).map((x0) => { const c = x0.clone(); if (i > 0 && c.color) c.color.multiply(new THREE.Color(tints[i % tints.length])); c.envMapIntensity = 1.2; return reg(c); }); if (m.material.length === 1) m.material = m.material[0]; } });
    const g = new THREE.Group(), pivot = new THREE.Group(); pivot.add(car); g.add(pivot); g.position.set(x, 0, z); root.add(g); contact(g, base[mi][1]);
    if (i === 0) pushers.push({ g, pivot, x, z });
  });
  const anchors = { wall: V(-13, 26, 6), wallN: V(1, 0, 0) };
  let lastVis = -1;
  // ---- moving traffic in the outer lanes (seek-safe: z from t), and pedestrians on both sidewalks
  const movers = [[-5.9, -1, 2, 0.05, 10.5, 0], [-5.9, -1, 1, 0.42, 9.0, 1], [-5.9, -1, 3, 0.77, 11.5, 2], [6.0, 1, 1, 0.2, 10.0, 3], [6.0, 1, 2, 0.58, 8.5, 4], [6.0, 1, 3, 0.9, 11.0, 5]].map(([x, dir, mi, ph, v, j]) => {
    const obj = base[mi][0].clone(true), car = fitCar(obj, base[mi][1], (dir > 0 ? Math.PI : 0) + base[mi][2]);
    obj.traverse((m) => { if (m.isMesh) { m.castShadow = false; m.material = [].concat(m.material).map((x0) => { const c = x0.clone(); if (c.color) c.color.multiply(new THREE.Color(tints[(j + 3) % tints.length])); c.envMapIntensity = 1.2; return reg(c); }); if (m.material.length === 1) m.material = m.material[0]; } });
    const g = new THREE.Group(); g.add(car); contact(g, base[mi][1]); root.add(g); return { g, x, dir, ph, v }; });
  let people = null; try { people = await buildPeople(root, { count: 14, crossers: 5 }); people.group.traverse((m) => { if (m.material) [].concat(m.material).forEach((q) => reg(q)); }); } catch (e) { console.warn("people", e); }
  return { root, anchors, update(st) {
    const vis = st.vis ?? 0, push = st.push || [];
    root.visible = vis > 0.003;
    if (root.visible) { const t = st.t ?? 0; for (const m of movers) { const z = ((((m.ph * 340 + m.dir * m.v * t) % 340) + 340) % 340) - 170; m.g.position.set(m.x, 0, z); m.g.visible = !(m.x > 0 && t > 34.0 && t < 42.6); }   // right lane clears for the low Ferrari shot
      people?.update(t, st.react ?? Infinity); }
    if (Math.abs(vis - lastVis) > 1e-4) { lastVis = vis; const tr = vis < 0.999; for (const m of mats) { if (m.userData.o == null) m.userData.o = m.opacity; m.opacity = m.userData.o * vis; if (m.transparent !== (tr || m.userData.t)) { if (m.userData.t == null) m.userData.t = m.transparent; m.transparent = tr || m.userData.t; m.needsUpdate = true; } } }
    for (const c of pushers) { const p = cl(push[0] ?? 0), e = 1 - Math.pow(1 - p, 3), rock = Math.sin(p * Math.PI * 4) * Math.pow(1 - p, 1.5) * (p > 0 ? 1 : 0);   // slide 1 m, yaw 6 deg, two rocks on the springs, settle
      c.g.position.set(c.x + 1.0 * e, 0, c.z); c.g.rotation.y = -0.105 * e; c.pivot.rotation.z = 0.018 * rock; c.pivot.rotation.x = 0.008 * rock; }
  } };
}
