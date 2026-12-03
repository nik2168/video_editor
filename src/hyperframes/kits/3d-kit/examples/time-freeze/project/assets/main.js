// time-freeze Short (Tropical Nik): renderer + glue. Every frame = shutter sub-frames of (world at simT, camera at t) -> DOF -> averaged.
// Query knobs: cam=x,y,z,lx,ly,lz,fov[,focusDist,amt] (lab camera), sub=N (shutter sub-frames), nodof, thumb, clean.
import * as THREE from "three";
import { makePipeline } from "./fx.js";
import { buildPark } from "./park.js";
import { buildCrash, paint } from "./crash.js";
import { buildCast, GAG0 } from "./cast.js";
import { buildCritters } from "./critters.js";
import { birdAt, flyAt } from "./gag.js";
import { L } from "./lines.js";
import { createShots } from "./shots.js";
import { simT, girlT, T, DUR } from "./beats.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";

const RT = document.getElementById("root"), W = +RT.dataset.width || 1080, H = +RT.dataset.height || 1920, Q = new URLSearchParams(location.search), THUMB = Q.has("thumb");
const qv = (n) => (window.__q && n in window.__q) ? window.__q[n] : Q.get(n);
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: false, preserveDrawingBuffer: true });
const DPR = THUMB ? 2 : Math.min(2, window.devicePixelRatio || 1) * +(document.documentElement.dataset.rscale || 1);
renderer.setPixelRatio(1); renderer.setSize(W * DPR, H * DPR, false); renderer.domElement.style.width = W + "px"; renderer.domElement.style.height = H + "px";
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, W / H, 0.05, 9000);
const fx = makePipeline(renderer, W, H, DPR);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const SHUTTER = 0.5 / 60;   // 180 degrees at 60 fps, whatever the preview fps
let world = null, shots = null, sun = null, ready = false, pending = window.__hfThreeTime || 0;

function setCamera(c) { camera.position.copy(c.pos); camera.up.set(Math.sin(c.roll || 0), Math.cos(c.roll || 0), 0); camera.lookAt(c.look); if (c.roll) camera.rotateZ(c.roll); camera.fov = c.fov; camera.updateProjectionMatrix(); }
function labCam() { const c = (qv("cam") || "").split(",").map(Number); if (c.length < 7) return null; return { pos: V(c[0], c[1], c[2]), look: V(c[3], c[4], c[5]), fov: c[6], focus: c[7] || V(c[0], c[1], c[2]).distanceTo(V(c[3], c[4], c[5])), amt: c[8] ?? 0, max: 26 }; }

function poseWorld(tt) {
  const s = simT(tt), gt = girlT(tt);
  world.crash.update(s, camera); world.cast.update(tt, s, gt, camera);
  const gagOn = tt >= GAG0;
  world.crash.root.visible = tt < L.n6.s - 0.2;   // the crash is never shown again after the rescue
  world.cast.updateExtra(tt, s, gt);
  if (gagOn) { world.cast.gag(s, gt); const cheek = world.cheek = world.cast.cheek(); world.critters.update({ bird: birdAt(s), fly: flyAt(s, cheek, world.cast.flyYaw) }); }
  else world.critters.update({});
}
function at(t) {
  if (!ready) { pending = t; return; }
  const n = THUMB ? 1 : +(qv("sub") || 8), lab = labCam();
  let lens = null, look = {};
  { poseWorld(t); const c0 = lab || shots.at(t); applyLook(c0.grade || {}, t); }   // set the look BEFORE drawing (it used to lag one frame behind: wrong on frame 0 and on every cut)
  fx.frame(scene, camera, n, (i, k) => {
    const tt = t + k * SHUTTER; poseWorld(tt); const c = lab || shots.at(tt); setCamera(c); if (c.hideBird) world.critters.bird.visible = false; if (c.hideFly) world.critters.fly.visible = false;
    // the sun's shadow box follows what we look at
    const f = c.look; const sd = sunQ || c.sun || SUNB; sun.target.position.copy(f); sun.position.copy(f).add(sd.clone().multiplyScalar(80)); { const nr = c.shNear ?? 1; if (sun.shadow.camera.near !== nr) { sun.shadow.camera.near = nr; sun.shadow.camera.updateProjectionMatrix(); } } sun.shadow.camera.updateMatrixWorld();   // shNear: the towers across the road do not shade this shot
    lens = { focus: c.focus ?? c.pos.distanceTo(c.look), amt: Q.has("nodof") ? 0 : +(qv("dofamt") ?? c.amt ?? 0), max: +(qv("dofmax") ?? c.max ?? 26), sharp: +(qv("dofsharp") || 0), taps: +(qv("doftaps") || 72) };   /* thumbnails: ?dofsharp=m keeps everything nearer than m sharp, dofamt/dofmax = blur */ look = c.grade || {};
  }, { get focus() { return lens.focus; }, get amt() { return lens.amt; }, get max() { return lens.max; }, get sharp() { return lens.sharp; }, get taps() { return lens.taps; } });
  applyLook(look, t);
}
function applyLook(look, t) {   // grade + fill light for this frame
  const g = fx.grade; g.uT.value = t; g.uFreeze.value = 0.45 * (look.freeze ?? 0); /* only a light cool tint while time is stopped */ g.uFlash.value = look.flash ?? 0; g.uBarrel.value = look.barrel ?? 0; g.uHex.value = look.hex ?? 0; g.uWarmPov.value = look.warm ?? 0; g.uWhite.value = look.white ?? 0;
  g.uExp.value = +(qv("exp") || 1) * (look.exp ?? 1);
  const br = look.bright ?? BRIGHT; g.uExp.value *= 1 + 0.22 * br; g.uSplit.value = 0.6 - 0.35 * br; g.uVig.value = 0.32 - 0.14 * br; g.uGrain.value = 0.018 - 0.008 * br; g.uCon.value = 0.22 - 0.04 * br; world.hemi.intensity = 1.05 + 0.35 * br;
  window.__lastShot = look.name;
  fpsEl.style.opacity = look.fpsOp ?? 0; if (look.fps != null) fpsEl.textContent = `${look.fps} FPS`;
}
const fpsEl = document.getElementById("fps");
// The grade the v4 preview was approved with = the standard one (exposure x1, fill 1.05). ?bright=1 = the brighter variant (exposure x1.22, fill 1.4, softer contrast) on every shot.
const BRIGHT = +(qv("bright") ?? 0);
const sunQ = (() => { const c = (qv("sun") || "").split(",").map(Number); return c.length === 3 ? V(c[0], c[1], c[2]).normalize() : null; })();   // lab: ?sun=x,y,z
const SUND = V(-0.62, 0.36, 0.7).normalize(), SUNB = V(0.25, 0.62, 0.74).normalize();   // SUNB: higher, behind the bird-take camera (bright, front-lit)   // low afternoon sun from the south-west: rakes across the avenue, backlights the dust

addEventListener("hf-seek", (e) => { pending = e.detail.time; if (ready) at(pending); });
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["time-freeze"] = (async () => {
  scene.fog = new THREE.Fog(0xcfd6dc, 120, 2600); scene.background = new THREE.Color(0xbcd0e2);
  { const f = qv("hdri") || "assets/hdri2/kloofendal_43d_clear_puresky.jpg", env = await new THREE.TextureLoader().loadAsync(f); env.mapping = THREE.EquirectangularReflectionMapping; env.colorSpace = THREE.SRGBColorSpace;
    const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromEquirectangular(env).texture; scene.background = env; scene.backgroundIntensity = 0.85; pm.dispose(); }
  sun = new THREE.DirectionalLight(0xffe2bd, 3.6); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02;
  Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, near: 1, far: 220 }); sun.shadow.camera.updateProjectionMatrix();
  const hemi = new THREE.HemisphereLight(0xcfdcf0, 0x6b6656, 1.05); scene.add(sun, sun.target, hemi); window.__hemi = hemi;
  const gl = new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath("assets/lib/three/jsm/libs/draco/gltf/")), load = (f) => gl.loadAsync(`assets/models/${f}`);
  const ferrari = await load("ferrari.glb"), figoOnly = paint(ferrari.scene.clone(true), +(qv("car2") || 0xc40f1c), new RegExp(qv("paint") || "^PaletteMaterial007$"));   // every car is a Ferrari: the one that hits the white hero is red
  const park = await buildPark({ scene });
  const crash = await buildCrash({ scene, models: { ferrari: ferrari.scene, figo: figoOnly, ferYaw: +(qv("feryaw") ?? 0), figoYaw: +(qv("figoyaw") ?? Math.PI / 2) } });
  const cast = await buildCast({ scene, park, load });
  const critters = await buildCritters({ scene, load, q: qv });
  world = { park, crash, cast, critters, hemi: window.__hemi };
  shots = createShots({ world });
  shots.setFocusPoints({ bird: () => critters.bird.position.clone(), fly: () => critters.fly.position.clone(), boyhead: () => cast.boyHead(), hand: () => cast.girl.wrist(), nose: () => { crash.F.updateMatrixWorld(true); return new THREE.Vector3(0, 0.45, 2.3).applyMatrix4(crash.F.children[0].matrixWorld); }, figo: () => crash.G.position.clone().add(new THREE.Vector3(0, 0.6, 0)), runner: () => cast.crowd[0].p.w.position.clone().add(new THREE.Vector3(0, 1.0, 0)), pair: () => cast.boyChest().add(cast.girlHead()).multiplyScalar(0.5).add(new THREE.Vector3(0, -0.2, 0)), ferrari: () => crash.F.position.clone().add(new THREE.Vector3(0, 0.3, 0)), boy: () => cast.boyChest(), girl: () => cast.girlHead(), water: () => cast.waterPt(), cheek: () => world.cheek ? world.cheek.clone() : new THREE.Vector3(13.9, 1.6, -11.9) });
  Object.assign(window, { THREE, __camera: camera, __world: world, __simT: simT, __T: T });
  window.__at = at; window.__ready = ready = true; at(pending);
})().catch((e) => { console.error("BUILD FAILED " + (e && e.stack || e)); throw e; });
