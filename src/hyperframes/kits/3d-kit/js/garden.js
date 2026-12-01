// A garden seen through a window (two-words v4): lawn that rises away from the house, swaying grass blades, flower beds, a window box,
// one flowering tree (Poly Haven jacaranda, CC0), shrubs and far trees, a sky that goes night -> day -> overcast, rain, drops on the glass, fog.
// buildGarden(scene, { cx, back, win }) -> { group, set({ day 0..1, rain 0..1, fog 0..1, t }) }.  The house wall is at z = back, the garden runs toward -z.
// A corridor in front of the window (|x - cx| < 1.1, 6 m deep) stays free of tall things: a camera may pull back through the window.
import * as THREE from "three";
import { phModel, glb, hash, V } from "./util.js";

const cl = (x) => Math.min(1, Math.max(0, x)), sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };

export async function buildGarden(scene, { cx = 0, back = -1.72, win = { x0: -0.78, x1: 0.78, y0: 1.02, y1: 2.24 }, y0 = -0.3 } = {}) {
  const G = new THREE.Group(); scene.add(G);
  const amb = [];   // materials that carry the garden's own ambient (emissive): the room's lights are tuned for the room, not for outdoors
  const lit = (m) => { m = m.clone(); if (m.map) { m.emissiveMap = m.map; m.emissive = new THREE.Color(1, 1, 1); } else m.emissive = m.color.clone(); m.emissiveIntensity = 0; amb.push(m); return m; };
  const litAll = (root) => { root.traverse((o) => { if (o.isMesh) { o.material = Array.isArray(o.material) ? o.material.map(lit) : lit(o.material); o.castShadow = false; o.receiveShadow = false; } }); return root; };
  // the lawn rises gently away from the house, so it shows through a window whose sill is a metre up
  const hAt = (x, z) => { const d = back - z; return y0 + 2.6 * sm(5, 30, d) + 0.12 * Math.sin(x * 0.35 + 1.3) * sm(3, 12, d); };
  const tl = new THREE.TextureLoader(), T = (n, data) => { const t = tl.load(`assets/ph/leafy_grass/leafy_grass_${n}_2k.jpg`); t.colorSpace = data ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(26, 18); t.anisotropy = 16; return t; };
  { const g = new THREE.PlaneGeometry(90, 60, 90, 60); g.rotateX(-Math.PI / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) + cx, z = p.getZ(i) + back - 30; p.setXYZ(i, x, hAt(x, z), z); } g.computeVertexNormals();
    const m = new THREE.Mesh(g, lit(new THREE.MeshStandardMaterial({ map: T("diff"), normalMap: T("nor_gl", 1), roughness: 1, color: 0x6f8a52 }))); G.add(m); }
  // grass blades: one tapered, slightly bent blade, instanced; they sway in the wind (vertex shader, pure in t)
  const wind = { value: 0 };
  const sway = (m, amp) => { m.onBeforeCompile = (sh) => { sh.uniforms.uWind = wind; sh.vertexShader = "uniform float uWind;\n" + sh.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>\n#ifdef USE_INSTANCING\n float ph = instanceMatrix[3].x * 1.7 + instanceMatrix[3].z * 2.3; float k = uv.y * uv.y; transformed.x += ${amp.toFixed(3)} * k * (sin(uWind * 1.9 + ph) + .5 * sin(uWind * 3.1 + ph * 1.7));\n transformed.z += ${(amp * 0.6).toFixed(3)} * k * sin(uWind * 1.4 + ph * .7);\n#endif`); }; return m; };
  { const g = new THREE.PlaneGeometry(0.02, 0.2, 1, 4); g.translate(0, 0.1, 0); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const v = p.getY(i) / 0.2; p.setX(i, p.getX(i) * (1 - 0.85 * v)); p.setZ(i, 0.05 * v * v); } g.computeVertexNormals();
    const N = 90000, im = new THREE.InstancedMesh(g, sway(lit(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, side: THREE.DoubleSide })), 0.03), N), o = new THREE.Object3D(), c = new THREE.Color();
    for (let i = 0; i < N; i++) { const d = 0.3 + Math.pow(hash(i * 3.1), 1.25) * 22, x = cx + (hash(i * 7.7) - 0.5) * (9 + d * 1.3), z = back - d; o.position.set(x, hAt(x, z) - 0.01, z); o.rotation.set(0, hash(i * 1.3) * 6.28, (hash(i * 5.9) - 0.5) * 0.5); const s = 0.7 + hash(i * 9.1) * 0.8; o.scale.set(s, s * (0.6 + hash(i * 2.9) * 0.9), s); o.updateMatrix(); im.setMatrixAt(i, o.matrix);
      c.setHSL(0.22 + hash(i * 4.3) * 0.08, 0.38 + hash(i * 6.1) * 0.22, 0.13 + hash(i * 8.7) * 0.13); im.setColorAt(i, c); }
    im.frustumCulled = false; G.add(im); }
  // flowers: stem + five petals + a centre, instanced per colour, planted in beds (and in the window box)
  const petal = (() => { const parts = []; for (let k = 0; k < 5; k++) { const s = new THREE.SphereGeometry(0.5, 7, 5); s.scale(0.42, 0.1, 0.62); s.translate(0, 0, 0.5); s.rotateY(k * Math.PI * 0.4); parts.push(s); }
    const pos = [], nor = [], idx = []; let off = 0; for (const s of parts) { pos.push(...s.attributes.position.array); nor.push(...s.attributes.normal.array); for (const i of s.index.array) idx.push(i + off); off += s.attributes.position.count; }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2).fill(1), 2)); g.setIndex(idx); return g; })();
  const stemG = new THREE.CylinderGeometry(0.004, 0.006, 1, 5); stemG.translate(0, 0.5, 0); const eyeG = new THREE.SphereGeometry(0.2, 7, 5); eyeG.scale(1, 0.45, 1);
  const spots = [];   // { x, y, z, h (stem), s (head size), c (colour index) }
  const COL = [0xe8799b, 0xe9c85a, 0xf3efe6, 0xc94a52, 0xa48bd6, 0xe39a4a, 0xf0a9bd];
  const bed = (bx, bz, rx, rz, n, seed, hgt = [0.3, 0.75], size = [0.07, 0.13]) => { for (let i = 0; i < n; i++) { const a = hash(seed + i * 1.7) * 6.28, r = Math.sqrt(hash(seed + i * 2.9)), x = bx + Math.cos(a) * r * rx, z = bz + Math.sin(a) * r * rz; spots.push({ x, y: hAt(x, z), z, h: hgt[0] + hash(seed + i * 4.1) * (hgt[1] - hgt[0]), s: size[0] + hash(seed + i * 5.3) * (size[1] - size[0]), c: Math.floor(hash(seed + Math.floor(i / 9) * 3.3) * COL.length) }); } };
  bed(cx - 2.6, back - 4.2, 1.5, 1.1, 170, 11, [0.6, 1.3], [0.05, 0.085]); bed(cx + 2.9, back - 3.6, 1.4, 1.0, 160, 23, [0.6, 1.35], [0.05, 0.085]);   // tall beds either side of the window corridor
  bed(cx - 1.5, back - 8.2, 3.2, 0.9, 260, 37, [0.25, 0.55], [0.05, 0.085]); bed(cx + 4.2, back - 9.4, 2.4, 1.0, 200, 43, [0.25, 0.55], [0.05, 0.085]); bed(cx - 6, back - 13, 3.5, 1.4, 240, 51, [0.25, 0.5], [0.06, 0.1]); bed(cx + 6.5, back - 12.5, 3.2, 1.3, 220, 67, [0.25, 0.5], [0.06, 0.1]); bed(cx + 0.5, back - 17, 7, 1.5, 380, 83, [0.25, 0.45], [0.07, 0.11]);
  // window box on the outside sill: always in view, the first thing behind the glass
  const BOXY = win.y0 - 0.2, bw = win.x1 - win.x0 + 0.3; { const box = new THREE.Mesh(new THREE.BoxGeometry(bw, 0.18, 0.2), lit(new THREE.MeshStandardMaterial({ color: 0x6b4a32, roughness: 0.8 }))); box.position.set((win.x0 + win.x1) / 2, BOXY, back - 0.14); G.add(box);
    for (let i = 0; i < 64; i++) { const x = win.x0 - 0.1 + hash(i * 3.7) * (bw - 0.1), z = back - 0.08 - hash(i * 5.1) * 0.12; spots.push({ x, y: BOXY + 0.08, z, h: 0.05 + hash(i * 7.9) * 0.1, s: 0.028 + hash(i * 2.3) * 0.018, c: [0, 3, 2, 6][i % 4] }); }
    const lg = new THREE.PlaneGeometry(0.022, 0.11, 1, 3); lg.translate(0, 0.055, 0); { const p = lg.attributes.position; for (let i = 0; i < p.count; i++) { const v = p.getY(i) / 0.11; p.setX(i, p.getX(i) * (1 - 0.7 * v * v)); p.setZ(i, 0.05 * v * v); } lg.computeVertexNormals(); }
    const LN = 700, lv = new THREE.InstancedMesh(lg, sway(lit(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, side: THREE.DoubleSide })), 0.012), LN), o = new THREE.Object3D(), c = new THREE.Color();
    for (let i = 0; i < LN; i++) { o.position.set(win.x0 - 0.12 + hash(i * 3.3) * (bw - 0.06), BOXY + 0.08, back - 0.06 - hash(i * 5.9) * 0.16); o.rotation.set((hash(i * 2.1) - 0.5) * 0.9, hash(i * 1.7) * 6.28, (hash(i * 4.9) - 0.5) * 0.9); const k = 0.6 + hash(i * 8.3) * 0.9; o.scale.set(k, k, k); o.updateMatrix(); lv.setMatrixAt(i, o.matrix); c.setHSL(0.25 + hash(i * 6.7) * 0.07, 0.42, 0.14 + hash(i * 9.9) * 0.12); lv.setColorAt(i, c); }
    lv.frustumCulled = false; G.add(lv); }
  { const o = new THREE.Object3D(), byC = COL.map(() => []); spots.forEach((s, i) => byC[s.c].push([s, i]));
    const stems = new THREE.InstancedMesh(stemG, sway(lit(new THREE.MeshStandardMaterial({ color: 0x3f7a2c, roughness: 0.9 })), 0.04), spots.length), eyes = new THREE.InstancedMesh(eyeG, lit(new THREE.MeshStandardMaterial({ color: 0xf2c230, roughness: 0.8 })), spots.length);
    spots.forEach((s, i) => { o.rotation.set(0, 0, 0); o.position.set(s.x, s.y, s.z); o.scale.set(0.8, s.h, 0.8); o.updateMatrix(); stems.setMatrixAt(i, o.matrix); o.position.y = s.y + s.h; o.scale.setScalar(s.s); o.updateMatrix(); eyes.setMatrixAt(i, o.matrix); });
    stems.frustumCulled = eyes.frustumCulled = false; G.add(stems, eyes);
    byC.forEach((list, ci) => { if (!list.length) return; const im = new THREE.InstancedMesh(petal, lit(new THREE.MeshStandardMaterial({ color: COL[ci], roughness: 0.7 })), list.length);
      list.forEach(([s, i], j) => { o.position.set(s.x, s.y + s.h, s.z); o.rotation.set((hash(i * 1.9) - 0.5) * 0.9, hash(i * 3.3) * 6.28, (hash(i * 6.7) - 0.5) * 0.9); o.scale.setScalar(s.s); o.updateMatrix(); im.setMatrixAt(j, o.matrix); }); im.frustumCulled = false; G.add(im); }); }
  // the hero tree (flowering jacaranda), shrubs, far trees closing the view
  const put = (m, x, z, h, ry = 0) => { m.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(m); m.scale.multiplyScalar(h / (b.max.y - b.min.y)); m.rotation.y = ry; m.position.set(x, hAt(x, z) - 0.05, z); G.add(m); return m; };
  try { put(litAll(await phModel("jacaranda_tree", "1k")), cx + 2.3, back - 6.2, 6.2, 0.6); put(litAll(await phModel("jacaranda_tree", "1k")), cx - 7.5, back - 15, 7.5, 2.1); } catch (e) { console.warn("garden: no jacaranda", e.message); }
  const tryG = async (f) => { try { return (await glb(f)).scene; } catch (e) { return null; } };
  const shrub = await tryG("assets/ph/lod/shrub_01_lod1.glb"), trees = (await Promise.all(["island_tree_01", "island_tree_02", "tree_small_02"].map((n) => tryG(`assets/ph/lod/${n}_lod1.glb`)))).filter(Boolean);
  if (shrub) for (let i = 0; i < 26; i++) { const side = i % 2 ? 1 : -1, d = 2.2 + hash(i * 3.9) * 12, x = cx + side * (1.6 + hash(i * 5.7) * 7); put(litAll(shrub.clone(true)), x, back - d, 0.8 + hash(i * 2.1) * 0.9, hash(i) * 6.28); }
  if (trees.length) for (let i = 0; i < 22; i++) { const x = cx - 26 + i * 2.5 + (hash(i * 4.4) - 0.5) * 2, z = back - 21 - hash(i * 6.6) * 9; put(litAll(trees[i % trees.length].clone(true)), x, z, 6 + hash(i * 8.8) * 5, hash(i * 3) * 6.28); }
  // sky behind everything: night and day canvases cross-faded, greyed when it is overcast
  const skyTex = (day) => { const c = document.createElement("canvas"); c.width = 512; c.height = 512; const g = c.getContext("2d"), s = g.createLinearGradient(0, 0, 0, 512);
    if (day) { s.addColorStop(0, "#6fa4de"); s.addColorStop(0.6, "#bcd8f0"); s.addColorStop(1, "#e6eef2"); } else { s.addColorStop(0, "#03060d"); s.addColorStop(0.6, "#0d1830"); s.addColorStop(1, "#1d2a45"); } g.fillStyle = s; g.fillRect(0, 0, 512, 512);
    if (!day) { for (let i = 0; i < 160; i++) { g.fillStyle = `rgba(255,255,255,${0.25 + hash(i * 3.3) * 0.6})`; g.fillRect(hash(i * 1.7) * 512, hash(i * 2.9) * 300, 1.4, 1.4); } const mg = g.createRadialGradient(360, 120, 4, 360, 120, 90); mg.addColorStop(0, "rgba(235,240,255,1)"); mg.addColorStop(0.12, "rgba(235,240,255,.95)"); mg.addColorStop(0.16, "rgba(190,205,255,.25)"); mg.addColorStop(1, "rgba(190,205,255,0)"); g.fillStyle = mg; g.fillRect(250, 10, 220, 220); }
    else { for (let i = 0; i < 9; i++) { const x = hash(i * 5.1) * 512, y = 60 + hash(i * 7.3) * 200, r = 40 + hash(i * 2.2) * 60, q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, "rgba(255,255,255,.85)"); q.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = q; g.fillRect(x - r, y - r * 0.6, r * 2, r * 1.2); } }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
  const skyN = new THREE.Mesh(new THREE.PlaneGeometry(180, 70), new THREE.MeshBasicMaterial({ map: skyTex(false), fog: false })), skyD = new THREE.Mesh(new THREE.PlaneGeometry(180, 70), new THREE.MeshBasicMaterial({ map: skyTex(true), transparent: true, opacity: 0, fog: false }));
  skyN.position.set(cx, 22, back - 62); skyD.position.set(cx, 22, back - 61.9); G.add(skyN, skyD);
  // rain: instanced streaks in a box in front of the house, falling on a loop (pure in t)
  const RN = 2600, rainM = new THREE.MeshBasicMaterial({ color: 0xc9d6ee, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }), rain = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.0016, 0.3), rainM, RN), ro = new THREE.Object3D(); rain.frustumCulled = false; G.add(rain);
  // drops on the outside of the glass: beads that sit, a few that run (canvas, redrawn while it rains)
  const dc = document.createElement("canvas"); dc.width = 1024; dc.height = 800; const dg = dc.getContext("2d"), dropTex = new THREE.CanvasTexture(dc); dropTex.colorSpace = THREE.SRGBColorSpace;
  const drops = new THREE.Mesh(new THREE.PlaneGeometry(win.x1 - win.x0, win.y1 - win.y0), new THREE.MeshBasicMaterial({ map: dropTex, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide })); drops.position.set((win.x0 + win.x1) / 2, (win.y0 + win.y1) / 2, back - 0.02); G.add(drops);
  function drawDrops(t) { dg.clearRect(0, 0, 1024, 800);
    for (let i = 0; i < 260; i++) { const born = hash(i * 9.9) * 6, life = 2.5 + hash(i * 4.7) * 5, a = ((t + born) % life) / life, run = i % 6 === 0, x = hash(i * 3.1 + Math.floor((t + born) / life) * 0.37) * 1024, y0 = hash(i * 6.3 + Math.floor((t + born) / life) * 0.71) * 800, y = run ? y0 + a * a * 520 : y0, r = (run ? 2.4 : 1.0 + hash(i * 2.7) * 1.6) * (run ? 1 : Math.min(1, a * 6));
      if (run) { const tr = dg.createLinearGradient(0, y - 60, 0, y); tr.addColorStop(0, "rgba(210,225,245,0)"); tr.addColorStop(1, "rgba(210,225,245,.16)"); dg.fillStyle = tr; dg.fillRect(x - 0.8, y - 90, 1.6, 90); }
      const q = dg.createRadialGradient(x - r * 0.3, y - r * 0.3, 0, x, y, r); q.addColorStop(0, "rgba(255,255,255,.5)"); q.addColorStop(0.45, "rgba(190,210,235,.2)"); q.addColorStop(1, "rgba(120,140,170,.03)"); dg.fillStyle = q; dg.beginPath(); dg.ellipse(x, y, r, r * 1.25, 0, 0, 7); dg.fill(); }
    dropTex.needsUpdate = true; }
  const fogC = new THREE.Color();
  function set({ day = 0, rain: rk = 0, fog = 0, t = 0 } = {}) {
    wind.value = t * (1 + 0.8 * rk);
    const over = Math.max(rk, fog) * 0.75;   // overcast greys the day down
    skyD.material.opacity = day; skyD.material.color.setScalar(1 - 0.45 * over); skyN.material.color.setScalar(1 - 0.5 * over);
    const k = 0.07 + 0.5 * day * (1 - 0.45 * over), wet = 1 - 0.18 * rk;   // night: a moonlit blue floor of light; day: daylight
    for (const m of amb) { m.emissiveIntensity = k * wet; if (m.emissiveMap) m.emissive.setRGB(0.62 + 0.38 * day, 0.74 + 0.26 * day, 1); }
    rainM.opacity = 0.2 * rk; rain.visible = rk > 0.01;
    if (rain.visible) { for (let i = 0; i < RN; i++) { const x = cx + (hash(i * 1.9) - 0.5) * 12, z = back - 0.15 - hash(i * 3.7) * 10, sp = 8 + hash(i * 5.3) * 3, y = 6 - ((t * sp + hash(i * 7.1) * 7) % 7); ro.position.set(x + 0.06 * y, y - 0.4, z); ro.rotation.set(0, 0, -0.06); ro.scale.set(1, 0.8 + hash(i * 2.3) * 0.9, 1); ro.updateMatrix(); rain.setMatrixAt(i, ro.matrix); } rain.instanceMatrix.needsUpdate = true; }
    drops.material.opacity = 0.75 * rk; drops.visible = rk > 0.01; if (drops.visible) drawDrops(t);
    fogC.setRGB(0.05 + 0.6 * day, 0.07 + 0.63 * day, 0.11 + 0.62 * day);
    if (!scene.fog) scene.fog = new THREE.FogExp2(0x000000, 0); scene.fog.color.copy(fogC); scene.fog.density = 0.012 + 0.075 * fog + 0.012 * rk;
  }
  set();
  return { group: G, set, hAt };
}
