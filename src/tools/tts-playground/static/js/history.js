// History tab: your takes grouped by day, searchable, one click to play in the
// player bar. Each take shows which processing steps it has, and a ⋯ menu to
// process it later (noise removal, pro voice, trim, loudness), restore, download or
// delete. Tick takes (shift-click for a range, or Select all) to process or
// delete many at once.

import { h, api, toast, ago, secs, MODEL_COLORS, processingOf, STEPS } from "./util.js";
import { icon } from "./icons.js";
import { voiceName } from "./voices.js";
import { showMenu, takeMenuItems, openProcessDialog, deleteTakes } from "./takeMenu.js";

const PAGE = 40;

function dayLabel(t) {
  const d = new Date(t * 1000);
  const start = (x) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
  const diff = Math.round((start(new Date()) - start(d)) / 86400000);
  if (diff === 0) return "Today";
  if (diff === 1) return "Yesterday";
  return d.toLocaleDateString(undefined, { weekday: "long", month: "short", day: "numeric" });
}

export class HistoryPanel {
  constructor(host, ctx) {
    this.ctx = ctx;
    this.items = [];
    this.query = "";
    this.limit = PAGE;
    this.rows = new Map();
    this.filtered = [];
    this.sel = new Set();
    this.anchor = null; // last ticked id, for shift-click ranges
    this.search = h("input", { class: "input", type: "search", placeholder: "Search your takes…" });
    this.search.addEventListener("input", () => { this.query = this.search.value.toLowerCase(); this.limit = PAGE; this.render(); });
    this.buildSelBar();
    this.list = h("div", { class: "hlist" });
    this.more = h("div", { class: "hmore" });
    host.replaceChildren(h("div", { class: "searchbox hsearch" }, icon("search"), this.search), this.selBar, this.list, this.more);
    ctx.player.live.on(() => this.paintPlaying());
    ctx.store.on((s) => s.queue, () => this.paintBusy(), { now: false });
    ctx.store.on((s) => s.processJob, () => this.paintBusy(), { now: false });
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
    const gone = ev.deleted_many || (ev.deleted ? [ev.deleted] : null);
    if (gone) {
      const set = new Set(gone);
      this.items = this.items.filter((r) => !set.has(r.id));
      for (const id of gone) this.sel.delete(id);
    }
    if (ev.updated) {
      const i = this.items.findIndex((r) => r.id === ev.updated.id);
      if (i >= 0) this.items[i] = ev.updated;
    }
    this.render();
  }

  find(id) { return this.items.find((r) => r.id === id) || null; }

  speedByModel() {
    const by = {};
    for (const r of this.items.slice(0, 40)) {
      const s = r.metrics?.speed;
      if (s) (by[r.model] ||= []).push(s);
    }
    return Object.fromEntries(Object.entries(by).map(([k, v]) => [k, v.slice(0, 5).reduce((a, b) => a + b, 0) / Math.min(5, v.length)]));
  }

  // --- selection --------------------------------------------------------------------------
  buildSelBar() {
    this.allBox = h("input", { type: "checkbox", class: "hcheck", title: "Select all matching takes" });
    this.allBox.addEventListener("change", () => this.toggleAll());
    this.selLabel = h("span", { class: "hsel-l" });
    const allLabel = h("label", { class: "hsel-all" }, this.allBox, this.selLabel);
    this.selProcess = h("button", { class: "btn xs", type: "button", title: "Remove noise, pro voice, trim or set loudness for the selected takes" },
      icon("wand"), "Process…");
    this.selProcess.addEventListener("click", () => openProcessDialog(this.ctx, this.selected()));
    this.selDelete = h("button", { class: "btn xs danger", type: "button" }, icon("trash"), "Delete");
    this.selDelete.addEventListener("click", async () => {
      if (await deleteTakes(this.ctx, this.selected())) this.clearSelection();
    });
    this.selClear = h("button", { class: "btn xs ghost icon-only", type: "button", title: "Clear selection (Esc)" }, icon("x"));
    this.selClear.addEventListener("click", () => this.clearSelection());
    this.selBar = h("div", { class: "hselbar" }, allLabel, h("span", { class: "sp" }), this.selProcess, this.selDelete, this.selClear);
  }

  selected() { return this.items.filter((r) => this.sel.has(r.id)); }

  clearSelection() {
    if (!this.sel.size) return false;
    this.sel.clear();
    this.paintSelection();
    return true;
  }

  toggleAll() {
    const ids = this.filtered.map((r) => r.id);
    const all = ids.length && ids.every((id) => this.sel.has(id));
    for (const id of ids) all ? this.sel.delete(id) : this.sel.add(id);
    this.anchor = null;
    this.paintSelection();
  }

  tick(id, on, shift) {
    const order = this.filtered.map((r) => r.id);
    if (shift && this.anchor && order.includes(this.anchor)) {
      const [a, b] = [order.indexOf(this.anchor), order.indexOf(id)].sort((x, y) => x - y);
      for (const rid of order.slice(a, b + 1)) on ? this.sel.add(rid) : this.sel.delete(rid);
    } else {
      on ? this.sel.add(id) : this.sel.delete(id);
    }
    this.anchor = id;
    this.paintSelection();
  }

  paintSelection() {
    const n = this.sel.size;
    const ids = this.filtered.map((r) => r.id);
    const inView = ids.filter((id) => this.sel.has(id)).length;
    this.allBox.checked = ids.length > 0 && inView === ids.length;
    this.allBox.indeterminate = inView > 0 && inView < ids.length;
    this.selLabel.textContent = n
      ? `${n} selected`
      : `Select all ${ids.length}${this.query ? " matching" : ""}`;
    this.selBar.hidden = !this.items.length || !ids.length;
    this.selBar.classList.toggle("on", n > 0);
    this.selProcess.hidden = this.selDelete.hidden = this.selClear.hidden = n === 0;
    this.list.classList.toggle("selecting", n > 0);
    for (const [id, row] of this.rows) {
      row.box.checked = this.sel.has(id);
      row.el.classList.toggle("sel", this.sel.has(id));
    }
  }

  // --- list ---------------------------------------------------------------------------------
  render() {
    const s = this.ctx.store.get();
    document.getElementById("hist-count").textContent = this.items.length || "";
    const q = this.query;
    const rows = this.items.filter((r) => !q ||
      `${r.text} ${r.model_name} ${voiceName(s, r.model, r.params)} ${r.seed ?? ""}`.toLowerCase().includes(q));
    this.filtered = rows;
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
    this.paintSelection();
    this.paintBusy();
  }

  row(r, s) {
    const color = MODEL_COLORS[r.model];
    const box = h("input", { type: "checkbox", class: "hcheck", title: "Select (shift-click for a range)" });
    box.addEventListener("click", (e) => { e.stopPropagation(); this.tick(r.id, box.checked, e.shiftKey); });
    const play = h("button", { class: "playbtn", type: "button", title: "Play" }, icon("play"));
    play.addEventListener("click", () => {
      const p = this.ctx.player;
      if (p.jobId === r.id && p.live.duration()) p.togglePlay();
      else p.showTake(r).catch(() => toast("That file is missing.", "bad"));
    });
    const more = h("button", { class: "btn xs ghost icon-only more", type: "button", title: "More" }, icon("ellipsis"));
    more.addEventListener("click", () => showMenu(more, takeMenuItems(this.ctx, r, { busy: this.busyIds().has(r.id) })));
    const voice = voiceName(s, r.model, r.params);
    const p = processingOf(r.postfx);
    const on = STEPS.filter((st) => p[st.key]);
    const chips = h("span", { class: "pchips" }, on.length
      ? on.map((st) => h("span", { class: "pchip", title: st.label }, st.short))
      : h("span", { class: "pchip raw", title: "No processing: exactly what the model made" }, "raw"));
    const busy = h("span", { class: "pchip busy", hidden: true });
    const el = h("div", { class: "hitem", style: { "--c": color } },
      h("label", { class: "hbox" }, box),
      play,
      h("div", { style: { minWidth: 0 } },
        h("div", { class: "txt", title: r.text }, r.text),
        h("div", { class: "meta" },
          h("span", { class: "mtext" }, h("span", { class: "dotc" }), [r.model_name + (r.params?.size ? ` ${r.params.size}` : ""), voice, secs(r.duration),
            r.metrics?.gen_s != null ? `made in ${secs(r.metrics.gen_s)}` : "", ago(r.created)].filter(Boolean).join(" · ")),
          chips, busy)),
      more);
    this.rows.set(r.id, { el, play, box, busy, chips });
    return el;
  }

  // Takes waiting in, or being worked on by, a processing job
  busyIds() {
    const s = this.ctx.store.get();
    const ids = new Set();
    for (const q of s.queue || []) if (q.kind === "process") for (const id of q.ids || []) ids.add(id);
    const j = s.processJob;
    if (j && (j.status === "running" || j.status === "queued")) {
      const done = new Set(j.done_ids || []);
      for (const id of j.ids || []) if (!done.has(id)) ids.add(id);
    }
    return ids;
  }

  paintBusy() {
    const ids = this.busyIds();
    const j = this.ctx.store.get().processJob;
    for (const [id, row] of this.rows) {
      const on = ids.has(id);
      row.busy.hidden = !on;
      row.chips.hidden = on;
      row.el.classList.toggle("busy", on);
      if (!on) continue;
      if (j?.status === "running" && j.current_id === id) {
        const verb = STEPS.find((st) => st.key === j.step)?.verb || "Finishing";
        const n = j.takes || 1;
        const pct = Math.max(0, Math.min(99, Math.round((j.pct / 100 * n - (j.take || 0)) * 100)));
        row.busy.replaceChildren(icon("loader", "spin"), `${verb} ${pct}%`);
      } else {
        row.busy.replaceChildren(icon("loader"), "Queued");
      }
    }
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
}
