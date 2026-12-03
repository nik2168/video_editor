// time-freeze set: an avenue on the Central Park edge, in metres. Avenue runs along Z (north = -Z), 4 lanes, ROAD = 9 m half width.
// West (x < -9): sidewalk + pre-war / glass towers with shopfronts, a side street at z -7..7 (the Figo comes out of it).
// East (x > 9): wide paver sidewalk, street trees, benches against a low grey stone park wall (x = 14.6), then lawn + park trees.
// Far south: Manhattan (truekit, CC BY 4.0) as the skyline. Poly Haven CC0 trees / bench / textures are used when present (assets/ph/...).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { pbr, boxUV, shopTex, markings, curtain } from "./street.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const hash = (n) => { const s = Math.sin(n * 91.7 + 0.3) * 43758.5453; return s - Math.floor(s); };
export const ROAD = 9, WSIDE = 14, ESIDE = 14.6, ZE = 260;
const gl = new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath("assets/lib/three/jsm/libs/draco/gltf/"));
const tryLoad = (f) => gl.loadAsync(f).then((x) => x.scene).catch(() => null);

export function fitCar(obj, len, yaw) {   // from street.js: length along Z, tyres on y = 0, centred
  obj.updateMatrixWorld(true); const s = new THREE.Box3().setFromObject(obj).getSize(V(0, 0, 0)); if (s.x > s.z) obj.rotation.y = Math.PI / 2; obj.updateMatrixWorld(true);
  const s2 = new THREE.Box3().setFromObject(obj).getSize(V(0, 0, 0)); obj.scale.setScalar(len / s2.z); obj.updateMatrixWorld(true);
  const all = new THREE.Box3().setFromObject(obj), H = all.max.y - all.min.y, b3 = new THREE.Box3();
  obj.traverse((m) => { if (!m.isMesh || !m.visible) return; const mb = new THREE.Box3().setFromObject(m), sz = mb.getSize(V(0, 0, 0)); if (sz.y < 0.015 * H || sz.x > 1.3 * s2.x * len / s2.z || sz.z > 1.3 * len) return; b3.union(mb); });
  if (b3.isEmpty()) b3.copy(all); const c = b3.getCenter(V(0, 0, 0)); let yMin = Infinity;
  obj.traverse((m) => { if (!m.isMesh || !m.visible) return; const mb = new THREE.Box3().setFromObject(m), hy = mb.max.y - mb.min.y; if (hy > 0.015 * H && hy < 0.8 * H) yMin = Math.min(yMin, mb.min.y); });
  if (!isFinite(yMin)) yMin = b3.min.y; obj.position.set(-c.x, -yMin, -c.z); const g = new THREE.Group(); g.add(obj); g.rotation.y = yaw; return g;
}

// ---- procedural stand-ins (replaced by Poly Haven models when assets/ph has them)
function leafTex() { const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d"); g.fillStyle = "#3d5a2a"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2600; i++) { const x = hash(i) * 256, y = hash(i + 0.5) * 256, k = hash(i + 0.7); g.fillStyle = `hsl(${85 + k * 30},${35 + k * 25}%,${16 + k * 26}%)`; g.beginPath(); g.ellipse(x, y, 3 + 4 * k, 1.6 + 2 * k, k * 6, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
function makeTree(seed, h, mats) {   // trunk + branching limbs + lumpy leaf masses; ~2.5k tris
  const g = new THREE.Group(), R = (k) => hash(seed * 13.1 + k);
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.16 * h / 10, 0.26 * h / 10, h * 0.45, 9), mats.bark); trunk.position.y = h * 0.225; trunk.castShadow = true; g.add(trunk);
  for (let i = 0; i < 5; i++) { const a = i / 5 * 6.28 + R(i), l = h * (0.3 + 0.12 * R(i + 9)), limb = new THREE.Mesh(new THREE.CylinderGeometry(0.05 * h / 10, 0.11 * h / 10, l, 6), mats.bark);
    limb.position.set(Math.cos(a) * l * 0.3, h * 0.42 + l * 0.35, Math.sin(a) * l * 0.3); limb.rotation.set(Math.sin(a) * 0.7, 0, -Math.cos(a) * 0.7); limb.castShadow = true; g.add(limb); }
  for (let i = 0; i < 9; i++) { const geo = new THREE.IcosahedronGeometry(1, 2), p = geo.attributes.position;
    for (let j = 0; j < p.count; j++) { const v = V(p.getX(j), p.getY(j), p.getZ(j)), d = 1 + 0.22 * Math.sin(v.x * 5 + seed + i) * Math.sin(v.y * 4.3 + i) * Math.sin(v.z * 5.7); p.setXYZ(j, v.x * d, v.y * d * 0.8, v.z * d); }
    geo.computeVertexNormals(); const m = new THREE.Mesh(geo, mats.leaf[i % mats.leaf.length]), a = R(i + 20) * 6.28, r = h * 0.18 * R(i + 30);
    m.scale.setScalar(h * (0.17 + 0.08 * R(i + 40))); m.position.set(Math.cos(a) * r, h * (0.68 + 0.18 * R(i + 50)), Math.sin(a) * r); m.castShadow = m.receiveShadow = true; g.add(m); }
  return g;
}
function makeBench(mats) {   // NYC park bench: cast-iron ends + wooden slats, 1.9 m
  const g = new THREE.Group(), slat = (y, z, rx) => { const s = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.035, 0.085), mats.wood); s.position.set(0, y, z); s.rotation.x = rx; s.castShadow = true; g.add(s); };
  for (let i = 0; i < 4; i++) slat(0.44, -0.2 + i * 0.1, 0); for (let i = 0; i < 3; i++) slat(0.6 + i * 0.11, -0.27 - i * 0.03, -0.25);
  for (const x of [-0.85, 0.85]) { const e = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.44, 0.5), mats.iron); e.position.set(x, 0.22, -0.05); e.castShadow = true; g.add(e);
    const b = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.42, 0.05), mats.iron); b.position.set(x, 0.65, -0.3); b.rotation.x = -0.25; g.add(b); }
  return g;
}
function makeLamp(mats) {   // Central Park lamppost: dark green fluted post, acorn globe, 4.2 m
  const g = new THREE.Group(), post = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.13, 3.6, 12), mats.green); post.position.y = 1.8; post.castShadow = true;
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.24, 0.6, 12), mats.green); base.position.y = 0.3;
  const glb = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 12), mats.globe); glb.scale.y = 1.35; glb.position.y = 3.95; const cap = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.25, 12), mats.green); cap.position.y = 4.35;
  g.add(post, base, glb, cap); return g;
}

const TLp = new THREE.TextureLoader();
function phMat(dir, rx, ry, extra = {}) {   // Poly Haven PBR set: <dir>/<dir>_{diff,nor_gl,rough}_2k.jpg
  const t = (k, srgb) => { const x = TLp.load(`assets/ph/${dir}/${dir}_${k}_2k.jpg`); x.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; x.wrapS = x.wrapT = THREE.RepeatWrapping; x.repeat.set(rx, ry); x.anisotropy = 16; return x; };
  return new THREE.MeshStandardMaterial({ map: t("diff", true), normalMap: t("nor_gl", false), roughnessMap: t("rough", false), roughness: 1, ...extra });
}
async function loadPH() {
  const one = async (n, file) => { const g = await tryLoad(file || `assets/ph/${n}/${n}_2k.gltf`); if (!g) return null; g.traverse((m) => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; } }); const b = new THREE.Box3().setFromObject(g); g.userData.h = b.max.y - b.min.y; return g; };
  const lod = async (n, k) => (await one(n, `assets/ph/lod/${n}_lod${k}.glb`));
  const near = (await Promise.all(["island_tree_01", "island_tree_02", "tree_small_02"].map((n) => lod(n, 1)))).filter(Boolean);
  const far = (await Promise.all(["island_tree_01", "island_tree_02", "tree_small_02"].map((n) => lod(n, 2)))).filter(Boolean);
  const [bench, lamp, hydrant, bin, shrub] = await Promise.all([one("painted_wooden_bench"), one("street_lamp_01"), one("fire_hydrant"), one("metal_trash_can"), lod("shrub_01", 2).then((x) => x || null)]);
  return { near, far, bench, lamp, hydrant, bin, shrub,
    mats: { asphalt: phMat("asphalt_04", 1, 1), pavers: phMat("concrete_pavement", 1, 1) } };
}

export async function buildPark(ctx) {
  const { scene } = ctx, root = new THREE.Group(); scene.add(root);
  const ph = ctx.ph || await loadPH();
  ph.trees = ph.near?.length ? ph.near : null;   // optional Poly Haven pieces: { trees: [Object3D...], bench, lamp, mats: { pavers, grass, stone, asphalt } }
  // ---------------- ground
  const asph = ph.mats?.asphalt || pbr("Asphalt031", { rough: 1 }); for (const k of ["map", "normalMap", "roughnessMap"]) if (asph[k]) asph[k].repeat.set(ROAD * 2 / 5, 2 * ZE / 5);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(ROAD * 2, ZE * 2), asph); road.rotation.x = -Math.PI / 2; road.receiveShadow = true; root.add(road);
  const side = new THREE.Mesh(new THREE.PlaneGeometry(90, 14), asph.clone()); side.material.map = asph.map?.clone(); if (side.material.map) { side.material.map.repeat.set(18, 2.8); side.material.map.needsUpdate = true; }
  side.rotation.x = -Math.PI / 2; side.position.set(-ROAD - 45, -0.002, 0); side.receiveShadow = true; root.add(side);   // side street to the west
  const mk = markings(); mk.repeat.set(1, 2 * ZE / 36); const paint = new THREE.Mesh(new THREE.PlaneGeometry(ROAD * 2, ZE * 2), new THREE.MeshStandardMaterial({ map: mk, transparent: true, roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false }));
  paint.rotation.x = -Math.PI / 2; paint.position.y = 0.01; paint.receiveShadow = true; root.add(paint);
  for (const zc of [-10, 10]) for (let i = -7; i <= 7; i++) { const s = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 3.4), new THREE.MeshStandardMaterial({ color: 0xe8e8e4, roughness: 0.75, polygonOffset: true, polygonOffsetFactor: -3 })); s.rotation.x = -Math.PI / 2; s.position.set(i * 1.2, 0.012, zc); s.receiveShadow = true; root.add(s); }
  const conc = pbr("Concrete049", { rough: 1 }); for (const k of ["map", "normalMap", "roughnessMap"]) conc[k].repeat.set(5 / 3, 2 * ZE / 3);
  const pav = ph.mats?.pavers || conc; if (ph.mats?.pavers) for (const k of ["map", "normalMap", "roughnessMap"]) pav[k].repeat.set((ESIDE - ROAD) / 2.5, 2 * ZE / 2.5);
  const curbM = new THREE.MeshStandardMaterial({ color: 0x9d9b95, roughness: 0.92 });
  { const w = WSIDE - ROAD, sw1 = new THREE.Mesh(new THREE.BoxGeometry(w, 0.15, ZE - 7), conc); sw1.position.set(-ROAD - w / 2, 0.075, -(ZE + 7) / 2); const sw2 = sw1.clone(); sw2.position.z = (ZE + 7) / 2; root.add(sw1, sw2); sw1.receiveShadow = sw2.receiveShadow = true;
    for (const zz of [-(ZE + 7) / 2, (ZE + 7) / 2]) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.17, ZE - 7), curbM); c.position.set(-ROAD - 0.11, 0.085, zz); root.add(c); } }
  { const w = ESIDE - ROAD, sw = new THREE.Mesh(new THREE.BoxGeometry(w, 0.15, ZE * 2), pav); sw.position.set(ROAD + w / 2, 0.075, 0); sw.receiveShadow = true; root.add(sw);
    const c = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.17, ZE * 2), curbM); c.position.set(ROAD + 0.11, 0.085, 0); c.receiveShadow = true; root.add(c); }
  // park wall (grey schist blocks with a dressed cap) + lawn
  const stone = ph.mats?.stone || (() => { const m = pbr("Concrete049", { rough: 1 }); m.color = new THREE.Color(0x8d8f8c); for (const k of ["map", "normalMap", "roughnessMap"]) m[k].repeat.set(1, 2 * ZE / 1.4); return m; })();
  const wall = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.78, ZE * 2), stone); wall.position.set(ESIDE + 0.27, 0.39, 0); wall.castShadow = wall.receiveShadow = true; root.add(wall);
  const capW = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.1, ZE * 2), new THREE.MeshStandardMaterial({ color: 0xa4a49e, roughness: 0.8 })); capW.position.set(ESIDE + 0.27, 0.83, 0); capW.castShadow = capW.receiveShadow = true; root.add(capW);
  const grassM = ph.mats?.grass || new THREE.MeshStandardMaterial({ color: 0x4f6f34, roughness: 1 });
  const lawn = new THREE.Mesh(new THREE.PlaneGeometry(400, ZE * 2), grassM); lawn.rotation.x = -Math.PI / 2; lawn.position.set(ESIDE + 0.55 + 200, 0.3, 0); lawn.receiveShadow = true; root.add(lawn);
  // ---------------- west towers (no tower over the side street)
  const brick = ["Facade018A", "Facade019A", "Facade020A", "Facade001", "Facade005"].map((id) => { const m = pbr(id, { metal: true, rough: 1, env: 0.9 }); m.color.setScalar(1.2); return m; });
  const glass = [0, 1, 2, 3].map((i) => curtain(i)), roofM = new THREE.MeshStandardMaterial({ color: 0x6d6f73, roughness: 0.9 });
  const shopMats = Array.from({ length: 6 }, (_, i) => { const m = new THREE.MeshStandardMaterial({ map: shopTex(i), roughness: 0.5, metalness: 0.1, emissive: 0xffffff, emissiveIntensity: 0.22 }); m.emissiveMap = m.map; return m; });
  let seed = 31; const R = () => hash(seed++);
  const tower = (z0, z1, h) => { const w = z1 - z0, depth = 30, isGlass = R() < 0.3, m = isGlass ? glass[Math.floor(R() * 4)] : brick[Math.floor(R() * brick.length)], tw = isGlass ? 24 : 14, th = isGlass ? 28 : 14;
    const b = new THREE.Mesh(boxUV(depth, h, w, tw, th), [m, m, roofM, roofM, m, m]); b.position.set(-(WSIDE + depth / 2), h / 2, (z0 + z1) / 2); b.castShadow = b.receiveShadow = true; root.add(b);
    const sp = new THREE.Mesh(new THREE.PlaneGeometry(w, 5), shopMats[Math.floor(R() * 6)].clone()); sp.material.map = sp.material.map.clone(); sp.material.map.repeat.set(w / 8, 1); sp.material.emissiveMap = sp.material.map; sp.material.map.needsUpdate = true;
    sp.material.polygonOffset = true; sp.material.polygonOffsetFactor = -2; sp.position.set(-(WSIDE - 0.02), 2.65, (z0 + z1) / 2); sp.rotation.y = Math.PI / 2; root.add(sp);
    const aw = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, w - 1), new THREE.MeshStandardMaterial({ color: [0x7a1d1d, 0x1d3d5a, 0x24482d, 0x5a4a1d][Math.floor(R() * 4)], roughness: 0.9 })); aw.position.set(-(WSIDE - 0.8), 5.1, (z0 + z1) / 2); aw.castShadow = true; root.add(aw); };
  { let z = -ZE; while (z < ZE) { const w = 20 + R() * 22, z1 = Math.min(ZE, z + w), h = 40 + Math.pow(R(), 1.5) * 150; if (z < 7 && z1 > -7) { if (z < -7) tower(z, -7, h); z = 7; continue; } tower(z, z1, h); z = z1; } }
  for (const s of [-1, 1]) for (let x = -WSIDE - 30; x > -100; x -= 26) { const h = 30 + 60 * hash(x * s), m = brick[Math.floor(hash(x + s) * brick.length)], b = new THREE.Mesh(boxUV(24, h, 24, 14, 14), m); b.position.set(x - 12, h / 2, s * (7 + 4 + 12)); b.castShadow = b.receiveShadow = true; root.add(b); }   // side-street flanks
  // ---------------- park trees, street trees, benches, lamps
  const mats = { bark: new THREE.MeshStandardMaterial({ color: 0x4a3f36, roughness: 1 }), leaf: [0, 1, 2].map((i) => new THREE.MeshStandardMaterial({ map: leafTex(), color: new THREE.Color().setHSL(0.24 + 0.03 * i, 0.4, 0.55), roughness: 0.95 })),
    wood: new THREE.MeshStandardMaterial({ color: 0x6b4a2e, roughness: 0.8 }), iron: new THREE.MeshStandardMaterial({ color: 0x1f2a22, metalness: 0.6, roughness: 0.5 }),
    green: new THREE.MeshStandardMaterial({ color: 0x1e2d23, metalness: 0.5, roughness: 0.45 }), globe: new THREE.MeshStandardMaterial({ color: 0xfff6e0, emissive: 0xffe7b8, emissiveIntensity: 0.4, roughness: 0.2 }) };
  const treeAt = (x, z, h, i, far) => { let t; const set = far && ph.far?.length ? ph.far : ph.trees; if (set?.length) { const src = set[i % set.length]; t = src.clone(true); t.scale.setScalar(h / (src.userData.h || 1)); } else t = makeTree(i, h, mats);
    t.position.set(x, x > ESIDE ? 0.3 : 0.15, z); t.rotation.y = hash(i * 3.3) * 6.28; root.add(t); return t; };
  let ti = 0; for (const z of [-37, -18, 22, 33]) treeAt(ROAD + 1.6, z, 11 + 2 * hash(z), ti++); for (let z = -ZE + 4; z < ZE; z += 15) { if (z > -40 && z < 40) continue; treeAt(ROAD + 1.6, z + hash(z) * 1.5, 10 + 3 * hash(z + 1), ti++); }   // street trees in the sidewalk pits (the crash block stays open to the sun)
  for (let i = 0; i < 90; i++) { const x = ESIDE + 4 + Math.pow(hash(i + 0.3), 0.7) * 90, z = -ZE + 2 * ZE * hash(i + 7.7); if (x < ESIDE + 30 && Math.abs(z - 5) < 35) continue; treeAt(x, z, 12 + 9 * hash(i + 2), ti++, true); }
  const benches = []; for (let z = -ZE + 6; z < ZE; z += 11) { if (z > 2 && z < 21) continue; const b = ph.bench ? (() => { const c = ph.bench.clone(true); c.scale.setScalar(1.25); return c; })() : makeBench(mats); b.position.set(ESIDE - 0.45, 0.15, z); b.rotation.y = -Math.PI / 2; root.add(b); benches.push(V(ESIDE - 0.45, 0.15, z)); }
  for (let z = -ZE + 9; z < ZE; z += 24) { const l = ph.lamp ? (() => { const c = ph.lamp.clone(true); c.scale.setScalar(4.3 / ph.lamp.userData.h); return c; })() : makeLamp(mats); l.position.set(ROAD + 0.75, 0.15, z); root.add(l); const l2 = makeLamp(mats); l2.position.set(-ROAD - 0.75, 0.15, z + 12); root.add(l2); }
  // street furniture: hydrants + bins on both sidewalks (clear of the crash lane)
  for (const [x, z, k] of [[ROAD + 0.6, -14, "hydrant"], [-ROAD - 0.6, 3, "hydrant"], [ROAD + 0.65, 27, "bin"], [-ROAD - 0.7, -22, "bin"], [ESIDE - 0.5, -6.5, "bin"], [-ROAD - 0.7, 18, "bin"]]) if (ph[k]) { const o = ph[k].clone(true); o.position.set(x, 0.15, z); o.rotation.y = hash(z) * 6.28; root.add(o); }
  if (ph.shrub) for (let z = -ZE + 3; z < ZE; z += 4.5) { const o = ph.shrub.clone(true); o.position.set(ESIDE + 1.3, 0.3, z); o.rotation.y = hash(z) * 6.28; o.scale.setScalar(1.2 + 0.5 * hash(z + 2)); root.add(o); }
  // ---------------- Manhattan skyline far south, softened by the haze
  const city = await tryLoad("assets/models/manhattan-full.glb");
  if (city) {   // Midtown seen from the park's south-east corner: south (+Z), 1.2 km on, tallest tower ~420 m, lifted out of the fog by haze only
    city.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(city), s = 420 / (b.max.y - b.min.y); city.scale.setScalar(s); city.updateMatrixWorld(true);
    const b2 = new THREE.Box3().setFromObject(city), c = b2.getCenter(V(0, 0, 0)), sz = b2.getSize(V(0, 0, 0));
    city.position.set(-c.x - 200, -b2.min.y - 1, -b2.min.z + 1200); city.rotation.y = 0;
    city.traverse((m) => { if (m.isMesh) { m.receiveShadow = m.castShadow = false; [].concat(m.material).forEach((q) => { q.envMapIntensity = 0.6; }); } }); root.add(city); city.userData.size = sz; }
  return { root, benches, anchors: { crash: V(0, 0, 0) } };
}
