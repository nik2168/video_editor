// History tab: your takes grouped by day, searchable, one click to play in the
// player bar, and a small menu per take (restore settings, re-run clean-up,
// download, delete).

import { h, api, toast, ago, secs, MODEL_COLORS } from "./util.js";
import { icon } from "./icons.js";
import { voiceName } from "./voices.js";

const PAGE = 40;

function dayLabel(t) {
  const d = new Date(t * 1000);
  const start = (x) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
  const diff = Math.round((start(new Date()) - start(d)) / 86400000);
  if (diff === 0) return "Today";
  if (diff === 1) return "Yesterday";
  return d.toLocaleDateString(undefined, { weekday: "long", month: "short", day: "numeric" });
}

let openMenu = null;
document.addEventListener("mousedown", (e) => { if (openMenu && !openMenu.el.contains(e.target)) openMenu.close(); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && openMenu) openMenu.close(); }, true);

function showMenu(anchor, items) {
  openMenu?.close();
  const el = h("div", { class: "menu", role: "menu" }, items.map((it) => {
    if (it === "-") return h("hr");
    const b = h("button", { type: "button", class: it.danger ? "danger" : "" }, icon(it.icon), it.label);
    b.addEventListener("click", () => { menu.close(); it.run(); });
    return b;
  }));
  document.body.append(el);
  const r = anchor.getBoundingClientRect();
  const top = r.bottom + 6 + el.offsetHeight > window.innerHeight ? r.top - el.offsetHeight - 6 : r.bottom + 6;
  el.style.top = `${Math.max(8, top)}px`;
  el.style.left = `${Math.max(8, Math.min(window.innerWidth - el.offsetWidth - 8, r.right - el.offsetWidth))}px`;
  anchor.classList.add("open");
  const menu = { el, close() { el.remove(); anchor.classList.remove("open"); if (openMenu === menu) openMenu = null; } };
  openMenu = menu;
}

export class HistoryPanel {
  constructor(host, ctx) {
    this.ctx = ctx;
    this.items = [];
    this.query = "";
    this.limit = PAGE;
    this.rows = new Map();
    this.search = h("input", { class: "input", type: "search", placeholder: "Search your takes…" });
    this.search.addEventListener("input", () => { this.query = this.search.value.toLowerCase(); this.limit = PAGE; this.render(); });
    this.list = h("div");
    this.more = h("div", { class: "hmore" });
    host.replaceChildren(h("div", { class: "searchbox hsearch" }, icon("search"), this.search), this.list, this.more);
    ctx.player.live.on(() => this.paintPlaying());
    this.load();
  }

  async load() {
    try {
      const { items } = await api("/api/history");
      this.items = items;
    } catch (err) { toast(err.message, "bad"); }
    this.render();
  }

  onEvent(ev) {
    if (ev.added) this.items.unshift(ev.added);
    if (ev.deleted) this.items = this.items.filter((r) => r.id !== ev.deleted);
    if (ev.updated) {
      const i = this.items.findIndex((r) => r.id === ev.updated.id);
      if (i >= 0) this.items[i] = ev.updated;
    }
    this.render();
  }

  speedByModel() {
    const by = {};
    for (const r of this.items.slice(0, 40)) {
      const s = r.metrics?.speed;
      if (s) (by[r.model] ||= []).push(s);
    }
    return Object.fromEntries(Object.entries(by).map(([k, v]) => [k, v.slice(0, 5).reduce((a, b) => a + b, 0) / Math.min(5, v.length)]));
  }

  render() {
    const s = this.ctx.store.get();
    document.getElementById("hist-count").textContent = this.items.length || "";
    const q = this.query;
    const rows = this.items.filter((r) => !q ||
      `${r.text} ${r.model_name} ${voiceName(s, r.model, r.params)} ${r.seed ?? ""}`.toLowerCase().includes(q));
    this.rows.clear();
    this.list.replaceChildren();
    if (!rows.length) {
      this.list.append(h("div", { class: "empty-state" }, this.items.length ? "No takes match." : "Your takes will appear here."));
    }
    let day = null;
    for (const r of rows.slice(0, this.limit)) {
      const label = dayLabel(r.created);
      if (label !== day) { day = label; this.list.append(h("div", { class: "hday" }, label)); }
      this.list.append(this.row(r, s));
    }
    const left = rows.length - this.limit;
    this.more.replaceChildren(left > 0 ? h("button", { class: "btn sm", type: "button", onclick: () => { this.limit += PAGE; this.render(); } }, `Show more (${left})`) : "");
    this.paintPlaying();
  }

  row(r, s) {
    const color = MODEL_COLORS[r.model];
    const play = h("button", { class: "playbtn", type: "button", title: "Play" }, icon("play"));
    play.addEventListener("click", () => {
      const p = this.ctx.player;
      if (p.jobId === r.id && p.live.duration()) p.togglePlay();
      else p.showTake(r).catch(() => toast("That file is missing.", "bad"));
    });
    const more = h("button", { class: "btn xs ghost icon-only more", type: "button", title: "More" }, icon("ellipsis"));
    more.addEventListener("click", () => showMenu(more, [
      { icon: "activity", label: "Play with details", run: () => { this.ctx.store.set({ details: true }); this.ctx.player.showTake(r); } },
      { icon: "history", label: "Restore text & settings", run: () => this.ctx.restore(r) },
      { icon: "wand", label: "Re-run output with current settings", run: () => this.reprocess(r) },
      { icon: "download", label: "Download", run: () => { location.href = `/out/${r.files.final}?dl=1`; } },
      "-",
      { icon: "trash", label: "Delete", danger: true, run: () => this.remove(r) },
    ]));
    const voice = voiceName(s, r.model, r.params);
    const el = h("div", { class: "hitem", style: { "--c": color } },
      play,
      h("div", { style: { minWidth: 0 } },
        h("div", { class: "txt", title: r.text }, r.text),
        h("div", { class: "meta" }, h("span", { class: "dotc" }),
          [r.model_name, voice, secs(r.duration), ago(r.created)].filter(Boolean).join(" · "))),
      more);
    this.rows.set(r.id, { el, play });
    return el;
  }

  paintPlaying() {
    const p = this.ctx.player;
    const playing = p.live.playing ? p.jobId : null;
    for (const [id, { el, play }] of this.rows) {
      const on = id === playing;
      el.classList.toggle("playing", on);
      play.classList.toggle("on", on);
      play.replaceChildren(icon(on ? "pause" : "play"));
    }
  }

  async reprocess(r) {
    try {
      await api("/api/postfx", { body: { id: r.id, postfx: this.ctx.store.get().postfx || {} } });
      toast("Output re-made with the current settings", "ok");
    } catch (err) { toast(err.message, "bad"); }
  }

  async remove(r) {
    if (!confirm("Delete this take and its audio files?")) return;
    try { await api(`/api/history/${r.id}`, { method: "DELETE" }); } catch (err) { toast(err.message, "bad"); }
  }
}
