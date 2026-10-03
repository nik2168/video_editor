// Form controls: searchable select, slider + number box, segmented, toggle, seed.
// Each control exposes .el, .value, .set(v, silent) and calls onChange(value).

import { h, icon, fmtNum, hashColor } from "./util.js";

let openSelect = null;
document.addEventListener("mousedown", (e) => {
  if (openSelect && !openSelect.el.contains(e.target) && !openSelect.pop?.contains(e.target)) openSelect.close();
});
window.addEventListener("resize", () => openSelect?.close());
document.addEventListener("scroll", (e) => {
  if (openSelect && !openSelect.pop?.contains(e.target)) openSelect.place();
}, true);

export class Select {
  constructor({ options = [], value = "", onChange, searchable, allowEmpty, placeholder = "Select…", avatar, preview, compact, onRemove } = {}) {
    this.options = options;
    this.onChange = onChange;
    this.searchable = searchable ?? options.length > 8;
    this.allowEmpty = allowEmpty;
    this.placeholder = placeholder;
    this.avatar = avatar;
    this.preview = preview;
    this.onRemove = onRemove;
    this.value = value ?? "";
    this.btn = h("button", { class: "sel-btn", type: "button", "aria-haspopup": "listbox" });
    this.el = h("div", { class: "sel" + (compact ? " compact" : "") }, this.btn);
    this.btn.addEventListener("click", () => (this.pop ? this.close() : this.open()));
    this.btn.addEventListener("keydown", (e) => {
      if (["ArrowDown", "ArrowUp", "Enter", " "].includes(e.key)) { e.preventDefault(); this.open(); }
    });
    this.render();
  }

  allOptions() {
    const list = this.options.slice();
    if (this.allowEmpty) list.unshift({ value: "", label: this.allowEmpty, meta: "" });
    return list;
  }

  current() {
    return this.allOptions().find((o) => String(o.value) === String(this.value));
  }

  render() {
    const cur = this.current();
    this.btn.replaceChildren(
      ...(this.avatar && cur && cur.value !== "" ? [this.avatar(cur)] : []),
      h("span", { class: "lab" },
        h("b", {}, cur ? cur.label : this.placeholder),
        cur?.meta ? h("small", {}, cur.meta) : null),
      h("span", { class: "chev" }, icon("chev")),
    );
  }

  set(v, silent) {
    this.value = v ?? "";
    this.render();
    if (!silent) this.onChange?.(this.value);
  }

  setOptions(options) {
    this.options = options;
    this.render();
  }

  open() {
    openSelect?.close();
    openSelect = this;
    this.el.classList.add("open");
    this.query = "";
    this.pop = h("div", { class: "sel-pop", role: "listbox" });
    if (this.searchable) {
      this.search = h("input", { class: "input", placeholder: "Search…", type: "search" });
      this.search.addEventListener("input", () => { this.query = this.search.value.toLowerCase(); this.fill(); });
      this.search.addEventListener("keydown", (e) => this.key(e));
      this.pop.append(h("div", { class: "search" }, this.search));
    } else {
      this.pop.tabIndex = -1;
      this.pop.addEventListener("keydown", (e) => this.key(e));
    }
    this.list = h("div", { class: "sel-list" });
    this.pop.append(this.list);
    document.body.append(this.pop);
    this.fill();
    this.place();
    (this.search || this.pop).focus();
    this.list.querySelector(".opt.cur")?.scrollIntoView({ block: "nearest" });
  }

  place() {
    if (!this.pop) return;
    const r = this.btn.getBoundingClientRect();
    const w = Math.max(r.width, 260);
    this.pop.style.width = `${w}px`;
    this.pop.style.left = `${Math.min(window.innerWidth - w - 8, r.left)}px`;
    const below = window.innerHeight - r.bottom - 12;
    const maxH = Math.min(380, Math.max(below, r.top - 12));
    this.pop.style.maxHeight = `${maxH}px`;
    if (below < 220 && r.top > below) {
      this.pop.style.top = "";
      this.pop.style.bottom = `${window.innerHeight - r.top + 6}px`;
    } else {
      this.pop.style.bottom = "";
      this.pop.style.top = `${r.bottom + 6}px`;
    }
  }

  fill() {
    const q = this.query || "";
    const items = this.allOptions().filter((o) =>
      !q || `${o.label} ${o.meta || ""} ${o.group || ""} ${o.value}`.toLowerCase().includes(q));
    this.items = items;
    this.list.replaceChildren();
    if (!items.length) { this.list.append(h("div", { class: "sel-empty" }, "No match")); return; }
    let group = null;
    items.forEach((o, i) => {
      if (o.group && o.group !== group) {
        group = o.group;
        this.list.append(h("div", { class: "sel-group" }, group));
      }
      const row = h("div", {
        class: "opt" + (String(o.value) === String(this.value) ? " cur act" : ""),
        role: "option", "data-i": i,
        onmousedown: (e) => { if (!e.target.closest(".play")) { e.preventDefault(); this.pick(o); } },
        onmousemove: () => this.activate(i, false),
      },
      this.avatar && o.value !== "" ? this.avatar(o) : null,
      h("span", { class: "lab" }, h("b", {}, o.label), o.meta ? h("small", {}, o.meta) : null),
      o.badge ? h("span", { class: "gb" }, o.badge) : null,
      this.preview && o.value !== "" ? h("button", {
        class: "btn xs ghost play", type: "button", title: "Preview this voice",
        onmousedown: (e) => { e.preventDefault(); e.stopPropagation(); this.preview(o.value, e.currentTarget); },
      }, icon("play")) : null,
      this.onRemove && o.removable ? h("button", {
        class: "btn xs ghost play", type: "button", title: "Delete",
        onmousedown: (e) => { e.preventDefault(); e.stopPropagation(); this.close(); this.onRemove(o); },
      }, icon("x")) : null,
      h("span", { class: "check" }, icon("check")));
      this.list.append(row);
    });
    this.act = Math.max(0, items.findIndex((o) => String(o.value) === String(this.value)));
    if (q) this.act = 0;
    this.activate(this.act, false);
  }

  activate(i, scroll = true) {
    this.act = i;
    this.list.querySelectorAll(".opt").forEach((el) => el.classList.toggle("act", Number(el.dataset.i) === i));
    if (scroll) this.list.querySelector(`.opt[data-i="${i}"]`)?.scrollIntoView({ block: "nearest" });
  }

  key(e) {
    if (e.key === "ArrowDown") { e.preventDefault(); this.activate(Math.min(this.items.length - 1, this.act + 1)); }
    else if (e.key === "ArrowUp") { e.preventDefault(); this.activate(Math.max(0, this.act - 1)); }
    else if (e.key === "Enter") { e.preventDefault(); if (this.items[this.act]) this.pick(this.items[this.act]); }
    else if (e.key === "Escape" || e.key === "Tab") { this.close(); this.btn.focus(); }
  }

  pick(o) {
    this.close();
    this.btn.focus();
    if (String(o.value) !== String(this.value)) this.set(o.value);
  }

  close() {
    this.pop?.remove();
    this.pop = null;
    this.el.classList.remove("open");
    if (openSelect === this) openSelect = null;
  }
}

export function voiceAvatar(color) {
  return (o) => h("span", { class: "avatar", style: { background: color || hashColor(String(o.value)) } },
    (o.label || "?").replace(/[^A-Za-z]/g, "").slice(0, 2).toUpperCase());
}

export class Slider {
  constructor({ min, max, step, value, unit, format, onChange }) {
    this.min = min; this.max = max; this.step = step; this.format = format; this.onChange = onChange;
    this.range = h("input", { type: "range", min, max, step });
    this.num = h("input", { class: "numbox", type: "text", inputmode: "decimal" });
    this.el = h("div", { class: "slider" }, this.range, this.num, h("span", { class: "unit" }, format === "percent" ? "%" : unit || ""));
    this.range.addEventListener("input", () => this.set(Number(this.range.value)));
    this.num.addEventListener("change", () => {
      let v = Number(this.num.value);
      if (format === "percent") v /= 100;
      if (!isFinite(v)) { this.set(this.value, true); return; }
      this.set(Math.min(max, Math.max(min, v)));
    });
    this.num.addEventListener("keydown", (e) => {
      if (e.key === "ArrowUp" || e.key === "ArrowDown") {
        e.preventDefault();
        const mult = e.shiftKey ? 10 : 1;
        this.set(Math.min(max, Math.max(min, this.value + (e.key === "ArrowUp" ? 1 : -1) * step * mult)));
      }
    });
    this.set(value, true);
  }

  set(v, silent) {
    v = Math.round(v / this.step) * this.step;
    v = Number(Math.min(this.max, Math.max(this.min, v)).toFixed(6));
    this.value = v;
    this.range.value = v;
    this.range.style.setProperty("--p", `${((v - this.min) / (this.max - this.min)) * 100}%`);
    this.num.value = this.format === "percent" ? Math.round(v * 100) : fmtNum(v, this.step);
    if (!silent) this.onChange?.(v);
  }
}

export class Segmented {
  constructor({ options, value, onChange }) {
    this.onChange = onChange;
    this.el = h("div", { class: "seg", role: "radiogroup" });
    this.buttons = options.map((o) => {
      const b = h("button", { type: "button", role: "radio", title: o.meta || "" }, o.label);
      b.addEventListener("click", () => this.set(o.value));
      b.dataset.v = o.value;
      this.el.append(b);
      return b;
    });
    this.set(value, true);
  }

  set(v, silent) {
    this.value = v;
    this.buttons.forEach((b) => {
      const on = b.dataset.v === String(v);
      b.classList.toggle("on", on);
      b.setAttribute("aria-checked", on);
    });
    if (!silent) this.onChange?.(v);
  }
}

export class Toggle {
  constructor({ label, value, onChange }) {
    this.onChange = onChange;
    this.input = h("input", { type: "checkbox" });
    this.el = h("label", { class: "toggle" }, this.input, h("span", { class: "sw" }), h("span", { class: "tl" }, label));
    this.input.addEventListener("change", () => { this.value = this.input.checked; this.onChange?.(this.value); });
    this.set(value, true);
  }

  set(v, silent) {
    this.value = !!v;
    this.input.checked = this.value;
    if (!silent) this.onChange?.(this.value);
  }
}

export class Seed {
  constructor({ value, onChange }) {
    this.onChange = onChange;
    this.input = h("input", { class: "input", placeholder: "random each run", inputmode: "numeric" });
    this.input.addEventListener("change", () => {
      const t = this.input.value.trim();
      this.set(t === "" ? null : Math.max(0, Math.min(2147483647, parseInt(t, 10) || 0)));
    });
    const dice = h("button", { class: "btn sm", type: "button", title: "Pick a random seed and keep it" }, icon("dice"));
    dice.addEventListener("click", () => this.set(Math.floor(Math.random() * 2147483647)));
    const clear = h("button", { class: "btn sm", type: "button", title: "Use a new random seed every run" }, icon("x"));
    clear.addEventListener("click", () => this.set(null));
    this.el = h("div", { class: "seedrow" }, this.input, dice, clear);
    this.set(value, true);
  }

  set(v, silent) {
    this.value = v ?? null;
    this.input.value = this.value == null ? "" : String(this.value);
    if (!silent) this.onChange?.(this.value);
  }
}
