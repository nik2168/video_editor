// time-freeze: the crash, a pure function of sim time s (s = 0 at impact). Hand-keyed rigid-body paths (Catmull-Rom), no live physics.
// Ferrari drives south (+Z) in the east lane; the Figo shoots out of the side street (+X) and clips its left rear quarter.
// The Ferrari yaws, lifts and slides over the kerb at the boy; frozen at s = SIM.freeze; after the rescue it lands and slides past.
// Debris (glass, sparks, plastic, dust) = seeded ballistic particles from the contact point, instanced, evaluated at s.
import * as THREE from "three";
import { fitCar } from "./park.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const cl = (x) => Math.min(1, Math.max(0, x));
// keys: [s, x, y, z, yaw, pitch, roll]
export const FER_KEYS = [
  [-3, 2.2, 0, -48, 0, 0, 0], [-1.2, 2.2, 0, -19.2, 0, 0, 0], [0, 2.2, 0, 0, 0, 0, 0],
  [0.15, 3.2, 0.12, 2.2, 0.22, 0.02, -0.08], [0.35, 4.9, 0.5, 3.7, 0.52, 0.07, -0.26], [0.62, 7.0, 0.82, 5.0, 0.78, 0.1, -0.36],
  [0.9, 9.4, 0.62, 6.8, 0.98, 0.06, -0.22], [1.15, 10.6, 0.15, 9.4, 1.0, 0.0, -0.04], [1.6, 10.9, 0.15, 13.2, 0.75, 0, 0.01], [2.4, 10.6, 0.15, 17.2, 0.5, 0, 0], [3.4, 10.4, 0.15, 18.6, 0.42, 0, 0], [9, 10.4, 0.15, 18.6, 0.42, 0, 0],
];
// the second car is a (red) Ferrari too, 0.8 m longer than the hatchback these keys were made for: centre 0.4 m further back
export const FIGO_KEYS = [
  [-3, -36.0, 0, -1.2, 0, 0, 0], [-1.2, -14.4, 0, -1.2, 0, 0, 0], [0, -0.7, 0, -1.2, 0, 0, 0],
  [0.12, 0.05, 0, -1.25, 0.05, -0.03, 0.02], [0.4, 0.45, 0, -1.15, 0.16, 0.01, 0.01], [0.9, 0.6, 0, -1.05, 0.22, 0, 0], [9, 0.6, 0, -1.05, 0.22, 0, 0],
];
function track(keys) {   // centripetal-free uniform Catmull-Rom over non-uniform s (good enough with these spacings)
  return (s) => {
    let i = 1; while (i < keys.length - 1 && s > keys[i][0]) i++;
    const k1 = keys[i - 1], k2 = keys[i], k0 = keys[Math.max(0, i - 2)], k3 = keys[Math.min(keys.length - 1, i + 1)];
    const u = cl((s - k1[0]) / (k2[0] - k1[0])), u2 = u * u, u3 = u2 * u, out = [];
    for (let c = 1; c < 7; c++) { const p0 = k0[c], p1 = k1[c], p2 = k2[c], p3 = k3[c];
      out.push(0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)); }
    if (s < keys[0][0]) { const d = s - keys[0][0], v = (keys[1][3] - keys[0][3]) / (keys[1][0] - keys[0][0]); out[2] += v * d; }
    return out;
  };
}
const figoRaw = track(FIGO_KEYS);
export const ferAt = track(FER_KEYS), figoAt = (s) => { const k = figoRaw(s); k[0] -= 0.4; return k; };
// repaint a Ferrari: the body paint is the clear-coated palette material 007 (white in the file), so a colour multiply tints only the paint
export function paint(obj, hex, re = /^PaletteMaterial007$/) { obj.traverse((m) => { if (!m.isMesh) return; const a = [].concat(m.material).map((x) => { if (!re.test(x.name)) return x; const c = x.clone(); c.color.multiply(new THREE.Color(hex)); return c; }); m.material = a.length === 1 ? a[0] : a; }); return obj; }
export const CONTACT = V(1.25, 0.65, -1.15);   // left rear quarter of the Ferrari at impact

// Ferrari paint under the high sun: mirror-smooth metallic paint and glass blow out into white patches and bokeh blobs, so a satin gloss
export function satin(m) { [].concat(m.material).forEach((x) => { if (x.clearcoat > 0) { x.clearcoatRoughness = Math.max(x.clearcoatRoughness, 0.3); x.roughnessMap = null; x.roughness = 0.5; x.metalnessMap = null; x.metalness = 0.25; x.clearcoatRoughnessMap = null; x.clearcoatMap = null; x.clearcoat = Math.min(x.clearcoat, 0.6); x.needsUpdate = true; }   /* mirror-smooth paint under the high sun blows out into white patches: a satin gloss instead */ if (x.name === "PaletteMaterial005") { x.clearcoat = 0; x.specularIntensity = 0.12; } }); }
export async function buildCrash({ scene, models }) {
  const root = new THREE.Group(); scene.add(root);
  const prep = (obj, len) => { const g = fitCar(obj, len, 0); g.traverse((m) => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; satin(m); } }); return g; };   // glass: a soft sun glint, not a blown-out blob
  const ferr = prep(models.ferrari, 4.7), figo = prep(models.figo, 4.7);
  const F = new THREE.Group(), G = new THREE.Group(), FY = new THREE.Group(), GY = new THREE.Group();
  F.add(FY); FY.add(ferr); G.add(GY); GY.add(figo); root.add(F, G);
  ferr.rotation.y = models.ferYaw ?? 0; figo.rotation.y = models.figoYaw ?? Math.PI / 2;   // the second car drives +X   // model-forward fixes (checked on a still)
  // ---- debris
  const N = { glass: 420, spark: 160, plastic: 70, dust: 46 };
  const glassM = new THREE.MeshPhysicalMaterial({ color: 0xdfeff4, roughness: 0.05, metalness: 0, transmission: 0, transparent: true, opacity: 0.55, envMapIntensity: 2.5, side: THREE.DoubleSide, specularIntensity: 1 });
  const glassG = new THREE.BufferGeometry(); glassG.setAttribute("position", new THREE.Float32BufferAttribute([0, 0.5, 0, -0.45, -0.4, 0.02, 0.5, -0.3, -0.02], 3)); glassG.computeVertexNormals();
  const glass = new THREE.InstancedMesh(glassG, glassM, N.glass); glass.frustumCulled = false;
  const spark = new THREE.InstancedMesh(new THREE.BoxGeometry(0.008, 0.008, 1), new THREE.MeshBasicMaterial({ color: 0xffb46a, toneMapped: false }), N.spark); spark.frustumCulled = false;
  spark.material.color.setRGB(3, 1.6, 0.6);   // HDR so bloom catches them
  const plastic = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.35, 0.7), new THREE.MeshStandardMaterial({ color: 0x1b1b1d, roughness: 0.6 }), N.plastic); plastic.castShadow = true; plastic.frustumCulled = false;
  const dustTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"), r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, "rgba(255,255,255,.55)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  const dust = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshStandardMaterial({ map: dustTex, color: 0x9d9488, transparent: true, depthWrite: false, opacity: 0.2, roughness: 1 }), N.dust); dust.frustumCulled = false;
  root.add(glass, spark, plastic, dust);
  const P = (k, i) => hash(i * 7.31 + k * 1.37);
  const mkp = (kind, i) => {   // initial velocity: mostly +X/+Z (the Ferrari's new direction) and up, glass sprays from the side window
    const a = P(1, i) * 6.283, up = P(2, i), sp = kind === "spark" ? 6 + 9 * P(3, i) : kind === "dust" ? 0.6 + 1.2 * P(3, i) : 2.5 + 6.5 * P(3, i);
    const dir = V(0.55 + 0.6 * P(4, i), 0.25 + 0.9 * up * (kind === "spark" ? 0.5 : 1), 0.35 + 0.9 * (P(5, i) - 0.3)).normalize();
    const o = CONTACT.clone().add(V((P(6, i) - 0.5) * (kind === "glass" ? 0.5 : 0.3), (P(7, i) - 0.3) * 0.5, (P(8, i) - 0.5) * (kind === "glass" ? 1.4 : 0.5)));
    return { o, v: dir.multiplyScalar(sp), spin: V(P(9, i) - 0.5, P(10, i) - 0.5, P(11, i) - 0.5).multiplyScalar(18), size: kind === "glass" ? 0.012 + 0.05 * Math.pow(P(12, i), 2.2) : kind === "plastic" ? 0.04 + 0.12 * P(12, i) : kind === "dust" ? 0.25 + 0.5 * P(12, i) : 1, t0: kind === "spark" ? 0.12 * P(13, i) : kind === "dust" ? 0.05 * P(13, i) : 0.03 * P(13, i), drag: kind === "dust" ? 2.2 : kind === "glass" ? 0.25 : 0.1 };
  };
  const parts = Object.fromEntries(Object.keys(N).map((k) => [k, Array.from({ length: N[k] }, (_, i) => mkp(k, i + (k === "spark" ? 1000 : k === "plastic" ? 2000 : k === "dust" ? 3000 : 0)))]));
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), sc = V(1, 1, 1), pos = V(0, 0, 0), zero = new THREE.Matrix4().makeScale(0, 0, 0);
  const ballistic = (p, s, out) => { const u = s - p.t0, k = p.drag, f = k > 0 ? (1 - Math.exp(-k * u)) / k : u; out.copy(p.o).addScaledVector(p.v, f); out.y -= 4.9 * u * u * (p.drag > 1 ? 0.03 : 1); if (out.y < 0.02) out.y = 0.02 + 0.0 * u; return u; };
  const place = (F_, kp) => { F_.position.set(kp[0], kp[1], kp[2]); F_.children[0].rotation.set(kp[4], kp[3], kp[5], "YXZ"); };
  return { root, F, G, update(s, camera) {
    place(F, ferAt(s)); place(G, figoAt(s));
    for (const [k, im] of [["glass", glass], ["plastic", plastic], ["dust", dust]]) { const arr = parts[k]; arr.forEach((p, i) => { const u = ballistic(p, s, pos);
        if (u < 0 || (k === "dust" && u > 6)) { im.setMatrixAt(i, zero); return; }
        if (k === "dust") { q.copy(camera.quaternion); const g = 1 + 1.2 * cl(u / 1.5); sc.setScalar(p.size * g); } else { e.set(p.spin.x * u, p.spin.y * u, p.spin.z * u); q.setFromEuler(e); sc.setScalar(p.size * (k === "glass" && camera ? cl((pos.distanceTo(camera.position) - 0.9) / 0.9) : 1)); /* a shard right on the lens mirrors the sun into a white patch */ if (k === "plastic") sc.set(p.size, p.size * 0.35, p.size * 0.7); if (pos.y <= 0.021) { e.set(1.57, p.spin.y, 0); q.setFromEuler(e); } }
        m4.compose(pos, q, sc); im.setMatrixAt(i, m4); }); im.instanceMatrix.needsUpdate = true; }
    parts.spark.forEach((p, i) => { const u = ballistic(p, s, pos); if (u < 0 || u > 0.55) { spark.setMatrixAt(i, zero); return; }
      const v = p.v.clone(); v.y -= 9.8 * u; const len = 0.035, nearK = camera ? cl((pos.distanceTo(camera.position) - 2.6) / 2.0) : 1; q.setFromUnitVectors(V(0, 0, 1), v.normalize()); sc.set(nearK, nearK, len * nearK);   /* sparks right at the lens would defocus into big white blobs: they thin out near the camera */ m4.compose(pos, q, sc); spark.setMatrixAt(i, m4); });
    spark.instanceMatrix.needsUpdate = true;
  } };
}
