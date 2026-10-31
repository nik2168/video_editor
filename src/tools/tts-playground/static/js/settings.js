// Settings tab: the voice and model cards, the few controls that matter most for
// the chosen model, presets, then "Advanced" and "Output" tucked away.

import { h, toast, bytes, MODEL_COLORS } from "./util.js";
import { icon } from "./icons.js";
import { Select } from "./controls.js";
import { Form } from "./form.js";
import { avatar, currentVoiceId, findVoice, previewButton, MODEL_ICON } from "./voices.js";
import { STAGE_TEXT, STATUS_TEXT } from "./modelPicker.js";

const BUILTIN_PRESETS = {
  "qwen-clone": [
    // tuned 2026-10-20 on the own-voice clone (Whisper small.en + medium.en clean on both)
    { name: "Best", values: { size: "1.7b-8bit", temperature: 0.9, top_p: 1.0, top_k: 50, repetition_penalty: 1.5 } },
    // 0.6B at temp 0.9 turned "Claude" into "plot"; this sampling was clean
    { name: "Best · 0.6B fast", values: { size: "0.6b-8bit", temperature: 0.7, top_p: 0.9, top_k: 50, repetition_penalty: 1.1 } },
    { name: "ElevenLabs", values: { temperature: 0.9, lang: "english" }, voiceMatch: /elevenlabs/i },
    { name: "Steady (low temp)", values: { temperature: 0.6, top_p: 0.9 } },
  ],
  "chatterbox-ml": [
    { name: "Hindi, calm", values: { lang: "hi", exaggeration: 0.5, cfg_weight: 0.3 } },
    { name: "Hindi, energetic", values: { lang: "hi", exaggeration: 0.8, cfg_weight: 0.4, temperature: 0.9 } },
  ],
};

export function defaultsFor(spec) {
  const out = {};
  for (const g of spec.groups) for (const f of g.fields) if (f.type !== "tags") out[f.key] = f.default;
  return out;
}

export function mountSettings(host, ctx) {
  const { store, schema, previewer } = ctx;

  // --- voice + model cards ----------------------------------------------------------
  const voiceBtn = h("button", { class: "pick", type: "button", title: "Browse and listen to voices" });
  const modelBtn = h("button", { class: "pick", type: "button", title: "Choose a model" });
  voiceBtn.addEventListener("click", () => ctx.openVoices());
  modelBtn.addEventListener("click", () => ctx.openModels());
  const picks = h("div", { class: "picks" }, voiceBtn, modelBtn);

  const paintVoice = () => {
    const s = store.get();
    const mid = s.model;
    const id = currentVoiceId(s, mid);
    const v = findVoice(s, mid, id);
    voiceBtn.style.setProperty("--c", MODEL_COLORS[mid]);
    voiceBtn.replaceChildren(
      avatar(v, mid),
      h("span", { class: "lab" }, h("div", { class: "k" }, "VOICE"), h("div", { class: "t" }, v ? v.name : "Pick a voice"),
        h("div", { class: "s" }, v ? v.desc : "This model needs a voice clip")),
      v ? previewButton(previewer, mid, id) : null,
      h("span", { class: "chev" }, icon("chevron-right")));
  };
  const paintModel = () => {
    const s = store.get();
    const mid = s.model;
    const spec = schema.models[mid];
    const st = s.models?.models?.[mid] || {};
    const busy = st.status === "loading" || st.status === "unloading";
    let sub;
    if (busy) sub = `${STAGE_TEXT[st.stage] || "Loading"} · ${(st.pct || 0).toFixed(0)}%`;
    else if (st.status === "ready") sub = `In memory · ${spec.tagline}`;
    else sub = `${STATUS_TEXT[st.status] || ""}${st.last_load ? ` · loads in ~${Math.round(st.last_load.total_s)} s` : ""} · ${bytes(st.disk_bytes)}`;
    modelBtn.style.setProperty("--c", MODEL_COLORS[mid]);
    modelBtn.replaceChildren(
      h("span", { class: "mdot" }, icon(MODEL_ICON[mid])),
      h("span", { class: "lab" }, h("div", { class: "k" }, "MODEL"),
        h("div", { class: "t" }, spec.name),
        h("div", { class: "s" }, h("span", { class: `status-dot ${st.status || ""}` }), sub)),
      h("span", { class: "chev" }, icon("chevron-right")),
      h("span", { class: "loadbar" }, h("i", { style: { width: busy ? `${st.pct || 0}%` : "0%" } })));
  };

  // --- per-model forms (basic + advanced share one params object in the store) -------
  const basicHost = h("div", { class: "sect" });
  const advHost = h("div", { class: "cbody" });
  const forms = {};
  const merged = (mid) => ({ ...defaultsFor(schema.models[mid]), ...(store.get().params?.[mid] || {}) });

  const write = (mid, values) => {
    const s = store.get();
    store.set({ params: { ...(s.params || {}), [mid]: { ...(s.params?.[mid] || {}), ...values } } });
  };

  function buildForms(mid) {
    const spec = schema.models[mid];
    const values = merged(mid);
    const formCtx = {
      color: MODEL_COLORS[mid],
      insertTag: ctx.insertTag,
      external: () => merged(mid),
    };
    const basic = new Form(spec.groups, {
      values, ctx: formCtx, bare: true, filter: (f) => f.basic && !f.picker,
      onChange: (_, __, v) => { write(mid, v); adv.refresh(); },
    });
    const adv = new Form(spec.groups, {
      values, ctx: formCtx, filter: (f) => !f.basic && !f.picker,
      onChange: (_, __, v) => { write(mid, v); basic.refresh(); },
    });
    // Advanced groups open flat inside the collapsible section
    adv.el.querySelectorAll(".group.coll").forEach((g) => g.classList.add("open"));
    forms[mid] = { basic, adv };
    return forms[mid];
  }

  function showForms() {
    const mid = store.get().model;
    const f = forms[mid] || buildForms(mid);
    basicHost.replaceChildren(...(f.basic.empty ? [] : [f.basic.el]));
    advHost.replaceChildren(f.adv.el);
  }
  ctx.reloadForms = (mid) => {
    delete forms[mid];
    if (store.get().model === mid) showForms();
  };

  // --- presets ---------------------------------------------------------------------------
  const presetHost = h("div", { class: "sel" });
  const saveBtn = h("button", { class: "btn sm ghost", type: "button", title: "Save these settings as a preset" }, icon("save"), "Save");
  const resetBtn = h("button", { class: "btn sm ghost", type: "button", title: "Reset this model's settings to defaults" }, icon("rotate-ccw"), "Reset");
  const presetsRow = h("div", { class: "presets" }, presetHost, saveBtn, resetBtn);

  const applyPreset = (mid, p) => {
    const s = store.get();
    const patch = { params: { ...(s.params || {}), [mid]: { ...merged(mid), ...p.values } } };
    let voice = p.voice;
    if (p.voiceMatch) {
      voice = (s.catalog?.[mid]?.voices || []).find((v) => p.voiceMatch.test(v.id))?.id;
      if (!voice) toast("No matching voice in src/assets/voices/, so only the settings were applied.");
    }
    if (voice !== undefined) patch.voices = { ...(s.voices || {}), [mid]: voice };
    store.set(patch);
    ctx.reloadForms(mid);
    toast(`Preset "${p.name}" applied`, "ok");
  };

  function buildPresets() {
    const mid = store.get().model;
    const mine = JSON.parse(localStorage.getItem(`tts.presets.${mid}`) || "[]");
    const opts = [
      ...(BUILTIN_PRESETS[mid] || []).map((p, i) => ({ value: `b${i}`, label: p.name, group: "Built-in" })),
      ...mine.map((p, i) => ({ value: `u${i}`, label: p.name, group: "Saved", removable: true })),
    ];
    const sel = new Select({
      options: opts, value: "", placeholder: "Presets", searchable: false,
      onRemove: (o) => {
        const i = Number(o.value.slice(1));
        if (!mine[i] || !confirm(`Delete preset "${mine[i].name}"?`)) return;
        mine.splice(i, 1);
        localStorage.setItem(`tts.presets.${mid}`, JSON.stringify(mine));
        buildPresets();
      },
      onChange: (v) => {
        const p = v.startsWith("b") ? BUILTIN_PRESETS[mid][Number(v.slice(1))] : mine[Number(v.slice(1))];
        if (p) applyPreset(mid, p);
        sel.set("", true);
      },
    });
    presetHost.replaceChildren(sel.el);
  }
  saveBtn.addEventListener("click", () => {
    const s = store.get();
    const mid = s.model;
    const name = prompt(`Name this ${schema.models[mid].name} preset:`, "");
    if (!name?.trim()) return;
    const mine = JSON.parse(localStorage.getItem(`tts.presets.${mid}`) || "[]");
    const entry = { name: name.trim().slice(0, 40), values: merged(mid), voice: currentVoiceId(s, mid), at: Date.now() };
    const i = mine.findIndex((p) => p.name.toLowerCase() === entry.name.toLowerCase());
    if (i >= 0) { if (!confirm(`Replace "${mine[i].name}"?`)) return; mine[i] = entry; } else mine.push(entry);
    localStorage.setItem(`tts.presets.${mid}`, JSON.stringify(mine));
    buildPresets();
    toast(`Saved preset "${entry.name}"`, "ok");
  });
  resetBtn.addEventListener("click", () => {
    const mid = store.get().model;
    if (!confirm(`Reset every ${schema.models[mid].name} setting to its default?`)) return;
    const s = store.get();
    store.set({ params: { ...(s.params || {}), [mid]: defaultsFor(schema.models[mid]) } });
    ctx.reloadForms(mid);
    toast("Settings reset", "ok");
  });

  // --- advanced + output -------------------------------------------------------------------
  const adv = h("details", { class: "collapse" },
    h("summary", {}, icon("chevron-right", "caret"), "Advanced settings", h("span", { class: "sum" }, "sampling, seed, splitting")),
    advHost);
  const pfxSum = h("span", { class: "sum" });
  const pfxHost = h("div", { class: "cbody" });
  const out = h("details", { class: "collapse" },
    h("summary", {}, icon("chevron-right", "caret"), "Output", pfxSum), pfxHost);
  for (const d of [adv, out]) {
    const key = `tts3.open.${d === adv ? "adv" : "out"}`;
    d.open = localStorage.getItem(key) === "1";
    d.addEventListener("toggle", () => localStorage.setItem(key, d.open ? "1" : "0"));
  }
  const pfxForm = new Form(schema.postfx, {
    values: store.get().postfx || {},
    onChange: (_, __, v) => store.set({ postfx: v }),
  });
  const offNote = h("div", { class: "note pfx-off" },
    "All steps off: new takes are saved exactly as the model made them. You can still process any take later from History (⋯).");
  pfxHost.append(offNote);
  pfxHost.append(pfxForm.el);
  store.on((s) => s.postfx, (v) => {
    v = v || pfxForm.values();
    // Restore or the editor's quick switch can change these from outside the form
    const cur = pfxForm.values();
    if (Object.keys(v).some((k) => JSON.stringify(cur[k]) !== JSON.stringify(v[k]))) pfxForm.set(v);
    const parts = [];
    if (v.denoise) parts.push("no noise");
    if (v.pro) parts.push(String(v.pro_amount) === "0.6" ? "pro voice (gentle)" : "pro voice");
    if (v.enabled) parts.push("trim");
    if (v.level) parts.push(v.normalize === "peak" ? "peak" : `${v.lufs} LUFS${v.normalize === "dynamic" ? " even" : ""}`);
    offNote.hidden = parts.length > 0;
    if (!parts.length) parts.push("raw");
    parts.push(`${String(v.format || "wav").toUpperCase()} ${(Number(v.sample_rate || 24000) / 1000).toFixed(0)}k`);
    pfxSum.textContent = parts.join(" · ");
  });
  if (!store.get().postfx) store.set({ postfx: pfxForm.values() });

  host.replaceChildren(picks, basicHost, presetsRow, adv, out);

  store.on((s) => s.model, () => { paintVoice(); paintModel(); showForms(); buildPresets(); });
  store.on((s) => s.voices, paintVoice, { now: false });
  store.on((s) => s.catalog, paintVoice, { now: false });
  store.on((s) => s.models, paintModel, { now: false });
}
