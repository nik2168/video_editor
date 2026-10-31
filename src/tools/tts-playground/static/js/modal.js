// A centered dialog over a dimmed backdrop. Esc or a click outside closes it.

import { h } from "./util.js";
import { icon } from "./icons.js";

let open = null;

export function openModal({ title, sub, filters, body, footer, width, onClose }) {
  open?.close();
  const closeBtn = h("button", { class: "btn ghost icon-only", type: "button", title: "Close (Esc)" }, icon("x"));
  const head = h("header", {}, h("div", { class: "sp" }, h("h2", {}, title), sub ? h("div", { class: "sub" }, sub) : null), closeBtn);
  const dialog = h("div", { class: "dialog", role: "dialog", "aria-modal": "true", "aria-label": typeof title === "string" ? title : "" },
    head, filters || null, h("div", { class: "dbody" }, body), footer ? h("footer", {}, footer) : null);
  if (width) dialog.style.width = `min(${width}px, 100%)`;
  const overlay = h("div", { class: "overlay" }, dialog);
  const onKey = (e) => {
    if (e.key === "Escape" && !document.querySelector(".sel-pop")) { e.stopImmediatePropagation(); api.close(); }
  };
  const api = {
    el: dialog,
    head,
    close() {
      if (open !== api) return;
      open = null;
      document.removeEventListener("keydown", onKey, true);
      overlay.remove();
      onClose?.();
    },
  };
  overlay.addEventListener("mousedown", (e) => { if (e.target === overlay) api.close(); });
  closeBtn.addEventListener("click", () => api.close());
  document.addEventListener("keydown", onKey, true);
  document.getElementById("modal-root").append(overlay);
  open = api;
  return api;
}

export const modalOpen = () => !!open;
