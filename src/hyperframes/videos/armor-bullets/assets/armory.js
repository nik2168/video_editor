// Procedural models: knight, weapons, mail, pistol. Units are metres, knight faces +z, feet at y = 0.
import * as THREE from "three";

export const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const smooth = (x) => x * x * (3 - 2 * x);
// Smooth interpolation through evenly spaced values, v in 0..1.
const curve = (arr) => (v) => {
  const p = Math.min(0.9999, Math.max(0, v)) * (arr.length - 1), i = Math.floor(p);
  return arr[i] + (arr[i + 1] - arr[i]) * smooth(p - i);
};

// Worn-steel maps: brushed grain, scratches, pits. Grey values drive both roughness and bump.
function wornCanvas(seed) {
  const c = document.createElement("canvas"); c.width = c.height = 1024;
  const g = c.getContext("2d");
  g.fillStyle = "#8c8c8c"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 2600; i++) {
    const v = 110 + hash(i + seed) * 70 | 0;
    g.strokeStyle = `rgba(${v},${v},${v},.16)`; g.lineWidth = 0.6 + hash(i + 3 + seed) * 1.6;
    const x = hash(i + 7 + seed) * 1024, y = hash(i + 11 + seed) * 1024, l = 60 + hash(i + 13 + seed) * 260;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y + (hash(i + 17) - 0.5) * 14); g.stroke();
  }
  for (let i = 0; i < 46; i++) { // cloudy wear
    const x = hash(i + 21 + seed) * 1024, y = hash(i + 23 + seed) * 1024, r = 50 + hash(i + 29) * 160, d = hash(i + 31) > 0.5;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, d ? "rgba(200,200,200,.22)" : "rgba(60,60,60,.22)"); gr.addColorStop(1, "rgba(128,128,128,0)");
    g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
  }
  for (let i = 0; i < 130; i++) { // battle scratches
    g.strokeStyle = `rgba(${hash(i) > 0.5 ? "235,235,235" : "35,35,35"},${0.25 + hash(i + 1) * 0.4})`;
    g.lineWidth = 0.8 + hash(i + 2) * 1.8;
    const x = hash(i + 41 + seed) * 1024, y = hash(i + 43 + seed) * 1024, a = hash(i + 47) * 6.28, l = 20 + hash(i + 53) * 150;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
  for (let i = 0; i < 900; i++) { // pits
    g.fillStyle = `rgba(40,40,40,${0.12 + hash(i + 61) * 0.3})`;
    g.beginPath(); g.arc(hash(i + 67 + seed) * 1024, hash(i + 71 + seed) * 1024, 0.6 + hash(i + 73) * 1.8, 0, 7); g.fill();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
const worn = wornCanvas(3);

export const steelMat = (color = 0xb9bfc6, rough = 0.72) => new THREE.MeshStandardMaterial({ color, metalness: 1, roughness: rough, roughnessMap: worn, bumpMap: worn, bumpScale: 0.9 });
const brass = new THREE.MeshStandardMaterial({ color: 0xc69a4a, metalness: 1, roughness: 0.42 });
const leather = new THREE.MeshStandardMaterial({ color: 0x4a2c18, roughness: 0.7 });
const blackout = new THREE.MeshStandardMaterial({ color: 0x08090b, roughness: 0.9 });
const cloth = new THREE.MeshStandardMaterial({ color: 0x2b2f38, roughness: 0.95 });
// Mail stands in for real rings where the arm is small on screen: dark steel under a heavy bump.
const mailMat = new THREE.MeshStandardMaterial({ color: 0x6f757c, metalness: 1, roughness: 0.62, roughnessMap: worn, bumpMap: worn, bumpScale: 2.4 });
const capeMat = new THREE.MeshStandardMaterial({ color: 0x15171c, roughness: 0.97, side: THREE.DoubleSide });

// A surface from a function (u, v) -> [x, y, z]; closed joins the u seam.
function grid(nu, nv, f, closed = false) {
  const pos = [], uv = [], idx = [], row = nu + 1;
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const u = i / nu, v = j / nv;
    pos.push(...f(closed && i === nu ? 0 : u, v)); uv.push(u * 2, v);
  }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
    const a = j * row + i, b = a + 1, c = a + row, d = c + 1;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals();
  if (closed) { // average the seam so no line shows
    const n = g.attributes.normal;
    for (let j = 0; j <= nv; j++) {
      const a = j * row, b = a + nu;
      const v = new THREE.Vector3(n.getX(a) + n.getX(b), n.getY(a) + n.getY(b), n.getZ(a) + n.getZ(b)).normalize();
      n.setXYZ(a, v.x, v.y, v.z); n.setXYZ(b, v.x, v.y, v.z);
    }
  }
  return g;
}
const mesh = (geo, mat, parent, pos, shadow = true) => {
  const m = new THREE.Mesh(geo, mat); m.castShadow = shadow; m.receiveShadow = true;
  if (pos) m.position.set(...pos);
  if (parent) parent.add(m);
  return m;
};
const lathe = (pts, seg = 48) => new THREE.LatheGeometry((pts[0][1] > pts.at(-1)[1] ? [...pts].reverse() : pts).map(([r, y]) => new THREE.Vector2(r, y)), seg);
const ball = (r = 1, a = 40, b = 28) => new THREE.SphereGeometry(r, a, b);
function tube(points, r, closed, mat, parent) {
  const c = new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p)), closed);
  return mesh(new THREE.TubeGeometry(c, Math.max(48, points.length * 3), r, 8, closed), mat, parent);
}

// Torso section: a rounded oval, deeper at the front.
const CH = { y0: 1.02, y1: 1.47 };
// v = 0 at the waist, 1 at the shoulders. A real cuirass pinches at the waist and carries its width
// up to the chest; the old curves bulged in the middle, which is what read as a balloon.
const halfW = curve([0.126, 0.147, 0.186, 0.214, 0.228, 0.221]);
const front = curve([0.090, 0.111, 0.146, 0.172, 0.179, 0.150]);
const back = curve([0.080, 0.090, 0.107, 0.121, 0.130, 0.120]);
function section(ang, v, grow = 0) {
  const c = Math.cos(ang), s = Math.sin(ang), p = 0.78;
  const x = (halfW(v) + grow) * Math.sign(c) * Math.abs(c) ** p;
  const z = ((s > 0 ? front(v) : back(v)) + grow) * Math.sign(s) * Math.abs(s) ** p;
  // Tapul: the medial ridge, strongest over the chest but still present down at the waist.
  const ridge = s > 0 ? 0.023 * Math.exp(-((x / 0.040) ** 2)) * (0.38 + 0.62 * Math.sin(Math.PI * Math.min(1, v * 1.08))) : 0;
  // Fluting: shallow grooves fanning off the ridge. Only on plate (grow >= 0), so the body and the
  // mail pad underneath stay smooth. This is what gives highlights something to run along in macro.
  const flute = s > 0 && grow >= 0 ? 0.0055 * Math.cos(ang * 9) * Math.exp(-((x / 0.165) ** 2)) * (1 - Math.exp(-((x / 0.055) ** 2))) * Math.sin(Math.PI * Math.min(1, v * 1.15)) : 0;
  return [x, z + ridge + flute];
}
const chestPoint = (ang, y, grow = 0) => { const v = (y - CH.y0) / (CH.y1 - CH.y0), [x, z] = section(ang, v, grow); return [x, y, z]; };
const cuirassGeo = (grow = 0, n = 192) => grid(n, 96, (u, v) => { const [x, z] = section(u * Math.PI * 2, v, grow); return [x, CH.y0 + v * (CH.y1 - CH.y0), z]; }, true);

// A point on the chest, in knight space, for aiming at: ang = PI/2 is dead centre.
export const chestAt = (ang, y) => new THREE.Vector3(...chestPoint(ang, y));

// Plate shader: two dents (displaced vertices with matching normals), a torn hole with a hot rim, and a ghost fade.
export function plateMaterial() {
  const m = steelMat(0xc4cad0, 0.66);
  const U = {
    uDent: { value: [new THREE.Vector4(0, 0, 9, 0.05), new THREE.Vector4(0, 0, 9, 0.03)] },
    uDepth: { value: [0, 0] },
    uHole: { value: new THREE.Vector4(0, 0, 9, 0) },
    uHeat: { value: 0 },
  };
  m.userData.U = U;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader
      .replace("#include <common>", `#include <common>
        uniform vec4 uDent[2]; uniform float uDepth[2]; varying vec3 vObj;`)
      .replace("#include <beginnormal_vertex>", `#include <beginnormal_vertex>
        for (int i = 0; i < 2; i++) { vec3 dd = position - uDent[i].xyz; float s2 = uDent[i].w * uDent[i].w;
          objectNormal -= 2. * uDepth[i] * exp(-dot(dd, dd) / s2) * dd / s2; }`)
      .replace("#include <begin_vertex>", `#include <begin_vertex>
        vObj = position;
        for (int i = 0; i < 2; i++) { vec3 dd = position - uDent[i].xyz;
          transformed -= normalize(normal) * uDepth[i] * exp(-dot(dd, dd) / (uDent[i].w * uDent[i].w)); }`);
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", `#include <common>
        uniform vec4 uHole; uniform float uHeat; varying vec3 vObj;`)
      .replace("#include <clipping_planes_fragment>", `#include <clipping_planes_fragment>
        vec3 hv = vObj - uHole.xyz; float hd = length(hv);
        float ha = atan(hv.y, hv.x + 1e-6); float hr = uHole.w * (1. + .22 * sin(ha * 7.) + .12 * sin(ha * 13. + 1.));
        if (uHole.w > 0. && hd < hr) discard;`)
      .replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
        float rimd = max(hd - hr, 0.);
        totalEmissiveRadiance += uHeat * (vec3(3.2, 1., .14) * exp(-rimd / .0028) + vec3(.55, .09, .01) * exp(-rimd / .011));`);
  };
  return m;
}

// The chest under the plate, seen when the steel ghosts away: a bruise from the mace, a hot glow from the bullet.
export function bodyMaterial() {
  const m = new THREE.MeshStandardMaterial({ color: 0xd9a487, roughness: 0.6 });
  const U = { uB: { value: new THREE.Vector4(0, 0, 9, 0.05) }, uBAmt: { value: 0 }, uW: { value: new THREE.Vector4(0, 0, 9, 0.03) }, uWAmt: { value: 0 } };
  m.userData.U = U;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vObj;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvObj = position;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nuniform vec4 uB, uW; uniform float uBAmt, uWAmt; varying vec3 vObj;")
      .replace("#include <color_fragment>", `#include <color_fragment>
        vec3 bd = vObj - uB.xyz; float bg = exp(-dot(bd, bd) / (uB.w * uB.w));
        float ax = abs(vObj.x), py = vObj.y - 1.27 - .24 * ax * ax / .04;
        float pec = exp(-pow(py / .012, 2.)) * smoothstep(.2, .05, ax);
        float abs_ = exp(-pow(vObj.x / .006, 2.)) * smoothstep(1.42, 1.34, vObj.y);
        diffuseColor.rgb *= 1. - .42 * clamp(pec + abs_, 0., 1.);
        diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.5, .16, .22), vec3(.2, .08, .3), bg), uBAmt * smoothstep(.04, .6, bg));`)
      .replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
        vec3 wd = vObj - uW.xyz; float wg = exp(-dot(wd, wd) / (uW.w * uW.w));
        totalEmissiveRadiance += uWAmt * wg * vec3(7., 1.5, .25);`);
  };
  return m;
}

function band(yTop, yBot, grow0, grow1, a0, a1, mat, parent, flat = 0.82) {
  return mesh(grid(72, 6, (u, v) => {
    const ang = a0 + (a1 - a0) * u, y = yTop + (yBot - yTop) * v, [x, z] = section(ang, 0, grow0 + (grow1 - grow0) * v);
    return [x, y, z * (flat + 0.18)];
  }, a1 - a0 >= 6.28), mat, parent);
}

function rivets(list, r, parent) {
  const geo = ball(r, 10, 8), im = new THREE.InstancedMesh(geo, brass, list.length), d = new THREE.Object3D();
  list.forEach((p, i) => { d.position.set(...p); d.updateMatrix(); im.setMatrixAt(i, d.matrix); });
  im.castShadow = false; parent.add(im); return im;
}

function arm(side, steel, parent) {
  const sh = new THREE.Group(); sh.position.set(side * 0.262, 1.415, -0.005); parent.add(sh);
  // Pauldron: dome plus stacked lames, tipped out over the shoulder.
  const pd = new THREE.Group(); pd.rotation.z = side * -0.38; pd.position.y = 0.012; pd.scale.setScalar(1.02); sh.add(pd);
  const cap = mesh(new THREE.SphereGeometry(0.132, 40, 20, 0, 6.2832, 0, 1.62), steel, pd); cap.scale.set(1, 0.86, 1.1);
  for (let i = 0; i < 3; i++) {
    const r = 0.126 - i * 0.003, y = -0.006 - i * 0.04;
    const l = mesh(lathe([[r - 0.012, y + 0.016], [r, y], [r + 0.004, y - 0.03], [r - 0.002, y - 0.046]]), steel, pd); l.scale.z = 1.1;
    tube(Array.from({ length: 24 }, (_, k) => { const a = k / 24 * 6.2832; return [Math.cos(a) * (r + 0.004), y - 0.044, Math.sin(a) * (r + 0.004) * 1.1]; }), 0.0032, true, steel, pd);
  }
  mesh(lathe([[0.047, 0], [0.053, -0.05], [0.050, -0.125], [0.044, -0.148]]), steel, sh);   // rerebrace, short
  // Mail between rerebrace and couter, as in the reference. The gap is what stops the upper arm
  // reading as one moulded sausage.
  mesh(new THREE.CylinderGeometry(0.0405, 0.0435, 0.165, 20), mailMat, sh, [0, -0.232, 0]);
  const el = new THREE.Group(); el.position.y = -0.3; sh.add(el);
  const cou = mesh(ball(0.052), steel, el); cou.scale.set(1, 0.92, 1.06);
  const wing = mesh(ball(0.066, 32, 16), steel, el, [side * 0.028, 0, -0.012]); wing.scale.set(0.3, 0.92, 1.05);
  // Lames above and below the couter: the articulation gap is what stops the arm reading as one sausage.
  for (const [r, y] of [[0.047, 0.052], [0.046, 0.034], [0.046, -0.038], [0.045, -0.056]])
    mesh(lathe([[r - 0.004, y + 0.012], [r, y], [r + 0.003, y - 0.013]]), steel, el);
  mesh(lathe([[0.043, -0.072], [0.047, -0.1], [0.040, -0.2], [0.033, -0.262]]), steel, el);
  const hand = new THREE.Group(); hand.position.y = -0.31; el.add(hand);
  mesh(lathe([[0.04, 0.05], [0.05, 0.015], [0.058, -0.02], [0.042, -0.03]]), steel, hand);   // steel cuff
  const palm = mesh(ball(0.042, 24, 16), leather, hand, [0, -0.052, 0]); palm.scale.set(0.82, 1.1, 1.05);
  for (let i = 0; i < 3; i++) { const f = mesh(ball(0.036, 20, 10), leather, hand, [0, -0.08 - i * 0.016, 0.012]); f.scale.set(0.95 - i * 0.08, 0.34, 0.95); }
  return { sh, el, hand };
}

function leg(side, steel, parent) {
  const hip = new THREE.Group(); hip.position.set(side * 0.1, 0.98, 0); parent.add(hip);
  mesh(lathe([[0.081, 0.03], [0.086, -0.08], [0.075, -0.28], [0.059, -0.41]]), steel, hip);
  const kn = new THREE.Group(); kn.position.y = -0.46; hip.add(kn);
  const pol = mesh(ball(0.059), steel, kn, [0, 0, 0.012]); pol.scale.set(1, 1.04, 1.1);
  const wing = mesh(ball(0.066, 32, 16), steel, kn, [side * 0.036, 0, 0]); wing.scale.set(0.32, 0.9, 1);
  mesh(lathe([[0.049, -0.03], [0.060, -0.14], [0.049, -0.28], [0.036, -0.42]]), steel, kn);
  // Sabaton: lames that taper to a point out front, the way a gothic foot actually looks.
  const foot = mesh(ball(1, 32, 20), steel, kn, [0, -0.468, 0.03]); foot.scale.set(0.046, 0.042, 0.082);
  for (let i = 0; i < 6; i++) {
    const k = i / 5, r = mesh(ball(1, 24, 10), steel, kn, [0, -0.466 + k * 0.004, 0.072 + i * 0.026]);
    r.scale.set(0.048 * (1 - k * 0.72), 0.042 * (1 - k * 0.6), 0.026);
  }
  return { hip, kn };
}

function helmet(steel, parent) {
  const h = new THREE.Group(); h.position.y = 1.615; parent.add(h);
  const skull = mesh(ball(0.118, 56, 36), steel, h); skull.scale.set(1, 1.1, 1.14);
  // Pointed visor over the face, with a brow, a dark sight slit and breath holes.
  const V = (u, v) => {
    const a = (u - 0.5) * 2.5, y = 0.07 - v * 0.19;
    const R = 0.128 - 0.018 * smooth(Math.abs(v - 0.3) * 1.3);
    const beak = 0.030 * Math.exp(-((a / 0.44) ** 2)) * Math.exp(-(((y + 0.045) / 0.052) ** 2));
    return [Math.sin(a) * R, y, Math.cos(a) * R * 1.12 + beak];
  };
  mesh(grid(72, 44, V), steel, h);
  const S = (u, v) => { const [x, y, z] = V(0.13 + u * 0.74, 0.135 + v * 0.03); return [x * 1.012, y, z + 0.0018]; };
  mesh(grid(48, 3, S), blackout, h, null, false);
  tube(Array.from({ length: 22 }, (_, k) => { const [x, y, z] = V(0.1 + k / 21 * 0.8, 0.1); return [x * 1.03, y, z + 0.003]; }), 0.0052, false, steel, h);
  const holes = [];
  for (const sd of [-1, 1]) for (let r = 0; r < 3; r++) for (let c = 0; c < 5; c++) {
    const [x, y, z] = V(0.5 + sd * (0.12 + c * 0.042), 0.46 + r * 0.075); holes.push([x * 1.016, y, z + 0.0012]);
  }
  const hi = new THREE.InstancedMesh(ball(0.0043, 8, 6), blackout, holes.length), d = new THREE.Object3D();
  holes.forEach((p, i) => { d.position.set(...p); d.updateMatrix(); hi.setMatrixAt(i, d.matrix); }); h.add(hi);
  const chin = mesh(ball(0.1, 40, 24), steel, h, [0, -0.1, 0.012]); chin.scale.set(1, 0.72, 1.12);
  tube(Array.from({ length: 16 }, (_, k) => { const a = -0.9 + k / 15 * 3.2; return [0, Math.sin(a + 0.25) * 0.133 + 0.0, Math.cos(a + 0.25) * 0.139]; }), 0.0088, false, steel, h);
  for (const sd of [-1, 1]) { const p = mesh(new THREE.CylinderGeometry(0.017, 0.019, 0.008, 20), brass, h, [sd * 0.123, 0.002, 0.012]); p.rotation.z = Math.PI / 2; }
  return h;
}

// The knight. opts.plate is the shader material for the chest; other parts share one steel.
export function makeKnight({ tint = 0xb9bfc6, plate = null, bodyMat = null } = {}) {
  const steel = steelMat(tint);
  const root = new THREE.Group();
  const hips = new THREE.Group(); root.add(hips);
  const torso = new THREE.Group(); hips.add(torso);
  const chestMat = plate || steelMat(tint, 0.72);
  const chest = new THREE.Group(); torso.add(chest);
  const cuirass = mesh(cuirassGeo(), chestMat, chest);
  mesh(new THREE.CylinderGeometry(0.06, 0.075, 0.14, 24), cloth, torso, [0, 1.49, 0]);
  const y0 = CH.y0, y1 = CH.y1, loop = (y, g, n = 40) => Array.from({ length: n }, (_, k) => chestPoint(k / n * 6.2832, y, g));
  tube(loop(y0, 0.002), 0.0062, true, steel, chest);
  tube(loop(y1 - 0.002, 0.002), 0.0062, true, steel, chest);
  // Gorget: stepped collar that closes the neck hole.
  const gor = mesh(lathe([[0.16, 0], [0.135, 0.022], [0.095, 0.05], [0.082, 0.082], [0.088, 0.092]]), steel, torso, [0, 1.442, 0.006]); gor.scale.z = 1.04;
  tube(Array.from({ length: 24 }, (_, k) => { const a = k / 24 * 6.2832; return [Math.cos(a) * 0.09, 1.534, 0.006 + Math.sin(a) * 0.094]; }), 0.0052, true, steel, torso);
  // Belt, faulds, tassets.
  band(1.04, 1.002, 0.004, 0.012, 0, 6.2832, leather, torso);
  const buckle = mesh(new THREE.BoxGeometry(0.034, 0.024, 0.010), brass, torso, [0, 1.020, 0.104]); buckle.castShadow = false;
  for (let i = 0; i < 4; i++) band(1.0 - i * 0.044, 0.954 - i * 0.044, 0.012 + i * 0.007, 0.02 + i * 0.007, 0, 6.2832, steel, torso);
  // Tassets: large plates hanging over the thighs, three overlapping lames each so the bottom edge
  // reads as a hard line instead of melting into the hip.
  for (const sd of [-1, 1]) for (let i = 0; i < 3; i++)
    band(0.828 - i * 0.072, 0.754 - i * 0.082, 0.046 + i * 0.016, 0.058 + i * 0.020,
         sd > 0 ? 0.30 : 1.58, sd > 0 ? 1.56 : 2.84, steel, torso, 0.88);
  const rv = [];
  for (let k = 0; k < 18; k++) { const [x, y, z] = chestPoint(0.5 + k / 17 * 2.14, y1 - 0.02, 0.003); rv.push([x, y, z]); }
  for (let i = 0; i < 4; i++) for (const a of [0.9, 2.24]) { const [x, , z] = section(a, 0, 0.012 + i * 0.007 + 0.006); rv.push([x, 0.98 - i * 0.044, z]); }
  rivets(rv, 0.0052, chest);
  const PLV = 0.44;                                   // placard runs from the waist to 44 % up the cuirass
  mesh(grid(160, 34, (u, v) => {
    const vv = v * PLV, [x, z] = section(u * Math.PI * 2, vv, 0.0075);
    return [x, y0 + vv * (y1 - y0), z];
  }, true), chestMat, chest);
  tube(loop(y0 + PLV * (y1 - y0), 0.0075), 0.0058, true, steel, chest);   // its rolled top edge
  const body = bodyMat ? mesh(cuirassGeo(-0.03, 96), bodyMat, torso, null, false) : null;
  const armL = arm(-1, steel, torso), armR = arm(1, steel, torso);
  // Cape off the shoulder blades. Parented to the torso, not the chest, so it survives the mail
  // swap and the ghost fade. Every camera in scene.js sits in front of the knight, so it never
  // covers a beat.
  mesh(grid(64, 40, (u, v) => {
    const a = 4.712 + (u - 0.5) * 2.5;                   // the back arc, shoulder blade to shoulder blade
    const flare = 1 + v * v * 1.55;                      // widens as it falls
    const fold = Math.sin(u * Math.PI * 3) * v * v * 0.012 + Math.sin(u * Math.PI) * v * v * 0.05;
    const [x, z] = section(a, 1, 0.018 + v * 0.03);
    const len = 1.34 - 0.30 * Math.abs(u - 0.5) ** 1.6 * 2;          // longest down the spine, so the hem curves
    return [x * flare, 1.46 - v * len, z * flare - fold - v * 0.06];
  }), capeMat, torso);
  const head = helmet(steel, torso);
  const legL = leg(-1, steel, hips), legR = leg(1, steel, hips);
  return { root, hips, torso, chest, cuirass, body, armL, armR, head, legL, legR, steel };
}

export function makeSword() {
  const g = new THREE.Group(), steel = steelMat(0xe6ebee, 0.5), L = 0.92;
  const W = curve([0.03, 0.028, 0.025, 0.021, 0.015, 0.0]);
  // Diamond-section blade with a fuller groove.
  const blade = mesh(grid(16, 72, (u, v) => {
    const a = u * 6.2832, w = W(v), t = 0.0058 * (1 - v * 0.55), c = Math.cos(a), s = Math.sin(a);
    const x = w * Math.sign(c) * Math.abs(c) ** 1.5, groove = Math.abs(x) < w * 0.26 ? 0.55 : 1;
    return [x, 0.08 + v * L, t * Math.sign(s) * Math.abs(s) ** 1.2 * groove];
  }, true), steel, g);
  const guard = mesh(new THREE.CapsuleGeometry(0.0095, 0.15, 8, 16), brass, g, [0, 0.07, 0]); guard.rotation.z = Math.PI / 2;
  mesh(lathe([[0.013, 0.06], [0.0155, 0], [0.0135, -0.1], [0.012, -0.12]], 20), leather, g);
  mesh(ball(0.024, 20, 16), brass, g, [0, -0.14, 0]);
  g.userData.blade = blade;
  return g;
}

export function makeMace() {
  const g = new THREE.Group(), steel = steelMat(0xb9c0c7, 0.7);
  mesh(lathe([[0.012, -0.32], [0.014, 0.28]], 20), steel, g);
  mesh(lathe([[0.016, -0.34], [0.018, -0.2], [0.016, -0.12]], 20), leather, g);
  mesh(ball(0.02, 20, 14), steel, g, [0, -0.345, 0]);
  const head = new THREE.Group(); head.position.y = 0.3; g.add(head);
  mesh(lathe([[0.016, -0.075], [0.03, -0.06], [0.03, 0.05], [0.014, 0.08]], 24), steel, head);
  const sh = new THREE.Shape(); sh.moveTo(0, -0.07); sh.lineTo(0.02, -0.065); sh.quadraticCurveTo(0.072, -0.02, 0.066, 0.015); sh.quadraticCurveTo(0.05, 0.06, 0.012, 0.08); sh.lineTo(0, 0.08); sh.closePath();
  const fl = new THREE.ExtrudeGeometry(sh, { depth: 0.008, bevelEnabled: true, bevelSize: 0.0022, bevelThickness: 0.0022, bevelSegments: 2, curveSegments: 12 });
  fl.translate(0, 0, -0.004);
  for (let i = 0; i < 7; i++) { const m = mesh(fl, steel, head); m.rotation.y = i / 7 * 6.2832; }
  g.userData.head = head;
  return g;
}

// Origin at the tip, flying along +z... the shaft runs back along -z.
export function makeArrow() {
  const g = new THREE.Group(), L = 0.74;
  const wood = new THREE.MeshStandardMaterial({ color: 0xa97a45, roughness: 0.62 });
  const shaft = mesh(new THREE.CylinderGeometry(0.0048, 0.0048, L, 12), wood, g, [0, 0, -L / 2 - 0.05]); shaft.rotation.x = Math.PI / 2;
  const head = mesh(new THREE.ConeGeometry(0.0085, 0.065, 4), steelMat(0xcfd5da, 0.5), g, [0, 0, -0.0325]); head.rotation.x = Math.PI / 2;
  const socket = mesh(new THREE.CylinderGeometry(0.0062, 0.0075, 0.03, 12), steelMat(0xaab1b8, 0.6), g, [0, 0, -0.075]); socket.rotation.x = Math.PI / 2;
  const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.quadraticCurveTo(0.016, -0.02, 0.018, -0.11); sh.lineTo(0.004, -0.13); sh.lineTo(0, -0.13); sh.closePath();
  const feather = new THREE.MeshStandardMaterial({ color: 0xe8e2d4, roughness: 0.85, side: THREE.DoubleSide });
  for (let i = 0; i < 3; i++) {
    const p = new THREE.Group(); p.rotation.z = i / 3 * 6.2832; p.position.z = -L + 0.09; g.add(p);
    const f = mesh(new THREE.ShapeGeometry(sh), feather, p); f.rotation.x = Math.PI / 2; f.position.x = 0.0044;
  }
  return g;
}

// Bullet with its nose along +z, origin at the nose.
export function makeBullet() {
  const g = new THREE.Group(), pts = [];
  for (let i = 0; i <= 18; i++) { const k = i / 18; pts.push([0.0045 * Math.sin(k * Math.PI / 2) ** 0.72, -k * 0.0115]); }
  pts.push([0.0045, -0.019], [0.0042, -0.0195], [0, -0.0195]);
  const m = mesh(lathe(pts, 40), new THREE.MeshStandardMaterial({ color: 0xc8703a, metalness: 1, roughness: 0.3 }), g, null, false);
  m.rotation.x = Math.PI / 2;
  return g;
}

// Pistol in side view, built from bevelled profiles. Origin at the muzzle, barrel along +z.
export function makePistol() {
  const g = new THREE.Group(), inner = new THREE.Group(); g.add(inner);
  inner.rotation.y = -Math.PI / 2; // profile runs along x, muzzle at x = 0 facing +x after rotation
  const dark = new THREE.MeshStandardMaterial({ color: 0x3c4049, metalness: 0.85, roughness: 0.34 });
  const poly = new THREE.MeshStandardMaterial({ color: 0x2a2d34, metalness: 0.2, roughness: 0.5 });
  const prof = (pts, depth, mat, z = 0) => {
    const s = new THREE.Shape(); s.moveTo(...pts[0]); pts.slice(1).forEach((p) => s.lineTo(...p)); s.closePath();
    const e = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: true, bevelSize: 0.0022, bevelThickness: 0.0022, bevelSegments: 3 });
    e.translate(0, 0, -depth / 2 + z); return mesh(e, mat, inner);
  };
  prof([[0, 0.012], [-0.178, 0.012], [-0.182, 0.0], [-0.182, -0.016], [0, -0.016]], 0.021, dark);
  prof([[-0.008, -0.018], [-0.168, -0.018], [-0.176, -0.03], [-0.208, -0.128], [-0.156, -0.136], [-0.13, -0.046], [-0.05, -0.046], [-0.008, -0.032]], 0.022, poly);
  const tg = mesh(new THREE.TorusGeometry(0.024, 0.0034, 10, 28, Math.PI), poly, inner, [-0.1, -0.046, 0]); tg.rotation.z = Math.PI; tg.scale.x = 1.15;
  for (let i = 0; i < 9; i++) { const b = mesh(new THREE.BoxGeometry(0.0022, 0.02, 0.0264), blackout, inner, [-0.15 - i * 0.0036, -0.002, 0], false); b.castShadow = false; }
  mesh(new THREE.BoxGeometry(0.009, 0.006, 0.005), dark, inner, [-0.012, 0.0155, 0]);
  mesh(new THREE.BoxGeometry(0.009, 0.006, 0.016), dark, inner, [-0.168, 0.0155, 0]);
  const bore = mesh(new THREE.CylinderGeometry(0.0052, 0.0052, 0.012, 20), blackout, inner, [0.0015, -0.003, 0], false); bore.rotation.z = Math.PI / 2;
  const lip = mesh(new THREE.TorusGeometry(0.0062, 0.0014, 8, 24), dark, inner, [0.0028, -0.003, 0], false); lip.rotation.y = Math.PI / 2;
  return g;
}

// Mail shirt on a padded body: real rings on the chest, so a macro shot holds up. Returns rings data for the arrow burst.
export function makeMail() {
  const g = new THREE.Group();
  const pad = mesh(cuirassGeo(-0.004, 96), new THREE.MeshStandardMaterial({ color: 0x6d5a44, roughness: 0.95 }), g);
  pad.scale.set(1, 1, 1);
  const sp = 0.0136, ring = new THREE.TorusGeometry(0.0084, 0.00145, 6, 14);
  const list = [];
  for (let row = 0; ; row++) {
    const y = 1.05 + row * sp * 0.62; if (y > 1.45) break;
    const v = (y - CH.y0) / (CH.y1 - CH.y0);
    for (let a = 0.12; a < 3.02; a += sp / 0.2) {
      const ang = a + (row % 2) * sp / 0.4, [x, z] = section(ang, v, 0.004);
      list.push({ x, y, z, ang, tilt: row % 2 ? 0.62 : -0.62, row });
    }
  }
  const im = new THREE.InstancedMesh(ring, new THREE.MeshStandardMaterial({ color: 0xc4c9cf, metalness: 1, roughness: 0.38 }), list.length);
  im.castShadow = false; im.frustumCulled = false; g.add(im);
  g.userData.rings = { im, list };
  return g;
}
