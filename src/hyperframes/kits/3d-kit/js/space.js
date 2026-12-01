// black-hole-hands: everything in space. Scene units = the girl's metres (she is 1.7 tall at the origin, facing +Z, her right = -X).
// The galaxy is built in light years in its own frame (core at 0, the Sun at +X 26,000 ly, north = +Y) and placed by main.js each frame.
// Display sizes: the Sun and the black hole are magnified by the same factor (BH_R / SUN_R = 18.3, the real horizon / Sun ratio).
import * as THREE from "three";
import { Line2 } from "three/addons/lines/Line2.js";
import { LineGeometry } from "three/addons/lines/LineGeometry.js";
import { LineMaterial } from "three/addons/lines/LineMaterial.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const h = (n) => { const s = Math.sin(n * 91.7 + 0.3) * 43758.5453; return s - Math.floor(s); };
const gauss = (n) => { const u = Math.max(1e-6, h(n)), v = h(n + 0.5); return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.2831853 * v); };
const TL = new THREE.TextureLoader();
const tex = (f) => { const t = TL.load(`assets/${f}`); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
function canvasTex(w, hh, draw) { const c = document.createElement("canvas"); c.width = w; c.height = hh; draw(c.getContext("2d"), w, hh); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const glowTex = (stops) => canvasTex(256, 256, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([o, c]) => r.addColorStop(o, c)); g.fillStyle = r; g.fillRect(0, 0, w, w); });
const additive = { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false };
const BB_VS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`;

// ------------------------------------------------------------------ background: faint far stars (follow the camera, never in front of anything)
export function farStars(n = 4000) {
  const p = new Float32Array(n * 3), c = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { const u = h(i * 3.1) * 2 - 1, a = h(i * 7.7 + 1) * 6.2831853, r = Math.sqrt(1 - u * u), b = 0.15 + 0.85 * h(i + 0.37) ** 4, w = h(i + 5.5);
    p.set([r * Math.cos(a), u, r * Math.sin(a)], i * 3); c.set([b * (0.9 + 0.1 * w), b * 0.95, b * (1.05 - 0.15 * w)], i * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("color", new THREE.BufferAttribute(c, 3));
  const m = new THREE.PointsMaterial({ size: 2.2, sizeAttenuation: false, vertexColors: true, transparent: true, depthWrite: false, depthTest: true, fog: false });
  const s = new THREE.Points(g, m); s.frustumCulled = false; s.renderOrder = -10; return s;
}

// ------------------------------------------------------------------ the Milky Way (ly, galactic frame), after the NASA/JPL-Caltech map (R. Hurt, Spitzer GLIMPSE):
// a warm bulge and a long central bar (about 27,000 ly, ~28 deg to the Sun-centre line), two major arms that leave the bar ends (Scutum-Centaurus, Perseus),
// two minor arms (Norma-Outer, Sagittarius-Carina), pitch ~12.5 deg so each winds about once, and the Orion Spur: the short arm the Sun sits in, 26,000 ly out.
function galaxy(N = 170000) {
  const P = new Float32Array(N * 3), C = new Float32Array(N * 3), S = new Float32Array(N);
  const PITCH = Math.tan(THREE.MathUtils.degToRad(12.5)), BAR = THREE.MathUtils.degToRad(28), R0 = 10500;
  const ARMS = [[0.0, 0.34], [Math.PI, 0.34], [Math.PI / 2, 0.16], [Math.PI * 1.5, 0.16]];
  const spur = (th) => { const r = 26000 * Math.exp(PITCH * th); return [r * Math.cos(th), r * Math.sin(th)]; };   /* Orion Spur: through the Sun at (+26,000 ly, 0) */
  const armTheta = (r, off) => off + Math.log(r / R0) / PITCH;
  for (let i = 0; i < N; i++) {
    const u = h(i * 1.37 + 0.11); let x, y, z, cr, cg, cb, s = 1;
    if (u < 0.10) {   // bulge: warm, round, a little flattened
      const r = Math.abs(gauss(i + 1)) * 2600 + 120, ct = h(i + 2) * 2 - 1, a = h(i + 3) * 6.2831853, st = Math.sqrt(1 - ct * ct);
      x = r * st * Math.cos(a); z = r * st * Math.sin(a); y = r * ct * 0.62; const w = h(i + 4); cr = 1.0; cg = 0.78 + 0.1 * w; cb = 0.46 + 0.12 * w; s = 1 + 1.2 * h(i + 5);
    } else if (u < 0.24) {   // bar
      const L = Math.max(-13500, Math.min(13500, gauss(i + 6) * 7000)), wd = gauss(i + 7) * 1100; x = L * Math.cos(BAR) - wd * Math.sin(BAR); z = L * Math.sin(BAR) + wd * Math.cos(BAR); y = gauss(i + 8) * 500;
      cr = 1.0; cg = 0.8; cb = 0.5;
    } else if (u < 0.26) {   // the Orion Spur
      const th = (h(i + 21) - 0.55) * 0.75, [sx, sz] = spur(th), o2 = gauss(i + 22) * 1100; x = sx + o2 * Math.cos(th); z = sz + o2 * Math.sin(th); y = gauss(i + 23) * 250;
      const w = h(i + 24); if (h(i + 25) < 0.06) { cr = 1.0; cg = 0.42; cb = 0.62; s = 2.2; } else { cr = 0.6 + 0.2 * w; cg = 0.76 + 0.12 * w; cb = 1.0; s = 1 + 1.4 * h(i + 26) ** 3; }
    } else if (u < 0.76) {   // arms
      const k = h(i + 9); let acc = 0, arm = ARMS[0]; for (const A of ARMS) { acc += A[1]; if (k * 1.0 <= acc) { arm = A; break; } }
      const r = Math.min(54000, R0 + -Math.log(Math.max(1e-6, h(i + 10))) * 15000), th = armTheta(r, arm[0]) + BAR, sc = 0.07 + 0.05 * h(i + 11);
      const off = gauss(i + 12) * r * sc, th2 = th + off / r; x = r * Math.cos(th2); z = r * Math.sin(th2); y = gauss(i + 13) * (180 + 0.004 * r);
      const hii = h(i + 14) < 0.06, w = h(i + 15);
      if (hii) { cr = 1.0; cg = 0.42; cb = 0.62; s = 2.2; } else { cr = 0.58 + 0.22 * w; cg = 0.75 + 0.13 * w; cb = 1.0; s = 1 + 1.6 * h(i + 16) ** 3; }
    } else {   // old thin disk: everywhere, neutral
      const r = Math.min(54000, 1500 - Math.log(Math.max(1e-6, h(i + 17))) * 9500), a = h(i + 18) * 6.2831853; x = r * Math.cos(a); z = r * Math.sin(a); y = gauss(i + 19) * 420;
      const w = h(i + 20); cr = 1.0; cg = 0.93 - 0.06 * w; cb = 0.82 - 0.1 * w; s = 0.8;
    }
    P.set([x, y, z], i * 3); C.set([cr, cg, cb], i * 3); S[i] = s;
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("color", new THREE.BufferAttribute(C, 3)); g.setAttribute("aSize", new THREE.BufferAttribute(S, 1));
  const mat = new THREE.ShaderMaterial({ ...additive, uniforms: { uOp: { value: 0 }, uPix: { value: 1.6 }, uGain: { value: 0.55 }, uRot: { value: 0 }, uNear: { value: 0.06 }, uFly: { value: 0 } },
    vertexShader: `attribute float aSize; attribute vec3 color; varying vec3 vC; varying float vA; uniform float uOp, uPix, uGain, uRot, uNear, uFly;
      void main(){ float c = cos(uRot), s = sin(uRot); vec3 p = vec3(c * position.x + s * position.z, position.y, -s * position.x + c * position.z);
        float rr = length(p.xz); p.xz *= 1. + uFly * smoothstep(3000., 50000., rr) * 1.3;   /* visible mass only: the outer disk flies apart */
        vec4 mv = modelViewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mv; float d = -mv.z;
        gl_PointSize = clamp(aSize * uPix, 1., 5.); vC = color * uGain; vA = uOp * (1. - .4 * uFly) * smoothstep(uNear * .4, uNear, d); }`,
    fragmentShader: `varying vec3 vC; varying float vA; void main(){ float r = length(gl_PointCoord - .5); float a = smoothstep(.5, .0, r); gl_FragColor = vec4(vC * a * vA, 1.); }` });
  const pts = new THREE.Points(g, mat); pts.frustumCulled = false;
  // the smooth light under the stars: one painted disk (bulge, bar, arms, dust lanes), seen face-on in the galactic plane
  const SZ = 2048, EXT = 56000, px = (v) => SZ / 2 + (v / EXT) * (SZ / 2);
  const lightT = canvasTex(SZ, SZ, (g2) => {
    g2.fillStyle = "#000"; g2.fillRect(0, 0, SZ, SZ); g2.globalCompositeOperation = "lighter";
    const blob = (x, z, r, col) => { const gr = g2.createRadialGradient(px(x), px(z), 0, px(x), px(z), r / EXT * SZ / 2); gr.addColorStop(0, col); gr.addColorStop(1, "rgba(0,0,0,0)"); g2.fillStyle = gr; g2.beginPath(); g2.arc(px(x), px(z), r / EXT * SZ / 2, 0, 6.2832); g2.fill(); };
    blob(0, 0, 52000, "rgba(70,70,80,0.35)");
    for (let k = 0; k < 2000; k++) { const A = ARMS[k % 4], r = R0 + (k / 2000) ** 0.8 * 43000, th = armTheta(r, A[0]) + BAR + gauss(k + 50) * 0.035; const w = A[1] > 0.2 ? 1 : 0.5;
      blob(r * Math.cos(th), r * Math.sin(th), 1700 + 0.05 * r, `rgba(70,110,225,${(0.06 * w * (1 - r / 60000)).toFixed(3)})`);
      if (k % 9 === 0) blob(r * Math.cos(th + 0.03), r * Math.sin(th + 0.03), 700, `rgba(255,90,140,${(0.16 * w).toFixed(3)})`); }   /* pink star-forming knots along the arms */
    for (let k = 0; k < 120; k++) { const [sx, sz] = spur((k / 119 - 0.55) * 0.75); blob(sx, sz, 1500, "rgba(70,110,225,0.035)"); }
    for (let k = 0; k < 60; k++) { const L = (k / 59 - 0.5) * 2 * 13500; blob(L * Math.cos(BAR), L * Math.sin(BAR), 2500, "rgba(255,175,90,0.15)"); }
    blob(0, 0, 6000, "rgba(255,190,115,0.4)"); blob(0, 0, 2600, "rgba(255,232,200,0.8)");
    g2.globalCompositeOperation = "source-over"; g2.lineCap = "round";
    for (const A of ARMS) { g2.beginPath(); for (let r = R0 * 1.05; r < 46000; r += 300) { const th = armTheta(r, A[0]) + BAR - 0.13, X = px(r * Math.cos(th)), Z = px(r * Math.sin(th)); r < R0 * 1.2 ? g2.moveTo(X, Z) : g2.lineTo(X, Z); }
      g2.strokeStyle = A[1] > 0.2 ? "rgba(20,8,0,0.5)" : "rgba(20,8,0,0.3)"; g2.lineWidth = 9; g2.stroke(); }   /* dust lanes on the inner edge of the major arms */
  });
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(2 * EXT, 2 * EXT), new THREE.MeshBasicMaterial({ map: lightT, ...additive, opacity: 0, side: THREE.DoubleSide, fog: false, toneMapped: true }));
  plane.rotation.x = -Math.PI / 2;
  const root = new THREE.Group(); root.add(plane, pts);
  return { root, pts, plane, mat };
}

// ------------------------------------------------------------------ the black hole, ray-traced per pixel (the look of NASA Goddard's 2019 visualisation, J. Schnittman):
// every pixel's light ray is bent by a Schwarzschild hole (d2x = -1.5 h^2 x / r^5, units of the Schwarzschild radius Rs) until it falls in, escapes,
// or crosses the thin accretion disk (ISCO 3 Rs -> 5.4 Rs). That gives, with no painting: the far side of the disk lifted over the top and folded under
// the bottom, the thin photon ring at the shadow's edge, and the side spinning toward us far brighter than the other (Doppler beaming + redshift).
// `r` (update) = the radius of the DARK SHADOW on screen (2.6 Rs), which is what the eye reads as "the black hole" and what the row of 18 Suns spans.
const SHADOW = 2.598, RB = 7.0;
export function blackHole() {
  const g = new THREE.Group();
  const horizon = new THREE.Mesh(new THREE.SphereGeometry(0.965, 64, 48), new THREE.MeshBasicMaterial({ color: 0x000000 })); horizon.renderOrder = 1;   /* the shadow: hides what is behind */
  const U = { uC: { value: V(0, 0, 0) }, uN: { value: V(0, 1, 0) }, uS: { value: 1 }, uT: { value: 0 }, uOp: { value: 1 }, uPV: { value: new THREE.Matrix4() } };
  const disk = new THREE.Mesh(new THREE.PlaneGeometry(2 * RB / SHADOW, 2 * RB / SHADOW), new THREE.ShaderMaterial({ ...additive, depthTest: true, uniforms: U,
    vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `varying vec3 vW; uniform vec3 uC, uN; uniform float uS, uT, uOp; uniform mat4 uPV;
      const float RIN = 3.0, ROUT = 5.4, RB = ${RB.toFixed(1)};
      float hash(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
      float noise(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f);
        return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
                   mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
      vec4 emit(vec3 p, vec3 v){   /* light of the disk at p, seen along the ray v (camera -> scene) */
        float rho = length(p); vec3 e1 = normalize(cross(uN, vec3(.3, .1, 1.))), e2 = cross(uN, e1);
        float ph = atan(dot(p, e2), dot(p, e1)), om = .9 * pow(RIN / rho, 1.5), a = ph - om * uT + log(rho) * 1.3;   /* Kepler: the inner gas laps the outer */
        float n = noise(vec3(rho * 2.6, cos(a) * 2.2, sin(a) * 2.2)) * .6 + noise(vec3(rho * 6.5, cos(a) * 5., sin(a) * 5.) + 7.) * .4;
        float edge = smoothstep(RIN, RIN + .35, rho) * (1. - smoothstep(ROUT * .72, ROUT, rho));
        float prof = pow(RIN / rho, 1.6) * edge, streak = .3 + 1.5 * n * n;
        vec3 tang = normalize(cross(uN, p)); float beta = sqrt(.5 / rho), gam = 1. / sqrt(1. - beta * beta);
        float gsh = sqrt(1. - 1. / rho) / (gam * (1. + beta * dot(tang, normalize(v))));   /* Doppler x gravitational redshift */
        float I = prof * streak * pow(gsh, 2.7) * 3.2;
        vec3 col = mix(vec3(1., .34, .06), vec3(1., .7, .32), clamp(I * .6, 0., 1.)); col = mix(col, vec3(1., .95, .86), clamp(I * .2 - .25, 0., 1.));
        return vec4(col * I, .93 * edge * (.5 + .5 * n)); }
      void main(){
        vec3 o = (cameraPosition - uC) / uS, d = normalize(vW - cameraPosition);
        float b = dot(o, d), c = dot(o, o) - RB * RB, disc = b * b - c; if (disc < 0.) discard;
        vec3 x = o + d * max(0., -b - sqrt(disc)), v = d; vec3 hv = cross(x, v); float h2 = dot(hv, hv);
        vec3 col = vec3(0.), hit = vec3(0.); float tr = 1., got = 0.;
        for (int i = 0; i < 150; i++) {
          float r2 = dot(x, x); if (r2 < 1.) break; if (r2 > RB * RB * 1.05 && dot(x, v) > 0.) break;
          float r = sqrt(r2), dt = .035 + .07 * max(r - 1.5, 0.);
          v += -1.5 * h2 * x / (r2 * r2 * r) * dt; vec3 xn = x + v * dt;
          float s0 = dot(x, uN), s1 = dot(xn, uN);
          if (s0 * s1 < 0.) { vec3 p = mix(x, xn, s0 / (s0 - s1)); float rho = length(p);
            if (rho > RIN && rho < ROUT) { vec4 e = emit(p, v); col += tr * e.rgb; tr *= 1. - e.a; if (got < .5) { hit = p; got = 1.; } if (tr < .02) break; } }
          x = xn; }
        if (got < .5) discard;
        vec4 cp = uPV * vec4(uC + hit * uS, 1.); gl_FragDepth = clamp(cp.z / cp.w * .5 + .5, 0., 1.);   /* her hand and body cut the disk where they really are */
        gl_FragColor = vec4(max(col, 0.) * uOp, 1.); }` }));
  disk.renderOrder = 3; disk.frustumCulled = false;
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, "rgba(255,170,90,.0)"], [0.22, "rgba(255,150,70,.13)"], [0.5, "rgba(255,120,50,.04)"], [1, "rgba(0,0,0,0)"]]), ...additive }));
  glow.scale.setScalar(4.4); glow.renderOrder = 2;
  g.add(horizon, disk, glow);
  const ring = { material: { uniforms: { uOp: { value: 1 } } } };   /* (old API: the photon ring is part of the traced image now) */
  return { g, horizon, disk, ring, glow,
    update({ pos, r, normal, t, op = 1, cam }) {
      g.visible = op > 0.002 && r > 1e-5; if (!g.visible) return;
      g.position.copy(pos); g.scale.setScalar(r); disk.quaternion.copy(cam.quaternion); g.updateMatrixWorld(true);
      U.uC.value.copy(pos); U.uN.value.copy(normal).normalize(); U.uS.value = r / SHADOW; U.uT.value = t; U.uOp.value = op;
      U.uPV.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorld.clone().invert());
      glow.material.opacity = op;
    } };
}

// ------------------------------------------------------------------ the Sun (real surface map, Solar System Scope CC BY 4.0) + corona
export function sunBall() {
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 48), new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 }, uB: { value: 1 }, map: { value: tex("tex/sun_2k.jpg") } },
    vertexShader: `varying vec3 vN, vP; varying vec2 vUv; void main(){ vUv = uv; vN = normalize(normalMatrix * normal); vP = (modelViewMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * vec4(vP, 1.); }`,
    fragmentShader: `varying vec3 vN, vP; varying vec2 vUv; uniform float uT, uB; uniform sampler2D map;
      void main(){ float mu = clamp(dot(normalize(-vP), vN), 0., 1.); vec2 w = vec2(sin(vUv.y * 40. + uT * .6), cos(vUv.x * 50. + uT * .5)) * .0018;
        vec3 c = texture2D(map, vUv + w + vec2(uT * .002, 0.)).rgb; c = pow(c, vec3(1.25)) * vec3(1.25, 1.05, .85);
        c *= (.42 + .58 * pow(mu, .5)); c += vec3(1., .55, .15) * pow(1. - mu, 3.) * .5; gl_FragColor = vec4(c * 3.2 * uB, 1.); }` }));
  const corona = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, "rgba(255,246,225,1)"], [0.12, "rgba(255,232,190,.55)"], [0.4, "rgba(255,210,150,.12)"], [1, "rgba(255,200,140,0)"]]), ...additive }));
  corona.renderOrder = 4; g.add(m, corona);
  return { g, m, corona, update({ pos, r, t, op = 1, glow = 1 }) { g.visible = op > 0.002 && r > 1e-6; if (!g.visible) return; g.position.copy(pos); m.scale.setScalar(r); m.rotation.y = t * 0.05; m.material.uniforms.uT.value = t; m.material.uniforms.uB.value = op; corona.scale.setScalar(r * 7 * glow); corona.material.opacity = op * glow; } };
}

// ------------------------------------------------------------------ the Earth (day map + atmosphere rim), radius 1 in its own group
export function earthBall() {
  const g = new THREE.Group();
  const e = new THREE.Mesh(new THREE.SphereGeometry(1, 128, 96), new THREE.MeshStandardMaterial({ map: tex("tex/earth_day_4096.jpg"), roughness: 0.85, metalness: 0, emissive: 0x0a1428, emissiveIntensity: 0.25 }));
  const vsh = `varying vec3 vN, vP; void main(){ vN = normalize(normalMatrix * normal); vP = (modelViewMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * vec4(vP, 1.); }`;
  const atm = new THREE.Mesh(new THREE.SphereGeometry(1.05, 96, 72), new THREE.ShaderMaterial({ ...additive, side: THREE.BackSide, uniforms: { uOp: { value: 1 } }, vertexShader: vsh,
    fragmentShader: `varying vec3 vN, vP; uniform float uOp; void main(){ float f = pow(clamp(dot(normalize(-vP), -vN), 0., 1.), 2.4); gl_FragColor = vec4(vec3(.35, .6, 1.) * f * 1.3 * uOp, 1.); }` }));
  const rim = new THREE.Mesh(new THREE.SphereGeometry(1.002, 96, 72), new THREE.ShaderMaterial({ ...additive, uniforms: { uOp: { value: 1 } }, vertexShader: vsh,
    fragmentShader: `varying vec3 vN, vP; uniform float uOp; void main(){ float f = pow(1. - clamp(dot(normalize(-vP), vN), 0., 1.), 3.); gl_FragColor = vec4(vec3(.3, .55, 1.) * f * .8 * uOp, 1.); }` }));
  g.add(e, atm, rim);
  // New York to the top (she stands on it at the start); three.js sphere uv: lon 0 on +x, lon +90 on -z
  const la = THREE.MathUtils.degToRad(40.77), lo = THREE.MathUtils.degToRad(-73.97), nyc = V(Math.cos(la) * Math.cos(lo), Math.sin(la), -Math.cos(la) * Math.sin(lo));
  e.quaternion.setFromUnitVectors(nyc, V(0, 1, 0));
  return { g, e, update({ pos, r, op = 1, spin = 0 }) { g.visible = op > 0.002 && r > 1e-6; if (!g.visible) return; g.position.copy(pos); g.scale.setScalar(r); g.rotation.y = spin; e.material.opacity = op; e.material.transparent = op < 1; atm.material.uniforms.uOp.value = rim.material.uniforms.uOp.value = op; } };
}

// ------------------------------------------------------------------ fast stars around the black hole (Kepler ellipses in units of the horizon radius), with trails
function sStars(n = 30) {
  const g = new THREE.Group(), stars = [];
  const dot = glowTex([[0, "rgba(255,255,255,1)"], [0.25, "rgba(220,235,255,.8)"], [1, "rgba(150,190,255,0)"]]);
  const ringT = canvasTex(128, 128, (c, w) => { c.strokeStyle = "rgba(255,255,255,1)"; c.lineWidth = 7; c.beginPath(); c.arc(w / 2, w / 2, w / 2 - 6, 0, 6.2832); c.stroke(); });   /* highlight circle round each star */
  for (let i = 0; i < n; i++) {
    const a = 1.8 + 2.4 * Math.pow(h(i + 0.3), 1.3), e = i === 0 ? 0.88 : 0.2 + 0.6 * h(i + 1.1), P = 2.2 * Math.pow(a / 4, 1.5), ph0 = h(i + 2.2) * 6.28;
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(h(i + 3) * 6.28, h(i + 4) * 6.28, h(i + 5) * 6.28));
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: dot, ...additive })); sp.renderOrder = 5;
    const ring = new THREE.Sprite(new THREE.SpriteMaterial({ map: ringT, ...additive, opacity: 0 })); ring.renderOrder = 6;
    const geo = new LineGeometry(); geo.setPositions(new Float32Array(48 * 3)); geo.setColors(new Float32Array(48 * 3));
    const lm = new LineMaterial({ linewidth: i === 0 ? 3.5 : 2.5, vertexColors: true, ...additive, worldUnits: false }); const ln = new Line2(geo, lm); ln.frustumCulled = false; ln.renderOrder = 4;
    g.add(sp, ring, ln); stars.push({ a, e, P, ph0, q, sp, ring, ln, geo, lm });
  }
  const kep = (s, tau) => { const M = 6.2831853 * tau / s.P + s.ph0; let E = M; for (let k = 0; k < 8; k++) E -= (E - s.e * Math.sin(E) - M) / (1 - s.e * Math.cos(E));
    return V(s.a * (Math.cos(E) - s.e), s.a * Math.sqrt(1 - s.e * s.e) * Math.sin(E), 0).applyQuaternion(s.q); };
  let FREE = 1e9;   /* tau at which the black hole is gone: from then on every star keeps its velocity in a straight line */
  const at = (s, tau) => { if (tau <= FREE) return kep(s, tau); const p = kep(s, FREE), v = kep(s, FREE + 0.002).sub(kep(s, FREE - 0.002)).divideScalar(0.004); return p.addScaledVector(v, tau - FREE); };
  return { g, stars, s2: () => stars[0].sp.getWorldPosition(V(0, 0, 0)), speedS2(tau) { const s = stars[0], p0 = at(s, tau - 0.01), p1 = at(s, tau + 0.01); return p0.distanceTo(p1) / 0.02 / (s.a * 6.2831853 / s.P); },
    update({ pos, r, tau, op = 1, res, free = 1e9, hi = 0, px = 0.01, cam = null }) { FREE = free; g.visible = op > 0.002; if (!g.visible) return; g.position.copy(pos); g.scale.setScalar(r);
      const camL = cam ? g.worldToLocal(cam.clone()) : null;
      for (const s of stars) { const p = at(s, tau), nf = camL ? Math.min(1, Math.max(0, (p.distanceTo(camL) * r - 0.25) / 0.5)) : 1; s.sp.position.copy(p); s.sp.scale.setScalar(s === stars[0] ? 0.2 : 0.15); s.sp.material.opacity = op * nf;   /* nf: a star passing the lens fades (it washed the frame grey) */
        s.ring.position.copy(p); s.ring.scale.setScalar(px / r); s.ring.material.opacity = op * hi * 0.9 * nf;   /* px = a fixed on-screen size in world units at that star */
        const P2 = [], C2 = []; for (let k = 47; k >= 0; k--) { const q = at(s, tau - k * s.P * (0.0035 + 0.0045 * hi)), f = (1 - k / 47) ** 1.3 * op * nf * (0.45 + 1.0 * hi);   /* short faint trails while they orbit, long bright ones when they fly off */ P2.push(q.x, q.y, q.z); C2.push(f * 0.8, f * 0.9, f); }
      s.geo.setPositions(P2); s.geo.setColors(C2); s.lm.resolution.copy(res); } } };
}

// ------------------------------------------------------------------ white dotted path (the Sun's orbit), white rings, the "expected size" ghost, 18 Suns in a row
export function dottedCircle(n = 220) {
  const p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const a = i / n * 6.2831853; p.set([Math.cos(a), 0, Math.sin(a)], i * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3));
  const m = new THREE.PointsMaterial({ color: 0xffffff, size: 3.2, sizeAttenuation: false, transparent: true, opacity: 0, depthWrite: false });
  const o = new THREE.Points(g, m); o.frustumCulled = false; return o;
}
function ghostSphere() {   // what people expect: a dashed white outline sphere (fresnel rim only)
  return new THREE.Mesh(new THREE.SphereGeometry(1, 64, 48), new THREE.ShaderMaterial({ ...additive, uniforms: { uOp: { value: 0 } },
    vertexShader: `varying vec3 vN, vP; void main(){ vN = normalize(normalMatrix * normal); vP = (modelViewMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * vec4(vP, 1.); }`,
    fragmentShader: `varying vec3 vN, vP; uniform float uOp; void main(){ float f = pow(1. - abs(dot(normalize(-vP), vN)), 4.); gl_FragColor = vec4(vec3(1.) * (f * .9 + .02) * uOp, 1.); }` }));
}
function haloCloud(n = 60000) {   // dark matter: a huge round cloud around the disk, densest in the middle (units: R = scale)
  const p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const r = 0.04 + 2.6 * Math.pow(h(i + 0.7), 1.7), u = h(i + 1.9) * 2 - 1, a = h(i + 2.3) * 6.2831853, s = Math.sqrt(1 - u * u); p.set([r * s * Math.cos(a), r * u, r * s * Math.sin(a)], i * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3));
  const m = new THREE.PointsMaterial({ color: 0x9fb0ff, size: 2.6, sizeAttenuation: false, ...additive, opacity: 0 });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false;
  const fog = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, "rgba(130,150,255,.42)"], [0.35, "rgba(110,125,255,.16)"], [0.7, "rgba(90,100,240,.05)"], [1, "rgba(0,0,0,0)"]]), ...additive, opacity: 0 }));
  fog.scale.setScalar(5.6);
  const o = new THREE.Group(); o.add(fog, pts); o.material = m; o.fog = fog; return o;
}
// a single bright star (the two speed markers)
export function markerStar() { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, "rgba(255,255,255,1)"], [0.2, "rgba(225,238,255,.85)"], [0.5, "rgba(160,195,255,.18)"], [1, "rgba(0,0,0,0)"]]), ...additive })); s.renderOrder = 6; return s; }

export function buildSpace() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x010103);
  const far = farStars(); scene.add(far);
  const gal = galaxy(); scene.add(gal.root);
  const bh = blackHole(), mini = blackHole(); scene.add(bh.g, mini.g);
  const sun = sunBall(); scene.add(sun.g);
  const suns = Array.from({ length: 18 }, () => { const s = sunBall(); scene.add(s.g); return s; });
  const earth = earthBall(), e1 = earthBall(), e2 = earthBall(); scene.add(earth.g, e1.g, e2.g);
  const ss = sStars(); scene.add(ss.g);
  const orbit = dottedCircle(); scene.add(orbit);
  const ghost = ghostSphere(); scene.add(ghost);
  const halo = haloCloud(); scene.add(halo);
  // lights: she must read bright and crisp in space (key from the front-left, cool fill, warm Sun bounce on her left side, rim from behind)
  const key = new THREE.DirectionalLight(0xfff3e4, 2.7); key.position.set(2.5, 3.5, 5);
  const rim = new THREE.DirectionalLight(0xbfd4ff, 2.2); rim.position.set(-3, 2.5, -4);
  const hemi = new THREE.HemisphereLight(0xd8e2f5, 0x3a3028, 1.15);
  const sunL = new THREE.PointLight(0xffd29a, 2.5, 3, 1.6);
  const earthKey = new THREE.DirectionalLight(0xffffff, 2.6); earthKey.position.set(5, 3, 2);
  scene.add(key, key.target, rim, rim.target, hemi, sunL, earthKey);
  return { scene, far, gal, bh, mini, sun, suns, earth, e1, e2, ss, orbit, ghost, halo, lights: { key, rim, hemi, sunL, earthKey } };
}
