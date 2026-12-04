// 2D data cards. Each: async (spec) => (t) => paint; spec.dur, spec.beat_times (s into the shot, from "beats" phrases).
// Every card's fields, beats and a tested example spec are in .claude/skills/3d-story-skill/edit.md and film/gallery.json.
// Text is always from the spec: a card never carries a video's own words.
import { sm, cl, lerp } from "./studio.js";
import { dom, el, img, ease, fadeUp, ink, chrome, circle, arrow, underline } from "./ui.js";

const SETS = { light: "layer light bg-light", dark: "layer dark bg-dark", paper: "layer light bg-paper" };
const NS = "http://www.w3.org/2000/svg";
// Set + content wrapper (slow push-in) + vignette; chrome stays unscaled on top.
function scene(spec, set) {
  dom.className = SETS[set];
  const w = el("div", "layer"); el("div", "vignette");
  const push = (t) => { w.style.transform = `scale(${1 + 0.04 * ease(t / spec.dur)})`; };
  return { w, push, over: chrome(spec) };
}
const place = (e, x, y, wd, h) => { Object.assign(e.style, { position: "absolute", left: x + "px", top: y + "px" }); if (wd) e.style.width = wd + "px"; if (h) e.style.height = h + "px"; return e; };
const marker = (p, text, x, y, size, rot, at) => { const e = place(el("div", "marker", p, text), x, y); e.style.fontSize = size + "px"; e.style.transform = `rotate(${rot}deg)`;
  return (t) => { const k = sm(at, at + 0.55, t); e.style.clipPath = `inset(-20% ${100 - k * 100}% -20% -5%)`; }; };
const svg = (p, wd = 1920, h = 1080) => { const s = document.createElementNS(NS, "svg"); s.setAttribute("viewBox", `0 0 ${wd} ${h}`); s.setAttribute("width", wd); s.setAttribute("height", h); Object.assign(s.style, { position: "absolute", left: 0, top: 0, overflow: "visible" }); p.appendChild(s); return s; };
const sp = (s, tag, attrs) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); s.appendChild(e); return e; };
const SH = "0 24px 60px rgba(0,0,0,.28), 0 4px 10px rgba(0,0,0,.12)";
const back = (k) => { const c = 1.70158; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };

export const CARDS = {
  async years(spec) {
    const { w, push, over } = scene(spec, "light"), { from, to } = spec, n = to - from, X0 = 180, X1 = 1740, Y = 720;
    const num = place(el("div", "big", w, from), 0, 150, 1920); Object.assign(num.style, { textAlign: "center", fontSize: "400px" });
    const s = svg(w); sp(s, "line", { x1: X0, x2: X1, y1: Y, y2: Y, stroke: "#bbb", "stroke-width": 6 });
    const prog = sp(s, "line", { x1: X0, x2: X0, y1: Y, y2: Y, stroke: "#111", "stroke-width": 10 });
    const px = (i) => X0 + (X1 - X0) * i / n;
    for (let i = 0; i <= n; i++) { sp(s, "line", { x1: px(i), x2: px(i), y1: Y - 22, y2: Y + 22, stroke: "#111", "stroke-width": i % 4 ? 3 : 5 });
      const l = place(el("div", "", w, from + i), px(i) - 60, Y + 36, 120); Object.assign(l.style, { textAlign: "center", font: "700 30px Antonio", letterSpacing: "2px", color: i % 4 ? "#888" : "#222" }); }
    const pin = sp(s, "path", { d: "M-22 -52 L22 -52 L0 -8 Z", fill: "#e2231a" });
    const lab = place(el("div", "", w, spec.label), 0, 850, 1920); Object.assign(lab.style, { textAlign: "center", font: "400 78px Anton", letterSpacing: "2px", textTransform: "uppercase" });
    return (t) => { const k = ease((t - 0.1) / (spec.dur - 0.6)), yr = Math.round(lerp(from, to, k)), x = lerp(X0, X1, k);
      num.textContent = yr; pin.setAttribute("transform", `translate(${x} ${Y - 4})`); prog.setAttribute("x2", x); fadeUp(lab, 1.8, t); push(t); over(t); };
  },

  async transitions(spec) {
    const { w, push, over } = scene(spec, "light"), b = spec.beat_times[0], W = 460, H = 400, Y = 280, xs = [150, 730, 1310];
    const cards = spec.items.map(([yr, nm], i) => { const c = place(el("div", "", w), xs[i], Y, W, H);
      Object.assign(c.style, { background: "#fff", boxShadow: SH, textAlign: "center", paddingTop: "70px" });
      el("div", "", c, yr).style.font = "400 170px/1 Anton"; const n = el("div", "", c, nm); n.style.cssText = "font:700 52px Antonio;letter-spacing:6px;text-transform:uppercase;margin-top:28px";
      if (i == 2 && spec.note) { const nt = place(el("div", "", c, spec.note), 0, 352, W); nt.style.cssText += ";text-align:center;font:400 30px Type;letter-spacing:3px;color:#777"; } return c; });
    const arrs = [0, 1].map((i) => place(el("div", "", w, "&rarr;"), xs[i] + W, Y + 120, 120)).map((a) => { a.style.cssText += ";text-align:center;font:400 110px Anton;color:#222"; return a; });
    const c2 = ink(circle([xs[1], Y, W, H]), b + 0.15, 0.7, w), at = [0.3, 1.2, 2.2];
    return (t) => { cards.forEach((c, i) => { const k = sm(at[i], at[i] + 0.5, t); let o = k, tr = `translateY(${(1 - k) * 30}px)`;
        if (i == 2) { o = k * 0.38; c.style.filter = "grayscale(1)"; } if (i == 1) { const l = sm(b, b + 0.5, t); tr = `translateY(${(1 - k) * 30 - 26 * l}px) scale(${1 + 0.05 * l})`; }
        c.style.opacity = o; c.style.transform = tr; });
      arrs.forEach((a, i) => { const k = sm(at[i + 1], at[i + 1] + 0.4, t); a.style.opacity = k * (i ? 0.35 : 1); }); c2(t); push(t); over(t); };
  },

  async price(spec) {
    const { w, push, over } = scene(spec, "light"), b = spec.beat_times[0], RW = 540, RH = 620, fx = [];
    const n = 28, pts = ["0 0", "100% 0", "100% calc(100% - 18px)"]; for (let i = n; i >= 0; i--) pts.push(`${(i / n * 100).toFixed(2)}% calc(100% - ${i % 2 ? 18 : 0}px)`);
    const rec = spec.items.map((it, i) => { const wrap = place(el("div", "", w), i ? 1020 : 330, 100, RW, RH); wrap.style.filter = "drop-shadow(0 22px 30px rgba(0,0,0,.3))";
      const p = el("div", "", wrap); p.style.cssText = `width:${RW}px;height:${RH}px;background:#f6f3ea;clip-path:polygon(${pts.join(",")});padding:56px 44px;font:400 34px/1.3 Type;color:#222;position:relative`;
      p.innerHTML = `<div style="font:400 62px Anton;letter-spacing:3px">${it[0].toUpperCase()}</div><div style="margin-top:6px;letter-spacing:2px;color:#555">${it[1].toUpperCase()}</div><div style="border-top:3px dashed #999;margin:28px 0"></div><div style="color:#777">CHIP</div><div style="font-size:42px;margin-bottom:26px">${it[2]}</div><div style="border-top:3px dashed #999;margin:12px 0 26px"></div>`;
      const tot = el("div", "", p); tot.style.cssText = "position:relative;display:flex;justify-content:space-between;align-items:flex-end;font:400 40px Type"; tot.innerHTML = `<span>TOTAL</span><span style="font:400 120px/1 Anton">${it[3]}</span>`;
      const hl = el("div", "", tot); hl.style.cssText = "position:absolute;left:-10px;right:-10px;top:22px;bottom:-4px;background:#ffd83a;mix-blend-mode:multiply;transform-origin:0 50%";
      return { wrap, hl, rot: i ? 2 : -2.2 }; });
    const at = [0.3, b], mk = marker(w, spec.marker, 560, 800, 78, -3, b + 1.5);
    return (t) => { rec.forEach((r, i) => { const k = ease((t - at[i]) / 0.8); r.wrap.style.opacity = sm(at[i], at[i] + 0.3, t);
        r.wrap.style.transform = `translateY(${(1 - k) * -900 * 0 + (1 - k) * 700}px) rotate(${r.rot * (0.5 + 0.5 * k)}deg)`; r.hl.style.transform = `scaleX(${sm(at[i] + 1.0, at[i] + 1.5, t)})`; }); mk(t); push(t); over(t); };
  },

  async burst(spec) {
    const { w, push, over } = scene(spec, "dark"), X0 = 200, X1 = 1720, YB = 740, N = 480;
    const s = svg(w); for (let i = 0; i <= 6; i++) sp(s, "line", { x1: X0, x2: X1, y1: YB - i * 100, y2: YB - i * 100, stroke: "#fff", "stroke-opacity": .09, "stroke-width": 2 });
    for (let i = 0; i <= 12; i++) sp(s, "line", { x1: X0 + (X1 - X0) * i / 12, x2: X0 + (X1 - X0) * i / 12, y1: YB, y2: YB - 600, stroke: "#fff", "stroke-opacity": .06, "stroke-width": 2 });
    sp(s, "line", { x1: X0, x2: X1, y1: YB + 10, y2: YB + 10, stroke: "#777", "stroke-width": 4 });
    const lbl = (txt, x, y, al) => { const e = place(el("div", "", w, txt), x, y, 400); e.style.cssText += `;text-align:${al};font:700 34px Antonio;letter-spacing:5px;color:#9a9690`; };
    lbl(spec.label || "ACTIVITY", X0, 130, "left"); lbl("TIME", X1 - 400, YB + 36, "right"); lbl("100%", X0 - 140, YB - 620, "left"); lbl("0", X0 - 60, YB - 30, "left");
    const f = (x) => { const bump = (c, wd, h) => h * Math.exp(-Math.pow((x - c) / wd, 2)); const j = Math.sin(x * 900) * 0.5 + Math.sin(x * 330);
      return 14 + 5 * Math.sin(x * 140) + bump(0.15, 0.012, 520 + 40 * j) + bump(0.145, 0.03, 80) + bump(0.64, 0.008, 70 + 8 * j); };
    const line = sp(s, "path", { fill: "none", stroke: "#fff", "stroke-width": 7, "stroke-linejoin": "round" }), dot = sp(s, "circle", { r: 13, fill: "#e2231a" });
    return (t) => { const k = cl((t - 0.4) / (spec.dur - 1.3)), m = Math.round(k * N); let d = "";
      for (let i = 0; i <= m; i++) { const x = i / N; d += (i ? "L" : "M") + (X0 + (X1 - X0) * x).toFixed(1) + " " + (YB - f(x)).toFixed(1); }
      line.setAttribute("d", d || "M0 0"); const xe = m / N; dot.setAttribute("cx", X0 + (X1 - X0) * xe); dot.setAttribute("cy", YB - f(xe)); dot.setAttribute("opacity", sm(0.4, 0.6, t)); push(t); over(t); };
  },

  async trio(spec) {
    const { w, push, over } = scene(spec, "light"), [b1, b2] = spec.beat_times, FL = 980;
    const imgs = await Promise.all(spec.files.map((f) => img("../assets/delivery/" + f)));
    const put = (i, h, x, cls) => { const e = el("img", "", w); e.src = imgs[i].src; const wd = h * imgs[i].naturalWidth / imgs[i].naturalHeight; Object.assign(e.style, { position: "absolute", left: x + "px", top: FL - h + "px", width: wd + "px", height: h + "px", filter: "drop-shadow(0 18px 22px rgba(0,0,0,.3))", transformOrigin: "50% 100%" }); return { e, wd, h }; };
    const sh = (x, wd) => { const e = place(el("div", "", w), x, FL - 14, wd, 28); e.style.cssText += ";border-radius:50%;background:rgba(0,0,0,.2);filter:blur(10px)"; return e; };
    const A = put(0, 900, 170), B = put(1, 640, 640), C = put(2, 420, 1500);
    const shs = [sh(160, 340), sh(650, 780), sh(1470, 220)];
    const [n1, n2] = spec.notes || [], none = () => {};
    const k1 = n1 ? ink("M830 250 L860 290 L930 190", b1 + 0.1, 0.35, w) : none, t1 = n1 ? marker(w, n1, 960, 170, 78, -4, b1 + 0.4) : none;
    const t2 = n2 ? marker(w, n2, 1330, 250, 70, 3, b2 + 0.3) : none;
    return (t) => { A.e.style.opacity = sm(0.1, 0.5, t); A.e.style.transform = `translateY(${(1 - ease(t / 0.7)) * 40}px)`; shs[0].style.opacity = sm(0.1, 0.5, t);
      const d = ease((t - b1) / 0.5); B.e.style.opacity = t < b1 ? 0 : 1; B.e.style.transform = `translateY(${-(1 - d) * 800}px)`; shs[1].style.opacity = d;
      const p = cl((t - b2) / 0.45); C.e.style.opacity = t < b2 ? 0 : 1; C.e.style.transform = `scale(${t < b2 ? 0 : back(p)})`; shs[2].style.opacity = p;
      k1(t); t1(t); t2(t); push(t); over(t); };
  },

  async budget(spec) {
    const { w, push, over } = scene(spec, "light"), [b1, b2] = spec.beat_times, X0 = 160, BW = 1600, Y = 430, BH = 190, T = spec.total;
    const U = spec.unit ? " " + spec.unit : "", big = place(el("div", "big", w, T + U), 0, 130, 1920); Object.assign(big.style, { textAlign: "center", fontSize: "230px" });
    const track = place(el("div", "", w), X0, Y, BW, BH); track.style.cssText += ";border:7px solid #111;background:#fff;box-shadow:0 14px 34px rgba(0,0,0,.18)";
    for (let i = 1; i < T; i++) { const tk = place(el("div", "", w), X0 + BW * i / T - 1, Y + BH + 8, 3, 20); tk.style.background = "#999"; }
    const cols = ["#111", "#7f7d78", "#d3d1cb"], at = [0.3, b1, b2]; let acc = 0;
    const seg = spec.parts.map(([nm, v], i) => { const x = X0 + BW * acc / T, wd = BW * v / T; acc += v;
      const f = place(el("div", "", w), x, Y, wd, BH); f.style.cssText += `;background:${cols[i]};transform-origin:0 50%`;
      const l = place(el("div", "", w, `<b style="font:400 56px Anton;display:block">${v}${U}</b>${nm.toUpperCase()}`), x, Y + BH + 44, wd); l.style.cssText += ";text-align:center;font:700 38px Antonio;letter-spacing:4px;color:#222"; return { f, l, a: at[i] }; });
    const edge = place(el("div", "", w), X0 + BW - 7, Y - 14, 14, BH + 28); edge.style.background = "#e2231a";
    return (t) => { seg.forEach((s) => { const k = ease((t - s.a) / 0.9); s.f.style.transform = `scaleX(${k})`; s.f.style.opacity = k > 0 ? 1 : 0; fadeUp(s.l, s.a + 0.5, t, 14); });
      edge.style.opacity = sm(b2 + 0.8, b2 + 1.1, t); push(t); over(t); };
  },

  async recap(spec) {
    const { w, push, over } = scene(spec, "paper"), bt = spec.beat_times, at = [0.2, bt[0], bt[1]], bd = bt[2];
    const rows = spec.items.map((tx, i) => { const c = place(el("div", "", w), 380, 90 + i * 150, 1160, 118); c.style.cssText += ";background:#fff;box-shadow:" + SH + ";display:flex;align-items:center;gap:30px;padding-left:28px";
      c.innerHTML = `<span style="background:#111;color:#fff;font:400 60px/1 Anton;width:78px;height:78px;display:flex;align-items:center;justify-content:center">${i + 1}</span><span style="font:400 62px Anton;letter-spacing:1px;text-transform:uppercase">${tx}</span>`; return c; });
    const eq = place(el("div", "", w, "="), 300, 545, 100); eq.style.cssText += ";font:400 120px/1 Anton;color:#e2231a";
    const ln = ink("M380 560 L1540 560", bd, 0.5, w), res = place(el("div", "big", w, spec.result), 0, 640, 1920); Object.assign(res.style, { textAlign: "center", fontSize: "230px", textTransform: "uppercase" });
    const ul = ink(underline([430, 905, 1060]), bd + 0.9, 0.4, w);
    return (t) => { rows.forEach((c, i) => fadeUp(c, at[i], t, 30)); ln(t); eq.style.opacity = sm(bd, bd + 0.3, t); fadeUp(res, bd + 0.35, t, 30); ul(t); push(t); over(t); };
  },

  async chart(spec) {
    const { w, push, over } = scene(spec, "dark"), b = spec.beat_times[0], YB = 840, S = 600 / 900, BW = 300, xs = [300, 760], cols = ["#7d7a75", "#f3f3f3"], at = [0.4, b];
    const s = svg(w); sp(s, "line", { x1: 180, x2: 1200, y1: YB, y2: YB, stroke: "#777", "stroke-width": 4 });
    const bars = spec.bars.map(([nm, v, lab], i) => { const h = v * S, e = place(el("div", "", w), xs[i], YB - h, BW, h); e.style.cssText += `;background:${cols[i]};transform-origin:50% 100%`;
      const val = place(el("div", "", w, lab), xs[i], YB - h - 112, BW); val.style.cssText += ";text-align:center;font:400 96px Anton;letter-spacing:1px;color:" + (i ? "#fff" : "#aaa");
      const n = place(el("div", "", w, nm.toUpperCase()), xs[i] - 40, YB + 28, BW + 80); n.style.cssText += ";text-align:center;font:700 42px Antonio;letter-spacing:5px;color:#ccc"; return { e, val, n, h, a: at[i] }; });
    const y1 = YB - spec.bars[0][1] * S, y2 = YB - spec.bars[1][1] * S, bt = b + 0.8;
    const br = ink(`M1090 ${y1} L1170 ${y1} L1170 ${y2 + 40} M1132 ${y2 + 84} L1170 ${y2 + 40} L1208 ${y2 + 84}`, bt, 0.7, w), mk = marker(w, spec.marker, 1235, (y1 + y2) / 2 - 50, 84, -4, b + 1.4);
    return (t) => { bars.forEach((r) => { const k = ease((t - r.a) / 0.9); r.e.style.transform = `scaleY(${k})`; r.e.style.opacity = k > 0 ? 1 : 0; fadeUp(r.val, r.a + 0.6, t, 12); fadeUp(r.n, r.a, t, 0); }); br(t); mk(t); push(t); over(t); };
  },

  async throttle(spec) {
    const { w, push, over } = scene(spec, "dark"), b = spec.beat_times[0], X0 = 220, X1 = 1700, YB = 780, H = 520, T0 = 0.4, T1 = spec.dur - 0.8, xb = (b - T0) / (T1 - T0), N = 400;
    const s = svg(w); sp(s, "line", { x1: X0, x2: X1, y1: YB, y2: YB, stroke: "#777", "stroke-width": 4 }); sp(s, "line", { x1: X0, x2: X0, y1: YB, y2: YB - H - 20, stroke: "#777", "stroke-width": 4 });
    const xd = X0 + (X1 - X0) * xb; sp(s, "line", { x1: xd, x2: xd, y1: YB, y2: YB - H - 20, stroke: "#fff", "stroke-opacity": .25, "stroke-width": 3, "stroke-dasharray": "10 12" });
    const lbl = (txt, x, y, col, al = "left", wd = 500) => { const e = place(el("div", "", w, txt), x, y, wd); e.style.cssText += `;text-align:${al};font:700 36px Antonio;letter-spacing:5px;color:${col}`; return e; };
    const [L1, L2, LP, LT] = spec.labels || ["SHORT TASK", "LONG TASK", "PERFORMANCE", "TEMPERATURE"];
    lbl("TIME", X1 - 500, YB + 28, "#9a9690", "right"); lbl(L1, X0 + 40, 130, "#9a9690"); lbl(L2, xd + 40, 130, "#9a9690");
    const pl = lbl("PERFORMANCE", X0 + 30, YB - H - 70, "#fff"); pl.style.top = "170px"; pl.style.left = "960px"; pl.style.display = "none";
    const lp = lbl("PERFORMANCE", X0 + 30, 800 - 0, "#fff"); lp.style.display = "none";
    const bump = (x, a, c) => sm(a, a + 0.03, x) * (1 - sm(c, c + 0.03, x)), q = xb + 0.04;
    const P = (x) => x < xb ? 0.06 + 0.8 * bump(x, 0.06, 0.2) : 0.06 + (0.8 - 0.12 * sm(xb + 0.28, xb + 0.5, x)) * sm(q, q + 0.03, x);
    const Tm = (x) => x < xb ? 0.1 + 0.07 * sm(0.06, 0.25, x) * (1 - sm(0.25, xb, x)) : 0.1 + 0.72 * (1 - Math.exp(-Math.max(0, x - q) / 0.2));
    const pp = sp(s, "path", { fill: "none", stroke: "#fff", "stroke-width": 7, "stroke-linejoin": "round" }), tp = sp(s, "path", { fill: "none", stroke: "#e2231a", "stroke-width": 7, "stroke-linejoin": "round" });
    const ltp = lbl(LT, X1 - 500, YB - H * 0.92 - 70, "#e2231a", "right"), lpp = lbl(LP, X0 + 120, YB - H * 0.93 - 56, "#fff"); lp.remove(); pl.remove();
    return (t) => { const m = Math.round(cl((t - T0) / (T1 - T0)) * N); let a = "", c = "";
      for (let i = 0; i <= m; i++) { const x = i / N, px = (X0 + (X1 - X0) * x).toFixed(1); a += (i ? "L" : "M") + px + " " + (YB - P(x) * H).toFixed(1); c += (i ? "L" : "M") + px + " " + (YB - Tm(x) * H).toFixed(1); }
      pp.setAttribute("d", a || "M0 0"); tp.setAttribute("d", c || "M0 0"); fadeUp(lpp, 0.5, t, 0); ltp.style.opacity = sm(b, b + 0.6, t); push(t); over(t); };
  },

  async universal(spec) {
    const { w, push, over } = scene(spec, "light"), b = spec.beat_times[0], SW = 440, SHH = 360, Y = 330;
    const ti = place(el("div", "", w, spec.title || ""), 0, 130, 1920); ti.style.cssText += ";text-align:center;font:400 120px Anton;text-transform:uppercase;letter-spacing:2px";
    const sl = spec.items.map((it, i) => { const [nm, ar] = it.split(" · "), e = place(el("div", "", w), 0, Y, SW, SHH);
      e.style.cssText += `;background:#fff;box-shadow:${SH};text-align:center;padding-top:110px;transform-origin:50% 50%`;
      e.innerHTML = `<div style="font:400 74px/1 Anton;text-transform:uppercase;letter-spacing:1px">${nm}</div><div style="font:400 42px Type;margin-top:22px;letter-spacing:2px">${ar}</div>`; return e; });
    const none = () => {}, mk = spec.marker ? marker(w, spec.marker, 1000, 735, 66, -3, b + 0.5) : none, ar = spec.marker ? ink(arrow([1180, 735, 1220, 690]), b + 0.4, 0.4, w) : none;
    return (t) => { const g = ease((t - 1.2) / 1.0), gap = 80 * g, x0 = 960 - SW - gap / 2, h = sm(b, b + 0.55, t);
      sl[0].style.left = x0 + "px"; sl[1].style.left = x0 + SW + gap + "px"; sl[0].style.zIndex = 1; sl[1].style.zIndex = 2;
      sl[0].style.opacity = 1 - 0.65 * h; sl[0].style.filter = `grayscale(${h})`; sl[0].style.transform = `scale(${1 - 0.05 * h})`;
      sl[1].style.background = h > 0.5 ? "#111" : "#fff"; sl[1].style.color = h > 0.5 ? "#fff" : "#111"; sl[1].style.transform = `translateY(${-30 * h}px) scale(${1 + 0.1 * h})`;
      sl[1].style.boxShadow = `0 ${24 + 30 * h}px ${60 + 30 * h}px rgba(0,0,0,${0.28 + 0.1 * h})`; mk(t); ar(t); push(t); over(t); };
  },

  async pressure(spec) {
    const { w, push, over } = scene(spec, "light"), b = spec.beat_times[0], PX = 340, PY = 110, PW = 1240, PH = 600, GX = PX + 50, GW = PW - 100, GY = PY + 130, GH = PH - 190, N = 300;
    const card = place(el("div", "", w), PX, PY, PW, PH); card.style.cssText += ";background:#fff;box-shadow:" + SH;
    const tt = place(el("div", "", w, spec.title || ""), GX, PY + 40, 600); tt.style.cssText += ";font:700 40px Antonio;letter-spacing:6px;color:#222";
    const s = svg(w); const bt = GY + GH; sp(s, "rect", { x: GX, y: GY, width: GW, height: GH, fill: "#f4f4f2", stroke: "#ccc", "stroke-width": 3 });
    for (let i = 1; i < 4; i++) sp(s, "line", { x1: GX, x2: GX + GW, y1: GY + GH * i / 4, y2: GY + GH * i / 4, stroke: "#ddd", "stroke-width": 2 });
    const f = (x) => 0.2 + 0.05 * Math.sin(x * 11) + 0.035 * Math.sin(x * 29 + 1) + 0.03 * Math.sin(x * 61);
    const area = sp(s, "path", { fill: "#47b85f", "fill-opacity": .85 }), top = sp(s, "path", { fill: "none", stroke: "#2d9344", "stroke-width": 5, "stroke-linejoin": "round" });
    const ck = ink("M470 790 L505 830 L570 735", b + 0.1, 0.4, w), mk = spec.marker ? marker(w, spec.marker, 600, 760, 80, -3, b + 0.4) : () => {};
    return (t) => { const m = Math.round(ease((t - 0.4) / (b + 0.2 - 0.4 + 1.2) ) * N * 0 + cl((t - 0.4) / (spec.dur - 1.4)) * N); let d = "";
      for (let i = 0; i <= m; i++) { const x = i / N; d += (i ? "L" : "M") + (GX + GW * x).toFixed(1) + " " + (bt - f(x) * GH).toFixed(1); }
      top.setAttribute("d", d || "M0 0"); area.setAttribute("d", d ? d + `L${GX + GW * m / N} ${bt} L${GX} ${bt}Z` : "M0 0"); ck(t); mk(t); push(t); over(t); };
  },

  async checks(spec) {
    const { w, push, over } = scene(spec, "paper"), [b1, b2] = spec.beat_times, at = [1.0, b1, b2];
    const sh = place(el("div", "", w), 300, 110, 1320, 800); sh.style.cssText += ";background:#fff;box-shadow:" + SH + ";transform:rotate(-1deg)";
    const hd = place(el("div", "", w, spec.title || ""), 380, 160, 1100); hd.style.cssText += ";font:400 38px Type;letter-spacing:4px;color:#666;transform:rotate(-1deg)";
    const rows = spec.items.map((tx, i) => { const y = 300 + i * 190, r = place(el("div", "", w), 0, 0, 1920, 1080), bx = place(el("div", "", r), 400, y, 96, 96); bx.style.border = "7px solid #111";
      place(el("div", "", r, tx), 540, y - 4, 1000).style.cssText += ";position:absolute;font:400 72px/104px Anton;text-transform:uppercase;white-space:nowrap";
      const tk = ink(`M${412} ${y + 52} L${442} ${y + 86} L${520} ${y - 24}`, at[i] + 0.25, 0.4, r); return { r, tk, a: at[i] }; });
    return (t) => { rows.forEach((o) => { fadeUp(o.r, o.a, t, 24); o.tk(t); }); push(t); over(t); };
  },
};
