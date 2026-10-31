// Boots the studio: loads the schema and voice catalog, creates the store, mounts
// the editor, sidebar, player and system pill, and streams server events into them.

import { h, api, toast, $, store as persist, resolvePostfx } from "./util.js";
import { makeAppStore } from "./store.js";
import { SysMon } from "./sysmon.js";
import { Previewer } from "./voices.js";
import { mountEditor } from "./editor.js";
import { mountSettings } from "./settings.js";
import { HistoryPanel } from "./history.js";
import { Player } from "./player.js";
import { openModelPicker } from "./modelPicker.js";
import { openVoiceLibrary } from "./voiceLibrary.js";
import { modalOpen } from "./modal.js";
import { UploadsView } from "./uploads.js";

// Carry settings over from the previous playground layout (tts.* keys) once
function migrate(schema) {
  if (persist("tts3.params")) return {};
  const params = {}, voices = {};
  for (const [mid, spec] of Object.entries(schema.models)) {
    const old = persist(`tts.params.${mid}`);
    if (!old) continue;
    const field = spec.voice_field;
    if (field && old[field] !== undefined) voices[mid] = old[field];
    const { [field]: _, ...rest } = old;
    params[mid] = rest;
  }
  const out = { params, voices };
  const model = persist("tts.model");
  if (model && schema.models[model]) out.model = model;
  const pf = persist("tts.postfx");
  if (pf) out.postfx = { enabled: false, ...pf };
  return out;
}

async function main() {
  const [schema, cat] = await Promise.all([api("/api/schema"), api("/api/voices")]);
  const store = makeAppStore({
    model: "chatterbox-ml", voices: {}, params: {}, postfx: null, tab: "settings", details: false, live: true, view: "studio",
    ...migrate(schema),
  });
  store.set({ catalog: cat.voices, models: null, job: null, processJob: null, queue: [], previews: null });
  // Settings saved before denoise/level existed: loudness rode on the clean-up switch
  if (store.get().postfx) store.set({ postfx: resolvePostfx(store.get().postfx) });
  if (!schema.models[store.get().model]) store.set({ model: Object.keys(schema.models)[0] });

  const ctx = { store, schema };
  ctx.previewer = new Previewer(store);
  ctx.reloadCatalog = async () => {
    const { voices } = await api("/api/voices");
    store.set({ catalog: voices });
  };
  ctx.openModels = () => openModelPicker(ctx);
  ctx.openVoices = (m) => openVoiceLibrary(ctx, m);
  ctx.player = new Player(ctx);
  ctx.previewer.onPlay = () => ctx.player.live.pause();
  ctx.historySpeed = () => ctx.history?.speedByModel() || {};

  mountEditor($("#editor"), ctx);
  mountSettings($("#panel-settings"), ctx);
  ctx.history = new HistoryPanel($("#panel-history"), ctx);
  const sys = new SysMon($("#sysmon"));

  ctx.restore = (rec) => {
    if (!schema.models[rec.model]) return toast(`${rec.model_name || rec.model} is no longer in the playground`, "bad");
    const s = store.get();
    const field = schema.models[rec.model].voice_field;
    const { [field]: voice, ...params } = rec.params || {};
    store.set({
      model: rec.model,
      voices: { ...(s.voices || {}), [rec.model]: voice ?? "" },
      params: { ...(s.params || {}), [rec.model]: params },
      // Older takes map onto today's steps (they always had clean-up and loudness together)
      postfx: rec.postfx ? resolvePostfx(rec.postfx) : s.postfx,
      tab: "settings",
    });
    ctx.reloadForms(rec.model);
    ctx.setText(rec.text);
    toast(`Restored text and settings${rec.seed != null ? ` (seed ${rec.seed})` : ""}`, "ok");
  };

  // Sidebar tabs
  const tabs = [...document.querySelectorAll("#stabs [data-tab]")];
  tabs.forEach((b) => b.addEventListener("click", () => store.set({ tab: b.dataset.tab })));
  store.on((s) => s.tab, (tab) => {
    tabs.forEach((b) => { b.classList.toggle("on", b.dataset.tab === tab); b.setAttribute("aria-selected", b.dataset.tab === tab); });
    $("#panel-settings").hidden = tab !== "settings";
    $("#panel-history").hidden = tab !== "history";
    if (tab === "history") $("#hist-dot").hidden = true;
  });

  // Top-level views: the voice studio and Uploads (YouTube publish + insights)
  ctx.uploads = new UploadsView($("#uploads"));
  const views = [...document.querySelectorAll("#views [data-view]")];
  views.forEach((b) => b.addEventListener("click", () => store.set({ view: b.dataset.view })));
  store.on((s) => s.view, (view) => {
    const up = view === "uploads";
    views.forEach((b) => { b.classList.toggle("on", b.dataset.view === view); b.setAttribute("aria-selected", b.dataset.view === view); });
    document.body.classList.toggle("view-uploads", up);
    $("#uploads").hidden = !up;
    if (up) { ctx.player.live?.pause?.(); ctx.uploads.open(); }
  });

  // Keyboard
  document.addEventListener("keydown", (e) => {
    if (store.get().view === "uploads") return;
    const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || "");
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") { e.preventDefault(); ctx.generate(); return; }
    if (modalOpen()) return;
    if (e.key === "Escape") {
      if (store.get().tab === "history" && ctx.history.clearSelection()) return;
      if (store.get().details) store.set({ details: false });
      else if (!document.querySelector(".sel-pop, .menu, .popover:not([hidden])")) ctx.stop();
      return;
    }
    if (typing || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === " " && document.activeElement?.tagName !== "BUTTON") { e.preventDefault(); ctx.player.togglePlay(); }
  });

  // Live server events
  const es = new EventSource("/api/events");
  const conn = $("#conn");
  es.onopen = () => conn.classList.add("on");
  es.onerror = () => conn.classList.remove("on");
  const on = (name, fn) => es.addEventListener(name, (e) => {
    try { fn(JSON.parse(e.data)); } catch (err) { console.error(name, err); }
  });
  on("system", (s) => sys.update(s));
  on("models", (m) => store.set({ models: m }));
  on("job", (j) => {
    if (j.kind === "generate") store.set({ job: j });
    if (j.kind === "process") store.set({ processJob: j });
    ctx.player.onJob(j);
  });
  on("chunk", (c) => ctx.player.onChunk(c));
  on("yt", (ev) => ctx.uploads.onEvent(ev));
  on("queue", (q) => { store.set({ queue: q.items }); ctx.player.setQueue(q.items); });
  on("history", (ev) => {
    ctx.history.onEvent(ev);
    ctx.player.onHistory(ev);
    if (ev.added && store.get().tab !== "history") $("#hist-dot").hidden = false;
  });
  on("previews", (p) => {
    const patch = { previews: p };
    if (p.added) {
      const { model, voice, url } = p.added;
      const cat = store.get().catalog;
      if (cat?.[model]) {
        patch.catalog = { ...cat, [model]: { ...cat[model], voices: cat[model].voices.map((v) => (v.id === voice ? { ...v, preview: url } : v)) } };
      }
    }
    store.set(patch);
  });
}

main().catch((err) => {
  console.error(err);
  document.body.prepend(h("div", { class: "errbox", style: { margin: "20px" } }, `Could not start: ${err.message}`));
});
