// System status: one compact pill in the top bar (CPU, RAM, GPU) that turns
// amber/red under memory pressure, with a popover holding the full breakdown.

import { h, bytes } from "./util.js";

export class SysMon {
  constructor(host) {
    this.pill = h("button", { class: "syspill", type: "button", title: "System details" });
    this.pop = h("div", { class: "popover", hidden: true, role: "dialog", "aria-label": "System" });
    host.replaceChildren(this.pill);
    document.body.append(this.pop);
    this.pill.addEventListener("click", (e) => { e.stopPropagation(); this.toggle(); });
    document.addEventListener("mousedown", (e) => {
      if (!this.pop.hidden && !this.pop.contains(e.target) && !this.pill.contains(e.target)) this.toggle(false);
    });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !this.pop.hidden) this.toggle(false); });
    window.addEventListener("resize", () => this.toggle(false));
  }

  toggle(force) {
    const show = force ?? this.pop.hidden;
    this.pop.hidden = !show;
    if (show) {
      if (this.last) this.renderDetail(this.last);
      const r = this.pill.getBoundingClientRect();
      this.pop.style.top = `${r.bottom + 8}px`;
      this.pop.style.left = `${Math.max(12, r.right - this.pop.offsetWidth)}px`;
    }
  }

  update(s) {
    this.last = s;
    const ramPct = (s.ram.used / s.ram.total) * 100;
    const level = ramPct > 92 || (s.ram.pressure ?? 0) > 70 ? "bad" : ramPct > 85 ? "warn" : "";
    this.pill.className = `syspill ${level}`;
    this.pill.replaceChildren(
      h("span", { class: "dotc" }),
      h("span", {}, "CPU ", h("b", { class: "num" }, `${s.cpu.total.toFixed(0)}%`)),
      h("span", { class: "sep" }),
      h("span", {}, "RAM ", h("b", { class: "num" }, `${(s.ram.used / 2 ** 30).toFixed(1)}/${(s.ram.total / 2 ** 30).toFixed(0)} GB`)),
      h("span", { class: "sep" }),
      h("span", {}, "GPU ", h("b", { class: "num" }, s.gpu.device != null ? `${s.gpu.device}%` : "–")));
    if (!this.pop.hidden) this.renderDetail(s);
  }

  renderDetail(s) {
    const info = s.info || {};
    const eff = Number(info.eff_cores) || 0;
    const cores = h("div", { class: "cores" }, s.cpu.cores.map((c, i) =>
      h("div", { class: i < eff ? "e" : "", title: `${i < eff ? "Efficiency" : "Performance"} core ${i}: ${c.toFixed(0)}%` },
        h("i", { style: { height: `${c}%` } }))));
    const total = s.ram.total;
    const mlxA = s.mlx?.active || 0, mlxC = s.mlx?.cache || 0;
    const kok = (s.processes || []).find((p) => p.label === "kokoro");
    const other = Math.max(0, s.ram.used - mlxA - mlxC - (kok?.rss || 0));
    const seg = (v, c) => h("i", { style: { width: `${(v / total) * 100}%`, background: c } });
    const lg = (c, t) => h("span", {}, h("b", { style: { background: c } }), t);
    const kv = (pairs) => h("div", { class: "kv" }, pairs.flatMap(([k, v]) => [h("span", {}, k), h("span", {}, v)]));
    this.pop.replaceChildren(
      h("div", {}, h("h4", {}, `CPU · ${info.chip || ""} · ${info.cores} cores`), cores),
      h("div", {}, h("h4", {}, "Memory"),
        h("div", { class: "membar" }, seg(mlxA, "#a78bfa"), seg(mlxC, "#6d5bb5"), seg(kok?.rss || 0, "#38bdf8"), seg(other, "#52525b")),
        h("div", { class: "legend" }, lg("#a78bfa", `MLX model ${bytes(mlxA)}`), lg("#6d5bb5", `MLX cache ${bytes(mlxC)}`),
          lg("#38bdf8", `Kokoro ${bytes(kok?.rss || 0)}`), lg("#52525b", `Other ${bytes(other)}`)),
        kv([["Available", bytes(s.ram.available)], ["Swap", `${bytes(s.swap.used)} / ${bytes(s.swap.total)}`],
          ["Memory pressure", s.ram.pressure == null ? "–" : `${s.ram.pressure}%`]])),
      h("div", {}, h("h4", {}, `GPU · ${info.gpu_cores || "?"} cores`),
        kv([["Utilization", `${s.gpu.device ?? "–"}%`], ["GPU memory in use", bytes(s.gpu.mem_used)],
          ["CPU speed limit", `${s.thermal?.cpu_speed_limit ?? 100}%`]])));
  }
}
