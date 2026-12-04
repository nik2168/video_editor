// Generic helpers for 3D modes: model surgery (pieces, pivots, lie flat), text slabs, pinned labels, glow.
// Extracted unchanged from the m1-air-still-good modes (2026-12). Import what a mode needs:
//   import { slab, textTex, pins, world, beat, asset } from "./kit/lib3d.js";
import { THREE, V, sm } from "./studio.js";

export const UP = V(0, 1, 0);

// Split every mesh of a model that holds two copies side by side (exploded + assembled) at the widest
// gap along `axis`, keep the compact copy. Returns the kept meshes by name.
export function keepAssembled(root, axis = "x") {
  root.updateMatrixWorld(true);
  const meshes = []; root.traverse((o) => o.isMesh && meshes.push(o));
  const per = meshes.map((m) => {
    const g = m.geometry, p = g.attributes.position, idx = g.index ? g.index.array : [...Array(p.count).keys()], v = V(), c = [];
    for (let i = 0; i < idx.length; i += 3) { let s = 0; for (let j = 0; j < 3; j++) { v.fromBufferAttribute(p, idx[i + j]).applyMatrix4(m.matrixWorld); s += v[axis]; } c.push(s / 3); }
    return { m, idx, c };
  });
  const all = per.flatMap((x) => x.c).sort((a, b) => a - b);
  let gap = 0, thr = 0; for (let i = 1; i < all.length; i++) if (all[i] - all[i - 1] > gap) { gap = all[i] - all[i - 1]; thr = (all[i] + all[i - 1]) / 2; }
  const side = (lo) => { const b = new THREE.Box3(); for (const { m, idx, c } of per) { const p = m.geometry.attributes.position, v = V();
    c.forEach((x, t) => { if ((x < thr) === lo) for (let j = 0; j < 3; j++) b.expandByPoint(v.fromBufferAttribute(p, idx[t * 3 + j]).applyMatrix4(m.matrixWorld)); }); }
    const s = b.getSize(V()); return s.x * s.y * s.z; };
  const lo = side(true) < side(false);
  for (const { m, idx, c } of per) { const keep = []; c.forEach((x, t) => { if ((x < thr) === lo) keep.push(idx[t * 3], idx[t * 3 + 1], idx[t * 3 + 2]); });
    m.geometry = compact(m.geometry, keep); }
  return Object.fromEntries(meshes.map((m) => [m.name, m]));
}

// A geometry holding only the vertices that `keep` (triangle indices) uses, so boxes and pivots ignore the rest.
export function compact(g, keep) {
  const map = new Map(), order = []; for (const i of keep) if (!map.has(i)) { map.set(i, order.length); order.push(i); }
  const out = new THREE.BufferGeometry();
  for (const [name, a] of Object.entries(g.attributes)) {
    const arr = new Float32Array(order.length * a.itemSize);
    order.forEach((src, dst) => { for (let c = 0; c < a.itemSize; c++) arr[dst * a.itemSize + c] = a.getComponent(src, c); });
    out.setAttribute(name, new THREE.BufferAttribute(arr, a.itemSize));
  }
  out.setIndex(keep.map((i) => map.get(i))); out.computeBoundingBox(); out.computeBoundingSphere(); return out;
}

// Centre of the largest welded piece of a geometry (the hub of an impeller; pins and clips are small pieces).
export function hub(g) {
  const pos = g.attributes.position, idx = g.index.array, key = new Map(), id = new Int32Array(pos.count), v = V();
  for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i); const k = `${Math.round(v.x * 1e4)},${Math.round(v.y * 1e4)},${Math.round(v.z * 1e4)}`; if (!key.has(k)) key.set(k, key.size); id[i] = key.get(k); }
  const par = Int32Array.from({ length: key.size }, (_, i) => i), find = (a) => { while (par[a] !== a) a = par[a] = par[par[a]]; return a; };
  for (let i = 0; i < idx.length; i += 3) { const a = find(id[idx[i]]); par[find(id[idx[i + 1]])] = a; par[find(id[idx[i + 2]])] = a; }
  const boxes = new Map(), count = new Map();
  for (let i = 0; i < pos.count; i++) { const r = find(id[i]); if (!boxes.has(r)) { boxes.set(r, new THREE.Box3()); count.set(r, 0); } boxes.get(r).expandByPoint(v.fromBufferAttribute(pos, i)); count.set(r, count.get(r) + 1); }
  const big = [...count.entries()].sort((a, b) => b[1] - a[1])[0][0];
  return boxes.get(big).getCenter(V());
}

// Split a mesh into its welded pieces (largest first), each a new Mesh sharing the material, same transform.
export function pieces(mesh) {
  const g = mesh.geometry, pos = g.attributes.position, idx = g.index.array, key = new Map(), id = new Int32Array(pos.count), v = V();
  for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i); const k = `${Math.round(v.x * 1e4)},${Math.round(v.y * 1e4)},${Math.round(v.z * 1e4)}`; if (!key.has(k)) key.set(k, key.size); id[i] = key.get(k); }
  const par = Int32Array.from({ length: key.size }, (_, i) => i), find = (a) => { while (par[a] !== a) a = par[a] = par[par[a]]; return a; };
  for (let i = 0; i < idx.length; i += 3) { const a = find(id[idx[i]]); par[find(id[idx[i + 1]])] = a; par[find(id[idx[i + 2]])] = a; }
  const tris = new Map();
  for (let i = 0; i < idx.length; i += 3) { const r = find(id[idx[i]]); if (!tris.has(r)) tris.set(r, []); tris.get(r).push(idx[i], idx[i + 1], idx[i + 2]); }
  return [...tris.values()].sort((a, b) => b.length - a.length).map((keep) => {
    const m = new THREE.Mesh(compact(g, keep), mesh.material); m.position.copy(mesh.position); m.quaternion.copy(mesh.quaternion); m.scale.copy(mesh.scale);
    m.castShadow = m.receiveShadow = true; return m; });
}

// Group welded pieces whose boxes touch (a chip and the lettering glued onto it), largest group first.
// Returns Groups whose children are in the source mesh's local space.
export function clusters(mesh, pad = 0.002) {
  const ps = pieces(mesh), boxes = ps.map((p) => p.geometry.boundingBox.clone().expandByScalar(pad)), par = ps.map((_, i) => i);
  const find = (a) => { while (par[a] !== a) a = par[a] = par[par[a]]; return a; };
  for (let i = 0; i < ps.length; i++) for (let j = i + 1; j < ps.length; j++) if (boxes[i].intersectsBox(boxes[j])) par[find(j)] = find(i);
  const groups = new Map(); ps.forEach((p, i) => { const r = find(i); if (!groups.has(r)) groups.set(r, []); p.position.set(0, 0, 0); p.quaternion.identity(); p.scale.set(1, 1, 1); groups.get(r).push(p); });
  return [...groups.values()].map((list) => { const g = new THREE.Group(); list.forEach((m) => g.add(m)); return g; })
    .sort((a, b) => new THREE.Box3().setFromObject(b).getSize(V()).length() - new THREE.Box3().setFromObject(a).getSize(V()).length());
}
// Rotate a flat object so its thinnest direction (PCA of its vertices) points up; returns a centred wrapper.
export function lieFlat(obj, flip = false) {
  obj.updateMatrixWorld(true); const pts = [], v = V();
  obj.traverse((o) => { if (!o.isMesh) return; const a = o.geometry.attributes.position; for (let i = 0; i < a.count; i += 3) pts.push(v.fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld).clone()); });
  const c = pts.reduce((s, p) => s.add(p), V()).divideScalar(pts.length);
  const C = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]; for (const p of pts) { const d = [p.x - c.x, p.y - c.y, p.z - c.z]; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) C[i][j] += d[i] * d[j]; }
  // smallest eigenvector by inverse power iteration on (C + eps I)
  const M = new THREE.Matrix3().set(...C.flat()); const tr = C[0][0] + C[1][1] + C[2][2];
  const A = M.clone(); A.elements[0] += tr * 1e-6; A.elements[4] += tr * 1e-6; A.elements[8] += tr * 1e-6; A.invert();
  let n = V(0.3, 0.8, 0.5).normalize(); for (let i = 0; i < 60; i++) n = n.applyMatrix3(A).normalize();
  if (flip) n.negate();
  const w = new THREE.Group(), inner = new THREE.Group(); inner.add(obj); obj.position.sub(c); w.add(inner);
  inner.quaternion.setFromUnitVectors(n, UP); return w;
}

// Re-pivot a mesh on its own geometry centre so it can spin in place about its thinnest local axis.
export function spinner(mesh) {
  const bb = mesh.geometry.boundingBox, s = bb.getSize(V()), c = hub(mesh.geometry);
  mesh.geometry = mesh.geometry.clone(); mesh.geometry.translate(-c.x, -c.y, -c.z);
  mesh.position.add(c.clone().multiply(mesh.scale).applyQuaternion(mesh.quaternion));
  const axis = s.x < s.y && s.x < s.z ? V(1, 0, 0) : s.y < s.z ? V(0, 1, 0) : V(0, 0, 1);
  const base = mesh.quaternion.clone(), q = new THREE.Quaternion();
  return { axis, set: (a) => mesh.quaternion.copy(base).multiply(q.setFromAxisAngle(axis, a)) };
}
// Angle of a rotor whose speed ramps up smoothly from rest: integral of w * sm(a,b,t).
export const rotor = (t, w, a, b) => { let s = 0; const n = Math.ceil(t * 240); for (let i = 0; i < n; i++) s += sm(a, b, (i + 0.5) / 240); return s / 240 * w; };

export const asset = (p) => "../assets/three/" + p;
export const beat = (spec, i, fallback) => spec.beat_times?.[i] ?? fallback;

// ---------- small builders ----------
export async function fontsReady() { await Promise.all(["700 40px Antonio", "400 40px Mono", "400 40px Anton"].map((f) => document.fonts.load(f))); }

// Canvas texture holding a few lines of text.
export function textTex(lines, { w = 1024, h = 256, bg = "#0b0b0b", fg = "#ffffff", font = "700 110px Antonio", lh = 1.15, align = "center", pad = 60, edge = null } = {}) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
  if (bg) { x.fillStyle = bg; x.fillRect(0, 0, w, h); }
  if (edge) { x.strokeStyle = edge; x.lineWidth = 10; x.strokeRect(5, 5, w - 10, h - 10); }
  x.fillStyle = fg; x.font = font; x.textAlign = align; x.textBaseline = "middle";
  const size = parseFloat(font.match(/(\d+)px/)[1]) * lh, top = h / 2 - (lines.length - 1) * size / 2;
  lines.forEach((l, i) => x.fillText(l, align === "center" ? w / 2 : pad, top + i * size));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;
}
// Box whose top face carries a texture; sides and bottom plain.
export function slab(w, h, d, top, side = 0x0d0d0d, opts = {}) {
  const sideM = new THREE.MeshStandardMaterial({ color: side, roughness: 0.55, metalness: 0.2 });
  const topM = top ? new THREE.MeshPhysicalMaterial({ map: top, roughness: opts.rough ?? 0.35, metalness: opts.metal ?? 0.1, clearcoat: opts.coat ?? 0.5, emissive: 0xffffff, emissiveMap: opts.glowMap ? top : null, emissiveIntensity: opts.glow ?? 0 }) : sideM;
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [sideM, sideM, topM, sideM, sideM, sideM]);
  m.castShadow = m.receiveShadow = true; return m;
}
// Screen position (1920x1080 css px) of a world point.
export const proj = (S, p) => { const v = p.clone().project(S.camera); return [(v.x + 1) / 2 * 1920, (1 - v.y) / 2 * 1080]; };
export function pins(dom) {
  const list = [];
  const add = (text, cls = "") => { const e = document.createElement("div"); e.className = "lbl " + cls; e.innerHTML = text; dom.appendChild(e); list.push(e); return e; };
  const place = (e, S, p, o = 1) => { const [x, y] = proj(S, p); e.style.left = x + "px"; e.style.top = y + "px"; e.style.opacity = o; };
  return { add, place };
}
export const world = (obj, x, y, z) => { obj.updateMatrixWorld(true); return obj.localToWorld(V(x, y, z)); };
// Glowing packet material (emissive, bloom-free look: bright core).
export const glowMat = (color, i = 2.5) => new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: i, roughness: 0.4 });


// One row of instruction tiles (canvas text on thin dark boxes).
export function instr(text, color) {
  const t = textTex([text], { w: 1024, h: 160, bg: "#101010", fg: color, font: "400 64px Mono", align: "left", pad: 50, edge: color });
  return slab(1.6, 0.05, 0.25, t, 0x101010, { rough: 0.5, coat: 0.2, glowMap: true, glow: 0.35 });
}
