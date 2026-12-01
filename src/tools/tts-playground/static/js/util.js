// Small DOM and formatting helpers shared by every module.

export function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "style" && typeof v === "object") {
      // Custom properties (--c) only take effect through setProperty
      for (const [prop, val] of Object.entries(v)) {
        if (prop.startsWith("--")) el.style.setProperty(prop, val);
        else el.style[prop] = val;
      }
    }
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "html") el.innerHTML = v;
    else if (v === true) el.setAttribute(k, "");
    else el.setAttribute(k, v);
  }
  for (const kid of kids.flat()) {
    if (kid == null || kid === false) continue;
    el.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
  }
  return el;
}

export const $ = (sel, root = document) => root.querySelector(sel);

// Icons live in icons.js (Lucide); re-exported so older modules keep importing from here
export { icon } from "./icons.js";

export function bytes(n, digits = 1) {
  if (n == null || !isFinite(n)) return "–";
  const units = ["B", "KB", "MB", "GB", "TB"];
  let i = 0;
  while (Math.abs(n) >= 1024 && i < units.length - 1) { n /= 1024; i++; }
  return `${n.toFixed(i < 2 ? 0 : digits)} ${units[i]}`;
}

export function secs(s, digits = 1) {
  if (s == null || !isFinite(s)) return "–";
  if (s < 60) return `${s.toFixed(digits)}s`;
  const m = Math.floor(s / 60);
  return `${m}m ${Math.round(s - m * 60)}s`;
}

export function clock(s) {
  if (!isFinite(s) || s < 0) s = 0;
  const m = Math.floor(s / 60);
  return `${m}:${(s - m * 60).toFixed(1).padStart(4, "0")}`;
}

export function ago(t) {
  const d = Date.now() / 1000 - t;
  if (d < 60) return "just now";
  if (d < 3600) return `${Math.floor(d / 60)}m ago`;
  if (d < 86400) return `${Math.floor(d / 3600)}h ago`;
  return new Date(t * 1000).toLocaleDateString(undefined, { month: "short", day: "numeric" });
}

export function db(x) {
  return x > 0 ? 20 * Math.log10(x) : -Infinity;
}

export function fmtNum(v, step) {
  const dec = step >= 1 ? 0 : Math.min(3, (String(step).split(".")[1] || "").length);
  return Number(v).toFixed(dec);
}

export function toast(msg, kind = "") {
  const host = $("#toasts");
  const el = h("div", { class: `toast ${kind}` }, msg);
  host.append(el);
  setTimeout(() => el.remove(), kind === "bad" ? 6000 : 3200);
}

export async function api(path, opts = {}) {
  const init = { method: opts.method || (opts.body !== undefined ? "POST" : "GET"), headers: {} };
  if (opts.body !== undefined) {
    if (opts.body instanceof Blob || opts.body instanceof ArrayBuffer) init.body = opts.body;
    else { init.body = JSON.stringify(opts.body); init.headers["Content-Type"] = "application/json"; }
  }
  const res = await fetch(path, init);
  let data = null;
  try { data = await res.json(); } catch { /* empty */ }
  if (!res.ok) throw new Error((data && data.error) || `${res.status} ${res.statusText}`);
  return data;
}

// A take's (or the settings') processing options with older keys mapped onto
// today's, mirroring postfx.resolve(): loudness used to ride on the clean-up switch.
export function resolvePostfx(pf) {
  const o = { ...(pf || {}) };
  if (!Object.keys(o).length) return o;
  if (o.enabled === undefined) o.enabled = true; // saved before the clean-up switch existed
  if (o.level === undefined) o.level = !!o.enabled && (o.normalize ?? "none") !== "none";
  if (o.normalize == null || o.normalize === "none") o.normalize = "lufs";
  o.denoise = !!o.denoise;
  o.pro = !!o.pro;
  delete o.enhance; // AI enhance was removed 2026-10-20
  return o;
}

export const STEPS = [
  { key: "denoise", opt: "denoise", label: "Remove background noise", short: "No noise", icon: "audio-lines", verb: "Removing noise" },
  { key: "pro", opt: "pro", label: "Pro voice", short: "Pro voice", icon: "sparkles", verb: "Polishing voice" },
  { key: "clean", opt: "enabled", label: "Trim silence & fades", short: "Trim", icon: "scissors", verb: "Trimming" },
  { key: "level", opt: "level", label: "Set loudness", short: "Loudness", icon: "gauge", verb: "Setting loudness" },
];

// Which steps are on: { denoise, pro, clean, level }
export function processingOf(pf) {
  const o = resolvePostfx(pf);
  return Object.fromEntries(STEPS.map((s) => [s.key, !!o[s.opt]]));
}

// kokoro/qwen/chatterbox are retired; kept so their old takes still render in history
export const MODEL_COLORS = { kokoro: "#38bdf8", qwen: "#a78bfa", "qwen-clone": "#34d399", "qwen-custom": "#2dd4bf", chatterbox: "#f5a524", "chatterbox-ml": "#fb7185", ming: "#60a5fa", upload: "#94a3b8" };

export function store(key, value) {
  try {
    if (value === undefined) return JSON.parse(localStorage.getItem(key) || "null");
    localStorage.setItem(key, JSON.stringify(value));
  } catch { return null; }
}

// One tooltip element follows whichever help icon is hovered
let tipEl = null;
export function attachTip(target, text) {
  if (!text) return;
  target.addEventListener("mouseenter", () => {
    tipEl?.remove();
    tipEl = h("div", { class: "tip" }, text);
    document.body.append(tipEl);
    const r = target.getBoundingClientRect();
    const w = tipEl.offsetWidth;
    tipEl.style.left = `${Math.max(8, Math.min(window.innerWidth - w - 8, r.left + r.width / 2 - w / 2))}px`;
    const top = r.top - tipEl.offsetHeight - 8;
    tipEl.style.top = `${top < 8 ? r.bottom + 8 : top}px`;
  });
  target.addEventListener("mouseleave", () => { tipEl?.remove(); tipEl = null; });
}

export function hashColor(str) {
  let x = 0;
  for (const c of str) x = (x * 31 + c.charCodeAt(0)) >>> 0;
  return `hsl(${x % 360} 55% 48%)`;
}

export function fitCanvas(cv) {
  const dpr = window.devicePixelRatio || 1;
  const w = Math.max(1, Math.round(cv.clientWidth * dpr));
  const ht = Math.max(1, Math.round(cv.clientHeight * dpr));
  if (cv.width !== w || cv.height !== ht) { cv.width = w; cv.height = ht; }
  return { w, h: ht, dpr, ctx: cv.getContext("2d") };
}

export function drawPeaks(cv, samples, color, opts = {}) {
  const { w, h: ht, ctx } = fitCanvas(cv);
  ctx.clearRect(0, 0, w, ht);
  if (!samples || !samples.length) return;
  const total = opts.total || samples.length;
  const cols = Math.max(1, Math.floor(w * Math.min(1, samples.length / total)));
  const per = samples.length / cols;
  const mid = ht / 2;
  ctx.fillStyle = color;
  for (let x = 0; x < cols; x++) {
    let mn = 0, mx = 0;
    const a = Math.floor(x * per), b = Math.min(samples.length, Math.floor((x + 1) * per));
    for (let i = a; i < b; i++) { const v = samples[i]; if (v < mn) mn = v; if (v > mx) mx = v; }
    const top = mid - mx * mid * 0.95, bot = mid - mn * mid * 0.95;
    ctx.fillRect(x, top, 1, Math.max(1, bot - top));
  }
  if (opts.progress != null) {
    ctx.fillStyle = "#ffffffcc";
    ctx.fillRect(Math.floor(opts.progress * w), 0, 2, ht);
  }
}
