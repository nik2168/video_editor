// A tiny Redux-style store: one state object, immutable updates, and
// subscriptions that only fire when the slice they select actually changes.

import { store as persist } from "./util.js";

export function createStore(initial) {
  let state = initial;
  const subs = new Set();
  return {
    get: () => state,
    // set({ key: value }) or set(state => ({ ... }))
    set(patch) {
      const next = typeof patch === "function" ? patch(state) : patch;
      if (!next) return;
      state = { ...state, ...next };
      for (const s of [...subs]) s(state);
    },
    // fn(selected, previous, state); runs once immediately unless { now: false }
    on(selector, fn, { now = true } = {}) {
      let last = selector(state);
      const sub = (st) => {
        const v = selector(st);
        if (v === last) return;
        const prev = last;
        last = v;
        fn(v, prev, st);
      };
      subs.add(sub);
      if (now) fn(last, undefined, state);
      return () => subs.delete(sub);
    },
  };
}

// The app's single store. Persisted slices are restored on load and saved on change.
const PERSIST = ["model", "voices", "params", "postfx", "tab", "details", "live", "view"];

export function makeAppStore(defaults) {
  const restored = {};
  for (const k of PERSIST) {
    const v = persist(`tts3.${k}`);
    if (v !== null && v !== undefined) restored[k] = v;
  }
  const s = createStore({ ...defaults, ...restored });
  for (const k of PERSIST) s.on((st) => st[k], (v) => persist(`tts3.${k}`, v), { now: false });
  return s;
}

// Helpers for the per-model maps
export const setIn = (map, key, value) => ({ ...(map || {}), [key]: value });
