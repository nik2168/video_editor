// Rocketbox rigs with face shapes. Every pose starts from the rest pose, so it is a pure function of t.
import * as THREE from "three"; import { clone as skClone } from "three/addons/utils/SkeletonUtils.js"; import { glb, V, hash, sm } from "./util.js";
const cache = {}, q = new THREE.Quaternion(), pq = new THREE.Quaternion(), aq = new THREE.Quaternion();
export async function rig(n, h, dir = "assets/m") {
  const g = await (cache[n] ||= glb(`${dir}/rig_${n}.glb`)), o = skClone(g.scene), w = new THREE.Group(); w.add(o); const B = {}, meshes = [];
  o.traverse((m) => { if (m.isBone || /Bip01/.test(m.name)) B[m.name.replace(/^Bip01_?/, "").replace(/[_ ]/g, "") || "Root"] = m; if (m.isMesh) { meshes.push(m); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; const k = m.material; if (k.map) k.map.anisotropy = 16; const head = /head/.test(k.name);
    m.material = new THREE.MeshPhysicalMaterial({ map: k.map, normalMap: k.normalMap, roughness: head ? 0.5 : 0.8, specularIntensity: head ? 0.45 : 0.3, sheen: head ? 0.14 : 0.5, sheenColor: head ? new THREE.Color(0.9, 0.35, 0.22) : new THREE.Color(0.35, 0.37, 0.42), sheenRoughness: 0.5 });
    if (head) m.material.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <lights_fragment_end>", "#include <lights_fragment_end>\nreflectedLight.directDiffuse += diffuseColor.rgb * vec3(.09,.026,.013) * pow(1. - saturate(dot(normal, normalize(vViewPosition))), 1.5);"); }; } });
  const rest = Object.values(B).map((b) => [b, b.quaternion.clone(), b.position.clone()]); w.updateMatrixWorld(true); const hy = B.Head.getWorldPosition(V(0, 0, 0)).y, fy = B.LFoot.getWorldPosition(V(0, 0, 0)).y; o.scale.multiplyScalar((h * 0.87 - 0.08) / Math.max(1e-5, hy - fy));
  const P = { w, B, reset() { for (const [b, r, p] of rest) { b.quaternion.copy(r); b.position.copy(p); } w.updateMatrixWorld(true); },
    pos: (n) => B[n].getWorldPosition(V(0, 0, 0)),
    bend(n, ax, an) { const k = B[n]; k.parent.updateWorldMatrix(true, false); k.updateWorldMatrix(false, false); k.getWorldQuaternion(q); aq.setFromAxisAngle(ax, an); q.premultiply(aq); k.parent.getWorldQuaternion(pq); k.quaternion.copy(pq.invert().multiply(q)); k.updateMatrixWorld(true); },
    /* two-bone reach (CCD, with an elbow hint) */
    reach(s, target, hint) { const U = s + "UpperArm", Fo = s + "Forearm", H = s + "Hand"; if (hint) { const a = P.pos(U), e = P.pos(Fo).sub(a).normalize(), d = hint.clone().sub(a).normalize(); const ax = e.clone().cross(d); if (ax.lengthSq() > 1e-8) P.bend(U, ax.normalize(), e.angleTo(d) * 0.75); }
      for (let i = 0; i < 14; i++) for (const n of [Fo, U]) { const c = P.pos(n), a = P.pos(H).sub(c).normalize(), b = target.clone().sub(c).normalize(), ax = a.clone().cross(b); if (ax.lengthSq() > 1e-10) P.bend(n, ax.normalize(), Math.min(0.5, a.angleTo(b))); } },
    grip(s, k = 0.9) { for (const f of [1, 2, 3, 4]) for (const j of ["", "1", "2"]) { const n = s + "Finger" + f + j, b = B[n]; if (b) b.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), k * (j ? 1 : 0.8))); } w.updateMatrixWorld(true); },
    face(o) { for (const m of meshes) { const d = m.morphTargetDictionary; if (!d) continue; for (const k in d) { let v = 0; for (const n in o) if (k.includes(n)) v = Math.max(v, o[n]); m.morphTargetInfluences[d[k]] = v; } } },
    /* look: yaw/pitch split over neck + head. right = the person's right-hand axis in world */
    look(right, yaw, pitch) { const up = V(0, 1, 0); P.bend("Neck", up, yaw * 0.4); P.bend("Head", up, yaw * 0.6); P.bend("Neck", right, pitch * 0.4); P.bend("Head", right, pitch * 0.6); },
    sit(yaw, hip, { thigh = 1.45, calf = 1.4, lean = 0 } = {}) { w.position.set(0, 0, 0); w.rotation.set(0, yaw, 0); P.reset(); const lx = V(Math.cos(yaw), 0, -Math.sin(yaw)); /* person's left */ for (const s of ["L", "R"]) { P.bend(s + "Thigh", lx, -thigh); P.bend(s + "Calf", lx, calf); } if (lean) P.bend("Spine", lx, lean); const p = P.pos("Pelvis"); w.position.copy(hip).sub(p); w.updateMatrixWorld(true); return lx; },
    armsDown(yaw, k = 0.62) { const fw = V(Math.sin(yaw), 0, Math.cos(yaw)); P.bend("LUpperArm", fw, -k); P.bend("RUpperArm", fw, k); } };
  return P; }
export const blink = (t, s = 0) => { const x = (t * 0.31 + s) % 1; return x < 0.045 ? Math.sin(x / 0.045 * Math.PI) : 0; };
export const talk = (t, on) => on * (0.25 + 0.22 * Math.sin(t * 13.7) + 0.16 * Math.sin(t * 22.3 + 1));
