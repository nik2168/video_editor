// Voice library dialog: every voice of a model with an instant preview, search,
// plus your own cloned voices with
// their original clip, and an "Add voice" flow for the cloning models.

import { h, api, toast, MODEL_COLORS } from "./util.js";
import { icon } from "./icons.js";
import { openModal } from "./modal.js";
import { AddVoice } from "./recorder.js";
import { avatar, currentVoiceId, previewButton, voiceList, MODEL_ICON } from "./voices.js";

const CLONE_MODELS = ["qwen-clone"];

export function openVoiceLibrary(ctx, model) {
  const { store, schema, previewer } = ctx;
  let mid = model || store.get().model;
  let query = "";
  let gender = "";
  let language = "";
  let adding = false;

  const search = h("input", { class: "input", type: "search", placeholder: "Search voices…" });
  search.addEventListener("input", () => { query = search.value.toLowerCase(); render(); });
  const mkSeg = (opts, set) => {
    const seg = h("div", { class: "seg" });
    for (const [val, label] of opts) {
      const b = h("button", { type: "button" }, label);
      b.dataset.v = val;
      b.addEventListener("click", () => { set(val); render(); });
      seg.append(b);
    }
    return seg;
  };
  const genderSeg = mkSeg([["", "All"], ["Female", "Female"], ["Male", "Male"]], (v) => { gender = v; });
  const langSeg = mkSeg([["", "All languages"], ["American", "American"], ["British", "British"], ["Hindi", "Hindi"]], (v) => { language = v; });
  const modelSeg = h("div", { class: "seg" });
  const modelBtns = Object.entries(schema.models).map(([id, spec]) => {
    const b = h("button", { type: "button", title: spec.tagline },
      h("span", { class: "dotc", style: { background: MODEL_COLORS[id], marginRight: "6px" } }), spec.name);
    b.addEventListener("click", () => { mid = id; adding = false; render(); });
    b.dataset.v = id;
    modelSeg.append(b);
    return b;
  });
  const filters = h("div", { class: "filters" },
    modelSeg, genderSeg, langSeg,
    h("div", { class: "searchbox" }, icon("search"), search));

  const addHost = h("div");
  const list = h("div", { class: "vgroups" });
  const body = h("div", {}, addHost, list);

  const status = h("div", { class: "preview-bar" });
  const buildBtn = h("button", { class: "btn sm", type: "button" }, icon("refresh-cw"), "Make missing previews");
  buildBtn.addEventListener("click", async () => {
    try {
      const r = await api("/api/previews/build", { body: {} });
      toast(r.queued ? `Making ${r.queued} preview${r.queued === 1 ? "" : "s"}…` : "Every preview is already made.");
    } catch (err) { toast(err.message, "bad"); }
  });
  const addBtn = h("button", { class: "btn sm primary", type: "button" }, icon("plus"), "Add voice");
  addBtn.addEventListener("click", () => { adding = true; render(); body.parentElement.scrollTop = 0; });
  const footer = h("div", { class: "row", style: { width: "100%" } }, status, buildBtn, addBtn);

  const use = (id) => {
    const s = store.get();
    const patch = { voices: { ...(s.voices || {}), [mid]: id }, model: mid };
    store.set(patch);
    ctx.reloadForms?.(mid);
    modal.close();
  };

  const removeVoice = async (v) => {
    if (!confirm(`Delete the voice "${v.name}"? Its clip, transcript and previews are removed from src/assets/voices/.`)) return;
    try {
      await api(`/api/refs/${encodeURIComponent(v.id)}`, { method: "DELETE" });
      await ctx.reloadCatalog();
      toast(`Deleted ${v.name}`);
    } catch (err) { toast(err.message, "bad"); }
  };

  // Hindi voices clone without a transcript and preview in Hindi; flipping drops the old previews
  const toggleLang = async (v) => {
    try {
      await api(`/api/refs/${encodeURIComponent(v.id)}/lang`, { body: { lang: v.lang === "hi" ? "en" : "hi" } });
      await ctx.reloadCatalog();
    } catch (err) { toast(err.message, "bad"); }
  };

  function row(v, selected) {
    const acts = h("div", { class: "acts" });
    if (v.kind === "clone") {
      const lb = h("button", { class: "btn xs ghost", type: "button", title: "Language spoken in the clip (click to switch)" },
        v.lang === "hi" ? "HI" : "EN");
      lb.addEventListener("click", (e) => { e.stopPropagation(); toggleLang(v); });
      acts.append(lb);
    }
    if (v.original) {
      const orig = h("button", { class: "btn xs ghost", type: "button", title: "Play the original recording" }, icon("file-audio"), "Original");
      orig.addEventListener("click", (e) => { e.stopPropagation(); previewer.toggleUrl(`orig|${v.id}`, v.original); });
      acts.append(orig);
    }
    acts.append(previewButton(previewer, mid, v.id));
    const useBtn = h("button", { class: `btn sm use${selected ? "" : ""}`, type: "button" },
      selected ? icon("check") : null, selected ? "In use" : "Use");
    useBtn.addEventListener("click", (e) => { e.stopPropagation(); use(v.id); });
    acts.append(useBtn);
    if (v.kind === "clone") {
      const del = h("button", { class: "btn xs ghost icon-only", type: "button", title: "Delete this voice" }, icon("trash"));
      del.addEventListener("click", (e) => { e.stopPropagation(); removeVoice(v); });
      acts.append(del);
    }
    const r = h("div", { class: `vrow${selected ? " cur" : ""}`, title: "Click to use this voice" },
      avatar(v, mid),
      h("div", { style: { minWidth: 0 } },
        h("div", { class: "t" }, v.name),
        h("div", { class: "d" }, v.desc)),
      acts);
    r.addEventListener("click", () => use(v.id));
    return r;
  }

  function render() {
    const s = store.get();
    modelBtns.forEach((b) => b.classList.toggle("on", b.dataset.v === mid));
    const all = voiceList(s, mid);
    const sel = currentVoiceId(s, mid);
    const filterable = all.some((v) => v.gender);
    genderSeg.hidden = langSeg.hidden = !filterable;
    genderSeg.querySelectorAll("button").forEach((b) => b.classList.toggle("on", b.dataset.v === gender));
    langSeg.querySelectorAll("button").forEach((b) => b.classList.toggle("on", b.dataset.v === language));
    const shown = all.filter((v) =>
      (!filterable || ((!gender || v.gender === gender) && (!language || v.language === language))) &&
      (!query || `${v.name} ${v.desc} ${v.group} ${v.id}`.toLowerCase().includes(query)));
    list.replaceChildren();
    if (!shown.length) {
      list.append(h("div", { class: "empty-state" }, all.length ? "No voices match." :
        "No voices yet. Add a 5-15 s clip of someone speaking to clone it."));
    }
    let group = null;
    for (const v of shown) {
      if (v.group !== group) {
        group = v.group;
        list.append(h("div", { class: "vgroup-h" }, group));
      }
      list.append(row(v, v.id === sel && s.model === mid));
    }
    addBtn.hidden = !CLONE_MODELS.includes(mid);
    if (adding && CLONE_MODELS.includes(mid)) {
      if (!addHost.firstChild) {
        const panel = new AddVoice({
          model: mid,
          onSaved: async (name) => { adding = false; addHost.replaceChildren(); await ctx.reloadCatalog(); use(name); },
          onClose: () => { adding = false; addHost.replaceChildren(); },
        });
        addHost.replaceChildren(panel.el);
      }
    } else addHost.replaceChildren();
    paintStatus();
  }

  function paintStatus() {
    const p = store.get().previews || {};
    const missing = p.missing ? Object.values(p.missing).reduce((a, b) => a + b, 0) : 0;
    const total = p.total_voices || 0;
    const mine = p.missing?.[mid] ?? 0;
    status.replaceChildren();
    if (p.running) {
      const pct = p.total ? (p.done / p.total) * 100 : 0;
      const cur = p.current ? `${schema.models[p.current.model]?.name} · ${p.current.voice || "built-in"}` : "";
      status.append(icon("loader", "spin"), h("span", {}, `Making previews ${p.done}/${p.total}`),
        h("div", { class: "bar" }, h("i", { style: { width: `${pct}%` } })), h("span", { class: "dim" }, cur));
    } else {
      status.append(icon(missing ? "info" : "circle-check"),
        h("span", {}, missing ? `${total - missing} of ${total} previews ready${mine ? ` · ${mine} missing for this model` : ""}` : `All ${total} previews ready`));
    }
    buildBtn.hidden = !missing || p.running;
  }

  const modal = openModal({
    title: "Voices",
    sub: "Listen to any voice, then pick one for your model.",
    filters, body, footer, width: 780,
    onClose: () => { offs.forEach((f) => f()); previewer.stop(); },
  });
  const offs = [
    store.on((s) => s.catalog, render, { now: false }),
    store.on((s) => s.previews, paintStatus, { now: false }),
  ];
  render();
  setTimeout(() => search.focus(), 30);
  return modal;
}

export { MODEL_ICON };
