// Bright stylised desert (Yoin look): flat sand site at the origin, dunes further out, the Nile + green banks + palms behind (-z).
// blocks(color) = a stone material with world-space mortar lines, so any box/frustum reads as built from blocks.
import * as THREE from "three";
import { V, hash, sm } from "./util.js";

const dune = (x, z) => Math.sin(x * 0.021 + Math.sin(z * 0.013) * 2) * 0.5 + Math.sin(z * 0.034 + x * 0.011) * 0.35 + Math.sin(x * 0.07 - z * 0.05) * 0.12;

export async function desertWorld(renderer, { hdri = "kloofendal_43d_clear_puresky.jpg", site = 70, nileZ = -150, sunDir = V(-0.55, 0.62, 0.45), shadow = 42 } = {}) {
  const scene = new THREE.Scene(); scene.fog = new THREE.Fog(0xf0dcb4, 260, 1400);
  const env = await new THREE.TextureLoader().loadAsync("assets/hdri2/" + hdri); env.mapping = THREE.EquirectangularReflectionMapping; env.colorSpace = THREE.SRGBColorSpace;
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromEquirectangular(env).texture; scene.background = env; scene.backgroundIntensity = 1.1; scene.environmentIntensity = 1.0; pm.dispose();

  const river = (z) => sm(26, 14, Math.abs(z - nileZ));               /* 1 in the water */
  const bank = (z) => sm(48, 30, Math.abs(z - nileZ));                /* 1 on the green strip */
  const hgt = (x, z) => { const r = Math.hypot(x, z); return dune(x, z) * 7 * sm(site, site * 2.2, r) * (1 - bank(z)) - 2.2 * river(z) + 0.4 * bank(z) * (1 - river(z)); };

  /* ground: vertex colours (sand, wet bank, grass) */
  const G = new THREE.PlaneGeometry(2400, 2400, 360, 360).rotateX(-Math.PI / 2), a = G.attributes.position, col = [];
  const sand = new THREE.Color(0xf0c27e), sand2 = new THREE.Color(0xe0a862), grass = new THREE.Color(0x7fae45), mud = new THREE.Color(0x8d7650), c = new THREE.Color();
  for (let i = 0; i < a.count; i++) { const x = a.getX(i), z = a.getZ(i); a.setY(i, hgt(x, z));
    c.copy(sand).lerp(sand2, 0.5 + 0.5 * Math.sin(x * 0.05 + z * 0.08) * Math.sin(z * 0.03)); c.lerp(grass, bank(z) * (1 - river(z)) * (0.8 + 0.2 * hash(i))); c.lerp(mud, river(z)); col.push(c.r, c.g, c.b); }
  G.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); G.computeVertexNormals();
  const gm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95 });
  gm.onBeforeCompile = (s) => {   /* fine wind ripples in the sand */
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vW;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vW;").replace("#include <color_fragment>", "#include <color_fragment>\n diffuseColor.rgb *= 0.94 + 0.06 * sin(vW.x * 2.3 + sin(vW.z * 0.9) * 2.5);"); };
  const ground = new THREE.Mesh(G, gm); ground.receiveShadow = true; scene.add(ground);

  /* the Nile */
  const water = new THREE.Mesh(new THREE.PlaneGeometry(2400, 30).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x2a8fb0, roughness: 0.08, metalness: 0.1, envMapIntensity: 1.4 }));
  water.position.set(0, -0.6, nileZ); scene.add(water);

  /* palms on both banks: curved trunk + drooping fronds, instanced */
  const palms = new THREE.Group(); scene.add(palms);
  const trunkG = new THREE.CylinderGeometry(0.16, 0.26, 7, 7, 6).translate(0, 3.5, 0), tp = trunkG.attributes.position;
  for (let i = 0; i < tp.count; i++) { const y = tp.getY(i); tp.setX(i, tp.getX(i) + 0.05 * y * y / 7); } trunkG.computeVertexNormals();
  const frondG = new THREE.ConeGeometry(0.55, 3.4, 4, 1).rotateZ(-Math.PI / 2).translate(1.7, 0, 0).scale(1, 0.25, 1);
  const N = 140, tm = new THREE.InstancedMesh(trunkG, new THREE.MeshStandardMaterial({ color: 0x8a6a45, roughness: 1, flatShading: true }), N), fm = new THREE.InstancedMesh(frondG, new THREE.MeshStandardMaterial({ color: 0x3f8f2f, roughness: 0.9, flatShading: true }), N * 8);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
  for (let i = 0; i < N; i++) {
    const side = i % 2 ? 1 : -1, x = (hash(i + 1) - 0.5) * 900, z = nileZ + side * (19 + 22 * hash(i + 7)), k = 0.8 + 0.5 * hash(i + 3), y = hgt(x, z) - 0.2, top = 7 * k;
    M.compose(V(x, y, z), Q.setFromEuler(E.set(0, hash(i + 5) * 6.28, 0)), V(k, k, k)); tm.setMatrixAt(i, M);
    for (let f = 0; f < 8; f++) { M.compose(V(x + 0.05 * 7 * k, y + top, z), Q.setFromEuler(E.set(0, f / 8 * 6.28 + hash(i), -0.35 - 0.25 * hash(i * 8 + f), "YXZ")), V(k, k, k)); fm.setMatrixAt(i * 8 + f, M); }
  }
  tm.castShadow = fm.castShadow = true; palms.add(tm, fm);

  /* light */
  const sun = new THREE.DirectionalLight(0xfff0d6, 4.2); sun.position.copy(sunDir.clone().normalize().multiplyScalar(120)); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.03;
  Object.assign(sun.shadow.camera, { left: -shadow, right: shadow, top: shadow, bottom: -shadow, near: 1, far: 320 });
  const hemi = new THREE.HemisphereLight(0xcfe3ff, 0xd7b483, 1.7);
  scene.add(sun, sun.target, hemi);
  return { scene, sun, hemi, hgt, ground, water, palms };
}

/* stone blocks: world-space mortar lines (course height ch, block length bl); top faces get a joint grid too */
export function blocks(color, { ch = 0.5, bl = 1.1, rough = 0.9, line = 0.55 } = {}) {
  const m = new THREE.MeshStandardMaterial({ color, roughness: rough, flatShading: true });
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vW; varying vec3 vNw;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvec4 bw = vec4(position, 1.); vec3 bn = normal;\n#ifdef USE_INSTANCING\nbw = instanceMatrix * bw; bn = mat3(instanceMatrix) * bn;\n#endif\nvW = (modelMatrix * bw).xyz; vNw = normalize(mat3(modelMatrix) * bn);");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
varying vec3 vW; varying vec3 vNw; float bh(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }`).replace("#include <color_fragment>", `#include <color_fragment>
{ float row = floor(vW.y / ${ch.toFixed(3)}); float u = abs(vNw.x) > abs(vNw.z) ? vW.z : vW.x; u += row * ${(bl * 0.5).toFixed(3)};
  float jy = smoothstep(0.035, 0.0, abs(fract(vW.y / ${ch.toFixed(3)}) - 0.5) - 0.465), jx = smoothstep(0.03, 0.0, abs(fract(u / ${bl.toFixed(3)}) - 0.5) - 0.47);
  float top = step(0.85, vNw.y); if (top > 0.5) { jy = smoothstep(0.03, 0.0, abs(fract(vW.x / ${bl.toFixed(3)}) - 0.5) - 0.47); jx = smoothstep(0.03, 0.0, abs(fract(vW.z / ${bl.toFixed(3)}) - 0.5) - 0.47); }
  float id = bh(vec2(floor(u / ${bl.toFixed(3)}), row)); diffuseColor.rgb *= (0.88 + 0.2 * id) * (1. - ${line.toFixed(2)} * max(jy, jx)); }`);
  };
  return m;
}

/* square frustum: base half-width b, top half-width t, height h (apex when t = 0) */
export function frustum(b, t, h) { const g = new THREE.CylinderGeometry(t * Math.SQRT2, b * Math.SQRT2, h, 4, 1).rotateY(Math.PI / 4).translate(0, h / 2, 0); return g.toNonIndexed(); }
