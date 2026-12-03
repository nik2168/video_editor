// Direction retarget: drive a Mixamo rig (the boy) from an animated Rocketbox rig (Bip01) every frame.
// Each target bone is turned (minimal rotation, world space) so that bone -> child points where the source bone -> child points.
// Hips get a full basis (up = hips->spine, side = right thigh->left thigh) + position. No twist on limbs (fine at this distance).
import * as THREE from "three";
const V = () => new THREE.Vector3(), Qn = () => new THREE.Quaternion();
const wp = (o) => o.getWorldPosition(V()), wq = (o) => o.getWorldQuaternion(Qn());
function rotW(b, dq) { const q = dq.clone().multiply(wq(b)); b.quaternion.copy(wq(b.parent).invert().multiply(q)); b.updateMatrixWorld(true); }

const MAP = [   // [mixamo bone, mixamo child, Bip01 bone, Bip01 child]
  ["Spine", "Spine2", "Spine", "Spine2"], ["Spine2", "Neck", "Spine2", "Neck"], ["Neck", "Head", "Neck", "Head"],
  ["LeftShoulder", "LeftArm", "L Clavicle", "L UpperArm"], ["LeftArm", "LeftForeArm", "L UpperArm", "L Forearm"], ["LeftForeArm", "LeftHand", "L Forearm", "L Hand"], ["LeftHand", "LeftHandMiddle1", "L Hand", "L Finger2"],
  ["RightShoulder", "RightArm", "R Clavicle", "R UpperArm"], ["RightArm", "RightForeArm", "R UpperArm", "R Forearm"], ["RightForeArm", "RightHand", "R Forearm", "R Hand"], ["RightHand", "RightHandMiddle1", "R Hand", "R Finger2"],
  ["LeftUpLeg", "LeftLeg", "L Thigh", "L Calf"], ["LeftLeg", "LeftFoot", "L Calf", "L Foot"], ["LeftFoot", "LeftToeBase", "L Foot", "L Toe0"],
  ["RightUpLeg", "RightLeg", "R Thigh", "R Calf"], ["RightLeg", "RightFoot", "R Calf", "R Foot"], ["RightFoot", "RightToeBase", "R Foot", "R Toe0"],
];
export function makeRetarget(dst, src) {
  const find = (root, re) => { let f = null; root.traverse((o) => { if (!f && re.test(o.name)) f = o; }); return f; };
  const M = (n) => find(dst, new RegExp(`mixamorig:?${n}(_\\d+)?$`)), B = (n) => find(src, new RegExp(`Bip01[ _]${n.replace(/ /g, "[ _]")}$`));
  const pairs = MAP.map(([a, ac, b, bc]) => ({ a: M(a), ac: M(ac), b: B(b), bc: B(bc) })).filter((p) => p.a && p.ac && p.b && p.bc);
  const hips = M("Hips"), spineM = M("Spine"), lul = M("LeftUpLeg"), rul = M("RightUpLeg"), pel = B("Pelvis"), spB = B("Spine"), lth = B("L Thigh"), rth = B("R Thigh");
  const rest = new Map(); dst.traverse((o) => rest.set(o, o.quaternion.clone()));
  const basis = (up, side) => { const u = up.clone().normalize(), s = side.clone().addScaledVector(u, -side.dot(u)).normalize(), f = s.clone().cross(u); return Qn().setFromRotationMatrix(new THREE.Matrix4().makeBasis(s, u, f)); };
  return function apply() {
    rest.forEach((q, o) => o.quaternion.copy(q)); dst.updateMatrixWorld(true); src.updateMatrixWorld(true);
    // hips: orientation from the source's (up, side) basis, position from the source pelvis (relative to its root, scaled by leg length)
    const qs = basis(wp(spB).sub(wp(pel)), wp(lth).sub(wp(rth))), qd = basis(wp(spineM).sub(wp(hips)), wp(lul).sub(wp(rul)));
    rotW(hips, qs.multiply(qd.invert()));
    for (const p of pairs) { const dd = wp(p.ac).sub(wp(p.a)), ds = wp(p.bc).sub(wp(p.b)); if (dd.lengthSq() < 1e-10 || ds.lengthSq() < 1e-10) continue; rotW(p.a, Qn().setFromUnitVectors(dd.normalize(), ds.normalize())); }
    dst.updateMatrixWorld(true);
  };
}
