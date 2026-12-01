// College campus (day) + college library (interior), for story videos (two-words). Poly Haven CC0 models/textures (assets/ph, assets/ph2).
// buildCampus(renderer, { hdri }) -> { scene, sun, hemi, set({ warm 0..1 golden-hour look }) }
//   Origin = centre of the plaza. The college front faces +Z at z = FACADE (entrance portico at x = 0); a tree-lined walk runs along x.
// buildLibrary(renderer) -> { scene, TABLE (top centre), set({ warm }) }   long reading table along x, shelves behind (-z), tall windows on +x.
import * as THREE from "three";
import { glb, phModel, phMat, V, hash, dropOnto, removeWhere } from "./util.js";

export const FACADE = -26, WALK_Z = -4;

function rep(mat, rx, ry) { for (const k of ["map", "normalMap", "roughnessMap"]) if (mat[k]) { mat[k] = mat[k].clone(); mat[k].repeat.set(rx, ry); mat[k].needsUpdate = true; } return mat; }
function phTexMat(dir, slug, r, o = {}) { const L = new THREE.TextureLoader(), T = (n, data) => { const t = L.load(`assets/${dir}/${slug}/${slug}_${n}_2k.jpg`); t.colorSpace = data ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(r[0], r[1]); t.anisotropy = 16; return t; };
  return new THREE.MeshStandardMaterial({ map: T("diff"), normalMap: T("nor_gl", 1), roughnessMap: T("rough", 1), color: o.color ?? 0xffffff, envMapIntensity: o.env ?? 1 }); }
async function sky(renderer, scene, file, bgI = 1, envI = 1) {
  const env = await new THREE.TextureLoader().loadAsync("assets/hdri2/" + file); env.mapping = THREE.EquirectangularReflectionMapping; env.colorSpace = THREE.SRGBColorSpace;
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromEquirectangular(env).texture; scene.background = env; scene.backgroundIntensity = bgI; scene.environmentIntensity = envI; pm.dispose(); }

// ---------- the college building: red brick, white bands and window frames, a white portico with columns and steps ----------
function college(L = 90, H = 13.5) {
  const g = new THREE.Group(), brick = phMat("red_brick", [L / 3, H / 3], { env: 0.5 }), white = new THREE.MeshStandardMaterial({ color: 0xf2efe8, roughness: 0.55 }), glassM = new THREE.MeshPhysicalMaterial({ color: 0x1d2633, roughness: 0.08, metalness: 0.2, envMapIntensity: 1.6 });
  const box = (w, h, d, m, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; g.add(b); return b; };
  box(L, H, 12, brick, 0, H / 2, -6);
  for (const y of [0.35, 4.4, 8.8, H - 0.3]) box(L + 0.2, y === 0.35 ? 0.7 : 0.35, 12.3, white, 0, y, -6);   // plinth + floor bands + cornice
  box(L + 1, 0.6, 13, white, 0, H + 0.1, -6);
  // windows: instanced frames + glass, 3 floors, skip the portico span
  const xs = []; for (let x = -L / 2 + 3; x <= L / 2 - 3; x += 3.4) if (Math.abs(x) > 8.5) xs.push(x);
  const fr = new THREE.InstancedMesh(new THREE.BoxGeometry(1.9, 2.6, 0.16), white, xs.length * 3), gl = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.62, 2.32), glassM, xs.length * 3), mx = new THREE.Matrix4(); let i = 0;
  for (const fy of [2.4, 6.6, 10.9]) for (const x of xs) { mx.makeTranslation(x, fy, 0.02); fr.setMatrixAt(i, mx); mx.makeTranslation(x, fy, 0.115); gl.setMatrixAt(i, mx); i++; }
  fr.castShadow = true; g.add(fr, gl);
  // portico: steps, 6 columns, entablature + pediment, big door
  for (let s = 0; s < 6; s++) box(16 - s * 0.4, 0.17, 4.2 - s * 0.35, white, 0, 0.085 + s * 0.17, 2.1 + (4.2 - s * 0.35) / 2 - 2.1 + 0.2);
  const colG = new THREE.CylinderGeometry(0.42, 0.48, 8.2, 28);
  for (let c = 0; c < 6; c++) { const m = new THREE.Mesh(colG, white); m.position.set(-6.5 + c * 2.6, 1.02 + 4.1, 3.3); m.castShadow = m.receiveShadow = true; g.add(m); box(1.2, 0.3, 1.2, white, -6.5 + c * 2.6, 1.17, 3.3); box(1.15, 0.3, 1.15, white, -6.5 + c * 2.6, 9.27, 3.3); }
  box(16.4, 1.2, 4.4, white, 0, 10, 1.6);
  const ped = new THREE.Shape([new THREE.Vector2(-8.4, 0), new THREE.Vector2(8.4, 0), new THREE.Vector2(0, 2.6)]), pg = new THREE.ExtrudeGeometry(ped, { depth: 4.2, bevelEnabled: false }); pg.translate(0, 10.6, -0.6);
  const pm = new THREE.Mesh(pg, white); pm.castShadow = true; g.add(pm);
  box(3.2, 4.6, 0.3, new THREE.MeshStandardMaterial({ color: 0x4a3524, roughness: 0.5 }), 0, 3.3, 0.05);
  for (const x of [-4.6, 4.6]) { box(1.9, 2.6, 0.16, white, x, 3.4, 0.02); const w = new THREE.Mesh(new THREE.PlaneGeometry(1.62, 2.32), glassM); w.position.set(x, 3.4, 0.115); g.add(w); }
  return g;
}

export async function buildCampus(renderer, { hdri = "kloofendal_43d_clear_puresky.jpg", dress = false } = {}) {   /* dress (opt-in): the lawn side of the walk gets tree groves and a far building, so no shot looks out over an empty plain */
  const scene = new THREE.Scene(); await sky(renderer, scene, hdri, 1.05, 1.2); scene.fog = new THREE.Fog(0xd5dde4, 70, 420);
  const sun = new THREE.DirectionalLight(0xfff0d8, 4.2); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02; sun.position.set(-30, 45, 30); sun.target.position.set(0, 0, -6);
  Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 160 }); scene.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight(0xdfe8f6, 0x8a8474, 1.6), fill = new THREE.DirectionalLight(0xffffff, 0.6); fill.position.set(0, 3, 20); scene.add(hemi, fill);
  // ground: paved plaza + walk, lawns either side
  const pave = phMat("patterned_paving", [30, 22], { env: 0.5 }), grass = phTexMat("ph", "leafy_grass", [40, 40], { env: 0.4 });
  const gr = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), grass); gr.rotation.x = -Math.PI / 2; gr.position.y = -0.01; gr.receiveShadow = true; scene.add(gr);
  const pl = new THREE.Mesh(new THREE.PlaneGeometry(60, 44), pave); pl.rotation.x = -Math.PI / 2; pl.position.set(0, 0, FACADE + 22); pl.receiveShadow = true; scene.add(pl);
  const walk = new THREE.Mesh(new THREE.PlaneGeometry(160, 5), rep(pave.clone(), 80, 2.5)); walk.rotation.x = -Math.PI / 2; walk.position.set(0, 0.002, WALK_Z); walk.receiveShadow = true; scene.add(walk);
  const kerbM = new THREE.MeshStandardMaterial({ color: 0xcfcac0, roughness: 0.8 }); for (const z of [-2.55, 2.55]) { const k = new THREE.Mesh(new THREE.BoxGeometry(160, 0.12, 0.18), kerbM); k.position.set(0, 0.06, WALK_Z + z); k.receiveShadow = true; scene.add(k); }
  const c = college(); c.position.z = FACADE; scene.add(c);
  const back = college(70, 11); back.position.set(-72, 0, -6); back.rotation.y = Math.PI / 2; scene.add(back);
  // trees along the walk (both sides), benches between them, lamps, planters
  const tryG = async (f) => { try { return (await glb(f)).scene; } catch (e) { return null; } };
  const trees = (await Promise.all(["island_tree_01", "island_tree_02", "tree_small_02"].map((n) => tryG(`assets/ph/lod/${n}_lod1.glb`)))).filter(Boolean);
  for (let k = 0; k < 18; k++) { const x = -60 + k * 7.2 + (hash(k) - 0.5) * 1.5; for (const side of [-1, 1]) { if (side < 0 && Math.abs(x) < 9) continue; const t = trees[(k + (side > 0)) % trees.length].clone(true); t.position.set(x, 0, WALK_Z + side * 5.2 + (hash(k * 3 + side) - 0.5)); t.rotation.y = hash(k * 7 + side) * 6.28; t.scale.setScalar(1.15 + hash(k + side) * 0.4); t.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); scene.add(t); } }
  if (dress && trees.length) { for (let k = 0; k < 46; k++) { const x = -70 + hash(k * 5 + 1) * 150, z = WALK_Z + 9 + hash(k * 11 + 2) * 30, t = trees[k % trees.length].clone(true); t.position.set(x, 0, z); t.rotation.y = hash(k * 13) * 6.28; t.scale.setScalar(1.3 + hash(k * 17) * 0.9); t.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); scene.add(t); }
    const far = college(70, 11); far.position.set(10, 0, WALK_Z + 46); far.rotation.y = Math.PI; scene.add(far); const end = college(70, 11); end.position.set(86, 0, 4); end.rotation.y = -Math.PI / 2; scene.add(end); }
  const bench = await tryG("assets/ph/painted_wooden_bench/painted_wooden_bench_2k.gltf"), lamp = await tryG("assets/ph/street_lamp_01/street_lamp_01_2k.gltf"), planter = await phModel("planter_box_01", "1k"), seat = await phModel("modular_street_seating", "1k");
  if (bench) for (let k = 0; k < 9; k++) { const x = -32 + k * 7.2 + 3.6; const b = bench.clone(true); b.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); b.position.set(x, 0, WALK_Z - 3.1); scene.add(b); }
  if (lamp) for (let k = 0; k < 10; k++) { const l = lamp.clone(true); l.position.set(-36 + k * 8, 0, WALK_Z + 3.0); l.traverse((o) => { if (o.isMesh) o.castShadow = true; }); scene.add(l); }
  for (const x of [-9.5, 9.5]) { const p = planter.clone(true); p.position.set(x, 0, FACADE + 6.5); p.scale.setScalar(1.6); scene.add(p); const s = seat.clone(true); s.position.set(x * 1.6, 0, FACADE + 11); scene.add(s); }
  const BENCH = { x: 3.6 + 7.2 * 4 - 32, z: WALK_Z - 3.1 };   // the bench nearest x = 0.4 on the far side of the walk (faces +z)
  function set({ warm = 0 } = {}) { sun.color.setRGB(1, 0.94 - 0.2 * warm, 0.85 - 0.4 * warm); sun.intensity = 4.2 + 0.6 * warm; sun.position.set(-30 - 40 * warm, 45 - 30 * warm, 30); hemi.intensity = 1.6 - 0.5 * warm; scene.backgroundIntensity = 1.05 - 0.15 * warm; }
  return { scene, sun, hemi, fill, set, BENCH };
}

// ---------- library: parquet, plaster, tall windows on +x with warm sun shafts, shelf rows with instanced books, long reading table ----------
export async function buildLibrary(renderer) {
  const scene = new THREE.Scene(); await sky(renderer, scene, "kloofendal_43d_clear_puresky.jpg", 1, 0.45);
  const W = 14, D = 11, H = 4.6, floor = new THREE.Mesh(new THREE.PlaneGeometry(W, D), phMat("herringbone_parquet", [5, 4], { env: 0.7 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const wallM = phMat("plastered_wall_04", [4, 1.5], { color: 0xf0e6d4, env: 0.4 });
  const wall = (w, x, z, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, H), wallM); m.position.set(x, H / 2, z); m.rotation.y = ry; m.receiveShadow = true; scene.add(m); return m; };
  wall(W, 0, -D / 2, 0); wall(D, -W / 2, 0, Math.PI / 2); wall(W, 0, D / 2, Math.PI);
  // +x wall = 4 tall windows (wall pieces between, frames, glass); the sky shows through
  const wm = new THREE.MeshStandardMaterial({ color: 0xf3efe6, roughness: 0.6 }), wx = W / 2;
  for (let k = 0; k <= 4; k++) { const z = -D / 2 + k * (D / 4); const p = new THREE.Mesh(new THREE.BoxGeometry(0.3, H, 0.9), wallM); p.position.set(wx, H / 2, Math.max(-D / 2 + 0.45, Math.min(D / 2 - 0.45, z))); p.castShadow = p.receiveShadow = true; scene.add(p); }
  for (const [y, h] of [[0.45, 0.9], [H - 0.35, 0.7]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.3, h, D), wallM); b.position.set(wx, y, 0); b.castShadow = b.receiveShadow = true; scene.add(b); }
  for (let k = 0; k < 4; k++) { const z = -D / 2 + (k + 0.5) * (D / 4); for (const y of [1.6, 2.8]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.06, D / 4 - 0.9), wm); m.position.set(wx - 0.05, y, z); scene.add(m); } const v = new THREE.Mesh(new THREE.BoxGeometry(0.08, H - 1.6, 0.06), wm); v.position.set(wx - 0.05, H / 2 + 0.1, z); scene.add(v); }
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(W, D), new THREE.MeshStandardMaterial({ color: 0xeee8dd, roughness: 0.9 })); ceil.rotation.x = Math.PI / 2; ceil.position.y = H; scene.add(ceil);
  // shelves: two rows of the worn bookshelf, every shelf filled with instanced books (seeded sizes + cloth colours)
  const shelf = await phModel("wooden_bookshelf_worn"), units = [];
  for (const z of [-D / 2 + 0.35, -1.6]) for (let k = 0; k < 7; k++) { const x = -W / 2 + 1.2 + k * 1.4; if (z > -2 && x > 2) continue; const s = shelf.clone(true); s.position.set(x, 0, z); scene.add(s); units.push([x, z]); }
  const COLS = [0x7a2e2a, 0x2f4a6b, 0x3d5a3a, 0x8a6a3a, 0x5a3a5e, 0x1f2a2e, 0xa8835a, 0x6b2b22, 0x2c3b4f, 0xc2b28f], bookG = new THREE.BoxGeometry(1, 1, 1);
  const books = new THREE.InstancedMesh(bookG, new THREE.MeshStandardMaterial({ roughness: 0.75 }), units.length * 5 * 34), mx = new THREE.Matrix4(), col = new THREE.Color(); let n = 0, sd = 1;
  for (const [ux, uz] of units) for (const y of [0.1, 0.52, 0.95, 1.38, 1.8]) { let x = ux - 0.62; while (x < ux + 0.6 && n < books.count) { const r = hash(sd++), w = 0.025 + r * 0.03, h = 0.24 + hash(sd++) * 0.13, d = 0.17 + hash(sd++) * 0.06, lean = hash(sd++) > 0.93 ? 0.25 : 0;
      if (hash(sd++) > 0.95) { x += 0.08; continue; }
      mx.compose(V(x + w / 2, y + h / 2 + 0.02, uz + 0.02), new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), -lean), V(w, h, d)); books.setMatrixAt(n, mx); books.setColorAt(n, col.setHex(COLS[Math.floor(hash(sd++) * COLS.length)]).multiplyScalar(0.7 + hash(sd++) * 0.4)); n++; x += w + 0.002; } }
  books.count = n; books.castShadow = books.receiveShadow = true; scene.add(books);
  // reading table + chairs, lamps, books on the table
  const TABLE = V(0.5, 0.88, 1.6), table = removeWhere(await phModel("dining_table"), (o) => /cloth/i.test(o.name)); table.position.set(TABLE.x, 0, TABLE.z); scene.add(table); table.updateMatrixWorld(true); TABLE.y = new THREE.Box3().setFromObject(table).max.y;
  const chair = await phModel("dining_chair_02", "1k"), chairs = []; for (const [x, s] of [[-0.35, 1], [0.35, 1], [1.2, 1], [-0.35, -1], [0.6, -1]]) { const c = chair.clone(true); c.position.set(TABLE.x + x, 0, TABLE.z + s * 0.75); c.rotation.y = s > 0 ? Math.PI : 0; scene.add(c); chairs.push(c); }
  const hl = await phModel("hanging_industrial_lamp", "1k"); for (const x of [-0.6, 1.6]) { const l = hl.clone(true); l.position.set(TABLE.x + x, H, TABLE.z); scene.add(l); const p = new THREE.PointLight(0xffc98a, 2.2, 4, 1.6); p.position.set(TABLE.x + x, H - 1.45, TABLE.z); scene.add(p); }
  const pad = await phModel("binder_notebook", "1k"), enc = await phModel("book_encyclopedia_set_01", "1k"), np = await phModel("office_notepads", "1k");
  const pd = pad.clone(true); pd.position.set(TABLE.x - 0.35, TABLE.y, TABLE.z + 0.18); pd.rotation.y = 0.1; scene.add(pd); const e = enc.clone(true); e.position.set(TABLE.x + 0.9, TABLE.y, TABLE.z - 0.25); e.rotation.y = 1.4; e.scale.setScalar(0.8); scene.add(e);
  const ns = np.clone(true); ns.position.set(TABLE.x + 0.3, TABLE.y, TABLE.z + 0.1); ns.scale.setScalar(0.45); scene.add(ns);
  for (const p of [pd, e, ns]) dropOnto(p, table, TABLE.y + 0.4);   /* rest on the bare wooden top */
  const plant = await phModel("potted_plant_01"); plant.position.set(W / 2 - 0.8, 0, D / 2 - 0.8); scene.add(plant);
  // light: low sun through the windows (+x side), warm; soft fill; dusty sun shafts (additive planes)
  const sun = new THREE.DirectionalLight(0xffd9a8, 5); sun.position.set(wx + 9, 6.5, 2); sun.target.position.set(0, 0, 0.5); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02;
  Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 40 }); scene.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight(0xf2e6d6, 0x5a4a3a, 0.8); scene.add(hemi);
  const shaftM = new THREE.MeshBasicMaterial({ color: 0xffe2b0, transparent: true, opacity: 0.07, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false }), shafts = new THREE.Group(); scene.add(shafts);
  for (let k = 0; k < 4; k++) { const z = -D / 2 + (k + 0.5) * (D / 4), m = new THREE.Mesh(new THREE.PlaneGeometry(9.5, 1.9), shaftM); m.position.set(wx - 4.5, 2.2, z); m.rotation.set(0, 0, 0.36); shafts.add(m); const m2 = m.clone(); m2.rotation.x = Math.PI / 2; shafts.add(m2); }
  function set({ warm = 1 } = {}) { shaftM.opacity = 0.07 * warm; sun.intensity = 3 + 2 * warm; }
  return { scene, TABLE, chairs, sun, hemi, set };   // chairs[3], chairs[4] = the near (-z) side: callers slide them under seated people
}
