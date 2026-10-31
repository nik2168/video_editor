// The ⋯ menu for a saved take, shared by History rows and the player bar, and
// the Process audio dialog. Processing always starts from the take's original
// audio, so any mix of noise removal, pro voice, trim and loudness can be applied,
// changed or removed later. Jobs run in the server's queue; progress arrives
// as "job" events and the new file as a history "updated" event.

import { h, api, toast, resolvePostfx, processingOf, STEPS } from "./util.js";
import { icon } from "./icons.js";
import { openModal } from "./modal.js";
import { Form } from "./form.js";

// --- popup menu --------------------------------------------------------------------

let openMenu = null;
document.addEventListener("mousedown", (e) => { if (openMenu && !openMenu.el.contains(e.target)) openMenu.close(); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && openMenu) { e.stopImmediatePropagation(); openMenu.close(); } }, true);

// items: { icon, label, run, danger?, check?, hint?, disabled? } | { heading } | "-"
export function showMenu(anchor, items) {
  openMenu?.close();
  const el = h("div", { class: "menu", role: "menu" }, items.filter(Boolean).map((it) => {
    if (it === "-") return h("hr");
    if (it.heading) return h("div", { class: "mhead" }, it.heading);
    const b = h("button", { type: "button", class: it.danger ? "danger" : "", disabled: !!it.disabled, role: "menuitem" },
      icon(it.icon), h("span", { class: "ml" }, it.label),
      it.hint ? h("span", { class: "mhint" }, it.hint) : null,
      it.check !== undefined ? h("span", { class: "mcheck" + (it.check ? " on" : "") }, it.check ? icon("check") : null) : null);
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

// --- actions -----------------------------------------------------------------------------

// The user's Output settings, which quick actions and bulk processing start from
const defaults = (ctx) => resolvePostfx(ctx.store.get().postfx || {});
const groupKeys = (ctx, id) => (ctx.schema.postfx.find((g) => g.id === id)?.fields || []).map((f) => f.key);

export async function processTakes(ctx, recs, postfx) {
  try {
    const { ids } = await api("/api/process", { body: { ids: recs.map((r) => r.id), postfx } });
    const p = processingOf(postfx);
    const what = STEPS.filter((s) => p[s.key]).map((s) => s.short.toLowerCase()).join(", ") || "original audio";
    toast(`${ids.length === 1 ? "Processing the take" : `Processing ${ids.length} takes`}: ${what}`, "ok");
  } catch (err) { toast(err.message, "bad"); }
}

export async function deleteTakes(ctx, recs) {
  if (!recs.length) return false;
  const n = recs.length;
  if (!confirm(n === 1 ? "Delete this take and its audio files?" : `Delete ${n} takes and their audio files?`)) return false;
  try {
    const { deleted } = await api("/api/history/delete", { body: { ids: recs.map((r) => r.id) } });
    if (n > 1) toast(`Deleted ${deleted} take${deleted === 1 ? "" : "s"}`, "ok");
    return true;
  } catch (err) { toast(err.message, "bad"); return false; }
}

// Turn one step on or off for a take, keeping the rest of what it already has.
// Turning a step on takes that step's settings from the Output settings.
function toggleStep(ctx, rec, step) {
  const cur = { ...defaults(ctx), ...resolvePostfx(rec.postfx) };
  const on = !processingOf(rec.postfx)[step.key];
  const next = { ...cur, [step.opt]: on };
  if (on) {
    const d = defaults(ctx);
    const keys = step.key === "denoise" ? ["denoise_db"] : step.key === "pro" ? ["pro_amount"] : groupKeys(ctx, step.key);
    for (const k of keys) if (k !== step.opt && d[k] !== undefined) next[k] = d[k];
  }
  processTakes(ctx, [rec], next);
}

function stepHint(ctx, rec, step) {
  const d = { ...defaults(ctx), ...(processingOf(rec.postfx)[step.key] ? resolvePostfx(rec.postfx) : {}) };
  if (step.key === "pro") return String(d.pro_amount ?? "1") === "0.6" ? "gentle" : "full";
  if (step.key === "level") {
    if (d.normalize === "peak") return `peak ${d.peak_db ?? -1} dB`;
    return `${d.lufs ?? -16} LUFS${d.normalize === "dynamic" ? " · even" : ""}`;
  }
  return "";
}

export function takeMenuItems(ctx, rec, { busy = false } = {}) {
  const p = processingOf(rec.postfx);
  const any = Object.values(p).some(Boolean);
  return [
    { icon: "activity", label: "Play with details", run: () => { ctx.store.set({ details: true }); ctx.player.showTake(rec); } },
    { icon: "history", label: "Restore text & settings", run: () => ctx.restore(rec) },
    "-",
    { heading: busy ? "Process audio · working…" : "Process audio" },
    ...STEPS.map((s) => ({
      icon: s.icon, label: s.label, check: p[s.key], hint: stepHint(ctx, rec, s), disabled: busy,
      run: () => toggleStep(ctx, rec, s),
    })),
    { icon: "wand", label: "Process audio…", disabled: busy, run: () => openProcessDialog(ctx, [rec]) },
    any ? { icon: "rotate-ccw", label: "Revert to original", disabled: busy,
      run: () => processTakes(ctx, [rec], { ...resolvePostfx(rec.postfx), denoise: false, enabled: false, level: false }) } : null,
    "-",
    { icon: "download", label: "Download", run: () => { location.href = `/out/${rec.files.final}?dl=1`; } },
    { icon: "trash", label: "Delete", danger: true, run: () => deleteTakes(ctx, [rec]) },
  ];
}

// --- Process audio dialog ---------------------------------------------------------------

export function openProcessDialog(ctx, recs) {
  if (!recs.length) return;
  const single = recs.length === 1;
  // One take: start from what it has now. Several: start from the Output settings.
  const start = { ...defaults(ctx), ...(single ? resolvePostfx(recs[0].postfx) : {}) };
  const note = h("div", { class: "note pnote" });
  const form = new Form(ctx.schema.postfx, { values: start, onChange: () => paint() });
  const go = h("button", { class: "btn primary", type: "button" }, icon("wand"), "Process");
  const cancel = h("button", { class: "btn", type: "button" }, "Cancel");
  const useDefaults = h("button", { class: "btn ghost sm", type: "button", title: "Fill in your Settings → Output values" },
    icon("reset"), "My defaults");
  useDefaults.addEventListener("click", () => { form.set(defaults(ctx)); paint(); });

  function paint() {
    const v = form.values();
    const p = processingOf(v);
    const on = STEPS.filter((s) => p[s.key]);
    const bits = [on.length ? on.map((s) => s.short).join(" → ") : "No steps: saves the original audio"];
    note.textContent = bits.join(" · ");
  }

  const preview = single ? recs[0].text.replace(/\s+/g, " ").slice(0, 90) + (recs[0].text.length > 90 ? "…" : "") : null;
  const modal = openModal({
    title: single ? "Process audio" : `Process ${recs.length} takes`,
    sub: single ? preview : "Each take is processed from its original audio.",
    body: h("div", { class: "pdialog" },
      h("div", { class: "note" }, "Starts from the original take, so you can change or remove these steps any time."),
      form.el),
    footer: [useDefaults, note, cancel, go],
    width: 460,
  });
  cancel.addEventListener("click", () => modal.close());
  go.addEventListener("click", async () => {
    go.disabled = true;
    await processTakes(ctx, recs, form.values());
    modal.close();
  });
  paint();
}
