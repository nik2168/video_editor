// Morning battlefield: sky, sun, grass, a castle on the ridge, banners, a treeline and pollen.
// Everything is a pure function of t or of a seeded hash, so any frame can be drawn on its own.
import * as THREE from "three";
import { OBJLoader } from "three/addons/loaders/OBJLoader.js";
import { hash } from "./armory.js";

// Mid-morning sun, well up and behind the knight's left: the steel still gets a warm rim, but the
// disc sits above the frame at fov 28, which is what keeps it from washing every shot orange.
export const SUN_AZ = -2.34, SUN_EL = 0.34, SUN_DIST = 120;
export const SUN = new THREE.Vector3(Math.sin(SUN_AZ) * Math.cos(SUN_EL), Math.sin(SUN_EL), Math.cos(SUN_AZ) * Math.cos(SUN_EL)).multiplyScalar(SUN_DIST);

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const dark = (v, rough = 0.95) => new THREE.MeshStandardMaterial({ color: new THREE.Color(v, v * 0.96, v * 0.98), roughness: rough, metalness: 0 });

// ---------------------------------------------------------------- sky
export function makeSky() {
  const m = new THREE.Mesh(new THREE.SphereGeometry(200, 48, 32), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, depthTest: false,
    uniforms: { uSun: { value: SUN.clone().normalize() } },
    vertexShader: `varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: `varying vec3 vP; uniform vec3 uSun;
      void main(){
        vec3 d = normalize(vP); float y = d.y;
        // Warm haze sitting on the horizon, lifting into a clean morning blue.
        vec3 c = mix(vec3(.88,.87,.82), vec3(.50,.68,.89), smoothstep(-.01,.22,y));
        c = mix(c, vec3(.24,.45,.80), smoothstep(.16,.78,y));
        c = mix(vec3(.40,.43,.38), c, smoothstep(-.14,-.005,y));       // below the horizon reads as far ground
        // A tight halo on the disc, not a sunset wash across half the sky.
        float s = max(dot(d, normalize(uSun)), 0.);
        c += vec3(1.00,.93,.76) * pow(s, 34.) * 1.30;
        c += vec3(.92,.88,.78) * pow(s, 4.) * .16 * smoothstep(.55,.0,y);
        gl_FragColor = vec4(pow(max(c, 0.), vec3(2.2)), 1.);
      }`,
  }));
  m.renderOrder = -1;
  return m;
}

// Studio-free environment: open sky overhead, a hot sun on one side, green bounce off the grass.
// Polished steel only reads through what it reflects, so this is what sells the plate.
export function makeEnvironment(renderer) {
  const env = new THREE.Scene();
  env.background = new THREE.Color().setRGB(0.10, 0.17, 0.30);
  const panel = (w, h, pos, rgb) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(...rgb), side: THREE.DoubleSide }));
    m.position.copy(pos); m.lookAt(0, 0, 0); env.add(m);
  };
  const sd = SUN.clone().normalize();
  panel(7, 7, sd.clone().multiplyScalar(10), [5.0, 4.1, 2.9]);                         // the sun, small and hot
  panel(30, 10, sd.clone().multiplyScalar(13).setY(3.0), [0.70, 0.68, 0.60]);          // haze around it
  panel(34, 16, V(0, 9, 0), [0.33, 0.46, 0.67]);                                       // open sky overhead
  panel(40, 40, V(0, -9, 0), [0.038, 0.052, 0.026]);                                   // grass bounce, green
  panel(16, 10, V(sd.z * 12, 4.0, -sd.x * 12), [0.19, 0.26, 0.37]);
  panel(16, 10, V(-sd.z * 12, 4.0, sd.x * 12), [0.17, 0.23, 0.36]);
  panel(30, 8, V(-sd.x * 12, 3.0, -sd.z * 12), [0.22, 0.29, 0.39]);                    // sky opposite the sun
  const tex = new THREE.PMREMGenerator(renderer).fromScene(env, 0.04).texture;
  env.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); });
  return tex;
}

// ---------------------------------------------------------------- ground
function grassTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 1024;
  const g = c.getContext("2d");
  g.fillStyle = "#56733f"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 260; i++) {                                   // lighter and darker turf, plus bare earth
    const x = hash(i + 5) * 1024, y = hash(i + 9) * 1024, r = 30 + hash(i + 13) * 150;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    const dry = hash(i + 17) > 0.62;
    gr.addColorStop(0, dry ? "rgba(120,112,74,.28)" : hash(i + 19) > 0.5 ? "rgba(112,142,80,.26)" : "rgba(44,62,32,.26)");
    gr.addColorStop(1, "rgba(86,115,63,0)");
    g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
  }
  for (let i = 0; i < 1400; i++) {                                  // blades, ruts and stones
    const x = hash(i + 101) * 1024, y = hash(i + 103) * 1024, l = 8 + hash(i + 107) * 70, a = hash(i + 109) * 6.283;
    g.strokeStyle = `rgba(${hash(i) > 0.5 ? "146,184,98" : "34,56,24"},${0.12 + hash(i + 2) * 0.30})`;
    g.lineWidth = 0.7 + hash(i + 3) * 2.6;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
  for (let i = 0; i < 2200; i++) {
    g.fillStyle = `rgba(28,48,22,${0.10 + hash(i + 211) * 0.30})`;
    g.beginPath(); g.arc(hash(i + 223) * 1024, hash(i + 227) * 1024, 0.7 + hash(i + 229) * 2.4, 0, 7); g.fill();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(26, 26); t.anisotropy = 8;
  return t;
}

export function makeGround() {
  const tex = grassTexture();
  const geo = new THREE.PlaneGeometry(340, 340, 90, 90);
  const p = geo.attributes.position;                                // gentle undulation, flat where the knight stands
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), d = Math.hypot(x, y);
    const h = (Math.sin(x * 0.07 + 1.3) * Math.cos(y * 0.061) + 0.5 * Math.sin(x * 0.019 - y * 0.023)) * 0.42;
    p.setZ(i, h * Math.min(1, Math.max(0, (d - 3.2) / 9)));
  }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({
    color: 0x7f8c6b, roughness: 1, metalness: 0, map: tex, bumpMap: tex, bumpScale: 0.6,
  }));
  m.rotation.x = -Math.PI / 2; m.receiveShadow = true;
  return m;
}

// ---------------------------------------------------------------- horizon: castle, banners
export function makeHorizon() {
  const g = new THREE.Group();
  const stone = dark(0.055), pole = dark(0.05);
  const cloth = new THREE.MeshStandardMaterial({ color: 0x5e1d25, roughness: 0.92, side: THREE.DoubleSide });
  const box = (w, h, d, x, y, z, ry = 0) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), stone);
    m.position.set(x, y + h / 2, z); m.rotation.y = ry; g.add(m); return m;
  };
  // A walled keep on the ridge, well off the knight's shoulder so it never crowds him.
  const CX = -40, CZ = -88;        // far enough back that the haze does the work, not black paint
  box(44, 5.0, 3, CX, 0, CZ);                                        // curtain wall, mostly behind the trees
  for (let i = 0; i < 15; i++) box(1.9, 1.1, 3.4, CX - 20 + i * 2.9, 5.0, CZ);   // crenellations
  for (const [dx, h, r] of [[-20, 12, 2.6], [2, 9.5, 2.2], [19, 14, 2.9]]) {
    const t = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.08, h, 14), stone);
    t.position.set(CX + dx, h / 2, CZ); g.add(t);
    const cap = new THREE.Mesh(new THREE.ConeGeometry(r * 1.3, r * 1.5, 14), stone);
    cap.position.set(CX + dx, h + r * 0.75, CZ); g.add(cap);
  }
  box(7, 7, 4, CX + 30, 0, CZ + 6, 0.22);                            // outbuilding
  // Banner poles planted across the field: tall, thin, instantly medieval in silhouette.
  for (let i = 0; i < 9; i++) {
    const x = -26 + hash(i * 3.1 + 7) * 54, z = -17 - hash(i * 2.7 + 11) * 26, h = 5.2 + hash(i + 31) * 3.4;
    if (Math.abs(x) < 3.4 && z > -20) continue;                      // keep the knight's ground clear
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.075, h, 8), pole);
    p.position.set(x, h / 2, z); g.add(p);
    const w = 0.95 + hash(i + 41) * 0.5, bh = 2.3 + hash(i + 43) * 1.1;
    const bg = new THREE.PlaneGeometry(w, bh, 7, 5);
    const a = bg.attributes.position;                                // a fixed ripple, so it is still at any frame
    for (let k = 0; k < a.count; k++) a.setZ(k, Math.sin(a.getX(k) * 5.5 + i) * 0.055 * (0.5 + (bh / 2 - a.getY(k)) / bh));
    bg.computeVertexNormals();
    const b = new THREE.Mesh(bg, cloth); b.material.side = THREE.DoubleSide;
    b.position.set(x + w / 2, h - bh / 2 - 0.18, z); b.rotation.y = hash(i + 53) * 0.8 - 0.4; g.add(b);
  }
  // Scattered spears stuck in the ground, the cheapest possible "this was a battle".
  for (let i = 0; i < 16; i++) {
    const x = -22 + hash(i * 5.3 + 3) * 46, z = -9 - hash(i * 4.1 + 17) * 30;
    if (Math.abs(x) < 2.6 && z > -11) continue;
    const h = 1.7 + hash(i + 61) * 1.0;
    const s = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.03, h, 6), pole);
    s.position.set(x, h / 2 - 0.12, z); s.rotation.set(hash(i + 67) * 0.4 - 0.2, 0, hash(i + 71) * 0.5 - 0.25); g.add(s);
  }
  return g;
}

// ---------------------------------------------------------------- treeline (CC0 OBJ, see models/CREDITS.md)
const TREES = [
  { file: "CommonTree_Dead_1.obj", s: 1.00 }, { file: "CommonTree_Dead_4.obj", s: 1.10 },
  { file: "CommonTree_2.obj", s: 0.95 }, { file: "PineTree_1.obj", s: 1.05 },
];
const ROCKS = ["Rock_1.obj", "Rock_6.obj"];

// Pull every mesh's geometry out of a loaded OBJ, baked into its own local transform. The pack tags
// its groups "Wood" and "Green", so carry the name through: part order alone put bark on the canopies.
function flatten(obj) {
  const out = [];
  obj.updateMatrixWorld(true);
  obj.traverse((o) => {
    if (!o.isMesh) return;
    const gg = o.geometry.clone(); gg.applyMatrix4(o.matrixWorld);
    // One `o` with two usemtl groups comes back as a single mesh with a material ARRAY, which is why
    // indexing by part put bark on every canopy. Keep the group names; the file orders them Wood, Green.
    out.push({ geo: gg, names: Array.isArray(o.material) ? o.material.map((m) => m.name) : [o.material?.name] });
  });
  return out;
}

export async function makeFoliage() {
  const loader = new OBJLoader();
  const g = new THREE.Group();
  const bark = new THREE.MeshStandardMaterial({ color: 0x4a3524, roughness: 0.95 });
  const leaf = new THREE.MeshStandardMaterial({ color: 0x4e7d30, roughness: 0.85 });
  // By group name, falling back to file order (Wood then Green) if the loader left the names empty.
  const skin = (p) => { const m = p.names.map((nm, i) => (nm === "Green" || (!nm && i === 1) ? leaf : bark)); return m.length > 1 ? m : m[0]; };
  const stone = new THREE.MeshStandardMaterial({ color: 0x4a4740, roughness: 0.95 });
  const load = (f) => new Promise((res, rej) => loader.load(`assets/models/${f}`, res, undefined, rej));

  const trees = await Promise.all(TREES.map((t) => load(t.file)));
  // The pack's own trunk/leaf split survives as separate meshes, so the trunks take bark and
  // everything else takes leaf. Aerial haze does the distancing now, not black paint.
  trees.forEach((obj, ti) => {
    const parts = flatten(obj);
    if (!parts.length) return;
    const placements = [];
    for (let i = 0; i < 46; i++) {
      const seed = ti * 100 + i;
      const a = -0.35 + hash(seed + 2) * 4.2, r = 15 + hash(seed + 5) * 44;
      const x = Math.sin(a) * r, z = Math.cos(a) * r - 12;
      if (z > -9 && Math.abs(x) < 7) continue;                        // never behind the knight's close shots
      placements.push({ x, z, s: TREES[ti].s * (0.75 + hash(seed + 9) * 0.7), ry: hash(seed + 13) * 6.283 });
    }
    parts.forEach((p) => {
      const im = new THREE.InstancedMesh(p.geo, skin(p), placements.length);
      const d = new THREE.Object3D();
      placements.forEach((p, i) => {
        d.position.set(p.x, -0.05, p.z); d.rotation.set(0, p.ry, 0); d.scale.setScalar(p.s);
        d.updateMatrix(); im.setMatrixAt(i, d.matrix);
      });
      im.castShadow = false; im.receiveShadow = false; im.frustumCulled = false; g.add(im);
    });
  });

  // The same canopy scaled right down makes cheap bushes, so the midground is not a bare lawn.
  const bushParts = flatten(trees[2]);
  if (bushParts.length) {
    const spots = [];
    for (let i = 0; i < 54; i++) {
      const a = hash(i * 1.9 + 5) * 6.283, r = 4 + hash(i * 2.3 + 13) * 11;
      const x = Math.sin(a) * r, z = Math.cos(a) * r - 5;
      if (z > -4 && Math.abs(x) < 4.5) continue;                      // keep the camera-to-knight corridor clear
      spots.push({ x, z, s: 0.17 + hash(i + 29) * 0.14, ry: hash(i + 37) * 6.283 });
    }
    bushParts.forEach((p) => {
      const im = new THREE.InstancedMesh(p.geo, skin(p), spots.length), d = new THREE.Object3D();
      spots.forEach((p, i) => { d.position.set(p.x, -0.06, p.z); d.rotation.set(0, p.ry, 0); d.scale.setScalar(p.s); d.updateMatrix(); im.setMatrixAt(i, d.matrix); });
      im.castShadow = false; im.frustumCulled = false; g.add(im);
    });
  }

  const rocks = await Promise.all(ROCKS.map(load));
  rocks.forEach((obj, ri) => {
    const parts = flatten(obj);
    if (!parts.length) return;
    const n = 22, d = new THREE.Object3D();
    const im = new THREE.InstancedMesh(parts[0].geo, stone, n);
    for (let i = 0; i < n; i++) {
      const seed = ri * 50 + i, a = hash(seed + 3) * 6.283, r = 5 + hash(seed + 7) * 30;
      d.position.set(Math.sin(a) * r, -0.08, Math.cos(a) * r - 6);
      d.rotation.set(0, hash(seed + 11) * 6.283, 0);
      d.scale.setScalar(0.5 + hash(seed + 17) * 1.4);
      d.updateMatrix(); im.setMatrixAt(i, d.matrix);
    }
    im.castShadow = false; im.frustumCulled = false; g.add(im);
  });
  return g;
}

// ---------------------------------------------------------------- dust in the light
// Closed-form drift with a wrap, so frame N never depends on frame N-1.
export function makeMotes() {
  const N = 900, pos = new Float32Array(N * 3), col = new Float32Array(N * 3);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
  const c = document.createElement("canvas"); c.width = c.height = 32;
  const gc = c.getContext("2d"), rg = gc.createRadialGradient(16, 16, 0, 16, 16, 16);
  rg.addColorStop(0, "#fff"); rg.addColorStop(0.4, "rgba(255,255,255,.5)"); rg.addColorStop(1, "rgba(255,255,255,0)");
  gc.fillStyle = rg; gc.fillRect(0, 0, 32, 32);
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({
    size: 0.009, map: new THREE.CanvasTexture(c), vertexColors: true,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.85,
  }));
  pts.frustumCulled = false; pts.layers.set(1); pts.renderOrder = 5;
  pts.userData.draw = (t, camera) => {
    const cx = camera.position.x, cy = camera.position.y, cz = camera.position.z;
    for (let i = 0; i < N; i++) {
      const h1 = hash(i * 1.7 + 1), h2 = hash(i * 1.7 + 2), h3 = hash(i * 1.7 + 3), h4 = hash(i * 1.7 + 4);
      // A 3 m box riding with the camera, so motes are always where the lens can see them.
      const sp = 0.018 + h4 * 0.03;
      const u = (h1 + t * sp * 0.5) % 1, v = (h2 + t * sp) % 1, w = (h3 + t * sp * 0.33) % 1;
      pts.geometry.attributes.position.setXYZ(i, cx + (u - 0.5) * 3.4, Math.max(0.05, cy + (v - 0.5) * 2.6), cz + (w - 0.5) * 3.4);
      // Brighter when it drifts toward the sun side, which is where real backlit dust lights up.
      const b = 0.22 + 0.78 * (0.5 + 0.5 * Math.sin(t * 1.3 + i * 2.1)) * (0.35 + 0.65 * h4);
      col[i * 3] = b * 1.0; col[i * 3 + 1] = b * 0.96; col[i * 3 + 2] = b * 0.84;
    }
    pts.geometry.attributes.position.needsUpdate = true;
    pts.geometry.attributes.color.needsUpdate = true;
  };
  return pts;
}

// ---------------------------------------------------------------- assembly
export async function buildWorld(scene, renderer) {
  const sky = makeSky(), ground = makeGround(), horizon = makeHorizon(), motes = makeMotes();
  scene.environment = makeEnvironment(renderer);
  scene.environmentIntensity = 0.55;
  scene.fog = new THREE.FogExp2(0xa8c0d4, 0.011);                    // morning haze: 0.2 % on the knight, 32 % on the castle, 87 % on the far ridge
  scene.add(sky, ground, horizon, motes);
  let foliage = null;
  try { foliage = await makeFoliage(); scene.add(foliage); }
  catch (e) { console.warn("foliage failed, carrying on without it:", e.message); }
  return { sky, ground, horizon, foliage, motes, drawMotes: (t, cam) => motes.userData.draw(t, cam) };
}
