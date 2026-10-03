// "Choose a model" dialog: one row per model with what it is good at, how big and
// fast it is, whether it is in memory (with live load progress), a sample to
// listen to, and load/unload. The footer holds the engine options.

import { h, api, toast, bytes, secs, MODEL_COLORS } from "./util.js";
import { icon } from "./icons.js";
import { Toggle } from "./controls.js";
import { openModal } from "./modal.js";
import { MODEL_ICON, previewButton, voiceList } from "./voices.js";

const LANGS = { kokoro: "9 languages", qwen: "10 languages", "qwen-clone": "10 languages", chatterbox: "English" };
export const STAGE_TEXT = {
  init: "Building graph", weights: "Reading weights", finalize: "Wiring weights", warmup: "Warming up",
  spawn: "Starting worker", session: "Creating session", unloading: "Unloading", ready: "Ready",
};
export const STATUS_TEXT = {
  unloaded: "Not loaded", loading: "Loading", ready: "In memory", error: "Failed to load", missing: "Not downloaded",
  unloading: "Unloading",
};

export function loadLine(st) {
  const d = st.detail || {};
  if (st.stage === "weights" && d.total) return `${bytes(d.bytes, 2)} / ${bytes(d.total, 2)}${d.eta != null ? ` · ${secs(d.eta)} left` : ""}`;
  if (d.expected) return `${secs(d.elapsed)} of ~${secs(d.expected)}`;
  return "";
}

export function openModelPicker(ctx) {
  const { store, schema, previewer } = ctx;
  const rows = {};
  const list = h("div", { class: "mlist" });

  for (const [mid, spec] of Object.entries(schema.models)) {
    const color = MODEL_COLORS[mid];
    const status = h("span", { class: "dim", style: { fontSize: "12px" } });
    const action = h("button", { class: "btn xs ghost", type: "button" });
    const facts = h("div", { class: "facts" });
    const loadBar = h("div", { class: "bar" }, h("i"));
    const loadTop = h("div", { class: "top" }, h("b"), h("span", { class: "num" }));
    const loadSub = h("div", { class: "sub" }, h("span"), h("span"));
    const load = h("div", { class: "mload" }, loadTop, loadBar, loadSub);
    const defVoice = store.get().catalog?.[mid]?.default ?? "";
    const listen = previewButton(previewer, mid, defVoice, { title: `Listen to ${spec.name}` });
    const check = h("span", { class: "check" }, icon("circle-check"));
    const row = h("div", { class: "mrow", style: { "--c": color }, tabindex: 0, role: "button" },
      h("span", { class: "mdot" }, icon(MODEL_ICON[mid])),
      h("div", {},
        h("div", { class: "title" }, h("b", {}, spec.name), ...(spec.badges || []).slice(0, 3).map((b, i) =>
          h("span", { class: `badge${i === 0 ? " c" : ""}` }, b))),
        h("div", { class: "tagline" }, spec.tagline || spec.blurb),
        facts),
      h("div", { class: "side" }, h("div", { class: "row" }, listen, check), h("div", { class: "row" }, status, action)),
      load);
    row.addEventListener("click", (e) => {
      if (e.target.closest("button")) return;
      store.set({ model: mid });
      modal.close();
    });
    row.addEventListener("keydown", (e) => { if (e.key === "Enter") { store.set({ model: mid }); modal.close(); } });
    action.addEventListener("click", async (e) => {
      e.stopPropagation();
      const st = store.get().models?.models?.[mid];
      const verb = st?.status === "ready" ? "unload" : "load";
      try {
        await api(`/api/models/${mid}/${verb}`, { body: mid === "kokoro" ? { provider: store.get().params?.kokoro?.provider } : {} });
      } catch (err) { toast(err.message, "bad"); }
    });
    rows[mid] = { row, status, action, facts, load, loadBar, loadTop, loadSub, check, spec };
    list.append(row);
  }

  const paint = () => {
    const s = store.get();
    const ms = s.models?.models || {};
    for (const [mid, r] of Object.entries(rows)) {
      const st = ms[mid] || {};
      r.row.classList.toggle("sel", s.model === mid);
      r.check.hidden = s.model !== mid;
      r.status.replaceChildren(h("span", { class: `status-dot ${st.status || ""}` }), STATUS_TEXT[st.status] || "–");
      const busy = st.status === "loading" || st.status === "unloading";
      r.action.hidden = busy || st.status === "missing";
      r.action.replaceChildren(icon(st.status === "ready" ? "power" : "zap"), st.status === "ready" ? "Unload" : "Load");
      r.action.title = st.status === "ready" ? "Free the memory this model uses" : "Load it now so the first take starts sooner";
      const speed = ctx.historySpeed?.()[mid];
      const voices = voiceList(s, mid).length;
      r.facts.replaceChildren(...[
        h("span", { title: "Size on disk" }, icon("memory"), bytes(st.disk_bytes)),
        speed ? h("span", { title: "Typical generation speed (from your takes)" }, icon("zap"), `${speed.toFixed(2)}× real time`) : null,
        h("span", {}, icon("globe"), LANGS[mid] || ""),
        voices ? h("span", {}, icon("user"), `${voices} voice${voices === 1 ? "" : "s"}`) : null,
        st.last_load ? h("span", { title: "Last load time" }, icon("history"), `loads in ~${secs(st.last_load.total_s, 0)}`) : null,
      ].filter(Boolean));
      r.load.hidden = !busy;
      if (busy) {
        const pct = st.pct || 0;
        r.loadBar.classList.toggle("indet", st.status === "unloading");
        r.loadBar.firstChild.style.width = `${pct}%`;
        r.loadTop.firstChild.textContent = STAGE_TEXT[st.stage] || st.stage || "";
        r.loadTop.lastChild.textContent = st.status === "unloading" ? "" : `${pct.toFixed(0)}%`;
        r.loadSub.firstChild.textContent = loadLine(st);
      }
      if (st.status === "error") r.status.title = st.error || "";
    }
  };

  // Engine options live here, next to the models they affect
  const settings = store.get().models?.settings || {};
  const opt = (key, label, title) => {
    const t = new Toggle({
      label, value: settings[key],
      onChange: async (v) => { try { await api("/api/settings", { body: { [key]: v } }); } catch (err) { toast(err.message, "bad"); } },
    });
    t.el.title = title;
    return t.el;
  };
  const footer = h("div", { class: "engine-opts" },
    opt("warmup", "Warm up after loading", "Runs one tiny generation so Metal kernels compile before your first take."),
    opt("keep_kokoro", "Keep Kokoro loaded", "Kokoro uses about 700 MB. Off frees it whenever a big MLX model loads."));

  const modal = openModal({
    title: "Choose a model",
    sub: "Only one of the large MLX models fits in memory; picking another loads it on your next take.",
    body: list,
    footer,
    onClose: () => { off1(); off2(); },
  });
  const off1 = store.on((s) => s.models, paint);
  const off2 = store.on((s) => s.model, paint, { now: false });
  return modal;
}
