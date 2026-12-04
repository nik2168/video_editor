// Shared DOM helpers for film.js (photo/page/three/phrase) and cards.js (2D diagram cards).
import { sm, cl } from "./studio.js";
export const dom = document.getElementById("dom"), gl = document.getElementById("gl");
export const el = (tag, cls, parent = dom, html = "") => { const e = document.createElement(tag); if (cls) e.className = cls; e.innerHTML = html; parent.appendChild(e); return e; };
export const img = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => i.decode().then(() => ok(i)); i.onerror = () => no(new Error("missing " + src)); i.src = src; });
export const ease = (k) => 0.5 - 0.5 * Math.cos(Math.PI * cl(k));
export const fadeUp = (e, a, t, y = 18) => { const k = sm(a, a + 0.45, t); e.style.opacity = k; e.style.transform = `translateY(${(1 - k) * y}px)`; };

// Marker ink: an SVG path that draws itself between a and a+len seconds.
export function ink(d, a, len = 0.55, parent = dom) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("class", "ink"); svg.setAttribute("viewBox", "0 0 1920 1080"); svg.setAttribute("width", 1920); svg.setAttribute("height", 1080);
  const p = document.createElementNS("http://www.w3.org/2000/svg", "path"); p.setAttribute("d", d); svg.appendChild(p); parent.appendChild(svg);
  const L = p.getTotalLength(); p.style.strokeDasharray = L;
  return (t) => { p.style.strokeDashoffset = L * (1 - sm(a, a + len, t)); };
}
// Marker shapes in frame px: hand-wobbly ellipse around a box, an arrow, an underline.
export const circle = ([x, y, w, h]) => { const cx = x + w / 2, cy = y + h / 2, rx = w / 2 + 26, ry = h / 2 + 22; let d = "";
  for (let i = 0; i <= 56; i++) { const a = -2.2 + i / 56 * Math.PI * 2.15, r = 1 + 0.035 * Math.sin(i * 0.9); d += (i ? "L" : "M") + (cx + Math.cos(a) * rx * r).toFixed(1) + " " + (cy + Math.sin(a) * ry * r).toFixed(1); } return d; };
export const arrow = ([x1, y1, x2, y2]) => { const a = Math.atan2(y2 - y1, x2 - x1), h = 46; const mx = (x1 + x2) / 2 + (y2 - y1) * 0.12, my = (y1 + y2) / 2 - (x2 - x1) * 0.12;
  return `M${x1} ${y1} Q${mx} ${my} ${x2} ${y2} M${x2 - h * Math.cos(a - 0.45)} ${y2 - h * Math.sin(a - 0.45)} L${x2} ${y2} L${x2 - h * Math.cos(a + 0.45)} ${y2 - h * Math.sin(a + 0.45)}`; };
export const underline = ([x, y, w]) => `M${x} ${y} Q${x + w * 0.5} ${y + 10} ${x + w} ${y - 4}`;

// Shared overlays: corner tag, bottom caption, marker notes, source line.
export function chrome(spec, parent = dom) {
  const fx = [];
  if (spec.tag) { const e = el("div", "tag" + (spec.tagGold ? " gold" : ""), parent, spec.tag); fx.push((t) => fadeUp(e, spec.tagAt ?? 0.15, t, 0)); }
  if (spec.cap) { const e = el("div", "ccap", parent, spec.cap); fx.push((t) => fadeUp(e, spec.capAt ?? 0.5, t)); }
  if (spec.src) { const e = el("div", "src", parent, spec.src); fx.push((t) => fadeUp(e, 0.3, t, 0)); }
  for (const m of spec.marks || []) {
    if (m.text) { const e = el("div", "marker", parent, m.text); Object.assign(e.style, { left: m.x + "px", top: m.y + "px", fontSize: (m.size || 64) + "px", transform: `rotate(${m.rot ?? -4}deg)` });
      fx.push((t) => { const k = sm(m.at, m.at + 0.5, t); e.style.clipPath = `inset(-20% ${100 - k * 100}% -20% -5%)`; }); }
    if (m.circle) fx.push(ink(circle(m.circle), m.at, 0.6, parent));
    if (m.arrow) fx.push(ink(arrow(m.arrow), m.at, 0.45, parent));
    if (m.underline) fx.push(ink(underline(m.underline), m.at, 0.35, parent));
  }
  return (t) => fx.forEach((f) => f(t));
}

