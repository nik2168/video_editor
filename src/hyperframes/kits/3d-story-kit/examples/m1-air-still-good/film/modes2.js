// 3D explainer modes for the v3 film (chips, memory, GPUs, translation). Same contract as modes.js:
// async mode(spec) -> { S, at(t, k), html?(dom) -> (t) => void }. Every pose is a function of t; beats come from spec.beat_times.
import { THREE, V, sm, cl, lerp, hash, model, fit, studio, glide, thermal, tex } from "./kit/studio.js";
import { asset as A, beat, fontsReady, textTex, slab, proj, pins, world, glowMat, instr } from "./kit/lib3d.js";

// The M1 package as Apple draws it: SoC die (real die art from the CC-BY Sketchfab M1 model) beside two memory packages.
async function m1Package() {
  const g = new THREE.Group(), die = await tex(A("m1-die.jpg"));
  const sub = slab(1.0, 0.03, 0.82, null, 0x1b2a22); sub.material.forEach((m) => { m.roughness = 0.75; m.metalness = 0.05; }); sub.position.y = 0.015; g.add(sub);
  const d = slab(0.44, 0.022, 0.44, die, 0x2a2a2a, { rough: 0.25, metal: 0.4, coat: 0.9 }); d.position.set(-0.2, 0.041, 0); g.add(d);
  const memTex = textTex(["DH3 NDPT", "SF34 CHFDCH"], { w: 768, h: 512, bg: "#0a0a0a", fg: "#8a8a8a", font: "400 64px Mono" });
  const mems = [-0.19, 0.19].map((z) => { const m = slab(0.3, 0.04, 0.32, memTex, 0x0a0a0a, { rough: 0.6, coat: 0.2 }); m.position.set(0.27, 0.05, z); g.add(m); return m; });
  return { g, die: d, mems, sub };
}
// The M1 as Apple's launch render: black package, silver Apple logo and "M1".
function m1Lid() {
  const c = document.createElement("canvas"); c.width = c.height = 1024; const x = c.getContext("2d");
  x.fillStyle = "#0c0c0d"; x.fillRect(0, 0, 1024, 1024);
  const grad = x.createLinearGradient(0, 300, 0, 720); grad.addColorStop(0, "#f2f2f2"); grad.addColorStop(1, "#9c9c9c");
  x.fillStyle = grad; x.textBaseline = "middle"; x.textAlign = "center"; x.font = "600 300px -apple-system, 'SF Pro Display', 'Helvetica Neue'";
  x.fillText("M1", 512, 520);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16;
  const m = slab(1.0, 0.07, 1.0, t, 0x111111, { rough: 0.3, metal: 0.3, coat: 1 }); m.position.y = 0.035; return m;
}
const X86 = ["push rbp", "mov rax, [rbp-8]", "add rax, 1", "imul ecx, edx", "call _draw"];
const ARM = ["stp x29, x30, [sp, #-16]!", "ldr x0, [x29, #16]", "add x0, x0, #1", "mul w8, w9, w10", "bl _draw"];

export const MODES2 = {
  // "Heat moves from the chip into the metal, spreads out, and leaves through the bottom of the case."
  async spreader(spec) {
    const S = studio("dark", { spot: [0.4, 6.5, 1.8], power: 1.1 }), root = new THREE.Group();
    const board = slab(2.6, 0.05, 1.6, null, 0x101a14); board.position.y = 0.025; root.add(board);
    const { g: pkg } = await m1Package(); pkg.scale.setScalar(0.62); pkg.position.set(-0.15, 0.05, 0); root.add(pkg);
    const alu = new THREE.MeshPhysicalMaterial({ color: 0xc9ccd0, metalness: 0.9, roughness: 0.32, clearcoat: 0.25 });
    const plate = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.025, 1.25), alu); plate.castShadow = plate.receiveShadow = true; root.add(plate);
    const caseM = new THREE.MeshPhysicalMaterial({ color: 0xb9bcc0, metalness: 0.85, roughness: 0.4 });
    const bottom = new THREE.Mesh(new THREE.BoxGeometry(3.0, 0.03, 1.9), caseM); bottom.position.y = -0.2; bottom.receiveShadow = true; root.add(bottom);
    root.position.y = 0.3; S.scene.add(root);
    const hot = V(-0.15, 0.4, 0);
    const heat = thermal(root, { hots: [hot], reach: 0.55 }); bottom.material.onBeforeCompile = () => {};
    // heat leaving downward: small warm motes under the case
    const motes = []; const mm = glowMat(0xff6a2a, 3);
    for (let i = 0; i < 60; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.012, 8, 8), mm.clone()); m.userData = { x: (hash(i) - 0.5) * 2.4, z: (hash(i + 9) - 0.5) * 1.5, o: hash(i + 3) }; S.scene.add(m); motes.push(m); }
    const cam = glide(S, [[0, [2.9, 1.6, 3.4], [-0.1, 0.3, 0], 30], [1, [1.4, 3.0, 3.3], [-0.1, 0.2, 0], 30]]);
    return { S, at: (t, k) => {
      cam(k);
      plate.position.y = lerp(1.0, 0.125, sm(0.08, 0.3, k));
      heat.heat.value = sm(0.3, 0.8, k) * 0.9; heat.reach.value = lerp(0.2, 1.1, sm(0.3, 0.85, k));
      const out = sm(0.62, 0.9, k);
      motes.forEach((m) => { const u = (t * 0.35 + m.userData.o) % 1; m.position.set(m.userData.x, 0.05 - u * 0.5, m.userData.z); m.material.opacity = out * (1 - u); m.material.transparent = true; m.visible = out > 0.01; });
    } };
  },

  // "So most of the trick is in the chip itself … three ideas inside the M1."
  async chiphero(spec) {
    await fontsReady();
    const S = studio("dark", { spot: [0.2, 7, 1.2], power: 1.25 }), chip = m1Lid(), g = new THREE.Group(); g.add(chip);
    g.scale.setScalar(1.25); S.scene.add(g);
    const cam = glide(S, [[0, [0.2, 2.6, 3.4], [0, 0.45, 0.25], 28], [1, [0.05, 2.9, 2.3], [0, 0.35, 0.25], 26]]);
    const ideas = spec.ideas || ["cores", "memory", "media"], at3 = spec.ideasAt ?? spec.dur - 3.2;
    return { S,
      at: (t, k) => { cam(k); g.position.y = lerp(-0.12, 0.05, sm(0, 0.35, k)); g.rotation.y = lerp(-0.55, 0.12, sm(0, 1, k)); },
      html: (dom) => { const box = document.createElement("div"); box.className = "ideas"; dom.appendChild(box);
        const items = ideas.map((s, i) => { const d = document.createElement("div"); d.innerHTML = `<b>${i + 1}</b>${s}`; box.appendChild(d); return d; });
        return (t) => items.forEach((d, i) => { const q = sm(at3 + i * 0.45, at3 + i * 0.45 + 0.4, t); d.style.opacity = q; d.style.transform = `translateY(${(1 - q) * 20}px)`; }); } };
  },

  // Four performance cores, four efficiency cores, light work on the small ones, all eight together.
  async cores(spec) {
    await fontsReady();
    const S = studio("dark", { spot: [0.3, 7, 1.5], power: 1.05 }), g = new THREE.Group();
    const base = slab(2.6, 0.06, 1.6, null, 0x161616); base.position.y = 0.03; g.add(base);
    const P = [], E = [];
    const tileTex = (s) => textTex([s], { w: 256, h: 256, bg: "#1c1c1c", fg: "#d8d8d8", font: "700 120px Antonio" });
    for (let i = 0; i < 4; i++) { const m = slab(0.5, 0.05, 0.62, tileTex("P"), 0x222222, { glowMap: true }); m.position.set(-0.95 + (i % 2) * 0.58, 0.085, -0.34 + Math.floor(i / 2) * 0.7); g.add(m); P.push(m); }
    for (let i = 0; i < 4; i++) { const m = slab(0.26, 0.05, 0.3, tileTex("E"), 0x222222, { glowMap: true }); m.position.set(0.55 + (i % 2) * 0.32, 0.085, -0.17 + Math.floor(i / 2) * 0.36); g.add(m); E.push(m); }
    S.scene.add(g);
    const pCol = new THREE.Color(0xff7a3a), eCol = new THREE.Color(0x58c7ff);
    const [b0, b1, b2, b3] = [beat(spec, 0, 0.6), beat(spec, 1, 4), beat(spec, 2, 8), beat(spec, 3, 14)];
    const cam = glide(S, [[0, [-0.3, 2.9, 2.6], [0, 0, 0.05], 30], [1, [0.5, 2.6, 2.3], [0.05, 0, 0.05], 30]]);
    const light = (m, c, v) => { const top = m.material[2]; top.emissiveMap = null; top.emissive.copy(c); top.emissiveIntensity = v * 0.9; m.material[0].emissive.copy(c); m.material[0].emissiveIntensity = v * 0.6; [1, 4, 5].forEach((j) => m.material[j] = m.material[0]); };
    return { S,
      at: (t, k) => { cam(k);
        const pOn = sm(b0, b0 + 0.4, t) * (1 - sm(b1, b1 + 0.4, t) * 0.85) * (1 - sm(b2, b2 + 0.4, t)) + sm(b3, b3 + 0.4, t);
        const eOn = sm(b1, b1 + 0.4, t) * (1 - sm(b1 + 1.8, b2, t) * 0.7) + sm(b3, b3 + 0.4, t);
        P.forEach((m, i) => { light(m, pCol, cl(pOn)); m.position.y = 0.085 + 0.03 * cl(pOn); });
        // typing: short pulses hop across the small cores
        const typing = sm(b2, b2 + 0.3, t) * (1 - sm(b3 - 0.3, b3, t));
        E.forEach((m, i) => { const pulse = typing * Math.pow(cl(Math.sin((t - b2) * 6.0 - i * 1.6)), 6); light(m, eCol, cl(eOn + pulse)); m.position.y = 0.085 + 0.03 * cl(eOn + pulse); });
      },
      html: (dom) => { const p = pins(dom), lp = p.add("4 performance cores", "big"), le = p.add("4 efficiency cores", "big"), lt = p.add("typing · sync · mail", ""), la = p.add("all eight", "big red");
        return (t) => {
          p.place(lp, S, world(g, -0.66, 0.2, -0.75), sm(b0 + 0.2, b0 + 0.6, t) * (1 - sm(b3 - 0.4, b3, t)));
          p.place(le, S, world(g, 0.71, 0.2, -0.42), sm(b1 + 0.2, b1 + 0.6, t) * (1 - sm(b3 - 0.4, b3, t)));
          p.place(lt, S, world(g, 0.71, 0.2, 0.62), sm(b2 + 0.3, b2 + 0.7, t) * (1 - sm(b3 - 0.4, b3, t)));
          p.place(la, S, world(g, 0, 0.2, -0.82), sm(b3 + 0.2, b3 + 0.6, t));
        }; } };
  },

  // "the CPU works out where you're standing and which objects just came into view"
  async frustum(spec) {
    const S = studio("dark", { spot: [0, 9, 0.5], power: 1.2 }), room = new THREE.Group(), boxes = [];
    const conc = new THREE.MeshStandardMaterial({ color: 0x9a9690, roughness: 0.85 });
    for (let i = 0; i < 26; i++) {
      const a = hash(i) * Math.PI * 2, r = 0.9 + hash(i + 40) * 2.0, h = 0.2 + hash(i + 7) * 1.0, w = 0.2 + hash(i + 13) * 0.35;
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, w * (0.6 + hash(i + 2))), conc.clone()); m.position.set(Math.cos(a) * r, h / 2, Math.sin(a) * r - 0.4); m.rotation.y = hash(i + 5) * 3;
      m.castShadow = m.receiveShadow = true; room.add(m); boxes.push(m); }
    S.scene.add(room);
    const eye = V(0, 0.35, 1.6), you = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.4, 20), glowMat(0xffffff, 1)); you.position.copy(eye); you.rotation.x = Math.PI / 2; S.scene.add(you);
    const fov = 0.62, len = 3.2, edgeM = glowMat(0xffd83a, 1.6), edges = [0, 1, 2].map(() => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 1, 8), edgeM); S.scene.add(m); return m; });
    const bar = (m, a, b) => { const d = b.clone().sub(a); m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(1, d.length(), 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); };
    const fillM = new THREE.MeshBasicMaterial({ color: 0xffd83a, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false });
    const fill = new THREE.Mesh(new THREE.BufferGeometry(), fillM); S.scene.add(fill);
    const cam = glide(S, [[0, [3.4, 6.2, 5.6], [0, 0, 0.1], 34], [1, [1.6, 6.8, 5.9], [0, 0, 0], 34]]);
    const hl = new THREE.Color(0xffe27a), base = new THREE.Color(0x9a9690);
    return { S, at: (t, k) => { cam(k);
      const yaw = lerp(0.55, -0.55, 0.5 - 0.5 * Math.cos(Math.PI * k)); you.rotation.set(Math.PI / 2, 0, 0); you.rotation.z = 0; you.lookAt(eye.x + Math.sin(yaw), eye.y, eye.z - Math.cos(yaw)); you.rotateX(Math.PI / 2);
      const dir = V(Math.sin(yaw), 0, -Math.cos(yaw)), side = V(Math.cos(yaw), 0, Math.sin(yaw));
      const far = (s) => eye.clone().addScaledVector(dir, len).addScaledVector(side, s * Math.tan(fov) * len).setY(0.02);
      const L = far(-1), Rr = far(1), e0 = eye.clone().setY(0.02);
      bar(edges[0], e0, L); bar(edges[1], e0, Rr); bar(edges[2], L, Rr); fill.geometry.setFromPoints([e0, L, Rr]);
      boxes.forEach((m) => { const v = m.position.clone().sub(eye).setY(0), d = v.dot(dir), s = Math.abs(v.dot(side)); const inside = d > 0 && d < len && s < d * Math.tan(fov);
        m.material.color.copy(inside ? hl : base); m.material.emissive = m.material.emissive || new THREE.Color(); m.material.emissive.set(inside ? 0x3a2c00 : 0x000000); });
    } };
  },

  // "the GPU takes those shapes, thousands of tiny triangles, and works out the colour of every pixel"
  async raster(spec) {
    const S = studio("dark", { spot: [0.5, 7, 2], power: 1.1 }), raw = await model("blower-impeller");
    raw.traverse((o) => { if (o.isMesh) o.material = new THREE.MeshStandardMaterial({ color: 0xd9a441, metalness: 0.6, roughness: 0.35 }); });
    const g = fit(raw, 2.2); S.scene.add(g);
    const wire = fit(raw.clone(true), 2.2); wire.traverse((o) => { if (o.isMesh) { o.material = new THREE.MeshBasicMaterial({ color: 0xffffff, wireframe: true, transparent: true, opacity: 0.55 }); o.castShadow = false; } }); S.scene.add(wire);
    // pixel stage: render the shaded object small, show it as big pixels with a grid, revealed by a sweep
    const RT = new THREE.WebGLRenderTarget(96, 54, { magFilter: THREE.NearestFilter, minFilter: THREE.NearestFilter }); RT.texture.colorSpace = THREE.SRGBColorSpace;
    const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false,
      uniforms: { map: { value: RT.texture }, sweep: { value: 0 } },
      vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }",
      fragmentShader: `varying vec2 vUv; uniform sampler2D map; uniform float sweep;
        void main(){ vec2 px = vUv * vec2(96., 54.); vec2 f = fract(px); vec4 c = texture2D(map, (floor(px) + .5) / vec2(96., 54.));
          float grid = step(.06, f.x) * step(.06, f.y); float on = step(vUv.x, sweep);
          gl_FragColor = vec4(c.rgb * mix(.55, 1., grid), on); }` }));
    quad.frustumCulled = false; quad.renderOrder = 10;
    const ortho = new THREE.Scene(); ortho.add(quad); const oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const cam = glide(S, [[0, [0.3, 2.4, 3.0], [0, 0.35, 0], 30], [1, [-0.4, 2.0, 2.6], [0, 0.35, 0], 30]]);
    const R = (await import("./kit/studio.js")).R;
    const mode = { S, at: (t, k) => { cam(k); g.rotation.y = wire.rotation.y = 0.4 * k;
      const shade = sm(0.1, 0.35, k); g.visible = shade > 0.02; wire.traverse((o) => { if (o.isMesh) o.material.opacity = lerp(0.85, 0.2, shade); });
      g.traverse((o) => { if (o.isMesh) { o.material.transparent = shade < 1; o.material.opacity = shade; } });
      quad.material.uniforms.sweep.value = sm(0.4, 0.85, k);
      R.setRenderTarget(RT); R.render(S.scene, S.camera); R.setRenderTarget(null);
    }, overlay: () => { R.autoClear = false; R.render(ortho, oc); R.autoClear = true; } };
    return mode;
  },

  // Typical gaming PC: data prepared in main memory, copied across to the graphics card's own memory.
  async dgpu(spec) {
    await fontsReady();
    const S = studio("dark", { spot: [0, 8, 1.6], power: 1.3 });
    const ram = await model("ram-ddr3"); const rg = fit(ram, 1.7); rg.position.set(-1.25, 0, 0.35); rg.rotation.y = 0.35; S.scene.add(rg);
    ram.traverse((o) => { if (o.isMesh) o.material.envMapIntensity = 1.2; });
    const gpu = await model("gpu-rtx2080ti");
    gpu.traverse((o) => { if (!o.isMesh) return; if (o.name === "Object_8") { // drop the novelty heart cable, keep the card
        const g0 = o.geometry, p = g0.attributes.position, idx = g0.index.array, keep = [], v = V();
        for (let i = 0; i < idx.length; i += 3) { let cx = 0, cz = 0; for (let j = 0; j < 3; j++) { v.fromBufferAttribute(p, idx[i + j]).applyMatrix4(o.matrixWorld); cx += v.x / 3; cz += v.z / 3; }
          if (Math.abs(cx) < 1.85 && cz > -4.3 && cz < 4.6) keep.push(idx[i], idx[i + 1], idx[i + 2]); }
        const ng = g0.clone(); ng.setIndex(keep); o.geometry = ng; }
      if (o.name === "Object_18") o.visible = false; });
    const gg = fit(gpu, 2.0); gg.position.set(1.3, 0, 0.1); gg.rotation.y = -0.2; S.scene.add(gg);
    // the copy path: an arc of light from RAM to GPU, packets riding it
    const a = V(-1.2, 0.25, 0.35), b = V(0.9, 0.35, 0.1), curve = new THREE.QuadraticBezierCurve3(a, V(-0.15, 1.0, 0.35), b);
    const track = new THREE.Mesh(new THREE.TubeGeometry(curve, 60, 0.008, 6), new THREE.MeshBasicMaterial({ color: 0x3a7bd5, transparent: true, opacity: 0 })); S.scene.add(track);
    const pk = []; for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.07, 0.07), glowMat(0x7ec8ff, 3)); S.scene.add(m); pk.push(m); }
    const b0 = beat(spec, 0, 4.5);
    const cam = glide(S, [[0, [-0.35, 1.8, 3.3], [-0.12, 0.3, 0.1], 36], [1, [0.4, 1.9, 3.3], [0.2, 0.35, 0.1], 36]]);
    let copies = 0;
    return { S,
      at: (t, k) => { cam(k); track.material.opacity = 0.6 * sm(b0 - 0.6, b0, t);
        const run = t - b0; copies = run > 0 ? Math.floor(run / 0.9) + 1 : 0;
        pk.forEach((m, i) => { const u = run / 1.4 - i * 0.4; m.visible = u > 0; const w = ((u % 1) + 1) % 1; m.position.copy(curve.getPoint(w)); m.rotation.set(t * 2 + i, t * 3, 0); });
        // before the copy: the data sits ready in main memory (packets parked on the stick)
        if (run < 0) pk.forEach((m, i) => { m.visible = i < 4 && t > 0.8 + i * 0.35; m.position.set(-1.6 + i * 0.22, 0.2, 0.45); });
      },
      html: (dom) => { const p = pins(dom), l1 = p.add("main memory"), l2 = p.add("graphics card · own memory"), c = document.createElement("div"); c.className = "count"; dom.appendChild(c);
        return (t) => { p.place(l1, S, world(rg, 0, 0.35, 0), sm(0.4, 0.9, t)); p.place(l2, S, world(gg, -0.35, 0.75, 0), sm(1.2, 1.7, t));
          c.innerHTML = `${copies}<small>COPIES</small>`; c.style.opacity = sm(b0, b0 + 0.3, t); }; } };
  },

  // Unified memory: the CPU writes once, the GPU reads the same place; the little piece of the picture stays put.
  async unified(spec) {
    await fontsReady();
    const S = studio("dark", { spot: [0.2, 7, 1.4], power: 0.75 }), { g, die, mems } = await m1Package(); g.scale.setScalar(2.2); S.scene.add(g); die.material[2].roughness = 0.5; die.material[2].clearcoat = 0.3; die.material[2].color.setScalar(0.8);
    const piece = await tex(A("control-frame.jpg"));
    const tile = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.012, 0.075), [0, 0, 0, 0, 0, 0].map((_, i) => i === 2 ? new THREE.MeshStandardMaterial({ map: piece, emissive: 0xffffff, emissiveMap: piece, emissiveIntensity: 0.55 }) : new THREE.MeshStandardMaterial({ color: 0xffd83a, emissive: 0xffd83a, emissiveIntensity: 1 })));
    tile.position.set(0.27, 0.077, -0.19); g.add(tile);
    const beam = (col) => new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 1, 8), glowMat(col, 3));
    const wB = beam(0xff7a3a), rB = beam(0x58c7ff); g.add(wB, rB);
    const setBeam = (m, from, to, k) => { const d = to.clone().sub(from), mid = from.clone().addScaledVector(d, k / 2); m.position.copy(mid); m.scale.set(1, d.length() * k + 1e-4, 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.clone().normalize()); };
    const cpu = V(-0.29, 0.06, -0.08), gpu = V(-0.11, 0.06, 0.1), mem = V(0.27, 0.08, -0.19);
    const [b0, b1] = [beat(spec, 0, 2.2), beat(spec, 1, 4.6)];
    const cam = glide(S, [[0, [0.3, 2.6, 2.5], [0, 0, 0.05], 30], [1, [0.15, 2.4, 2.1], [0, 0, 0.05], 29]]);
    return { S,
      at: (t, k) => { cam(k);
        const w = sm(0.5, 1.1, t) * (1 - sm(b0 - 0.2, b0 + 0.2, t)); wB.visible = w > 0.01; setBeam(wB, cpu, mem, sm(0.5, 1.0, t)); wB.material.opacity = w;
        tile.visible = t > 0.95; tile.scale.setScalar(lerp(0.2, 1, sm(0.95, 1.2, t)));
        const r = sm(b0, b0 + 0.5, t); rB.visible = r > 0.01; setBeam(rB, gpu, mem, r);
        tile.position.y = 0.077 + 0.004 * Math.sin(t * 2); },
      html: (dom) => { const p = pins(dom), lc = p.add("CPU writes", "big"), lg = p.add("GPU reads", "big"), lm = p.add("memory"), ls = p.add("same piece · same place", "red flat");
        lc.style.color = "#ff9a5a"; lg.style.color = "#7fd3ff";
        return (t) => { p.place(lc, S, world(g, -0.42, 0.08, -0.25), sm(0.4, 0.8, t)); p.place(lg, S, world(g, -0.42, 0.08, 0.36), sm(b0, b0 + 0.4, t));
          p.place(lm, S, world(g, 0.27, 0.08, 0.38), sm(0.2, 0.6, t)); p.place(ls, S, world(g, 0.27, 0.12, -0.36), sm(b1, b1 + 0.4, t)); }; } };
  },

  // Video playback handed from the CPU to a small block built for that job.
  async media(spec) {
    await fontsReady();
    const S = studio("dark", { spot: [0.3, 7.5, 1.6], power: 1.1 }), base = new THREE.Group();
    const die = slab(2.2, 0.05, 1.3, null, 0x1a1a1a); die.position.y = 0.025; base.add(die);
    const lab = (s, col) => textTex([s], { w: 512, h: 256, bg: "#202020", fg: col, font: "700 92px Antonio" });
    const cpu = slab(1.0, 0.06, 0.8, lab("CPU", "#e6e6e6"), 0x2a2a2a, { glowMap: true }); cpu.position.set(-0.45, 0.08, 0.05); base.add(cpu);
    const me = slab(0.42, 0.06, 0.34, lab("MEDIA", "#7fd3ff"), 0x2a2a2a, { glowMap: true }); me.position.set(0.68, 0.08, -0.22); base.add(me);
    S.scene.add(base);
    const heat = thermal(cpu, { hots: [V(-0.45, 0.12, 0.05)], reach: 0.7 });
    const frameT = await tex(A("garden-frame.jpg"));
    const frames = []; for (let i = 0; i < 10; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.01, 0.27), [0, 0, 0, 0, 0, 0].map((_, j) => j === 2 ? new THREE.MeshStandardMaterial({ map: frameT, emissive: 0xffffff, emissiveMap: frameT, emissiveIntensity: 0.5 }) : new THREE.MeshStandardMaterial({ color: 0xeeeeee })));
      S.scene.add(m); frames.push(m); }
    const [b0, b1] = [beat(spec, 0, 3), beat(spec, 1, 8)];   // "Playing common video formats", "hands it to a small block"
    const start = V(-2.6, 0.35, 0.9), toCpu = V(-0.45, 0.2, 0.05), toMe = V(0.68, 0.2, -0.22);
    const cam = glide(S, [[0, [-0.9, 1.9, 2.6], [-0.3, 0.1, 0], 34], [1, [0.5, 1.8, 2.3], [0.15, 0.1, 0], 34]]);
    return { S,
      at: (t, k) => { cam(k); const sw = sm(b1, b1 + 0.6, t);
        heat.heat.value = sm(b0 + 0.5, b0 + 3.5, t) * (1 - sw * 0.9);
        cpu.material[2].emissiveMap = null; cpu.material[2].emissive.set(0xff5a1a); cpu.material[2].emissiveIntensity = 0.05 + 0.7 * heat.heat.value;
        me.material[2].emissive.set(0x58c7ff); me.material[2].emissiveIntensity = 0.2 + 1.2 * sw;
        frames.forEach((m, i) => { const u = (t - b0) * 0.45 - i * 0.1; m.visible = u > 0 && u < 1 && t > b0;
          const w = cl(u); const target = (b0 + (i * 0.1 + w) / 0.45) > b1 ? toMe : toCpu;
          // grinding on the CPU: frames bunch up and stutter; on the media block they flow evenly
          const stutter = target === toCpu ? Math.floor(w * 6) / 6 : w;
          m.position.lerpVectors(start, target, stutter); m.position.y += Math.sin(w * Math.PI) * 0.35; m.rotation.y = 0.3 * (1 - w); });
      },
      html: (dom) => { const p = pins(dom), l1 = p.add("video frames"), l2 = p.add("dedicated video block", "big");
        l2.style.color = "#7fd3ff";
        return (t) => { p.place(l1, S, start.clone().add(V(0.4, 0.4, 0)), sm(b0, b0 + 0.4, t) * (1 - sm(b0 + 2.5, b0 + 3, t))); p.place(l2, S, world(base, 0.68, 0.25, -0.22), sm(b1 + 0.2, b1 + 0.6, t)); }; } };
  },

  // "almost every Mac app was written for Intel's instructions, and the M1 speaks a different language"
  async isa(spec) {
    await fontsReady();
    const S = studio("dark", { spot: [0.2, 7.5, 1.6], power: 1.15 }), chip = m1Lid(); const cg = new THREE.Group(); cg.add(chip); cg.scale.setScalar(1.0); cg.position.set(0.15, 0, -0.1); cg.rotation.y = -0.15; S.scene.add(cg);
    const xs = X86.map((s) => instr(s, "#7fb2ff")), as = ARM.map((s) => instr(s, "#ff9a5a"));
    xs.forEach((m) => S.scene.add(m)); as.forEach((m) => S.scene.add(m));
    const b0 = beat(spec, 0, 3.2);
    const cam = glide(S, [[0, [-0.3, 3.4, 4.0], [0.1, 0, 0], 38], [1, [0.3, 3.2, 3.7], [0.2, 0, 0], 38]]);
    return { S,
      at: (t, k) => { cam(k);
        xs.forEach((m, i) => { const q = sm(0.2 + i * 0.25, 0.7 + i * 0.25, t); m.scale.setScalar(0.85); m.position.set(lerp(-3.6, -1.75, q), 0.05 + 0.002 * i, -0.75 + i * 0.36); m.visible = q > 0;
          // they reach the chip and get pushed back: it does not read them
          const bump = sm(1.7 + i * 0.12, 2.0 + i * 0.12, t) * (1 - sm(2.0 + i * 0.12, 2.5 + i * 0.12, t)); m.position.x += bump * 0.35; });
        as.forEach((m, i) => { const q = sm(b0 + i * 0.18, b0 + 0.5 + i * 0.18, t); m.visible = q > 0; m.scale.setScalar(0.85); m.position.set(lerp(0.4, 2.05, q), 0.06 + 0.002 * i, -0.75 + i * 0.36); });
        chip.material[2].emissiveIntensity = 0; },
      html: (dom) => { const p = pins(dom), l1 = p.add("Intel · x86-64"), l2 = p.add("M1 · Arm64", "big");
        l1.style.color = "#9cc3ff"; l2.style.color = "#ffb07a";
        return (t) => { p.place(l1, S, V(-1.75, 0.1, -1.05), sm(0.4, 0.9, t)); p.place(l2, S, V(2.05, 0.12, -1.05), sm(b0, b0 + 0.4, t)); }; } };
  },

  // Rosetta: Intel instructions go in, Arm instructions come out, the app just opens.
  async rosetta(spec) {
    await fontsReady();
    const S = studio("light", { power: 1.05 }), stone = await model("rosetta-stone"); const sg = fit(stone, 2.0); sg.position.set(0, 0, -0.4); S.scene.add(sg);
    stone.traverse((o) => { if (o.isMesh) { o.material.envMapIntensity = 0.9; } });
    const xs = X86.map((s) => instr(s, "#2f6fe0")), as = ARM.map((s) => instr(s, "#e2231a"));
    [...xs, ...as].forEach((m) => { m.scale.setScalar(0.8); S.scene.add(m); });
    const cam = glide(S, [[0, [0, 1.0, 5.4], [0, 1.15, 0], 36], [1, [0.4, 1.5, 5.0], [0, 1.1, 0], 36]]);
    return { S,
      at: (t, k) => { cam(k);
        const n = xs.length;
        for (let i = 0; i < n; i++) {
          const u = (t - 0.2 - i * 0.55) / 2.6, y = 1.75 - i * 0.24;
          xs[i].visible = u > 0 && u < 0.5; as[i].visible = u >= 0.5;
          const x = lerp(-2.3, 1.75, cl(u));
          [xs[i], as[i]].forEach((m) => { m.position.set(x, y, 0.55); m.rotation.set(Math.PI / 2 - 0.05, 0, 0); });
        } },
      html: (dom) => { const p = pins(dom), l1 = p.add("Intel app"), l2 = p.add("runs on M1"); l1.style.color = "#2f6fe0"; l2.style.color = "#e2231a";
        return (t) => { p.place(l1, S, V(-1.55, 2.05, 0.55), sm(0.5, 1.0, t)); p.place(l2, S, V(1.55, 2.05, 0.55), sm(2.0, 2.5, t)); }; } };
  },
};
