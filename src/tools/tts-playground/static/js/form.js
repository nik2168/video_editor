// Builds a form from the server's parameter schema and keeps its values.

import { h, icon, attachTip } from "./util.js";
import { Select, Slider, Segmented, Toggle, Seed, voiceAvatar } from "./controls.js";

function visible(field, values) {
  const cond = field.showIf;
  if (!cond) return true;
  return Object.entries(cond).every(([k, want]) => {
    if (want === "!empty") return !!values[k];
    if (typeof want === "string" && want.startsWith("!")) return values[k] !== want.slice(1);
    return values[k] === want;
  });
}

export class Form {
  // spec: list of groups ({id,label,collapsed,fields}) or a flat list of fields
  // filter: keep only fields it accepts (empty groups are dropped)
  // bare: one plain list without group headers
  constructor(spec, { values = {}, onChange, ctx = {}, columns = false, filter = null, bare = false } = {}) {
    let groups = spec.length && spec[0].fields ? spec : [{ id: "all", fields: spec }];
    if (filter) groups = groups.map((g) => ({ ...g, fields: g.fields.filter(filter) })).filter((g) => g.fields.length);
    if (bare) groups = [{ id: "all", fields: groups.flatMap((g) => g.fields) }];
    this.groups = groups;
    this.fields = this.groups.flatMap((g) => g.fields);
    this.empty = this.fields.length === 0;
    this.onChange = onChange;
    this.ctx = ctx;
    this.controls = {};
    this.wrappers = {};
    this.state = {};
    for (const f of this.fields) {
      if (f.type === "tags") continue;
      this.state[f.key] = values[f.key] !== undefined ? values[f.key] : f.default;
    }
    this.el = h("div", { class: "form" });
    for (const g of this.groups) this.el.append(this.buildGroup(g, columns));
    this.refresh();
  }

  buildGroup(g, columns) {
    const body = h("div", { class: "gbody" + (columns ? " grid2" : "") });
    for (const f of g.fields) body.append(this.buildField(f));
    if (g.id === "all") return body;
    const openKey = `tts.group.${g.id}`;
    const wrap = h("div", { class: "group" + (g.collapsed ? " coll" : "") });
    const head = h("div", { class: "ghead" },
      g.collapsed ? h("span", { class: "caret" }, icon("caret")) : null,
      h("h3", {}, g.label), h("span", { class: "sp" }));
    if (g.collapsed) {
      if (localStorage.getItem(openKey) === "1") wrap.classList.add("open");
      head.addEventListener("click", () => {
        wrap.classList.toggle("open");
        localStorage.setItem(openKey, wrap.classList.contains("open") ? "1" : "0");
      });
    }
    wrap.append(head, body);
    return wrap;
  }

  buildField(f) {
    const set = (v) => this.change(f.key, v);
    let ctrl;
    const v = this.state[f.key];
    switch (f.type) {
      case "voice":
      case "select":
        ctrl = new Select({
          options: f.options, value: v ?? "", onChange: set, allowEmpty: f.allowEmpty,
          searchable: f.options.length > 8,
          avatar: f.type === "voice" ? voiceAvatar(this.ctx.color) : null,
          preview: f.preview ? this.ctx.preview : null,
        });
        break;
      case "slider":
        ctrl = new Slider({ ...f, value: v, onChange: set });
        break;
      case "segmented":
        ctrl = new Segmented({ options: f.options, value: v, onChange: set });
        break;
      case "toggle":
        ctrl = new Toggle({ label: f.label, value: v, onChange: set });
        break;
      case "seed":
        ctrl = new Seed({ value: v, onChange: set });
        break;
      case "text": {
        const input = h("input", { class: "input", placeholder: f.placeholder || "", maxlength: f.maxLength || 300 });
        input.value = v || "";
        input.addEventListener("input", () => set(input.value));
        const chips = f.presets ? h("div", { class: "chips", style: { marginTop: "8px" } },
          f.presets.map((p) => h("button", { class: "chip", type: "button", onclick: () => { input.value = p; set(p); } }, p))) : null;
        ctrl = { el: h("div", {}, input, chips), set: (x) => { input.value = x || ""; } };
        break;
      }
      case "tags": {
        // The most used tags up front; the rest behind a "+N more" chip
        const SHOW = 8;
        const chips = f.options.map((t, i) =>
          h("button", { class: "chip tag", type: "button", hidden: i >= SHOW, onclick: () => this.ctx.insertTag?.(t) }, t));
        const more = f.options.length > SHOW
          ? h("button", { class: "chip", type: "button" }, `+${f.options.length - SHOW} more`) : null;
        more?.addEventListener("click", () => { chips.forEach((c) => { c.hidden = false; }); more.remove(); });
        ctrl = { el: h("div", { class: "chips" }, chips, more) };
        break;
      }
      case "ref":
        ctrl = this.ctx.refPicker({ value: v, onChange: set, required: !!f.required });
        break;
      default:
        ctrl = { el: h("div", {}, `Unknown field ${f.type}`) };
    }
    this.controls[f.key] = ctrl;
    const help = f.help ? h("span", { class: "help" }, "?") : null;
    if (help) attachTip(help, f.help);
    const reset = h("button", { class: "btn xs ghost reset", type: "button", title: "Reset to default" }, icon("reset"));
    reset.addEventListener("click", () => { ctrl.set?.(f.default, true); this.change(f.key, f.default); });
    const label = f.type === "toggle"
      ? null
      : h("div", { class: "flabel" }, f.label, help, h("span", { class: "sp" }), f.type === "tags" ? null : reset);
    const wrap = h("div", { class: "field", "data-key": f.key }, label, ctrl.el,
      f.type === "toggle" && help ? null : null);
    if (f.type === "toggle" && help) ctrl.el.append(help);
    this.wrappers[f.key] = { wrap, reset, field: f };
    return wrap;
  }

  change(key, value) {
    this.state[key] = value;
    this.refresh();
    this.onChange?.(key, value, this.values());
  }

  refresh() {
    // showIf may refer to a field that lives in a sibling form (basic vs advanced)
    const all = { ...(this.ctx.external?.() || {}), ...this.state };
    for (const [key, { wrap, reset, field }] of Object.entries(this.wrappers)) {
      wrap.hidden = !visible(field, all);
      if (field.type !== "tags") {
        const isDefault = JSON.stringify(this.state[key] ?? null) === JSON.stringify(field.default ?? null);
        reset.classList.toggle("on", !isDefault);
      }
    }
  }

  values() {
    return { ...this.state };
  }

  set(values, silent = true) {
    for (const f of this.fields) {
      if (f.type === "tags" || !(f.key in values)) continue;
      this.state[f.key] = values[f.key];
      this.controls[f.key]?.set?.(values[f.key], true);
    }
    this.refresh();
    if (!silent) this.onChange?.(null, null, this.values());
  }

  reset() {
    const defaults = {};
    for (const f of this.fields) if (f.type !== "tags") defaults[f.key] = f.default;
    this.set(defaults, false);
  }

  setValue(key, value) {
    this.controls[key]?.set?.(value, true);
    this.state[key] = value;
    this.refresh();
    this.onChange?.(key, value, this.values());
  }

  setOptions(key, options) {
    this.controls[key]?.setOptions?.(options);
  }
}
