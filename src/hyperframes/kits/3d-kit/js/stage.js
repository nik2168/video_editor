// Renderer boilerplate, shot camera, park-day world. A video's main.js only supplies: worlds, place(t), grade.
import * as THREE from "three";
import { makePipeline } from "./fx.js";
import { buildPark } from "./park.js";
const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0);
export const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
export const bump = (a, b, c, d, t) => sm(a, b, t) * (1 - sm(c, d, t));

// SHOTS = [ [[t, pos, look, fov], ...], ... ]: a new inner list = a cut. at(t) -> camera.
export function shotCamera(SHOTS) {
  SHOTS.forEach((s, i) => s.forEach((k, j) => { if (![k[0], ...k[1], ...k[2], k[3]].every(Number.isFinite) || (j && k[0] <= s[j - 1][0])) throw new Error(`shot ${i} key ${j}: bad number or time not increasing`); }));
  function hermite(keys, t) {
    const n = keys.length; if (t <= keys[0][0]) return keys[0]; if (t >= keys[n - 1][0]) return keys[n - 1];
    let i = 0; while (t > keys[i + 1][0]) i++;
    const k0 = keys[i], k1 = keys[i + 1], hg = k1[0] - k0[0], s = (t - k0[0]) / hg, s2 = s * s, s3 = s2 * s, comp = (k, c) => c < 3 ? k[1][c] : c < 6 ? k[2][c - 3] : k[3];
    const tan = (j, c) => { const a = keys[Math.max(0, j - 1)], b = keys[Math.min(n - 1, j + 1)]; return (j === 0 || j === n - 1 ? 0.7 : 1) * (comp(b, c) - comp(a, c)) / (b[0] - a[0]); };
    const o = []; for (let c = 0; c < 7; c++) o.push((2 * s3 - 3 * s2 + 1) * comp(k0, c) + (s3 - 2 * s2 + s) * hg * tan(i, c) + (-2 * s3 + 3 * s2) * comp(k1, c) + (s3 - s2) * hg * tan(i + 1, c));
    return [t, o.slice(0, 3), o.slice(3, 6), o[6]]; }
  return { at(t) { let s = SHOTS[0]; for (const x of SHOTS) if (t >= x[0][0]) s = x; const [, p, l, f] = hermite(s, t); return { pos: V(...p), look: V(...l), fov: f }; } };
}

export function makeStage() {
  const RT = document.getElementById("root"), W = +RT.dataset.width, H = +RT.dataset.height, Q = new URLSearchParams(location.search);
  if (Q.has("clean") || Q.has("thumb")) document.documentElement.classList.add("thumb");
  const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: false, preserveDrawingBuffer: true });
  const DPR = Q.has("thumb") ? 2 : Math.min(2, window.devicePixelRatio || 1);
  renderer.setPixelRatio(1); renderer.setSize(W * DPR, H * DPR, false); renderer.domElement.style.width = W + "px"; renderer.domElement.style.height = H + "px";
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 9000), fx = makePipeline(renderer, W, H, DPR), lab = (Q.get("cam") || "").split(",").map(Number);
  function setCamera(c) { if (lab.length === 7) c = { pos: V(...lab.slice(0, 3)), look: V(...lab.slice(3, 6)), fov: lab[6] }; camera.position.copy(c.pos); camera.up.copy(UP); camera.lookAt(c.look); camera.fov = c.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld(true); return c; }
  // start({ sceneAt(t), place(t) poses everything + camera, lensAt(t)? depth of field, after(t)? UI + grade })
  function start({ sceneAt, place, lensAt = () => ({ focus: 3, amt: 0, max: 20 }), after = () => {} }) {
    window.__at = (t) => { place(t); fx.frame(sceneAt(t), camera, lensAt(t)); fx.grade.uT.value = t; after(t, fx.grade); };
    addEventListener("hf-seek", (e) => window.__at(e.detail.time));   // HyperFrames Studio preview still works
    Object.assign(window, { __camera: camera, __fx: fx, THREE }); window.__at(+(Q.get("t") || window.__hfThreeTime || 0)); window.__ready = true; }
  return { renderer, camera, fx, W, H, Q, setCamera, start };
}

// Daylight park edge of the avenue, moved so her spot is the origin and she faces +Z (the park side).
export async function parkWorld(renderer, { hdri = "kloofendal_43d_clear_puresky.jpg" } = {}) {
  const FB = V(0.86, 0, -0.5).normalize(), P0 = V(12.13, 0.15, -4.75), yaw = Math.atan2(FB.x, FB.z), scene = new THREE.Scene(); scene.fog = new THREE.Fog(0xcfd6dc, 120, 2600);
  const env = await new THREE.TextureLoader().loadAsync("assets/hdri2/" + hdri); env.mapping = THREE.EquirectangularReflectionMapping; env.colorSpace = THREE.SRGBColorSpace;
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromEquirectangular(env).texture; scene.background = env; scene.backgroundIntensity = 1.15; scene.environmentIntensity = 1.35; pm.dispose();
  const sun = new THREE.DirectionalLight(0xfff0d8, 4.4); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02; sun.position.set(-40, 60, 25);
  Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 220 });
  const hemi = new THREE.HemisphereLight(0xdfe8f6, 0x8a8474, 1.9), fill = new THREE.DirectionalLight(0xffffff, 1.1), world = new THREE.Group(); scene.add(sun, sun.target, hemi, fill, fill.target, world); fill.position.set(0, 2, 6);
  world.rotation.y = -yaw; await buildPark({ scene: world }); world.position.copy(P0.applyAxisAngle(UP, -yaw).multiplyScalar(-1)); world.updateMatrixWorld(true);
  return { scene, world, sun, hemi, fill };
}
