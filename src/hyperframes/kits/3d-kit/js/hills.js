// The Tropical Nik garden (banner src/assets/branding/tropical-nik/hills, also the cat-righting world) as a kit world, in metres:
// TROPICAL NIK sign on a hill under a mountain range, a terrace garden (picnic table, chair, herb pot, farmer, trestle table, sapling,
// guard's van), pines, flowers, a post-and-rail fence and a meadow of instanced blades. Built into a Group so a video can scale it.
// buildHills(group, { look, K, clear }) -> { height(x, z), spot(x, z), P }
//   look  day | golden | fog   (palette; the banner's dusk glow / mist are not ported)
//   K     prop scale (banner 2.1 = toy look; 1 = life size)
//   clear [x, z, r]: no meadow blades inside this circle (a video draws its own detailed ground there)
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OBJLoader } from "three/addons/loaders/OBJLoader.js";
import { FontLoader } from "three/addons/loaders/FontLoader.js";
import { TextGeometry } from "three/addons/geometries/TextGeometry.js";

export const LOOKS = {
  day:    { fog: 0xcfe0ea, fogNear: 70, fogFar: 520, sun: [0xfff3dc, 3.0], sunPos: [-40, 70, 45], hemi: [0xcfe6ff, 0x5a6e3a, 1.1], grass: [0x6c9b3c, 0x48782b] },
  golden: { fog: 0xf0c8a0, fogNear: 50, fogFar: 420, sun: [0xffc58a, 3.2], sunPos: [-70, 25, 20], hemi: [0xffd9b0, 0x4d4a2a, 0.9], grass: [0x7f9a3a, 0x566f27] },
  fog:    { fog: 0xc8ced2, fogNear: 30, fogFar: 260, sun: [0xfff4e6, 1.25], sunPos: [-30, 60, 35], hemi: [0xe2e8ec, 0x4b5240, 1.7], grass: [0x6d8a47, 0x46603a] },
};
const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
function vnoise(x, y) {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, h = (i, j) => hash(i * 57.13 + j * 113.7);
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v;
}
const fbm = (x, z) => vnoise(x, z) * 0.5 + vnoise(x * 2.1, z * 2.1) * 0.27 + vnoise(x * 4.3, z * 4.3) * 0.15 + vnoise(x * 8.7, z * 8.7) * 0.08;
const bump = (x, z, cx, cz, rx, rz, h) => h * Math.exp(-(((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2));
const sstep = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const SIGN_Z = -30, TERRACE = 4.6;
const signArc = (x) => bump(x, SIGN_Z, 0, -120, 42, 34, 50) + bump(x, SIGN_Z, 0, SIGN_Z - 6, 40, 13, 10);
export function height(x, z) {
  let h = bump(x, z, 0, -120, 42, 34, 50) + bump(x, z, -70, -105, 34, 30, 36) + bump(x, z, 72, -110, 36, 30, 38) + bump(x, z, -125, -90, 40, 30, 24) + bump(x, z, 130, -95, 40, 30, 26);
  h += bump(x, z, 0, SIGN_Z - 6, 40, 13, 10);
  const rough = Math.max(0, h - 6) / 40;
  h += (fbm(x * 0.05, z * 0.05) - 0.5) * (1.2 + rough * 22);
  const up = sstep(-4, -11, z);
  h = Math.max(h, TERRACE * up + (fbm(x * 0.12, z * 0.12) - 0.5) * 0.4 * up);
  if (z > -4) h = (fbm(x * 0.08, z * 0.08) - 0.5) * 0.3;
  return h;
}

export async function buildHills(root, { look = "day", K = 1, clear = null, base = "assets/" } = {}) {
  const P = LOOKS[look], add = (o) => (root.add(o), o);
  const gltf = new GLTFLoader(), glb = (f) => gltf.loadAsync(`${base}hills/${f}`);
  // terrain: vertex-coloured grass -> forest -> rock -> snow
  {
    const geo = new THREE.PlaneGeometry(420, 260, 420, 260); geo.rotateX(-Math.PI / 2); geo.translate(0, 0, -100);
    const pos = geo.attributes.position, col = [], tmp = new THREE.Color();
    const cGrass = new THREE.Color(P.grass[0]), cForest = new THREE.Color(P.grass[1]), cRock = new THREE.Color(0x8a8378), cRock2 = new THREE.Color(0x6f675e), cSnow = new THREE.Color(0xf4f6f8);
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i), y = height(x, z); pos.setY(i, y);
      const slope = Math.hypot(height(x + 0.8, z) - y, height(x, z + 0.8) - y) / 0.8, n = fbm(x * 0.15, z * 0.15);
      tmp.copy(cGrass).lerp(cForest, Math.min(1, Math.max(0, (y - 2) / 12)) * 0.8 + n * 0.25);
      tmp.lerp(n > 0.5 ? cRock : cRock2, Math.min(1, Math.max(0, (y - 22) / 10 + (slope - 1.1) * 0.8)));
      tmp.lerp(cSnow, Math.min(1, Math.max(0, (y - 42 + n * 8) / 5)));
      col.push(tmp.r, tmp.g, tmp.b);
    }
    geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
    const m = add(new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95 }))); m.receiveShadow = m.castShadow = true;
  }
  // the sign: matte painted sheet-metal letters on scaffold legs
  {
    const font = await new FontLoader().loadAsync(`${base}fonts/helvetiker_bold.typeface.json`), c = document.createElement("canvas"); c.width = c.height = 512;
    const g2 = c.getContext("2d"), img = g2.createImageData(512, 512), d = img.data;
    for (let y = 0; y < 512; y++) for (let x = 0; x < 512; x++) { const v = 255 - (fbm(x * 0.02, y * 0.02) * 10 + vnoise(x * 0.35, y * 0.012) * Math.min(1, y / 512 + 0.2) * 9 + hash(x * 7.1 + y * 13.3) * 4), k = (y * 512 + x) * 4; d[k] = v; d[k + 1] = v * 0.992; d[k + 2] = v * 0.975; d[k + 3] = 255; }
    g2.putImageData(img, 0, 0); const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(0.28, 0.28);
    const white = new THREE.MeshStandardMaterial({ color: 0xf7f5f0, map: tex, roughness: 0.93, emissive: 0xffffff, emissiveIntensity: 0.06 }), post = new THREE.MeshStandardMaterial({ color: 0x8c8c88, roughness: 0.6, metalness: 0.35 });
    const LH = 3.4, letters = []; let x = 0;
    for (const ch of "TROPICAL NIK") { if (ch === " ") { x += 2.1; continue; }
      const geo = new TextGeometry(ch, { font, size: LH, depth: 0.14, curveSegments: 6, bevelEnabled: false }); geo.computeBoundingBox(); const w = geo.boundingBox.max.x - geo.boundingBox.min.x;
      geo.translate(-geo.boundingBox.min.x - w / 2, 0, 0); geo.scale(0.82, 1, 1); letters.push({ geo, w: w * 0.82, x: x + w * 0.41 }); x += w * 0.82 + 0.45; }
    const total = x - 0.45;
    letters.forEach((L, li) => { const lx = L.x - total / 2, ground = signArc(lx) - 0.3, m = add(new THREE.Mesh(L.geo, white)); m.castShadow = m.receiveShadow = true;
      m.position.set(lx, ground + 0.9 + (hash(li * 3.7) - 0.5) * 0.35, SIGN_Z + (hash(li * 5.1) - 0.5) * 0.5); m.rotation.set(-0.1 + (hash(li * 2.3) - 0.5) * 0.06, (hash(li * 4.9) - 0.5) * 0.12, (hash(li * 8.3) - 0.5) * 0.045);
      for (const px of [-L.w * 0.28, L.w * 0.28]) { const h = ground + 0.9 + LH * 0.75 - height(lx + px, SIGN_Z - 0.5) + 0.3, leg = add(new THREE.Mesh(new THREE.BoxGeometry(0.09, h, 0.09), post));
        leg.position.set(lx + px, height(lx + px, SIGN_Z - 0.5) + h / 2 - 0.3, SIGN_Z - 0.45); leg.castShadow = true;
        const br = add(new THREE.Mesh(new THREE.BoxGeometry(0.06, h * 0.8, 0.06), post)); br.position.set(lx + px, height(lx + px, SIGN_Z - 1.4) + h * 0.35, SIGN_Z - 1.1); br.rotation.x = 0.55; br.castShadow = true; } });
  }
  function plant(obj, x, z, h, ry = 0, sink = 0) {   // h metres tall, rotated, standing on the terrain at (x, z)
    obj.rotation.y = ry; const s = new THREE.Box3().setFromObject(obj).getSize(new THREE.Vector3()); obj.scale.multiplyScalar(h / s.y); obj.updateMatrixWorld(true);
    const b = new THREE.Box3().setFromObject(obj); obj.position.x += x - (b.min.x + b.max.x) / 2; obj.position.z += z - (b.min.z + b.max.z) / 2; obj.position.y += height(x, z) - b.min.y - sink;
    obj.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); return add(obj);
  }
  async function objTree(file, leafColor) {
    const obj = await new OBJLoader().loadAsync(`${base}hills/${file}`), bark = new THREE.MeshStandardMaterial({ color: 0x5a3f28, roughness: 0.95 }), leaf = new THREE.MeshStandardMaterial({ color: leafColor, roughness: 0.85, flatShading: true });
    obj.traverse((o) => { if (!o.isMesh) return; const names = Array.isArray(o.material) ? o.material.map((m) => m.name) : [o.material?.name], mats = names.map((nm, i) => (nm === "Green" || (!nm && i === 1) ? leaf : bark)); o.material = mats.length > 1 ? mats : mats[0]; });
    return obj;
  }
  function scatter(proto, n, seed, area, hRange, avoid) {
    proto.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(proto), s = box.getSize(new THREE.Vector3()), parts = [], d = new THREE.Object3D(), mats = [];
    proto.traverse((o) => { if (o.isMesh) { const g = o.geometry.clone(); g.applyMatrix4(o.matrixWorld); g.translate(0, -box.min.y, 0); parts.push({ g, m: o.material }); } });
    for (let i = 0; i < n * 3 && mats.length < n; i++) {
      const x = area[0] + hash(seed + i * 3.1) * (area[1] - area[0]), z = area[2] + hash(seed + i * 7.7 + 1) * (area[3] - area[2]), y = height(x, z);
      if (y > 20 || avoid(x, z)) continue;
      d.position.set(x, y - 0.2, z); d.rotation.set(0, hash(seed + i) * 6.28, 0); d.scale.setScalar((hRange[0] + hash(seed + i * 1.3 + 2) * (hRange[1] - hRange[0])) / s.y); d.updateMatrix(); mats.push(d.matrix.clone());
    }
    for (const p of parts) { const im = add(new THREE.InstancedMesh(p.g, p.m, mats.length)); mats.forEach((m, i) => im.setMatrixAt(i, m)); im.castShadow = im.receiveShadow = true; }
  }
  const nearSign = (x, z) => Math.abs(z - SIGN_Z) < 9 && Math.abs(x) < 26;
  const pine = await objTree("PineTree_1.obj", 0x2f5a2a), tree = await objTree("PineTree_1.obj", 0x2a5228);
  scatter(pine, 260, 11, [-150, 150, -110, -40], [7, 12], nearSign);
  scatter(tree, 140, 23, [-120, 120, -60, -12], [7, 11], (x, z) => nearSign(x, z) || z > -22);
  // the garden on the terrace: left = picnic + farmer, right = trestle table + sapling + van
  const Z = -15;
  const table = plant((await glb("heavy-timber-picnic-table-1ac060.glb")).scene, -14.2, Z, 0.8 * K, 0.35);
  const pot = plant((await glb("table-herb-pot-3c0cf4.glb")).scene, -14.2, Z, 0.4 * K, 0); pot.position.y += 0.75 * K;
  plant((await glb("dining-chair-530532.glb")).scene, -14.2 + 3 * K / 2.1, Z + 0.8 * K / 2.1, 0.95 * K, -1.2);
  const farmerG = await glb("farmer-base.glb");
  if (farmerG.animations.length) { const mx = new THREE.AnimationMixer(farmerG.scene); mx.clipAction(farmerG.animations[0]).play(); mx.update(0.6); }
  const farmer = plant(farmerG.scene, -17, Z + 1.4, 1.8 * K, 0.7);
  plant((await glb("timber-trestle-table-024d88.glb")).scene, 16, Z + 0.6, 0.85 * K, -0.35);
  plant((await glb("palm-sapling-ef7ae4.glb")).scene, 12.6, Z + 2.2, 2.0 * K, 0.3);
  plant((await glb("guard-s-van-6231d0.glb")).scene, 20, Z - 3.5, 3.6 * 1.6, -0.55);
  plant((await glb("tall-pine-tree-ab4108.glb")).scene, -25, Z - 4, 14, 0.2);
  plant((await glb("tall-pine-tree-ab4108.glb")).scene, 27.5, Z - 6, 15, 1.2);
  plant(tree.clone(), -22, Z - 2.5, 10, 0.4);
  plant((await glb("tall-pine-tree-ab4108.glb")).scene, -29, Z + 2, 12, 0.8);
  plant(tree.clone(), 25, Z + 1.5, 10, 2.1);
  plant(pine.clone(), 31, Z + 3, 11, 0.9);
  const inClear = (x, z, pad = 0) => clear && Math.hypot(x - clear[0], z - clear[1]) < clear[2] + pad;
  for (const [cx, cz, rx, rz, n, seed] of [[-17, Z + 2.5, 7, 2.2, 320, 3], [17, Z + 2.5, 7, 2.2, 320, 9], [0, Z + 4, 9, 1.5, 200, 17]]) {   // flower dots
    const bloom = add(new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.06, 1), new THREE.MeshStandardMaterial({ roughness: 0.6 }), n)), dd = new THREE.Object3D(), c = new THREE.Color(), cols = [0xe63946, 0xf4d35e, 0xffffff, 0xf28482, 0x9b5de5];
    for (let i = 0; i < n; i++) { const a = hash(seed + i) * 6.28, r = Math.sqrt(hash(seed + i * 2.3)), x = cx + Math.cos(a) * rx * r, z = cz + Math.sin(a) * rz * r;
      dd.position.set(x, inClear(x, z, 0.1) ? -999 : height(x, z) + 0.2 + hash(i) * 0.15, z); dd.scale.setScalar(0.7 + hash(i * 3) * 0.6); dd.updateMatrix(); bloom.setMatrixAt(i, dd.matrix); bloom.setColorAt(i, c.set(cols[i % cols.length])); }
    bloom.castShadow = true;
  }
  // weathered post-and-rail fence along the lawn
  {
    const c = document.createElement("canvas"); c.width = c.height = 256; const g2 = c.getContext("2d"), img = g2.createImageData(256, 256), dd = img.data;
    for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) { const grain = vnoise(x * 0.6, y * 0.035) * 0.6 + vnoise(x * 1.7, y * 0.08) * 0.25 + fbm(x * 0.03, y * 0.03) * 0.3, crack = vnoise(x * 0.9 + 40, y * 0.02) > 0.86 ? 0.55 : 1, v = (70 + grain * 95) * crack, k = (y * 256 + x) * 4; dd[k] = v * 1.02; dd[k + 1] = v * 0.93; dd[k + 2] = v * 0.82; dd[k + 3] = 255; }
    g2.putImageData(img, 0, 0); const wt = new THREE.CanvasTexture(c); wt.colorSpace = THREE.SRGBColorSpace; wt.wrapS = wt.wrapT = THREE.RepeatWrapping;
    const wood = new THREE.MeshStandardMaterial({ map: wt, bumpMap: wt, bumpScale: 0.6, roughness: 1, color: 0xb9ab9a });
    for (const side of [-1, 1]) { let prev = null;
      for (let k = 0; k < 13; k++) {
        const x = side * (4 + k * 2.6 + (hash(k * 3.1 + side) - 0.5) * 0.25), z = 3 + (hash(k * 5.3 + side) - 0.5) * 0.3, h = 1.25 + (hash(k * 7.7 + side) - 0.5) * 0.18, y0 = height(x, z);
        const p = add(new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.095, h + 0.3, 9), wood)); p.position.set(x, y0 + h / 2 - 0.15, z); p.rotation.set((hash(k * 2.9 + side) - 0.5) * 0.12, hash(k) * 3, (hash(k * 4.1 + side) - 0.5) * 0.12); p.castShadow = p.receiveShadow = true;
        if (prev) for (const [rh, sag] of [[0.42, 0.03], [0.82, 0.05], [1.12, 0.02]]) {
          const a = new THREE.Vector3(prev.x, prev.y + rh, prev.z + 0.09), b = new THREE.Vector3(x, y0 + rh, z + 0.09), r = add(new THREE.Mesh(new THREE.BoxGeometry(a.distanceTo(b) + 0.25, 0.11, 0.045), wood));
          r.position.copy(a).add(b).multiplyScalar(0.5); r.position.y -= sag; r.lookAt(b.x, b.y - sag, b.z); r.rotateY(Math.PI / 2); r.castShadow = r.receiveShadow = true; }
        prev = { x, z, y: y0 };
      } }
  }
  // meadow: curved 3-segment blades, dark root, pale tip, combed by one wind with gusty patches; tall seed stems
  {
    const N = 640000, P3 = [], C3 = [], I3 = [], SEG = 3;
    for (let k = 0; k <= SEG; k++) { const v = k / SEG, w = (1 - v) ** 0.8 * 0.5, bend = v * v * 0.35;
      if (k < SEG) { P3.push(-w, v, bend, w, v, bend); const cc = 0.3 + v * 0.7; C3.push(cc * 0.9, cc, cc * 0.8, cc * 0.9, cc, cc * 0.8); } else { P3.push(0, 1, bend); C3.push(1.05, 1.08, 0.82); } }
    for (let k = 0; k < SEG - 1; k++) { const a = k * 2; I3.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    I3.push((SEG - 1) * 2, (SEG - 1) * 2 + 1, SEG * 2);
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(P3, 3)); geo.setAttribute("color", new THREE.Float32BufferAttribute(C3, 3));
    geo.setAttribute("normal", new THREE.Float32BufferAttribute(Array.from({ length: P3.length / 3 }, () => [0, 0.93, 0.36]).flat(), 3)); geo.setIndex(I3);
    const im = add(new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.8 }), N)), d = new THREE.Object3D(), c = new THREE.Color();
    const base0 = new THREE.Color(P.grass[0]), dark = new THREE.Color(P.grass[1]), dry = new THREE.Color(0x77744c), lush = new THREE.Color(0x587a44);
    let n = 0;
    for (let i = 0; n < N && i < N * 2; i++) {
      const x = (hash(i * 1.37 + 0.1) - 0.5) * 100, z = 25 - hash(i * 2.71 + 0.3) * 68, y = height(x, z);
      if (y > 16 || inClear(x, z, 0.3)) continue;
      const patch = fbm(x * 0.09, z * 0.09), gust = fbm(x * 0.05 + 9, z * 0.05 + 4), seed = hash(i * 6.1) > 0.965, tall = seed ? 0.75 + hash(i * 3.3) * 0.5 : 0.16 + hash(i * 3.3) * 0.3 + patch * 0.42;
      d.position.set(x, y - 0.03, z); d.rotation.set(0.25 + gust * 0.55 + (hash(i * 5.1) - 0.5) * 0.35, 0.9 + (gust - 0.5) * 1.6 + (hash(i * 7.3) - 0.5) * 1.3, (hash(i * 9.7) - 0.5) * 0.3, "YXZ");
      d.scale.set(seed ? 0.018 : 0.026 + hash(i * 4.4) * 0.03, tall, tall); d.updateMatrix(); im.setMatrixAt(n, d.matrix);
      c.copy(dark).lerp(base0, patch * 1.1).lerp(lush, Math.max(0, gust - 0.5) * 0.7); if (seed) c.lerp(dry, 0.75); else if (hash(i * 6.6) > 0.9) c.lerp(dry, 0.45);
      im.setColorAt(n, c.multiplyScalar(0.78 + hash(i * 8.8) * 0.4)); n++;
    }
    im.count = n; im.receiveShadow = true; im.frustumCulled = false;
  }
  return { height, spot: (x, z) => new THREE.Vector3(x, height(x, z), z), P, table, farmer };
}
