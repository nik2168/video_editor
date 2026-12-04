// Shot kinds for a 3d-story film. __load(spec) builds one shot, __at(t) paints it at t seconds.
// spec.dur is the shot length; k = t / dur drives each move so retiming never changes the look.
// A video's film/scene.html calls boot({ MODES, CARDS }) with its own 3D modes (and optional extra cards).
import { R, sm, cl, lerp, render } from "./studio.js";

import { dom, gl, el, img, ease, fadeUp, ink, chrome } from "./ui.js";
import { CARDS } from "./cards.js";

let MODES = {};
const KINDS = {
  // 3D hardware shot from modes.js on a studio set.
  async three(spec) {
    gl.style.display = "block";
    const mode = await MODES[spec.mode](spec);
    dom.className = "layer " + (mode.S.dark ? "dark" : "light"); el("div", "vignette");
    const over = chrome(spec), html = mode.html ? mode.html(dom) : null;
    return (t) => { mode.at(t, cl(t / spec.dur)); render(mode.S); mode.overlay?.(); over(t); html?.(t); };
  },
  // A real source page: greyscale, tilted, soft except the quoted line, yellow highlight sweeps on.
  async page(spec) {
    dom.className = "layer " + (spec.dark ? "dark bg-dark" : "light bg-light");
    const st = el("div", "stage3d"), sheet = el("div", "sheet", st), src = "../assets/delivery/evidence/" + spec.file;
    await img(src);
    const soft = el("img", "soft", sheet); soft.src = src; const sharp = el("img", "", sheet); sharp.src = src;
    const k3 = 1440 / spec.size[0], rects = spec.rects.map(([x, y, w, h]) => [x * k3, y * k3, w * k3, h * k3]);
    const top = Math.min(...rects.map((r) => r[1])) - 70, bot = Math.max(...rects.map((r) => r[1] + r[3])) + 70;
    sharp.style.maskImage = `linear-gradient(to bottom, transparent ${top - 60}px, #000 ${top}px, #000 ${bot}px, transparent ${bot + 60}px)`;
    const hls = rects.map(([x, y, w, h]) => { const e = el("div", "hl", sheet); Object.assign(e.style, { left: x - 4 + "px", top: y + 2 + "px", width: w + 8 + "px", height: h - 2 + "px" }); return e; });
    const cx = (Math.min(...rects.map((r) => r[0])) + Math.max(...rects.map((r) => r[0] + r[2]))) / 2, cy = (top + bot) / 2;
    sheet.style.transformOrigin = `${cx}px ${cy}px`; el("div", "vignette");
    const [rx, ry] = spec.tilt || [9, -14], over = chrome(spec);
    return (t) => {
      const k = ease(t / spec.dur), z = lerp(spec.zoom?.[0] ?? 1.08, spec.zoom?.[1] ?? 1.32, k);
      sheet.style.transform = `translate(${720 - cx}px, ${450 - cy}px) rotateX(${lerp(rx, rx * 0.55, k)}deg) rotateY(${lerp(ry, ry * 0.6, k)}deg) scale(${z})`;
      const span = 0.75 / hls.length; hls.forEach((e, i) => { e.style.transform = `scaleX(${sm(0.55 + i * span, 0.55 + (i + 1) * span, t)})`; });
      over(t);
    };
  },
  // A photo (teardown, product, person) on a studio or paper set with marker notes.
  async photo(spec) {
    dom.className = "layer " + ({ light: "light bg-light", dark: "dark bg-dark", paper: "light bg-paper" }[spec.set || "light"]);
    const src = spec.file.startsWith("/") ? spec.file : "../assets/delivery/" + spec.file, i = await img(src);
    const card = el("div", "photo" + (spec.polaroid ? " polaroid" : "")), im = el("img", "", card); im.src = src;
    const w = spec.w || 1500, h = w * i.naturalHeight / i.naturalWidth; Object.assign(im.style, { width: w + "px", height: h + "px" });
    if (spec.bare) { card.style.background = "none"; card.style.boxShadow = "none"; card.style.padding = 0; }
    el("div", "vignette"); const over = chrome(spec);
    const [x0, y0] = spec.at || [0, 0], rot = spec.rot ?? -1.5;
    return (t) => { const k = ease(t / spec.dur), z = lerp(spec.zoom?.[0] ?? 1, spec.zoom?.[1] ?? 1.08, k);
      card.style.transform = `translate(calc(-50% + ${x0 + (spec.pan?.[0] ?? 0) * k}px), calc(-50% + ${y0 + (spec.pan?.[1] ?? 0) * k}px)) rotate(${rot + 0.8 * k}deg) scale(${z})`; over(t); };
  },
  // One big line of condensed caps with an optional red marker aside.
  async phrase(spec) {
    dom.className = "layer " + (spec.dark ? "dark bg-dark" : "light bg-light");
    const box = el("div", "phrase"), h = el("h1", "", box, spec.text);
    const mk = spec.marker ? el("div", "marker", box, spec.marker) : null; el("div", "vignette"); const over = chrome(spec);
    return (t) => { fadeUp(h, 0.05, t, 30); h.style.transform += ` scale(${lerp(1, 1.04, ease(t / spec.dur))})`;
      if (mk) { const k = sm(spec.markerAt ?? 0.7, (spec.markerAt ?? 0.7) + 0.5, t); mk.style.clipPath = `inset(-20% ${100 - k * 100}% -20% -5%)`; } over(t); };
  },
  // Transparent overlay (dateline / tag / caption) composited over footage by ffmpeg.
  async overlay(spec) {
    // spec.bg: an opaque studio backdrop (light|dark) for keyed memes; otherwise transparent.
    dom.className = "layer" + (spec.bg ? ` ${spec.bg} bg-${spec.bg}` : ""); if (spec.bg) el("div", "vignette"); const fx = [chrome(spec)];
    if (spec.dateline) { const d = el("div", "dateline"); el("b", "", d, spec.dateline[0]); el("i", "", d, spec.dateline[1]); }
    return (t) => fx.forEach((f) => f(t));
  },
};

Object.assign(KINDS, CARDS);

let paint = null;
export function boot({ MODES: modes = {}, CARDS: extra = {} } = {}) {
  MODES = modes; Object.assign(KINDS, extra);
  window.__load = async (spec) => {
    dom.innerHTML = ""; dom.className = "layer"; gl.style.display = "none"; paint = null;
    R.clear();
    if (!KINDS[spec.kind]) throw new Error(`unknown kind ${spec.kind}`);
    if (spec.kind === "three" && !MODES[spec.mode]) throw new Error(`unknown 3D mode ${spec.mode}`);
    paint = await KINDS[spec.kind](spec);
    if (document.fonts) await document.fonts.ready;
    return true;
  };
  window.__at = (t) => { if (paint) paint(t); };
  window.__ready = true;
}
