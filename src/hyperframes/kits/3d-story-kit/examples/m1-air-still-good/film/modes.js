// 3D hardware modes. Each returns { S, at(t, k), html?(dom) }; one idea per mode, one camera move per mode.
import { THREE, V, sm, cl, lerp, hash, model, fit, studio, glide, thermal } from "./kit/studio.js";
import { UP, keepAssembled, compact, hub, pieces, clusters, lieFlat, spinner, rotor } from "./kit/lib3d.js";
import { MODES2 } from "./modes2.js";


export const MODES = {
  // A laptop blower fan spins up under a spotlight. "…wake up the little blower fan under the keyboard."
  async blower(spec) {
    const S = studio("dark", { spot: [0.6, 7, 1.6] }), raw = await model("laptop-fan"), parts = keepAssembled(raw, spec.splitAxis || "x");
    const fanMesh = Object.values(parts).find((m) => /fan/i.test(m.name));
    const sp = spinner(fanMesh); raw.updateMatrixWorld(true);
    const n = sp.axis.clone().transformDirection(fanMesh.matrixWorld);
    const g0 = new THREE.Group(); g0.add(raw); g0.quaternion.setFromUnitVectors(n.y < 0 ? n.negate() : n, UP);
    const g = fit(g0, 2.6); g.rotation.y = 0.5; S.scene.add(g);
    raw.traverse((o) => { if (o.isMesh) { o.material.envMapIntensity = 1.4; } });
    const cam = glide(S, [[0, [0.5, 2.9, 2.6], [0, 0.05, 0], 30], [1, [0.3, 2.45, 2.0], [0, 0.05, 0], 30]]);
    return { S, at: (t, k) => { cam(k); sp.set(-rotor(t, Math.PI * 2 * 0.45, 0.4, 2.4)); } };
  },

  // The Intel-era wedge: side profile reads "thin", then the camera climbs and heat pools under the deck.
  async wedge(spec) {
    const S = studio("light"), raw = await model("macbook-air-2017-open");
    const alu = new THREE.MeshPhysicalMaterial({ color: 0xcfd1d4, metalness: 0.92, roughness: 0.3, clearcoat: 0.2 });
    const black = new THREE.MeshStandardMaterial({ color: 0x08090b, metalness: 0.2, roughness: 0.15 });
    const meshes = []; raw.traverse((o) => o.isMesh && meshes.push(o));
    raw.updateMatrixWorld(true);
    for (const m of meshes) m.material = (spec.screen || []).includes(m.name) ? black.clone() : alu.clone();
    const g = fit(raw, 2.4); g.rotation.y = spec.yaw ?? 0; S.scene.add(g); g.updateMatrixWorld(true);
    const b = new THREE.Box3().setFromObject(g), c = b.getCenter(V());
    const heat = thermal(g, { hots: [V(c.x - 0.15, b.min.y + 0.07, c.z - 0.2)], reach: 0.6 });
    const cam = glide(S, [[0, [3.6, 0.16, 0.25], [0, 0.12, 0.25], 24], [0.45, [3.3, 0.6, 1.1], [0, 0.18, 0.1], 26], [1, [0.9, 2.5, 2.7], [0, 0.1, -0.1], 30]]);
    return { S, at: (t, k) => { cam(k); heat.heat.value = sm(0.5, 1, k); } };
  },

  // Debug: split one model into welded pieces, colour and list them.
  async pieces(spec) {
    const S = studio("light"), raw = await model(spec.model); raw.updateMatrixWorld(true); const info = [];
    const meshes = []; raw.traverse((o) => o.isMesh && meshes.push(o));
    const grp = new THREE.Group(); let i = 0;
    for (const m of meshes) for (const p of pieces(m)) { const n = i++; if (spec.tint) p.material = new THREE.MeshStandardMaterial({ color: new THREE.Color().setHSL(n * 0.17 % 1, 0.8, 0.5) });
      p.geometry.applyMatrix4(m.matrixWorld); p.position.set(0, 0, 0); p.quaternion.identity(); p.scale.set(1, 1, 1); grp.add(p);
      const bb = p.geometry.boundingBox; info.push(`#${n} tris ${p.geometry.index.count / 3} min ${bb.min.toArray().map((v) => v.toFixed(3))} max ${bb.max.toArray().map((v) => v.toFixed(3))}`); }
    console.log("INSPECT pieces " + spec.model + "\n" + info.join("\n"));
    const g = fit(grp, 2.4); S.scene.add(g); const p = spec.cam || [2.6, 1.8, 2.6];
    return { S, at: () => { S.camera.position.set(...p); S.camera.lookAt(0, 0.3, 0); S.camera.fov = 32; S.camera.updateProjectionMatrix(); } };
  },

  // Debug: show chip cluster spec.i lying flat, seen from above.
  async cluster(spec) {
    const S = studio("light"), raw = await model(spec.model); raw.updateMatrixWorld(true); const m = []; raw.traverse((o) => o.isMesh && m.push(o));
    const cs = clusters(m[0]); console.log("INSPECT clusters " + cs.length + " " + cs.map((c) => c.children.length).join(","));
    const g = fit(lieFlat(cs[spec.i], spec.flip), 2.0); S.scene.add(g);
    return { S, at: () => { S.camera.position.set(0, 4.2, 0.6); S.camera.lookAt(0, 0, 0); S.camera.fov = 32; S.camera.updateProjectionMatrix(); } };
  },

  // Debug: colour every mesh and print names/bboxes to the console (not used in the cut).
  async inspect(spec) {
    const S = studio("light"), raw = await model(spec.model); let i = 0; const info = [];
    raw.updateMatrixWorld(true);
    raw.traverse((o) => { if (!o.isMesh) return; const col = new THREE.Color().setHSL((i++ * 0.13) % 1, 0.8, 0.5);
      o.material = new THREE.MeshStandardMaterial({ color: col }); const bb = new THREE.Box3().setFromObject(o);
      info.push(`${o.name} #${col.getHexString()} min ${bb.min.toArray().map((v) => v.toFixed(3))} max ${bb.max.toArray().map((v) => v.toFixed(3))}`); });
    console.log("INSPECT " + spec.model + "\n" + info.join("\n"));
    const g = fit(raw, 2.4); g.rotation.y = spec.yaw || 0; S.scene.add(g);
    const p = spec.cam || [2.6, 1.8, 2.6];
    return { S, at: () => { S.camera.position.set(...p); S.camera.lookAt(0, 0.3, 0); S.camera.fov = 32; S.camera.updateProjectionMatrix(); } };
  },
};
Object.assign(MODES, MODES2);
