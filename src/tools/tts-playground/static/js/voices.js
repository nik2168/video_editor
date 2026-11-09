// Voice catalog helpers and the previewer: one audio element that auditions
// cached voice/model samples, asking the server for any that are missing.

import { h, api, toast, hashColor, MODEL_COLORS } from "./util.js";
import { icon } from "./icons.js";

export const MODEL_ICON = { "qwen-clone": "user", "chatterbox-ml": "globe", ming: "sparkles", kokoro: "mic" };

export function voiceList(state, model) {
  return state.catalog?.[model]?.voices || [];
}

export function currentVoiceId(state, model) {
  const entry = state.catalog?.[model];
  if (!entry) return "";
  const chosen = state.voices?.[model];
  const ids = entry.voices.map((v) => v.id);
  if (chosen !== undefined && ids.includes(chosen)) return chosen;
  return ids.includes(entry.default) ? entry.default : ids[0] ?? "";
}

export function findVoice(state, model, id) {
  return voiceList(state, model).find((v) => v.id === id) || null;
}

export function voiceName(state, model, params) {
  const field = state.catalog?.[model]?.field;
  const v = field ? findVoice(state, model, params?.[field] ?? "") : null;
  return v ? v.name : "";
}

export function avatar(voice, model, size = "") {
  if (!voice) return h("span", { class: `avatar ${size}`, style: { background: "#26262b" } }, "?");
  if (voice.kind === "builtin") {
    return h("span", { class: `avatar ${size}`, style: { background: MODEL_COLORS[model] + "33", color: MODEL_COLORS[model] } },
      icon(MODEL_ICON[model] || "audio-lines"));
  }
  const initials = voice.name.replace(/[^A-Za-z ]/g, "").split(/\s+/).filter(Boolean).map((w) => w[0]).join("").slice(0, 2).toUpperCase()
    || voice.name.slice(0, 2).toUpperCase();
  return h("span", { class: `avatar ${size}`, style: { background: hashColor(voice.id || voice.name) } }, initials);
}

// One previewer for the whole app, so starting a sample stops any other
export class Previewer {
  constructor(store) {
    this.store = store;
    this.audio = new Audio();
    this.key = null; // "model|voice" currently playing
    this.pending = new Set(); // keys waiting for the server to make them
    this.subs = new Set();
    this.audio.addEventListener("ended", () => this.stop());
    this.audio.addEventListener("pause", () => { if (this.key && this.audio.ended) this.stop(); });
    // When a requested preview appears in the catalog, play it if it is still wanted
    store.on((s) => s.catalog, () => {
      for (const key of [...this.pending]) {
        const [m, v] = key.split("|");
        const url = findVoice(store.get(), m, v)?.preview;
        if (url) {
          this.pending.delete(key);
          if (this.want === key) this.start(key, url);
        }
      }
      this.emit();
    }, { now: false });
    // Preview run finished but a sample never landed: it failed. Stop the spinner and say why.
    store.on((s) => s.previews, (p) => {
      if (!p || p.running || !this.pending.size) return;
      this.pending.clear();
      toast(p.errors?.[0] || "That preview could not be made.", "bad");
      this.emit();
    }, { now: false });
  }

  on(fn) { this.subs.add(fn); return () => this.subs.delete(fn); }
  emit() { for (const fn of this.subs) fn(); }

  state(model, voice) {
    const key = `${model}|${voice}`;
    if (this.key === key) return "playing";
    if (this.pending.has(key)) return "pending";
    return findVoice(this.store.get(), model, voice)?.preview ? "ready" : "missing";
  }

  start(key, url) {
    this.onPlay?.();
    this.key = key;
    this.audio.src = url;
    this.audio.currentTime = 0;
    this.audio.play().catch(() => {});
    this.emit();
  }

  async toggle(model, voice) {
    const key = `${model}|${voice}`;
    if (this.key === key) { this.stop(); return; }
    this.want = key;
    const url = findVoice(this.store.get(), model, voice)?.preview;
    if (url) { this.start(key, url); return; }
    this.stop();
    this.want = key;
    this.pending.add(key);
    this.emit();
    try {
      const res = await api("/api/preview", { body: { model, voice } });
      if (res.url) {
        this.pending.delete(key);
        if (this.want === key) this.start(key, res.url);
      } else {
        toast("Making that preview now. It plays as soon as it is ready.");
      }
    } catch (err) {
      this.pending.delete(key);
      toast(err.message, "bad");
      this.emit();
    }
  }

  // Plays any URL (e.g. a voice's original clip) under its own key
  toggleUrl(key, url) {
    if (this.key === key) { this.stop(); return; }
    this.want = key;
    this.start(key, url);
  }

  stop() {
    this.audio.pause();
    this.key = null;
    this.want = null;
    this.emit();
  }
}

// A round play button that tracks the previewer state for one voice
export function previewButton(previewer, model, voice, { title } = {}) {
  const b = h("button", { class: "playbtn", type: "button", title: title || "Listen to a sample" });
  let off = null;
  const paint = () => {
    // Buttons are rebuilt freely; a removed one drops its subscription
    if (b.__mounted && !b.isConnected) { off?.(); return; }
    if (b.isConnected) b.__mounted = true;
    const st = previewer.state(model, voice);
    b.className = `playbtn${st === "playing" ? " on" : ""}${st === "missing" ? " missing" : ""}`;
    b.replaceChildren(icon(st === "playing" ? "pause" : st === "pending" ? "loader" : "play", st === "pending" ? "spin" : ""));
    b.title = st === "missing" ? "Make and play a sample" : st === "pending" ? "Making the sample…" : (title || "Listen to a sample");
  };
  b.addEventListener("click", (e) => { e.stopPropagation(); previewer.toggle(model, voice); });
  off = previewer.on(paint);
  paint();
  return b;
}
