// The script editor: a big, quiet text area, starter chips while it is empty,
// and a footer with length, estimated audio, the clean-up switch and Generate.

import { h, api, toast, secs, store as persist } from "./util.js";
import { icon } from "./icons.js";
import { currentVoiceId } from "./voices.js";
import { defaultsFor } from "./settings.js";
import { openProcessDialog } from "./takeMenu.js";

const SAMPLES = [
  { label: "Short hook", text: "Claude Code just got mods. A mod is a tiny TypeScript file that hooks into Claude Code, a bit like a browser extension. It can rewrite your prompt." },
  { label: "Explainer", text: "Here's the idea in one sentence: a hash map trades memory for speed. Instead of searching every item, you jump straight to the bucket where it must live." },
  { label: "News read", text: "Today's top story: researchers released a speech model small enough to run on a laptop, and fast enough to talk back in real time." },
  { label: "Emotions", text: "I can't believe it actually worked. [laugh] Okay, okay. [sigh] Let's run it one more time, just to be sure." },
  { label: "Numbers", text: "On October 3rd, 2026, version 4.5.1 shipped with 1,200 fixes, a 37% speed-up, and support for SQL, JSON, and GIFs." },
  { label: "Long read", text: "Streaming matters more than raw speed. When the first sentence starts playing while the rest is still being generated, a slow model can feel instant.\n\nThat is why this playground sends audio in chunks. Each chunk is decoded, queued and played back without gaps, while the waveform grows.\n\nOpen the details panel to watch the speed chart: above the dashed line, the model is producing audio faster than you can listen to it." },
];
const DEFAULT_CPS = { "qwen-clone": 14, "chatterbox-ml": 12, ming: 14, kokoro: 15 };

// The full parameter set for a model: defaults, the user's settings, and the voice
export function paramsFor(state, schema, mid) {
  const spec = schema.models[mid];
  const p = { ...defaultsFor(spec), ...(state.params?.[mid] || {}) };
  const field = spec.voice_field;
  if (field) p[field] = currentVoiceId(state, mid);
  return p;
}

export function mountEditor(host, ctx) {
  const { store, schema } = ctx;
  const ta = h("textarea", { id: "text", spellcheck: "true", placeholder: "Start typing here or paste any text you want to turn into speech…" });
  ta.value = persist("tts.text") ?? SAMPLES[0].text;
  const starters = h("div", { class: "starters" },
    h("div", { class: "lbl" }, "Get started with one of these"),
    h("div", { class: "chips" }, SAMPLES.map((s) => {
      const b = h("button", { class: "starter", type: "button", title: s.text }, icon("sparkles"), s.label);
      b.addEventListener("click", () => { ta.value = s.text; onInput(); ta.focus(); });
      return b;
    })));

  const count = h("span", { class: "num" });
  const est = h("span", { class: "num" });
  const hint = h("span", { class: "hint" });
  const quick = h("label", { class: "toggle quick", title: "Clean up & level new takes: trim silence, fades, padding and loudness. Noise removal and Pro voice are in Settings → Output. Off saves exactly what the model made; you can still process any take later from History (⋯)." },
    h("input", { type: "checkbox" }), h("span", { class: "sw" }), h("span", { class: "tl" }, "Clean-up"));
  const quickIn = quick.querySelector("input");
  quickIn.addEventListener("change", () => {
    const pf = store.get().postfx || {};
    store.set({ postfx: { ...pf, enabled: quickIn.checked, level: quickIn.checked } });
    toast(quickIn.checked ? "Clean-up & level on for new takes" : "Clean-up & level off for new takes");
  });
  const stopBtn = h("button", { class: "btn", type: "button", title: "Stop the running take and clear the queue (Esc)" }, icon("stop"), "Stop");
  const goBtn = h("button", { class: "btn primary big", type: "button" }, h("span", {}, "Generate"), h("kbd", {}, "⌘↵"));
  // Upload an existing recording and run only the clean-up steps on it (no generation)
  const fileIn = h("input", { type: "file", accept: "audio/*,video/*", hidden: true });
  const upBtn = h("button", { class: "btn", type: "button", title: "Upload an audio file and clean it up (denoise, pro voice, trim, loudness)" },
    icon("upload"), "Clean up audio");
  upBtn.addEventListener("click", () => fileIn.click());
  fileIn.addEventListener("change", async () => {
    const f = fileIn.files[0];
    fileIn.value = "";
    if (!f) return;
    try {
      toast(`Reading ${f.name}…`);
      const { take } = await api(`/api/upload-take?name=${encodeURIComponent(f.name)}`, { body: f });
      openProcessDialog(ctx, [take]);
    } catch (err) { toast(err.message, "bad"); }
  });
  stopBtn.addEventListener("click", () => ctx.stop());
  goBtn.addEventListener("click", () => ctx.generate());

  const foot = h("footer", { class: "editor-foot" },
    h("div", { class: "meta" }, count, est, hint), h("span", { class: "sp" }), quick, upBtn, fileIn, stopBtn, goBtn);
  // The details drawer sits between the text and the footer, so Generate stays in reach
  host.replaceChildren(h("div", { class: "editor-body" }, ta, starters), document.getElementById("details"), foot);

  const cps = (mid, p) => {
    const r = store.get().models?.rates || {};
    const key = mid === "chatterbox-ml" ? `${mid}:${p.ref || "default"}` : `${mid}:${p.ref}`;
    return r[key] || r[mid] || DEFAULT_CPS[mid];
  };
  const estimate = () => {
    const s = store.get();
    const text = ta.value.trim();
    return text ? text.length / cps(s.model, paramsFor(s, schema, s.model)) : 0;
  };
  ctx.estimate = estimate;

  function paintMeta() {
    const s = store.get();
    const n = ta.value.length;
    const max = schema.max_chars;
    count.textContent = `${n.toLocaleString()} / ${max.toLocaleString()}`;
    count.className = "num" + (n > max ? " over" : "");
    const e = estimate();
    const speed = ctx.historySpeed?.()[s.model];
    est.textContent = e ? `≈ ${secs(e, 0)} of audio${speed ? ` · ≈ ${secs(e / speed, 0)} to make` : ""}` : "";
    const st = s.models?.models?.[s.model];
    hint.replaceChildren();
    if (st && st.status !== "ready" && st.status !== "loading") {
      hint.append(icon("info"), `${schema.models[s.model].name} loads first${st.last_load ? ` (~${Math.round(st.last_load.total_s)} s)` : ""}`);
    }
    starters.hidden = ta.value.trim().length > 0;
  }
  function onInput() {
    persist("tts.text", ta.value);
    paintMeta();
  }
  ta.addEventListener("input", onInput);

  ctx.insertTag = (tag) => {
    const s0 = ta.selectionStart ?? ta.value.length, e0 = ta.selectionEnd ?? s0;
    const before = ta.value.slice(0, s0), after = ta.value.slice(e0);
    const ins = `${before && !/\s$/.test(before) ? " " : ""}${tag} `;
    ta.value = before + ins + after;
    ta.focus();
    ta.selectionStart = ta.selectionEnd = s0 + ins.length;
    onInput();
  };
  ctx.setText = (t) => { ta.value = t; onInput(); };
  ctx.focusText = () => ta.focus();

  ctx.generate = async () => {
    const s = store.get();
    const text = ta.value.trim();
    if (!text) { toast("Write something first.", "bad"); ta.focus(); return; }
    ctx.player.prime();
    try {
      const { id } = await api("/api/generate", {
        body: { model: s.model, text, params: paramsFor(s, schema, s.model), postfx: s.postfx || {} },
      });
      ctx.player.expect(id, estimate());
    } catch (err) { toast(err.message, "bad"); }
  };
  // Stop only touches takes: the running one and any queued after it. Preview
  // builds and model loads in the same queue carry on.
  // Processing jobs (History ⋯ → Process audio) count as takes here too.
  const takeIds = () => {
    const s = store.get();
    const ids = (s.queue || []).filter((q) => q.kind === "generate" || q.kind === "process").map((q) => q.id);
    if (s.job && s.job.status === "running") ids.unshift(s.job.id);
    if (s.processJob && s.processJob.status === "running") ids.unshift(s.processJob.id);
    return ids;
  };
  ctx.stop = async () => {
    const ids = takeIds();
    if (!ids.length) return;
    try {
      for (const id of ids) await api("/api/cancel", { body: { id } });
    } catch (err) { toast(err.message, "bad"); }
  };

  store.on((s) => !!(s.postfx?.enabled || s.postfx?.level), (on) => {
    quickIn.checked = on;
    quick.classList.toggle("on", on);
  });
  store.on((s) => s.models, paintMeta);
  store.on((s) => s.model, paintMeta, { now: false });
  store.on((s) => s.voices, paintMeta, { now: false });
  const paintStop = () => {
    const j = store.get().job;
    const running = !!(j && j.status === "running");
    stopBtn.hidden = !takeIds().length;
    goBtn.firstChild.textContent = running ? "Queue another" : "Generate";
  };
  store.on((s) => s.job, paintStop);
  store.on((s) => s.processJob, paintStop, { now: false });
  store.on((s) => s.queue, paintStop, { now: false });
}
