// Three.js studio for the v3 hardware shots. One WebGL renderer at native 3840x2160.
// Every pose is a pure function of (t, k = t / dur): seek-safe, no clocks, no randomness.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

export { THREE };
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const cl = (x) => Math.min(1, Math.max(0, x));
export const sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
export const lerp = (a, b, k) => a + (b - a) * k;
export const hash = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };

const canvas = document.getElementById("gl");
export const R = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
R.setPixelRatio(1); R.setSize(3840, 2160, false);
canvas.style.width = "1920px"; canvas.style.height = "1080px";
R.toneMapping = THREE.ACESFilmicToneMapping; R.outputColorSpace = THREE.SRGBColorSpace;
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
const ENV = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), 0.04).texture;

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const cache = {};
// A private copy: shared geometry is fine, materials are cloned so each shot can restyle them.
export async function model(name) {
  cache[name] ??= loader.loadAsync(`../assets/three/models/${name}.glb`);
  const root = (await cache[name]).scene.clone(true);
  root.traverse((o) => { if (o.isMesh) { o.material = o.material.clone(); o.castShadow = o.receiveShadow = true; } });
  return root;
}
const texLoader = new THREE.TextureLoader();
export async function tex(url) { const t = await texLoader.loadAsync(url); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t; }

// Wrap, scale so the largest side = size, centre on x/z, rest on the floor.
export function fit(obj, size) {
  const g = new THREE.Group(); g.add(obj); g.updateMatrixWorld(true);
  const s = new THREE.Box3().setFromObject(g).getSize(V());
  obj.scale.multiplyScalar(size / Math.max(s.x, s.y, s.z)); g.updateMatrixWorld(true);
  const b = new THREE.Box3().setFromObject(g), c = b.getCenter(V());
  obj.position.x -= c.x; obj.position.z -= c.z; obj.position.y -= b.min.y;
  return g;
}

function gridTex(line, bg, cells = 8) {
  const c = document.createElement("canvas"); c.width = c.height = 1024; const x = c.getContext("2d");
  x.fillStyle = bg; x.fillRect(0, 0, 1024, 1024); x.strokeStyle = line; x.lineWidth = 3;
  for (let i = 0; i <= 1024; i += 1024 / cells) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.moveTo(0, i); x.lineTo(1024, i); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(22, 22);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;
}

// "dark": black void, grid floor, one soft spotlight pool (ref B x86/ARM). "light": pale studio sweep (ref B M1/M2).
export function studio(kind = "dark", { spot = [1.2, 9, 2.5], power = 1 } = {}) {
  const dark = kind === "dark", scene = new THREE.Scene();
  const bg = new THREE.Color(dark ? 0x040404 : 0xe6e6e4);
  scene.background = bg; scene.fog = new THREE.Fog(bg, dark ? 6 : 9, dark ? 16 : 24);
  scene.environment = ENV; scene.environmentIntensity = dark ? 0.28 : 0.85;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.MeshStandardMaterial(
    dark ? { color: 0xffffff, map: gridTex("#2a2a2a", "#141414"), roughness: 0.6, metalness: 0 } : { color: 0xe4e4e2, roughness: 0.95, metalness: 0 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  if (dark) {
    const key = new THREE.SpotLight(0xffffff, 260 * power, 40, 0.36, 0.9, 1.6);
    key.position.set(...spot); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0002; key.shadow.radius = 6;
    const rim = new THREE.DirectionalLight(0xbfd4ff, 0.5); rim.position.set(-4, 3, -5);
    scene.add(key, key.target, rim);
  } else {
    const key = new THREE.DirectionalLight(0xffffff, 2.3 * power); key.position.set(3, 9, 5); key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 8; key.shadow.bias = -0.0002;
    Object.assign(key.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 30 });
    scene.add(key, new THREE.HemisphereLight(0xffffff, 0xd6d6d4, 1.1));
  }
  const camera = new THREE.PerspectiveCamera(30, 16 / 9, 0.02, 200);
  return { scene, camera, dark, floor };
}

// keys: [[k, [pos], [look], fov], ...]; one eased glide across the whole shot.
export function glide(S, keys, ease = true) {
  return (k) => {
    const u = ease ? 0.5 - 0.5 * Math.cos(Math.PI * cl(k)) : cl(k);
    let i = 0; while (i < keys.length - 2 && u > keys[i + 1][0]) i++;
    const a = keys[i], b = keys[i + 1] || a, f = b[0] > a[0] ? cl((u - a[0]) / (b[0] - a[0])) : 0;
    S.camera.position.set(...a[1].map((v, j) => lerp(v, b[1][j], f)));
    S.camera.lookAt(...a[2].map((v, j) => lerp(v, b[2][j], f)));
    S.camera.fov = lerp(a[3], b[3], f); S.camera.updateProjectionMatrix();
  };
}

// Thermal false-colour that spreads from hot points over any material (heat in metal, a warm deck).
// uniforms.heat 0..1, uniforms.hot[i] world positions, uniforms.reach world radius.
export function thermal(root, { hots = [V(0, 0, 0)], reach = 0.6 } = {}) {
  const u = { heat: { value: 0 }, reach: { value: reach }, hot: { value: [...hots, ...Array(4 - hots.length).fill(V(999, 999, 999))] } };
  root.traverse((o) => {
    if (!o.isMesh) return;
    o.material.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, { uHeat: u.heat, uReach: u.reach, uHot: u.hot });
      sh.vertexShader = "varying vec3 vWP;\n" + sh.vertexShader.replace("#include <worldpos_vertex>",
        "#include <worldpos_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;");
      sh.fragmentShader = "varying vec3 vWP; uniform float uHeat, uReach; uniform vec3 uHot[4];\n" +
        "vec3 ramp(float h){ return h<.33? mix(vec3(.05,.05,.35),vec3(.55,.05,.55),h/.33) : h<.66? mix(vec3(.55,.05,.55),vec3(.95,.25,.05),(h-.33)/.33) : mix(vec3(.95,.25,.05),vec3(1.,.92,.35),(h-.66)/.34); }\n" +
        sh.fragmentShader.replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
          float d = 1e3; for (int i = 0; i < 4; i++) d = min(d, distance(vWP, uHot[i]));
          float h = clamp(uHeat * 1.25 - d / uReach, 0., 1.);
          float w = smoothstep(.0, .3, h) * smoothstep(0., .2, uHeat);
          diffuseColor.rgb = mix(diffuseColor.rgb, ramp(h) * .3, w * .9);
          totalEmissiveRadiance += ramp(h) * w * (.2 + 1.2 * h);`);
    };
    o.material.needsUpdate = true;
  });
  return u;
}

export const render = (S) => R.render(S.scene, S.camera);
