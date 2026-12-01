// A generic modern smartphone (no brand marks): rounded aluminium body, glass front, camera bump, and a screen drawn on a canvas.
// makePhone() -> { group, screen, draw(state), light? }. The phone's local frame: +Y = top edge, +Z = out of the screen, origin = centre.
// draw(state) only repaints when the state changes (cheap per frame). state = {
//   on 0..1 (screen brightness), mode "lock" | "chat", clock "11:42", date "Monday, 30 November",
//   notif { title, text, k 0..1 slide-in },  head { name, sub }  (chat header),
//   msgs [{ me: bool, text, k 0..1 pop-in, blur px (the text is painted blurred: unreadable at any focus) }],
//   draft "text being typed" (shown in the input bar), keys bool (keyboard up), seen "Seen" label under the last mine }
import * as THREE from "three";

const CW = 720, CH = 1560;   // canvas px (19.5:9)
function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function heart(g, x, y, s, c) { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = c; g.beginPath(); g.moveTo(0, 0.35); g.bezierCurveTo(-0.9, -0.25, -0.45, -1, 0, -0.5); g.bezierCurveTo(0.45, -1, 0.9, -0.25, 0, 0.35); g.fill(); g.restore(); }
function wrap(g, text, maxW) { const out = []; let line = ""; for (const w of text.split(" ")) { const t = line ? line + " " + w : w; if (g.measureText(t).width > maxW && line) { out.push(line); line = w; } else line = t; } if (line) out.push(line); return out; }
const FONT = (w, s) => `${w} ${s}px -apple-system, "SF Pro Text", "Helvetica Neue", Inter, sans-serif`;

function paint(g, s) {
  g.fillStyle = "#000"; g.fillRect(0, 0, CW, CH);
  if (s.mode === "chat") {
    g.fillStyle = "#0b0b0d"; g.fillRect(0, 0, CW, CH);
    // header
    g.fillStyle = "#1b1b1f"; g.fillRect(0, 0, CW, 190); g.fillStyle = "#fff"; g.font = FONT(600, 26); g.textAlign = "left"; g.fillText(s.clock || "11:42", 56, 56);
    g.fillStyle = "#3a3a40"; g.beginPath(); g.arc(120, 128, 38, 0, 7); g.fill(); heart(g, 120, 132, 30, "#ff4d6d");
    g.fillStyle = "#fff"; g.font = FONT(700, 34); g.fillText(s.head?.name || "", 176, 122); g.fillStyle = "#8e8e93"; g.font = FONT(400, 24); g.fillText(s.head?.sub || "", 176, 156);
    g.strokeStyle = "#5aa0ff"; g.lineWidth = 6; g.beginPath(); g.moveTo(48, 112); g.lineTo(30, 128); g.lineTo(48, 144); g.stroke();
    // messages, stacked from the bottom up
    const keys = s.keys ? 560 : 0, barY = CH - 150 - keys; let y = barY - 40; g.font = FONT(400, 34);
    const ms = (s.msgs || []).filter((m) => (m.k ?? 1) > 0.001);
    if (s.seen && ms.length && ms[ms.length - 1].me) { g.fillStyle = "#8e8e93"; g.font = FONT(500, 22); g.textAlign = "right"; g.fillText(s.seen, CW - 50, y); y -= 34; g.font = FONT(400, 34); }
    for (let i = ms.length - 1; i >= 0; i--) {
      const m = ms[i], k = m.k ?? 1, lines = wrap(g, m.text, 430), w = Math.max(...lines.map((l) => g.measureText(l).width)) + 56, h = lines.length * 46 + 34, x = m.me ? CW - 40 - w : 40;
      y -= h; g.save(); g.globalAlpha = Math.min(1, k * 1.4); g.translate(x + (m.me ? w : 0), y + h); g.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k); g.translate(-(x + (m.me ? w : 0)), -(y + h));
      g.fillStyle = m.me ? "#2f7cf6" : "#2a2a2f"; rr(g, x, y, w, h, 34); g.fill();
      g.fillStyle = "#fff"; g.textAlign = "left"; if (m.blur) g.filter = `blur(${m.blur}px)`; lines.forEach((l, j) => g.fillText(l, x + 28, y + 58 + j * 46)); g.filter = "none"; g.restore();
      y -= 22; if (y < 210) break; }
    // input bar + keyboard
    g.fillStyle = "#1b1b1f"; g.fillRect(0, barY, CW, CH - barY); g.strokeStyle = "#3a3a40"; g.lineWidth = 3; rr(g, 40, barY + 26, CW - 150, 74, 37); g.stroke();
    g.fillStyle = s.draft ? "#fff" : "#6b6b70"; g.font = FONT(400, 30); g.textAlign = "left"; if (s.draftBlur) g.filter = `blur(${s.draftBlur}px)`;
    const dr = s.draft || "Message"; g.save(); rr(g, 40, barY + 26, CW - 150, 74, 37); g.clip(); g.fillText(dr.length > 26 ? "…" + dr.slice(-26) : dr, 70, barY + 74); g.restore(); g.filter = "none";
    g.fillStyle = "#2f7cf6"; g.beginPath(); g.arc(CW - 70, barY + 63, 34, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.moveTo(CW - 70, barY + 44); g.lineTo(CW - 84, barY + 64); g.lineTo(CW - 56, barY + 64); g.fill(); g.fillRect(CW - 74, barY + 60, 8, 22);
    if (keys) { const ky = CH - keys; g.fillStyle = "#26262b"; g.fillRect(0, ky, CW, keys); const rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm"];
      rows.forEach((r, ri) => { const kw = 62, gap = 8, x0 = (CW - r.length * (kw + gap)) / 2; for (let i = 0; i < r.length; i++) { g.fillStyle = s.press === ri * 10 + i ? "#9a9aa2" : "#55555c"; rr(g, x0 + i * (kw + gap), ky + 30 + ri * 110, kw, 92, 12); g.fill(); g.fillStyle = "#fff"; g.font = FONT(400, 34); g.textAlign = "center"; g.fillText(r[i], x0 + i * (kw + gap) + kw / 2, ky + 88 + ri * 110); } });
      g.fillStyle = s.press === 99 ? "#9a9aa2" : "#55555c"; rr(g, 170, ky + 360, 380, 92, 12); g.fill(); }
  } else {
    // lock screen: dusk gradient wallpaper, big clock, notifications
    const gr = g.createLinearGradient(0, 0, CW, CH); gr.addColorStop(0, "#1d2a4a"); gr.addColorStop(0.55, "#3b2f5c"); gr.addColorStop(1, "#c06a7a"); g.fillStyle = gr; g.fillRect(0, 0, CW, CH);
    g.fillStyle = "rgba(255,255,255,.92)"; g.textAlign = "center"; g.font = FONT(500, 30); g.fillText(s.date || "Monday, 30 November", CW / 2, 230); g.font = FONT(700, 170); g.fillText(s.clock || "11:42", CW / 2, 400);
    const n = s.notif; if (n && (n.k ?? 1) > 0.001) { const k = n.k ?? 1, y = 520 + (1 - k) * -80; g.save(); g.globalAlpha = Math.min(1, k * 1.5);
      g.fillStyle = "rgba(245,245,250,.82)"; rr(g, 34, y, CW - 68, 170, 36); g.fill();
      g.fillStyle = "#34c759"; rr(g, 62, y + 30, 64, 64, 15); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.ellipse(94, y + 60, 20, 17, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(82, y + 70); g.lineTo(78, y + 84); g.lineTo(94, y + 74); g.fill();
      g.fillStyle = "#111"; g.textAlign = "left"; g.font = FONT(700, 30); g.fillText(n.title, 146, y + 58); const tw = g.measureText(n.title).width; if (n.heart) heart(g, 146 + tw + 26, y + 52, 22, "#ff2d55");
      g.fillStyle = "#6b6b70"; g.font = FONT(400, 24); g.textAlign = "right"; g.fillText("now", CW - 64, y + 56);
      g.fillStyle = "#222"; g.textAlign = "left"; g.font = FONT(400, 28); wrap(g, n.text, CW - 200).slice(0, 2).forEach((l, j) => g.fillText(l, 146, y + 102 + j * 36)); g.restore(); }
    g.fillStyle = "rgba(255,255,255,.85)"; rr(g, CW / 2 - 110, CH - 34, 220, 9, 5); g.fill();
  }
}

export function makePhone({ w = 0.0716, h = 0.1476, d = 0.0083, color = 0x2b2d31 } = {}) {
  const group = new THREE.Group(), r = 0.0105;
  const sh = new THREE.Shape(); sh.moveTo(-w / 2 + r, -h / 2); sh.lineTo(w / 2 - r, -h / 2); sh.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r); sh.lineTo(w / 2, h / 2 - r); sh.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2);
  sh.lineTo(-w / 2 + r, h / 2); sh.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r); sh.lineTo(-w / 2, -h / 2 + r); sh.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  const bg = new THREE.ExtrudeGeometry(sh, { depth: d - 0.002, bevelEnabled: true, bevelThickness: 0.001, bevelSize: 0.0009, bevelSegments: 4, curveSegments: 10 }); bg.translate(0, 0, -(d - 0.002) / 2);
  const body = new THREE.Mesh(bg, new THREE.MeshPhysicalMaterial({ color, metalness: 0.85, roughness: 0.32, clearcoat: 0.6, clearcoatRoughness: 0.2 })); group.add(body);
  // camera bump on the back (top-left seen from the back)
  const bump = new THREE.Mesh(new THREE.BoxGeometry(0.031, 0.031, 0.0016), new THREE.MeshPhysicalMaterial({ color: 0x1c1d20, metalness: 0.6, roughness: 0.25, clearcoat: 1 })); bump.position.set(w / 2 - 0.021, h / 2 - 0.021, -d / 2 - 0.0008); group.add(bump);
  for (const [x, y] of [[-0.007, 0.007], [0.007, -0.007], [-0.007, -0.007]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.0055, 0.0058, 0.0016, 24), new THREE.MeshPhysicalMaterial({ color: 0x050507, metalness: 0.2, roughness: 0.05, clearcoat: 1 })); l.rotation.x = Math.PI / 2; l.position.set(bump.position.x + x, bump.position.y + y, -d / 2 - 0.0018); group.add(l); }
  // screen: black glass + canvas emissive, rounded by an alpha mask in the shader-free way (rounded shape geometry)
  const cv = document.createElement("canvas"); cv.width = CW; cv.height = CH; const g = cv.getContext("2d"), map = new THREE.CanvasTexture(cv); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
  const sw = w - 0.0034, shh = h - 0.0034, sr = r - 0.0017, ss = new THREE.Shape(); ss.moveTo(-sw / 2 + sr, -shh / 2); ss.lineTo(sw / 2 - sr, -shh / 2); ss.quadraticCurveTo(sw / 2, -shh / 2, sw / 2, -shh / 2 + sr); ss.lineTo(sw / 2, shh / 2 - sr); ss.quadraticCurveTo(sw / 2, shh / 2, sw / 2 - sr, shh / 2); ss.lineTo(-sw / 2 + sr, shh / 2); ss.quadraticCurveTo(-sw / 2, shh / 2, -sw / 2, shh / 2 - sr); ss.lineTo(-sw / 2, -shh / 2 + sr); ss.quadraticCurveTo(-sw / 2, -shh / 2, -sw / 2 + sr, -shh / 2);
  const sg = new THREE.ShapeGeometry(ss, 10), uv = sg.attributes.uv, p = sg.attributes.position; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / sw + 0.5, p.getY(i) / shh + 0.5);
  const smat = new THREE.MeshPhysicalMaterial({ color: 0x000000, emissive: 0xffffff, emissiveMap: map, emissiveIntensity: 0, roughness: 0.55, metalness: 0, clearcoat: 0, envMapIntensity: 0.25, specularIntensity: 0 });
  const screen = new THREE.Mesh(sg, smat); screen.position.z = d / 2 + 0.0002; group.add(screen);
  const island = new THREE.Mesh(new THREE.CapsuleGeometry(0.0034, 0.011, 4, 12), new THREE.MeshBasicMaterial({ color: 0x000000 })); island.rotation.z = Math.PI / 2; island.position.set(0, h / 2 - 0.0085, d / 2 + 0.0004); group.add(island);
  group.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  let last = "";
  function draw(state) { const key = JSON.stringify(state); smat.emissiveIntensity = 1.6 * (state.on ?? 1); if (key === last) return; last = key; paint(g, state); map.needsUpdate = true; }
  // where a key is on the glass (phone-local x, y in metres) while the keyboard is up; press id for draw({ press }) (99 = space, -1 = send / none)
  const ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"], loc = (cx, cy) => [(cx / CW - 0.5) * sw, (0.5 - cy / CH) * shh];
  function key(ch) { ch = (ch || "").toLowerCase(); const ky = CH - 560;
    if (ch === "send") return { xy: loc(CW - 70, CH - 150 - 560 + 63), press: -1 };
    for (let ri = 0; ri < 3; ri++) { const i = ROWS[ri].indexOf(ch); if (i >= 0) { const x0 = (CW - ROWS[ri].length * 70) / 2; return { xy: loc(x0 + i * 70 + 31, ky + 76 + ri * 110), press: ri * 10 + i }; } }
    return ch === " " ? { xy: loc(360, ky + 406), press: 99 } : null; }   /* punctuation: no tap */
  return { group, screen, draw, key, size: { w, h, d } };
}
