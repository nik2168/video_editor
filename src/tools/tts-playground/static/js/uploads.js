// Uploads view: pick a finished video from videos/, choose or edit its title, thumbnail,
// description, tags, comment and caption (pre-filled from the upload kit), and send it to
// YouTube, Facebook and Instagram. The Analytics section compares each video across the three.
// Server side: uploads.py + youtube-upload/yt.py (YouTube) and meta.py (Facebook + Instagram).

import { h, api, toast, icon, store as persist, bytes } from "./util.js";

const TITLE_MAX = 100, DESC_MAX = 5000, TAGS_MAX = 500, CAPTION_MAX = 2200;
const PLATFORMS = ["youtube", "facebook", "instagram"];
const PNAME = { youtube: "YouTube", facebook: "Facebook", instagram: "Instagram" };
const PLACEHOLDER = /<\s*paste[^>]*>/gi; // for replace()
const HAS_PLACEHOLDER = /<\s*paste[^>]*>/i;
const enc = new TextEncoder();

// ---------- formatting ----------
const n0 = (v) => (v == null ? "–" : Math.round(v).toLocaleString());
function compact(v) {
  if (v == null) return "–";
  const a = Math.abs(v);
  if (a >= 1e6) return `${(v / 1e6).toFixed(a >= 1e7 ? 0 : 1)}M`;
  if (a >= 1e4) return `${Math.round(v / 1e3)}K`;
  if (a >= 1e3) return `${(v / 1e3).toFixed(1)}K`;
  return String(Math.round(v));
}
function mmss(s) {
  if (s == null || !isFinite(s)) return "–";
  s = Math.round(s);
  const hr = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), ss = String(s % 60).padStart(2, "0");
  return hr ? `${hr}:${String(m).padStart(2, "0")}:${ss}` : `${m}:${ss}`;
}
const pct = (v, d = 1) => (v == null ? "–" : `${Number(v).toFixed(d)}%`);
// Date-only strings ("2026-10-01") are calendar days: read them as local, not UTC midnight
const asDate = (iso) => new Date(/^\d{4}-\d{2}-\d{2}$/.test(iso) ? `${iso}T00:00` : iso);
const day = (iso) => (iso ? asDate(iso).toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" }) : "–");
const dayShort = (iso) => (iso ? asDate(iso).toLocaleDateString(undefined, { month: "short", day: "numeric" }) : "–");
const when = (iso) => (iso ? new Date(iso).toLocaleString(undefined, { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" }) : "");

// Same budget YouTube applies: commas between tags count, tags with spaces get quotes
function fitTags(list) {
  const kept = [], dropped = [];
  let used = 0;
  for (const t of list) {
    const cost = t.length + (t.includes(" ") ? 2 : 0) + (kept.length ? 1 : 0);
    if (!dropped.length && used + cost <= TAGS_MAX) { kept.push(t); used += cost; } else dropped.push(t);
  }
  return { kept, dropped, used };
}
const splitTags = (s) => s.split(/[,\n]/).map((t) => t.trim()).filter(Boolean);

// A Short's live description already holds the long video's link: reuse it for the kit's comment
function fillFromDescription(text, description) {
  const url = (description || "").match(/https:\/\/(?:youtu\.be\/|(?:www\.)?youtube\.com\/(?:watch\?v=|shorts\/))[\w-]{11}/)?.[0];
  return url ? text.replace(PLACEHOLDER, url) : text;
}

// Default publish time (config.json defaultPublishTime, 7:30 PM IST = 10 AM ET): today if it's
// at least 30 min away (time for YouTube to finish HD), otherwise tomorrow. Same rule as yt.next_slot.
function nextSlot(hhmm = "19:30") {
  const [hh, mm] = hhmm.split(":").map(Number);
  const d = new Date();
  d.setHours(hh, mm, 0, 0);
  if (d - Date.now() < 30 * 60000) d.setDate(d.getDate() + 1);
  const p = (x) => String(x).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}`;
}

// Facebook + Instagram caption: title, the description's first paragraph, 5 hashtags. Same as meta.caption.
function caption(title, description, tags) {
  const first = description.split("\n\n").map((x) => x.trim()).find(Boolean) || "";
  const hash = tags.slice(0, 5).map((t) => "#" + t.replace(/[a-z]+/gi, (w) => w[0].toUpperCase() + w.slice(1).toLowerCase()).replace(/[^\p{L}\p{N}]/gu, "")).join(" ");
  return [title, first, hash].filter(Boolean).join("\n\n").slice(0, CAPTION_MAX);
}

const pdot = (p, cls = "") => h("i", { class: `pdot ${p} ${cls}` });

function seg(options, value, onPick, cls = "") {
  return h("div", { class: `seg ${cls}` }, options.map(([v, label, disabled]) =>
    h("button", { type: "button", class: v === value ? "on" : "", disabled: !!disabled, onclick: () => onPick(v) }, label)));
}

function card(title, iconName, extra, ...body) {
  return h("section", { class: "up-card" },
    h("header", {}, icon(iconName), h("h3", {}, title), h("span", { class: "sp" }), extra || null), ...body);
}

// replaceChildren() would print null/false as text
const put = (el, ...kids) => el.replaceChildren(...kids.flat().filter((k) => k != null && k !== false));

const media = (slug, file) => `/yt-media/${encodeURIComponent(slug)}/${encodeURIComponent(file)}`;

export class UploadsView {
  constructor(root) {
    // drafts saved before 2026-11-29 can hold another video's title/description (yt.draft.*): drop them
    try { Object.keys(localStorage).filter((k) => k.includes("yt.draft.")).forEach((k) => localStorage.removeItem(k)); } catch {}
    this.root = root;
    this.section = persist("yt.section") || "publish";
    this.days = persist("yt.adays") ?? 0;  // analytics: videos published in the last N days, 0 = all
    this.social = null;
    this.status = null;
    this.local = [];
    this.jobs = {};
    this.config = {};
    this.channelVideos = null;
    this.playlists = null;
    this.selected = persist("yt.selected");
    this.analytics = null;
    this.open_ = null;
    this.sort = persist("yt.asort") || "top";
    this.started = false;
  }

  // ---------- lifecycle ----------
  open() {
    if (this.started) return;
    this.started = true;
    this.root.append(
      this.headEl = h("div", { class: "up-head" }),
      this.bodyEl = h("div", { class: "up-body" }),
    );
    this.renderHead();
    this.refresh();
  }

  async refresh(fresh = false) {
    try {
      const [status, local, social] = await Promise.all([api("/api/yt/status"), api("/api/yt/local"), api("/api/social/status")]);
      this.status = status;
      this.social = social;
      this.local = local.videos;
      this.jobs = local.jobs || {};
      this.config = local.config || {};
      if (!this.local.some((v) => v.slug === this.selected)) this.selected = this.local[0]?.slug || null;
    } catch (e) {
      toast(`Uploads: ${e.message}`, "bad");
    }
    this.renderHead();
    this.renderBody();
    if (this.status?.connected) this.loadChannel(fresh);
  }

  async loadChannel(fresh = false) {
    const q = fresh ? "?fresh=1" : "";
    try {
      const [vids, pls] = await Promise.all([api(`/api/yt/channel-videos${q}`), api(`/api/yt/playlists${q}`)]);
      this.channelVideos = vids.videos;
      this.playlists = pls.playlists;
    } catch (e) {
      toast(`YouTube: ${e.message}`, "bad");
      this.channelVideos = this.channelVideos || [];
      this.playlists = this.playlists || [];
    }
    if (this.section === "publish") this.renderBody();
    else this.renderList?.();
  }

  onEvent(ev) {
    if (ev.kind === "auth") {
      if (ev.ok) { toast(`Connected to ${ev.status?.channel?.title || "YouTube"}`, "ok"); this.channelVideos = this.playlists = this.analytics = null; this.refresh(true); }
      else { toast(`Sign-in failed: ${ev.error}`, "bad"); this.refresh(); }
      return;
    }
    if (ev.kind === "publish" && ev.platform) {
      this.jobs[`${ev.slug}:${ev.platform}`] = ev;
      const v = this.local.find((x) => x.slug === ev.slug);
      if (ev.state === "done") {
        if (v) v.social = { ...v.social, [ev.platform]: ev.record };
        const st = ev.record.state;
        toast(`${PNAME[ev.platform]}: ${st === "live" ? "posted" : st === "held" ? "uploaded, waiting for Go live" : st === "draft" ? "saved as a private draft" : `scheduled for ${when(ev.record.publishAt)}`}`, "ok");
        this.analytics = null;
      } else if (ev.state === "error") {
        if (v && ev.record) v.social = { ...v.social, [ev.platform]: ev.record };
        toast(`${PNAME[ev.platform]}: ${ev.error}`, "bad");
      }
      this.renderList?.();
      if (ev.slug === this.selected && ev.state !== "running") this.renderSettings?.();
      if (ev.slug === this.selected) this.renderAction?.();
      return;
    }
    if (ev.kind === "publish") {
      this.jobs[ev.slug] = ev;
      if (ev.state === "done") {
        toast(`${ev.record.via === "insert" ? "Uploaded" : "Filled in"} “${ev.record.title}”`, "ok");
        const v = this.local.find((x) => x.slug === ev.slug);
        if (v) v.record = ev.record;
        this.loadChannel(true);
      } else if (ev.state === "error") {
        toast(ev.error, "bad");
      }
      this.renderList?.();
      if (ev.slug === this.selected) this.renderAction?.();
    }
  }

  // ---------- head ----------
  renderHead() {
    const st = this.status;
    let conn;
    if (!st) conn = h("span", { class: "dim" }, "…");
    else if (st.connected && st.channel) {
      conn = h("div", { class: "up-chan" },
        st.channel.thumb ? h("img", { src: st.channel.thumb, alt: "" }) : null,
        h("div", {}, h("b", {}, st.channel.title), h("small", {}, `${compact(st.channel.subscribers)} subscribers · ${n0(st.channel.videos)} videos`)),
        this.accountPicker(st),
        h("button", { class: "btn ghost sm icon-only", title: `Sign out of ${st.channel.title}`, onclick: async () => {
          if (!confirm(`Sign out of ${st.channel.title} here? Other channels stay signed in.`)) return;
          await api("/api/yt/disconnect", { body: {} });
          this.channelVideos = this.playlists = this.analytics = null;
          this.refresh();
        } }, icon("log-out")));
    } else if (!st.client) {
      conn = h("span", { class: "up-warn" }, icon("alert"), "No Google OAuth client in .env");
    } else {
      conn = h("button", { class: "btn primary sm", disabled: st.connecting, onclick: () => this.connect() },
        icon(st.connecting ? "loader" : "link", st.connecting ? "spin" : ""), st.connecting ? "Waiting for the browser…" : "Connect YouTube");
    }
    put(this.headEl, 
      seg([["publish", "Publish"], ["insights", "Analytics"]], this.section, (s) => {
        this.section = s;
        persist("yt.section", s);
        this.renderHead();
        this.renderBody();
      }, "up-sections"),
      st?.error ? h("span", { class: "up-warn", title: st.error }, icon("alert"), st.error.slice(0, 90)) : null,
      h("span", { class: "sp" }),
      this.social?.connected
        ? h("div", { class: "up-meta", title: "Facebook Page + Instagram, through META_PAGE_TOKEN in .env" },
          ["facebook", "instagram"].map((p) => h("a", { href: this.social.account[p].url, target: "_blank", rel: "noopener" }, pdot(p), this.social.account[p].name)))
        : this.social ? h("span", { class: "up-warn", title: this.social.error }, icon("alert"), "Facebook/Instagram: check META_* in .env") : null,
      conn,
      h("button", { class: "btn ghost sm icon-only", title: "Reload from disk and YouTube", onclick: () => this.refresh(true) }, icon("refresh-cw")),
    );
  }

  // Every signed-in channel, switchable without signing in again, plus "Add account".
  accountPicker(st) {
    if (st.connecting) return h("span", { class: "dim" }, icon("loader", "spin"), "Waiting for the browser…");
    const sel = h("select", { class: "input sm", title: "Switch YouTube channel", onchange: async () => {
      if (sel.value === "+add") { sel.value = st.channel.id; return this.connect(true); }
      try {
        await api("/api/yt/switch", { body: { id: sel.value } });
        this.channelVideos = this.playlists = this.analytics = null;
        this.refresh(true);
      } catch (e) { sel.value = st.channel.id; toast(e.message, "bad"); }
    } },
      (st.accounts || []).map((a) => h("option", { value: a.id, selected: a.id === st.channel.id }, a.title)),
      h("option", { value: "+add" }, "+ Add account…"));
    return sel;
  }

  async connect(add = false) {
    try {
      const res = await api("/api/yt/connect", { body: { add } });
      if (res.connected) { this.refresh(true); return; }
      toast("Finish signing in in the browser tab that just opened.");
      this.status = { ...this.status, connecting: true };
      this.renderHead();
    } catch (e) { toast(e.message, "bad"); }
  }

  renderBody() {
    if (this.section === "insights") this.renderInsights();
    else this.renderPublish();
  }

  // =====================================================================
  // Publish
  // =====================================================================
  renderPublish() {
    this.listEl = h("div", { class: "up-list" });
    this.editorEl = h("div", { class: "up-editor" });
    put(this.bodyEl, h("div", { class: "up-publish" }, this.listEl, this.editorEl));
    this.renderList = () => this.renderListNow();
    this.renderList();
    this.renderEditor();
  }

  // Where this video lives on YouTube: our youtube.json record, or the channel video the
  // server matched it to (uploaded by hand in Studio) by title wording + exact length.
  // Only this video's own upload record: a fuzzy title/length match (v.match) once pulled
  // another video's title and target into a card.
  ytOf(v) {
    const id = v.record?.videoId;
    if (!id) return null;
    const remote = this.channelVideos?.find((c) => c.id === id) || null;
    return { id, url: v.record?.url || `https://youtu.be/${id}`, remote, how: v.record ? "record" : "matched" };
  }

  remoteOf(v) {
    return this.ytOf(v)?.remote || null;
  }

  statusPill(v) {
    const job = this.jobs[v.slug];
    if (job?.state === "running") {
      const p = job.progress != null ? ` ${Math.round(job.progress * 100)}%` : "";
      return h("span", { class: "pill run" }, icon("loader", "spin"), job.stage === "upload" ? `Uploading${p}` : "Working…");
    }
    const yt = this.ytOf(v);
    if (!yt) return h("span", { class: "pill" }, "Not on YouTube");
    const privacy = yt.remote?.privacy || v.record?.privacy;
    const sched = privacy !== "public" && (yt.remote?.publishAt || v.record?.publishAt);
    if (privacy === "public") return h("span", { class: "pill ok" }, "Public");
    if (sched) return h("span", { class: "pill warn" }, icon("calendar"), when(sched));
    return h("span", { class: "pill" }, privacy === "unlisted" ? "Unlisted" : "Private");
  }

  // [css state, label] of one video on one platform: live | sched | wait | run | none
  stateOf(v, p) {
    const job = this.jobs[p === "youtube" ? v.slug : `${v.slug}:${p}`];
    if (job?.state === "running") return ["run", job.progress != null ? `${Math.round(job.progress * 100)}%` : "…"];
    if (p === "youtube") {
      const yt = this.ytOf(v);
      if (!yt) return ["none", "–"];
      const privacy = yt.remote?.privacy || v.record?.privacy;
      if (privacy === "public") return ["live", "Live"];
      return (yt.remote?.publishAt || v.record?.publishAt) ? ["sched", dayShort(yt.remote?.publishAt || v.record?.publishAt)] : ["wait", "Private"];
    }
    const rec = v.social?.[p];
    if (!rec) return ["none", "–"];
    return { live: ["live", "Live"], scheduled: ["sched", dayShort(rec.publishAt)], draft: ["wait", "Draft"], held: ["wait", "Held"], missed: ["wait", "Missed"] }[rec.state] || ["wait", rec.state];
  }

  renderListNow() {
    if (!this.listEl) return;
    if (!this.local.length) {
      put(this.listEl, h("div", { class: "up-empty" }, "No finished videos yet. A video shows up here once videos/<slug>/ has <slug>.mp4 and upload.txt."));
      return;
    }
    put(this.listEl, 
      h("div", { class: "up-list-h" }, `Finished videos · ${this.local.length}`),
      ...this.local.map((v) => {
        const thumb = v.thumbnails[0];
        return h("button", { type: "button", class: `up-item${v.slug === this.selected ? " on" : ""}`, onclick: () => {
          this.selected = v.slug;
          persist("yt.selected", v.slug);
          this.renderListNow();
          this.renderEditor();
        } },
          h("div", { class: `up-thumb${v.portrait ? " tall" : ""}` }, thumb ? h("img", { src: media(v.slug, thumb), alt: "", loading: "lazy" }) : icon("film")),
          h("div", { class: "lab" },
            h("b", {}, this.ytOf(v)?.remote?.title || v.titles[0] || v.slug),
            h("small", {}, `${v.slug} · ${mmss(v.duration)} · ${v.portrait ? "Short" : "16:9"}`),
            h("div", { class: "pdots" }, PLATFORMS.map((p) => { const [st, label] = this.stateOf(v, p); return h("span", { class: `pst ${st}`, title: `${PNAME[p]}: ${st === "none" ? "not posted" : label}` }, pdot(p), st === "none" ? null : label); }))));
      }));
  }

  // ---------- drafts ----------
  defaultDraft(v) {
    const remoteDraft = this.channelVideos?.find((c) => c.title.trim().toLowerCase() === v.slug.toLowerCase());
    // Fill in targets only this video's own upload record or a Studio draft titled like the file.
    // A fuzzy title/length match (v.match) never picks the target: it once overwrote a live Short.
    const yt = v.record ? this.ytOf(v) : null;
    const videoId = yt?.id || remoteDraft?.id || "";
    // Already on YouTube under a real title: start from that title, not the kit's first option
    const live = yt?.remote && yt.remote.title !== v.slug ? yt.remote : null;  // a Studio draft still titled like the file isn't "live" yet
    const liveTitle = live?.title || null;
    return {
      titleIdx: liveTitle ? v.titles.indexOf(liveTitle) : 0,
      title: liveTitle || v.titles[0] || "",
      thumbnail: v.thumbnails.find((t) => t.startsWith("thumbnail-1")) || v.thumbnails[0] || null,
      description: live && live.description ? live.description : v.description,
      tags: (live && live.tags?.length ? live.tags : v.tags).join(", "),
      comment: fillFromDescription(v.comment, live?.description),
      mode: videoId ? "update" : "insert",
      videoId,
      // Scheduled by default; a video that is already public is left alone
      privacy: (yt?.remote?.privacy || v.record?.privacy) === "public" ? "keep" : "scheduled",
      publishAt: nextSlot(this.config.defaultPublishTime),
      playlist: this.config.playlist || "",
      synthetic: this.config.containsSyntheticMedia === true,
      // Every platform starts off, and the YouTube channel / Instagram account must be picked
      // by hand each time a video is opened (the kit's suggestion is only shown next to the picker).
      to: { youtube: false, facebook: false, instagram: false },
      fb: "scheduled",
      ig: "now",
      ytChannel: "",
      igAccount: "",
      caption: v.igCaption || caption(liveTitle || v.titles[0] || "", v.description, v.tags),
    };
  }

  draftOf(v) {
    const saved = persist(`yt.draft2.${v.slug}`) || {};
    const auto = this.defaultDraft(v);
    // a saved title that's neither a kit option nor this video's own YouTube title came from another video
    if (saved.title && !v.record && !v.titles.includes(saved.title)) delete saved.title;
    const d = { ...auto, ...saved };
    if (!saved.destSet) { d.mode = auto.mode; d.videoId = auto.videoId; }
    // A draft saved before the kit was filled in (or before a thumbnail moved) shouldn't blank it out
    for (const k of ["title", "description", "tags", "comment"]) if (!d[k] && auto[k]) d[k] = auto[k];
    if (!v.thumbnails.includes(d.thumbnail)) d.thumbnail = auto.thumbnail;
    // A video uploaded since the draft was saved: fill that one in from now on
    const yt = v.record ? this.ytOf(v) : null;
    if (yt && d.mode === "insert") { d.mode = "update"; d.videoId = yt.id; }
    if (!saved.privacySet && d.privacy !== auto.privacy) d.privacy = auto.privacy; // scheduled unless picked by hand
    // the next 7:30 PM unless a time was typed by hand (and that one is still ahead)
    if (!saved.publishAtSet || !d.publishAt || new Date(d.publishAt) - Date.now() < 30 * 60000) { d.publishAt = auto.publishAt; d.publishAtSet = false; }
    if (d.mode === "update" && !d.videoId && auto.videoId) d.videoId = auto.videoId;
    // platform toggles + channel/account picks live in memory only: off and unpicked after a page load
    const picks = (this.picks ||= {})[v.slug] || {};
    d.to = { ...auto.to, ...picks.to };
    d.ytChannel = picks.ytChannel || auto.ytChannel;
    d.igAccount = picks.igAccount || auto.igAccount;
    for (const p of ["facebook", "instagram"]) if (v.social?.[p] && v.social[p].state !== "missed") d.to[p] = false;  // already there
    if (!saved.captionSet) d.caption = v.igCaption || caption(d.title, d.description, splitTags(d.tags));
    return d;
  }

  save() {
    const { to, ytChannel, igAccount, ...rest } = this.d;
    (this.picks ||= {})[this.v.slug] = { to: { ...to }, ytChannel, igAccount };
    persist(`yt.draft2.${this.v.slug}`, rest);
  }

  // ---------- editor ----------
  renderEditor() {
    const v = this.local.find((x) => x.slug === this.selected);
    if (!v) { put(this.editorEl, h("div", { class: "up-empty" }, "Pick a video on the left.")); return; }
    this.v = v;
    this.d = this.draftOf(v);
    const d = this.d;

    // Preview + facts
    const player = h("video", { class: `up-video${v.portrait ? " tall" : ""}`, src: media(v.slug, v.video), controls: true, preload: "metadata",
      poster: d.thumbnail ? media(v.slug, d.thumbnail) : null });
    const facts = h("div", { class: "up-facts" },
      h("h2", {}, v.slug),
      h("div", { class: "kv" },
        h("span", {}, "Length"), h("b", { class: "num" }, mmss(v.duration)),
        h("span", {}, "Format"), h("b", {}, `${v.width}×${v.height}${v.portrait ? " · Short" : ""}`),
        h("span", {}, "File"), h("b", { class: "num" }, bytes(v.size)),
        h("span", {}, "On YouTube"), this.ytOf(v)
          ? h("span", { class: "up-onyt" },
            h("a", { href: this.ytOf(v).url, target: "_blank", rel: "noopener" }, this.ytOf(v).url.replace("https://", ""), icon("external")),
            this.statusPill(v),
            this.ytOf(v).how === "matched" ? h("small", { class: "dim", title: "Uploaded by hand in Studio; matched by title and exact length" }, `as “${this.ytOf(v).remote?.title || ""}”`) : null)
          : h("b", { class: "dim" }, "not yet")),
      v.notes ? h("details", { class: "up-notes" }, h("summary", {}, "Notes from the kit (not sent to YouTube)"), h("pre", {}, v.notes)) : null);

    // Title
    const titleInput = h("input", { class: "input", value: d.title, maxlength: 140, oninput: () => {
      d.title = titleInput.value;
      d.titleIdx = v.titles.indexOf(d.title);
      this.save();
      paintTitles();
    } });
    const titleCount = h("span", { class: "count num" });
    const titleOpts = h("div", { class: "up-options" });
    const paintTitles = () => {
      put(titleOpts, ...v.titles.map((t, i) => h("button", {
        type: "button", class: `up-opt${d.title === t ? " on" : ""}`, onclick: () => {
          d.title = t; d.titleIdx = i; titleInput.value = t; this.save(); paintTitles();
        } }, h("span", { class: "radio" }), h("span", { class: "t" }, t), h("span", { class: "num dim" }, t.length))));
      const n = d.title.trim().length;
      titleCount.textContent = `${n}/${TITLE_MAX}`;
      titleCount.classList.toggle("over", n > TITLE_MAX || !n);
    };
    paintTitles();

    // Thumbnails
    const thumbNotes = Object.fromEntries((v.thumbnotes || "").split("\n").map((l) => {
      const m = l.match(/^\s*([\w.-]+\.(?:png|jpe?g))\s*:\s*(.+)$/i);
      return m ? [m[1], m[2]] : null;
    }).filter(Boolean));
    const thumbGrid = h("div", { class: `up-thumbs${v.portrait ? " tall" : ""}` });
    const paintThumbs = () => put(thumbGrid, ...(v.thumbnails.length ? v.thumbnails.map((t) => h("button", {
      type: "button", class: `up-th${d.thumbnail === t ? " on" : ""}`, title: thumbNotes[t] || t, onclick: () => {
        d.thumbnail = t; this.save(); paintThumbs(); player.poster = media(v.slug, t);
      } }, h("img", { src: media(v.slug, t), alt: thumbNotes[t] || t, loading: "lazy" }),
      h("span", { class: "cap" }, h("b", {}, t.replace(/\.(png|jpe?g)$/i, "")), thumbNotes[t] ? h("small", {}, thumbNotes[t]) : null),
      d.thumbnail === t ? h("span", { class: "tick" }, icon("check")) : null)) : [h("div", { class: "dim" }, "No thumbnail files in this folder; YouTube will pick a frame.")]));
    paintThumbs();

    // Description (+ long-video link for Shorts)
    const desc = h("textarea", { class: "input up-desc", rows: 14, spellcheck: "true" });
    desc.value = d.description;
    const descCount = h("span", { class: "count num" });
    const comment = h("textarea", { class: "input", rows: 3 });
    comment.value = d.comment;
    const linkRow = h("div", { class: "up-linkrow" });
    const paintDesc = () => {
      const b = enc.encode(d.description).length;
      const chapters = (d.description.match(/^\s*\d{1,2}:\d{2}(?::\d{2})?\s+\S/gm) || []).length;
      descCount.textContent = `${chapters ? `${chapters} chapters · ` : ""}${b.toLocaleString()}/${DESC_MAX} bytes`;
      descCount.classList.toggle("over", b > DESC_MAX);
      linkRow.hidden = !(HAS_PLACEHOLDER.test(d.description) || HAS_PLACEHOLDER.test(d.comment));
    };
    desc.addEventListener("input", () => { d.description = desc.value; this.save(); paintDesc(); });
    comment.addEventListener("input", () => { d.comment = comment.value; this.save(); paintDesc(); });

    const longChoices = () => {
      const out = [];
      for (const lv of this.local) {
        const y = !lv.portrait && this.ytOf(lv);
        if (y) out.push([y.url, `${y.remote?.title || lv.titles[0] || lv.slug} (${lv.slug})`]);
      }
      for (const c of this.channelVideos || []) {
        const url = `https://youtu.be/${c.id}`;
        if (c.duration > 180 && !out.some(([u]) => u === url)) out.push([url, `${c.title} · ${c.privacy}`]);
      }
      return out;
    };
    const linkSel = h("select", { class: "input" }, h("option", { value: "" }, "Pick the long video…"), longChoices().map(([u, l]) => h("option", { value: u }, l)));
    const linkInput = h("input", { class: "input", placeholder: "…or paste https://youtu.be/…" });
    linkSel.addEventListener("change", () => { linkInput.value = linkSel.value; });
    linkRow.append(
      h("div", { class: "up-hint" }, icon("link"), "This Short points to the long video. Pick it to fill the link into the description and comment."),
      h("div", { class: "row" }, linkSel, linkInput, h("button", { class: "btn sm", type: "button", onclick: () => {
        const url = linkInput.value.trim();
        if (!/^https:\/\/(youtu\.be\/|(www\.)?youtube\.com\/)/.test(url)) { toast("Use a youtu.be or youtube.com link", "bad"); return; }
        d.description = d.description.replace(PLACEHOLDER, url);
        d.comment = d.comment.replace(PLACEHOLDER, url);
        desc.value = d.description; comment.value = d.comment;
        this.save(); paintDesc();
      } }, "Insert link")));
    paintDesc();

    // Tags
    const tags = h("textarea", { class: "input", rows: 3 });
    tags.value = d.tags;
    const tagInfo = h("div", { class: "up-tags" });
    const tagCount = h("span", { class: "count num" });
    const paintTags = () => {
      const { kept, dropped, used } = fitTags(splitTags(d.tags));
      tagCount.textContent = `${kept.length} tags · ${used}/${TAGS_MAX}`;
      put(tagInfo, ...kept.map((t) => h("span", { class: "chip" }, t)),
        ...dropped.map((t) => h("span", { class: "chip off", title: "Over YouTube's 500-character budget, won't be sent" }, t)));
    };
    tags.addEventListener("input", () => { d.tags = tags.value; this.save(); paintTags(); });
    paintTags();

    // Uploaded videos start from their live text; the kit's version stays one click away
    const kitText = { description: v.description, tags: v.tags.join(", ") };
    const kitBtn = (field) => (d[field] === kitText[field] ? null : h("button", {
      class: "btn ghost xs", type: "button", title: "Replace with the text from the upload kit", onclick: () => {
        d[field] = kitText[field];
        if (field === "description") { desc.value = d.description; paintDesc(); } else { tags.value = d.tags; paintTags(); }
        this.save();
      } }, icon("rotate-ccw"), "Use kit text"));

    // Facebook + Instagram caption
    const cap = h("textarea", { class: "input", rows: 6 });
    cap.value = d.caption;
    const capCount = h("span", { class: "count num" });
    const paintCap = () => { capCount.textContent = `${d.caption.length}/${CAPTION_MAX}`; capCount.classList.toggle("over", d.caption.length > CAPTION_MAX || !d.caption.trim()); };
    cap.addEventListener("input", () => { d.caption = cap.value; d.captionSet = true; this.save(); paintCap(); this.renderAction(); });
    paintCap();
    const capBtn = h("button", { class: "btn ghost xs", type: "button", title: "Rebuild from the title, description and tags", onclick: () => {
      d.caption = caption(d.title, d.description, splitTags(d.tags)); d.captionSet = false; cap.value = d.caption; this.save(); paintCap();
    } }, icon("rotate-ccw"), "Regenerate");

    // Destination + visibility
    this.settingsEl = h("div", { class: "up-settings" });
    this.actionEl = h("div", { class: "up-action" });

    put(this.editorEl, 
      h("div", { class: "up-top" }, player, facts),
      card("Title", "sparkles", titleCount, titleOpts, h("label", { class: "up-edit" }, h("span", {}, "Edit"), titleInput)),
      card("Thumbnail", "image", h("span", { class: "count dim" }, v.portrait ? "1080×1920" : "1280×720"), thumbGrid,
        !v.portrait && v.thumbnails.length > 1 ? h("div", { class: "up-hint" }, icon("info"), "After upload, try the others with Studio → Thumbnail → Test & compare.") : null),
      card("Description", "file-audio", h("span", { class: "row0" }, kitBtn("description"), descCount), linkRow, desc),
      card("Tags", "layers", h("span", { class: "row0" }, kitBtn("tags"), tagCount), tags, tagInfo),
      card("Pinned comment", "message", h("span", { class: "count dim" }, "posted once public"), comment),
      card("Caption · Facebook + Instagram", "message", h("span", { class: "row0" }, capBtn, capCount), cap),
      card("Platforms", "upload", null, this.settingsEl),
      this.actionEl,
    );
    this.editorEl.scrollTop = 0;
    this.renderSettings();
    this.renderAction();
  }

  ytSettings() {
    const { v, d } = this;
    const connected = this.status?.connected;
    const chan = this.channelVideos || [];
    const parts = [];

    parts.push(h("div", { class: "field" },
      h("div", { class: "flabel" }, "Destination"),
      seg([["update", "Video already on the channel"], ["insert", "New upload from here"]], d.mode, (m) => {
        d.mode = m;
        d.destSet = true;
        if (m === "insert" && d.privacy === "keep") d.privacy = "private";
        this.save(); this.renderSettings(); this.renderAction();
      }),
      d.mode === "insert"
        ? h("div", { class: "up-hint warn" }, icon("alert"),
          "Until YouTube approves the API audit, videos uploaded from here stay locked to private. To publish normally, drag the mp4 into Studio, close the dialog, and use “Video already on the channel”.")
        : h("div", { class: "up-hint" }, icon("info"), "Drag the mp4 into YouTube Studio and close the upload dialog. It shows up below titled like the file. Then everything here gets filled in.")));

    if (d.mode === "update") {
      const sel = h("select", { class: "input", disabled: !connected, onchange: () => { d.videoId = sel.value; d.destSet = true; this.save(); this.renderAction(); } },
        h("option", { value: "" }, connected ? (this.channelVideos ? "Pick the video…" : "Loading channel…") : "Connect YouTube to list videos"),
        chan.map((c) => h("option", { value: c.id, selected: c.id === d.videoId },
          `${c.title === v.slug ? "★ " : ""}${c.title} · ${c.privacy}${c.publishedAt ? ` · ${day(c.publishedAt)}` : ""}`)));
      if (d.videoId && !chan.some((c) => c.id === d.videoId)) sel.append(h("option", { value: d.videoId, selected: true }, `${d.videoId} (saved)`));
      const target = chan.find((c) => c.id === d.videoId);
      parts.push(h("div", { class: "field" }, h("div", { class: "flabel" }, "Video on the channel", h("span", { class: "sp" }),
        h("button", { class: "btn ghost xs", type: "button", disabled: !connected, onclick: () => this.loadChannel(true) }, icon("refresh-cw"), "Refresh")), sel,
        target?.privacy === "public"
          ? h("div", { class: "up-hint warn" }, icon("alert"), "This video is already public. Applying changes its title, description, tags and thumbnail right away.")
          : target?.publishAt ? h("div", { class: "up-hint" }, icon("calendar"), `Scheduled for ${when(target.publishAt)}. Applying keeps the schedule unless you change Visibility.`) : null));
    }

    const plSel = h("select", { class: "input", onchange: () => { d.playlist = plSel.value; this.save(); } },
      h("option", { value: "" }, "No playlist"),
      (this.playlists || []).map((p) => h("option", { value: p.id, selected: p.id === d.playlist }, `${p.title} · ${p.count} videos · ${p.privacy}`)));
    if (d.playlist && !(this.playlists || []).some((p) => p.id === d.playlist)) plSel.append(h("option", { value: d.playlist, selected: true }, d.playlist));
    parts.push(h("div", { class: "field" }, h("div", { class: "flabel" }, "Playlist"), plSel));

    const syn = h("input", { type: "checkbox", checked: d.synthetic, onchange: () => { d.synthetic = syn.checked; this.save(); } });
    parts.push(h("label", { class: "toggle" }, syn, h("span", { class: "sw" }),
      h("span", { class: "tl" }, "Altered or synthetic content", h("small", { class: "dim", style: { display: "block" } }, "Off by default (the narration is the creator's own voice). Tick it only for someone else's voice or realistic altered footage."))));

    return parts;
  }

  // A required dropdown that starts on "Pick…", with the kit's suggestion beside it.
  picker(label, options, value, onPick, hint, empty) {
    const sel = h("select", { class: "input sm", onchange: () => onPick(sel.value) },
      h("option", { value: "", selected: !value, disabled: true }, "Pick…"),
      options.map(([id, name]) => h("option", { value: id, selected: id === value }, name)));
    return h("div", { class: "row pslot" }, icon("user"), h("span", {}, label), empty ? h("span", { class: "up-warn" }, icon("alert"), empty) : sel,
      hint ? h("span", { class: "dim" }, hint) : null);
  }

  renderSettings() {
    const { v, d } = this;
    if (!this.settingsEl || !v) return;
    const save = () => { this.save(); this.renderSettings(); this.renderAction(); };
    const posted = (p) => {
      const rec = v.social?.[p];
      if (!rec) return null;
      const [st, label] = this.stateOf(v, p);
      return h("span", { class: "row0" },
        h("span", { class: `pill ${st === "live" ? "ok" : st === "sched" ? "warn" : ""}` }, st === "sched" ? `Scheduled ${when(rec.publishAt)}` : label),
        rec.url ? h("a", { class: "btn ghost xs", href: rec.url, target: "_blank", rel: "noopener" }, icon("external"), "Open") : null,
        p === "instagram" && ["held", "missed", "scheduled"].includes(rec.state)
          ? h("button", { class: "btn xs", type: "button", disabled: this.jobs[`${v.slug}:instagram`]?.state === "running", onclick: () => this.goLive() }, icon("zap"), "Post now") : null);
    };
    const row = (p, kind, options, value, onPick) => {
      const on = h("input", { type: "checkbox", checked: !!d.to[p], disabled: p !== "youtube" && !!v.social?.[p] && v.social[p].state !== "missed",
        onchange: () => { d.to[p] = on.checked; save(); } });
      return h("div", { class: `prow${d.to[p] ? "" : " off"}` },
        h("label", { class: "toggle quick" }, on, h("span", { class: "sw" })),
        h("span", { class: "pname" }, pdot(p), h("b", {}, PNAME[p]), h("small", {}, kind)),
        posted(p) || seg(options, value, onPick, "pseg"));
    };
    const ytOptions = [...(d.mode === "update" ? [["keep", "Keep as is"]] : []), ["scheduled", "Scheduled"], ["private", "Private"]];
    const usesSlot = (d.to.youtube && d.privacy === "scheduled") || (d.to.facebook && d.fb === "scheduled") || (d.to.instagram && d.ig === "scheduled");
    const schedInput = h("input", { class: "input", type: "datetime-local", value: d.publishAt, onchange: () => { d.publishAt = schedInput.value; d.publishAtSet = true; this.save(); this.renderAction(); } });
    const hints = [];
    if (!v.portrait) hints.push([icon("info"), "16:9 video: Facebook gets a normal Page video, Instagram is off (Reels are vertical)."]);
    else if (!v.reel) hints.push([icon("info"), `Over 90 s, so Facebook gets a normal Page video, not a Reel.`]);
    if (d.to.facebook && d.fb === "public") hints.push([icon("alert"), "Facebook: public the moment the upload finishes.", "warn"]);
    if (d.to.instagram && d.ig === "now") hints.push([icon("alert"), "Instagram: live the moment it's processed (Instagram can't schedule or keep private).", "warn"]);
    if (d.to.instagram && d.ig === "scheduled") hints.push([icon("clock"), "Instagram can't schedule, so the playground posts it at that time: keep it running and the Mac awake. Missed it? A Post now button shows up."]);
    if (d.to.instagram && d.ig === "hold") hints.push([icon("eye"), "Uploads and waits. Post it with Post now within 24 h."]);

    put(this.settingsEl,
      row("youtube", d.mode === "insert" ? "New upload" : "Fill in", ytOptions, d.privacy, (x) => { d.privacy = x; d.privacySet = true; save(); }),
      row("facebook", v.reel ? "Reel" : "Video", [["scheduled", "Scheduled"], ["public", "Public now"], ["private", "Private draft"]], d.fb, (x) => { d.fb = x; save(); }),
      row("instagram", "Reel", [["now", "Post now"], ["scheduled", "Scheduled"], ["hold", "Hold"]], d.ig, (x) => { d.ig = x; save(); }),
      d.to.youtube ? this.picker("YouTube channel", (this.status?.accounts || []).map((a) => [a.id, a.title]), d.ytChannel,
        async (x) => {
          d.ytChannel = x; save();
          if (x === this.status?.channel?.id) return;
          try {  // switch now, so "fill in a video" lists this channel's uploads
            await api("/api/yt/switch", { body: { id: x } });
            this.channelVideos = this.playlists = this.analytics = null;
            this.refresh(true);
          } catch (e) { toast(e.message, "bad"); }
        }, v.channel && `kit says ${v.channel[0].toUpperCase() + v.channel.slice(1)} Nik`,
        this.status?.accounts?.length ? null : "No channel signed in: Connect YouTube first.") : null,
      d.to.instagram ? this.picker("Instagram account", [["tropical", "Tropical Nik"], ["otis", "Otis"]], d.igAccount,
        (x) => { d.igAccount = x; save(); }, v.igAccount && `kit says ${v.igAccount === "otis" ? "Otis" : "Tropical Nik"}`) : null,
      usesSlot ? h("div", { class: "row pslot" }, icon("calendar"), h("span", {}, "Scheduled time"), schedInput, h("span", { class: "dim" }, "your local time, for every Scheduled above")) : null,
      hints.map(([ic, text, cls]) => h("div", { class: `up-hint ${cls || ""}` }, ic, text)),
      d.to.youtube ? h("details", { class: "up-more", open: d.mode === "update" && !d.videoId },
        h("summary", {}, icon("chevron-right"), "YouTube settings", h("span", { class: "dim" }, ` · ${d.mode === "insert" ? "new upload" : "fill in a video on the channel"} · playlist · synthetic flag`)),
        h("div", { class: "up-more-body" }, this.ytSettings())) : null);
  }

  renderAction() {
    if (!this.actionEl || !this.v) return;
    const { v, d } = this;
    const targets = PLATFORMS.filter((p) => d.to[p]);
    const jobOf = (p) => this.jobs[p === "youtube" ? v.slug : `${v.slug}:${p}`];
    const running = PLATFORMS.filter((p) => jobOf(p)?.state === "running");
    const problems = [];
    if (!targets.length) problems.push("pick a platform");
    if (d.to.youtube) {
      if (!d.title.trim()) problems.push("title is empty");
      if (d.title.trim().length > TITLE_MAX) problems.push("title too long");
      if (enc.encode(d.description).length > DESC_MAX) problems.push("description too long");
      if (HAS_PLACEHOLDER.test(d.description)) problems.push("insert the long video link");
      if (d.mode === "update" && !d.videoId) problems.push("pick the video on the channel");
      if (!this.status?.connected) problems.push("connect YouTube");
      else if (!d.ytChannel) problems.push("pick the YouTube channel");
    }
    if (d.to.instagram && !d.igAccount) problems.push("pick the Instagram account");
    if (d.to.facebook || d.to.instagram) {
      if (!d.caption.trim() || d.caption.length > CAPTION_MAX) problems.push("fix the caption");
      if (HAS_PLACEHOLDER.test(d.caption)) problems.push("insert the link in the caption");
      if (!this.social?.connected) problems.push("add META_* to .env");
    }

    const label = targets.length === 1 && targets[0] === "youtube" ? (d.mode === "insert" ? "Upload to YouTube" : "Apply to video")
      : targets.length === 1 ? `Post to ${PNAME[targets[0]]}` : `Publish to ${targets.length} platforms`;
    const go = h("button", { class: "btn primary big", disabled: running.length > 0 || problems.length > 0, onclick: () => this.publish() },
      icon(running.length ? "loader" : "upload", running.length ? "spin" : ""), running.length ? "Working…" : label);
    const reset = h("button", { class: "btn ghost sm", type: "button", onclick: () => {
      if (!confirm("Throw away your edits? This goes back to what's on YouTube now (or the upload kit if it isn't uploaded yet).")) return;
      persist(`yt.draft2.${v.slug}`, null);
      this.renderEditor();
    } }, icon("rotate-ccw"), this.ytOf(v)?.remote && this.ytOf(v).remote.title !== v.slug ? "Reset to YouTube" : "Reset to kit");

    const STAGE = { start: "Starting", upload: "Uploading", update: "Filling in details", thumbnail: "Setting thumbnail", playlist: "Adding to playlist",
      finish: "Finishing", processing: "Processing", publish: "Publishing", "waiting for Facebook cover": "Waiting for the Facebook cover" };
    const lines = PLATFORMS.map((p) => {
      const job = jobOf(p);
      if (job?.state === "running") {
        const pr = job.progress;
        const mb = (b) => (b / 1048576).toFixed(1);
        const rate = job.total ? [` · ${mb(job.sent)} / ${mb(job.total)} MB`, job.speed ? ` · ${mb(job.speed)} MB/s · ${mmss(job.eta)} left` : ""].join("") : "";
        return h("div", { class: "up-progress" }, pdot(p), h("div", { class: `bar${pr == null ? " indet" : ""}` }, h("i", { style: { width: `${((pr ?? 0.3) * 100).toFixed(1)}%` } })),
          h("span", { class: "num" }, `${STAGE[job.stage] || job.stage}${pr != null ? ` · ${(pr * 100).toFixed(1)}%` : "…"}${rate}`));
      }
      if (job?.state === "error") return h("div", { class: "up-err", title: job.error }, pdot(p), icon("alert"), job.error);
      return null;
    }).filter(Boolean);

    const rec = v.record;
    let result = null;
    if (rec && !running.includes("youtube")) {
      const others = v.thumbnails.filter((t) => t !== rec.thumbnail);
      const steps = [];
      if (rec.comment || v.comment) steps.push(h("li", {}, "Once public, post the comment, then pin it in Studio → Comments.",
        rec.commentId ? h("span", { class: "pill ok" }, icon("check"), "posted") :
          h("button", { class: "btn xs", type: "button", onclick: async (e) => {
            e.target.disabled = true;
            try { const r = await api("/api/yt/comment", { body: { slug: v.slug } }); v.record = r.record; toast("Comment posted. Now pin it in Studio.", "ok"); this.renderAction(); }
            catch (err) { toast(err.message, "bad"); e.target.disabled = false; }
          } }, icon("message"), "Post comment")));
      if (!v.portrait && others.length) steps.push(h("li", {}, `Thumbnail → Test & compare with ${others.join(", ")}`));
      if (v.related) steps.push(h("li", {}, `Shorts → Related video: ${v.related.split("\n")[0]}`));
      if (!v.portrait) steps.push(h("li", {}, "End screen: subscribe + next video in the playlist"));
      steps.push(h("li", {}, rec.publishAt ? `Check the schedule (${when(rec.publishAt)}).` : "Watch it once, then set it to Public."));
      result = h("details", { class: "up-result" },
        h("summary", { class: "row" }, pdot("youtube"), h("b", {}, rec.via === "insert" ? "Uploaded" : "Filled in"), h("span", { class: "dim" }, `${when(rec.uploadedAt)} · ${steps.length} steps left in Studio`),
          h("span", { class: "sp" }),
          h("a", { class: "btn sm", href: rec.url, target: "_blank", rel: "noopener" }, icon("eye"), "Watch"),
          h("a", { class: "btn sm", href: rec.studio, target: "_blank", rel: "noopener" }, icon("external"), "Open in Studio")),
        (rec.warnings || []).map((w) => h("div", { class: "up-hint warn" }, icon("alert"), w)),
        h("ol", {}, steps));
    }
    const fbWarn = (v.social?.facebook?.warnings || []).map((w) => h("div", { class: "up-hint warn" }, pdot("facebook"), w));

    put(this.actionEl,
      result,
      fbWarn,
      lines.length ? h("div", { class: "up-lines" }, lines) : null,
      h("div", { class: "up-actbar" },
        reset,
        h("span", { class: "sp" }),
        problems.length && !running.length ? h("span", { class: "dim" }, `To continue: ${problems.join(", ")}`) : null,
        go));
  }

  async publish() {
    const { v, d } = this;
    const fields = {
      mode: d.mode, videoId: d.mode === "update" ? d.videoId : null, title: d.title, description: d.description,
      tags: fitTags(splitTags(d.tags)).kept, comment: d.comment, privacy: d.privacy,
      publishAt: d.privacy === "scheduled" ? d.publishAt : null, thumbnail: d.thumbnail, playlist: d.playlist, synthetic: d.synthetic,
    };
    if (d.to.youtube && d.mode === "update") {
      const target = this.channelVideos?.find((c) => c.id === d.videoId);
      if (!confirm(`${target?.privacy === "public" ? "THIS VIDEO IS PUBLIC. " : ""}Replace the title, description, tags and thumbnail of “${target?.title || d.videoId}” with ${v.slug}'s?`)) return;
      fields.confirmPublic = true;
    }
    const start = async (key, url, body) => {
      try {
        this.jobs[key] = { slug: v.slug, state: "running", stage: "start" };
        this.renderAction();
        await api(url, { body });
      } catch (e) {
        this.jobs[key] = { slug: v.slug, state: "error", error: e.message };
        toast(e.message, "bad");
        this.renderAction();
      }
    };
    const publishAt = new Date(d.publishAt).toISOString();
    if (d.to.youtube) await start(v.slug, "/api/yt/publish", { slug: v.slug, channel: d.ytChannel, fields });
    if (d.to.facebook) await start(`${v.slug}:facebook`, "/api/social/publish", { slug: v.slug, platform: "facebook",
      fields: { caption: d.caption, privacy: d.fb, publishAt, title: d.title, thumbnail: d.thumbnail } });
    if (d.to.instagram) await start(`${v.slug}:instagram`, "/api/social/publish", { slug: v.slug, platform: "instagram",
      fields: { caption: d.caption, privacy: d.ig, publishAt, account: d.igAccount } });
  }

  async goLive() {
    const { v } = this;
    if (!confirm("Post this Reel on Instagram now? It goes public right away.")) return;
    try {
      this.jobs[`${v.slug}:instagram`] = { slug: v.slug, state: "running", stage: "start" };
      this.renderAction();
      await api("/api/social/golive", { body: { slug: v.slug, platform: "instagram" } });
    } catch (e) {
      this.jobs[`${v.slug}:instagram`] = { slug: v.slug, state: "error", error: e.message };
      toast(e.message, "bad");
      this.renderAction();
    }
  }

  // =====================================================================
  // Analytics: every video, side by side on YouTube, Facebook and Instagram
  // =====================================================================
  renderInsights() {
    this.listEl = null;
    this.renderList = null;
    this.insWrap = h("div", { class: "up-insights" });
    put(this.bodyEl, this.insWrap);
    if (this.analytics) this.paintAnalytics();
    else this.loadAnalytics();
  }

  async loadAnalytics(fresh = false) {
    if (!this.analytics) put(this.insWrap, h("div", { class: "up-empty" }, icon("loader", "spin"), "Reading YouTube, Facebook and Instagram…"));
    try {
      this.analytics = await api(`/api/analytics${fresh ? "?fresh=1" : ""}`);
      this.paintAnalytics();
    } catch (e) {
      put(this.insWrap, h("div", { class: "up-empty" }, icon("alert"), e.message));
    }
  }

  paintAnalytics() {
    const an = this.analytics;
    const since = this.days ? Date.now() - this.days * 864e5 : 0;
    const views = (r, p) => r[p]?.views || 0;
    const total = (r) => PLATFORMS.reduce((s, p) => s + views(r, p), 0);
    const on = (r) => PLATFORMS.filter((p) => r[p]);
    const rows = an.videos.filter((r) => !since || new Date(r.publishedAt) >= since);
    const order = this.sort === "new" ? (a, b) => new Date(b.publishedAt) - new Date(a.publishedAt) : (a, b) => total(b) - total(a);
    rows.sort(order);
    const max = Math.max(1, ...rows.map(total));

    // a split bar: one segment per platform, widths by share of `of`
    const split = (r, of) => h("div", { class: "split" }, PLATFORMS.filter((p) => views(r, p) > 0).map((p) =>
      h("i", { class: p, style: { width: `${(views(r, p) / of) * 100}%` }, title: `${PNAME[p]}: ${n0(views(r, p))} views` })));
    const legend = (vals) => h("div", { class: "plegend" }, PLATFORMS.map((p) => h("span", {}, pdot(p), PNAME[p], vals ? h("b", { class: "num" }, vals[p]) : null)));

    // ---- widgets
    const sums = Object.fromEntries(PLATFORMS.map((p) => [p, rows.reduce((s, r) => s + views(r, p), 0)]));
    const all = PLATFORMS.reduce((s, p) => s + sums[p], 0);
    const fol = an.followers || {};
    const cross = rows.filter((r) => on(r).length >= 2);
    const avg = PLATFORMS.map((p) => {
      const rs = cross.filter((r) => r[p]);
      return { p, n: rs.length, avg: rs.length ? rs.reduce((s, r) => s + views(r, p), 0) / rs.length : 0 };
    }).filter((x) => x.n).sort((a, b) => b.avg - a.avg);
    const top = rows.slice().sort((a, b) => total(b) - total(a))[0];
    const tile = (k, value, ...body) => h("div", { class: "kpi" }, h("span", { class: "k" }, k), h("b", { class: "num" }, value), ...body);
    const best = avg.length >= 2 && avg[0].avg > 0
      ? tile("Best platform", h("span", { class: "row0" }, pdot(avg[0].p), PNAME[avg[0].p]),
        h("div", { class: "s" }, avg[1].avg ? `${(avg[0].avg / avg[1].avg).toFixed(1)}× ${PNAME[avg[1].p]}'s views per video` : `the only one with views`),
        h("small", { class: "dim" }, `across ${cross.length} video${cross.length > 1 ? "s" : ""} posted on 2+ platforms`))
      : tile("Best platform", "–", h("small", { class: "dim" }, "Post a Short to two or more platforms to compare them."));
    const widgets = h("div", { class: "kpis" },
      tile("Total views", compact(all), all ? h("div", { class: "split big" }, PLATFORMS.filter((p) => sums[p]).map((p) => h("i", { class: p, style: { width: `${(sums[p] / all) * 100}%` }, title: `${PNAME[p]}: ${n0(sums[p])}` }))) : null,
        legend(Object.fromEntries(PLATFORMS.map((p) => [p, all ? pct((sums[p] / all) * 100, 0) : "–"])))),
      tile("Followers", n0(PLATFORMS.reduce((s, p) => s + (fol[p] || 0), 0)), legend(Object.fromEntries(PLATFORMS.map((p) => [p, fol[p] == null ? "–" : compact(fol[p])])))),
      best,
      top && total(top) ? tile("Top video", compact(total(top)), h("button", { type: "button", class: "kpi-link", onclick: () => this.toggleRow(top.key, true) }, top.title), split(top, total(top)))
        : tile("Top video", "–", h("small", { class: "dim" }, "No views in this period yet.")));

    // ---- the comparison: one row per video
    const cell = (r, p) => r[p]
      ? (r[p].views == null ? h("span", { class: "dim", title: r[p].error || "Not live yet, or no numbers reported yet" }, r[p].state && r[p].state !== "live" ? r[p].state : "…") : compact(r[p].views))
      : h("span", { class: "dim" }, "–");
    const winner = (r) => {
      const ps = on(r).filter((p) => views(r, p) > 0).sort((a, b) => views(r, b) - views(r, a));
      return on(r).length >= 2 && ps.length ? pdot(ps[0], "win") : null;
    };
    this.cmpEl = h("div", { class: "cmp" },
      h("div", { class: "cmp-row head" }, h("span", {}, "Video"), h("span", {}, "Views by platform"), h("span", { class: "num" }, "Total"),
        PLATFORMS.map((p) => h("span", { class: "num" }, pdot(p), p === "youtube" ? "YT" : p === "facebook" ? "FB" : "IG")), h("span", { title: "Best platform for this video" }, "")),
      rows.length ? rows.flatMap((r) => [
        h("button", { type: "button", class: `cmp-row${this.open_ === r.key ? " on" : ""}`, "data-key": r.key, onclick: () => this.toggleRow(r.key) },
          h("span", { class: "vcell" }, r.thumb ? h("img", { src: r.thumb, alt: "", loading: "lazy", class: r.short ? "tall" : "" }) : h("span", { class: "noimg" }),
            h("span", {}, h("b", {}, r.title), h("small", {}, `${r.short ? "Short" : "Video"} · ${day(r.publishedAt)}`))),
          h("span", { class: "barcell" }, h("span", { class: "barbox", style: { width: `${(total(r) / max) * 100}%` } }, split(r, total(r) || 1))),
          h("b", { class: "num" }, compact(total(r))),
          PLATFORMS.map((p) => h("span", { class: "num" }, cell(r, p))),
          h("span", {}, winner(r))),
        this.open_ === r.key ? this.rowDetail(r) : null,
      ]) : h("div", { class: "up-empty" }, "No videos published in this period."));

    put(this.insWrap,
      h("div", { class: "up-ins-head" },
        seg([[0, "All"], [90, "90 days"], [28, "28 days"], [7, "7 days"]], this.days, (dd) => { this.days = dd; persist("yt.adays", dd); this.paintAnalytics(); }),
        h("span", { class: "dim", title: "Facebook and Instagram only report lifetime numbers per post, so the period picks which videos count by publish date." }, "videos published in this period · lifetime numbers"),
        h("span", { class: "sp" }),
        h("span", { class: "dim" }, `Updated ${new Date(an.fetchedAt * 1000).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })}`),
        h("button", { class: "btn ghost sm", onclick: () => this.loadAnalytics(true) }, icon("refresh-cw"), "Refresh")),
      (an.notes || []).map((n) => h("div", { class: "up-hint warn" }, icon("alert"), n)),
      widgets,
      card(`Videos · ${rows.length}`, "bar-chart", h("span", { class: "row0" }, legend(), seg([["top", "Most viewed"], ["new", "Newest"]], this.sort, (x) => { this.sort = x; persist("yt.asort", x); this.paintAnalytics(); }, "sm")), this.cmpEl));
    if (this.open_) this.loadYtDetail(rows.find((r) => r.key === this.open_));
  }

  toggleRow(key, scroll = false) {
    this.open_ = this.open_ === key && !scroll ? null : key;
    this.paintAnalytics();
    if (scroll) this.cmpEl.querySelector(`[data-key="${CSS.escape(key)}"]`)?.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  // Expanded row: the same numbers per platform in three columns, then YouTube's retention
  rowDetail(r) {
    const eng = (m) => (m.views ? (((m.likes || 0) + (m.comments || 0) + (m.shares || 0)) / m.views) * 100 : null);
    const watchPct = (m) => m.avgPercent ?? (m.avgWatch != null && r.duration ? (m.avgWatch / r.duration) * 100 : null);
    const lines = [
      ["Views", (m) => n0(m.views)],
      ["Avg watch", (m) => (m.avgWatch == null ? "–" : `${mmss(m.avgWatch)}${watchPct(m) != null ? ` · ${pct(watchPct(m), 0)}` : ""}`)],
      ["Engagement", (m) => pct(eng(m))],
      ["Likes · comments", (m) => `${n0(m.likes)} · ${n0(m.comments)}`],
      ["Shares · saves", (m) => `${n0(m.shares)} · ${n0(m.saves)}`],
      ["New followers", (m) => n0(m.follows)],
    ];
    const col = (p) => {
      const m = r[p];
      return h("div", { class: `pcol ${m ? "" : "off"}` },
        h("div", { class: "pcol-h" }, pdot(p), h("b", {}, PNAME[p]), h("span", { class: "sp" }),
          m?.url ? h("a", { class: "btn ghost xs", href: m.url, target: "_blank", rel: "noopener" }, icon("external"), "Open") : null),
        m ? h("div", { class: "kv" }, lines.flatMap(([k, f]) => [h("span", {}, k), h("b", { class: "num" }, f(m))]),
          ...(p === "youtube" && m.impressions != null ? [h("span", {}, "Impressions · CTR"), h("b", { class: "num" }, `${compact(m.impressions)} · ${pct(m.ctr)}`)] : []))
          : h("div", { class: "dim" }, "Not posted here."),
        m?.error ? h("div", { class: "up-hint" }, icon("info"), m.error) : null);
    };
    this.ytDetailEl = r.youtube ? h("div", { class: "up-ytdetail" }, h("div", { class: "up-empty" }, icon("loader", "spin"), "Loading YouTube retention…")) : null;
    return h("div", { class: "cmp-more" }, h("div", { class: "pcols" }, PLATFORMS.map(col)), this.ytDetailEl);
  }

  async loadYtDetail(r) {
    const el = this.ytDetailEl;
    if (!r?.youtube || !el) return;
    const id = r.youtube.id;
    let d;
    try { d = await api(`/api/yt/video/${id}`); }
    catch (e) { put(el, h("div", { class: "up-hint warn" }, icon("alert"), e.message)); return; }
    if (this.ytDetailEl !== el) return;
    const dur = d.meta?.duration || r.duration || 0;
    const pts = (d.retention || []).map((x) => ({ x: x.elapsedVideoTimeRatio, y: x.audienceWatchRatio * 100, rel: x.relativeRetentionPerformance }));
    const sections = (d.sections || []).filter((s) => dur && s.start < dur);
    const secAt = (sec) => [...sections].reverse().find((s) => s.start <= sec);

    // Biggest drops (after the first 3%, which is always steep)
    const drops = [];
    for (let i = 1; i < pts.length; i++) {
      if (pts[i].x < 0.03) continue;
      drops.push({ at: pts[i].x, by: pts[i - 1].y - pts[i].y });
    }
    const worst = drops.filter((x) => x.by >= 2).sort((a, b) => b.by - a.by).slice(0, 3).sort((a, b) => a.at - b.at);
    const endY = pts.length ? pts[pts.length - 1].y : null;
    const notes = [];
    if (pts.length) {
      const at30 = pts.find((p) => p.x * dur >= 30);
      if (at30 && dur > 60) notes.push(`${pct(at30.y, 0)} are still watching at 0:30`);
      if (endY != null) notes.push(`${pct(endY, 0)} reach the end${endY > 100 ? " (rewatches)" : ""}`);
      for (const w of worst) {
        const sec = w.at * dur, s = secAt(sec);
        notes.push(`−${w.by.toFixed(1)} pts around ${mmss(sec)}${s ? ` in ${s.id}` : ""}`);
      }
    }

    const retChart = h("div", { class: "up-chart" });
    const traffic = (d.traffic || []);
    const tTotal = traffic.reduce((s, x) => s + x.views, 0) || 1;
    const trafficName = (k) => ({ YT_SEARCH: "YouTube search", SUBSCRIBER: "Subscriptions / browse", RELATED_VIDEO: "Suggested videos", SHORTS: "Shorts feed",
      EXT_URL: "External sites", NO_LINK_OTHER: "Direct / unknown", PLAYLIST: "Playlists", YT_CHANNEL: "Channel page", NOTIFICATION: "Notifications",
      YT_OTHER_PAGE: "Other YouTube pages", END_SCREEN: "End screens", HASHTAGS: "Hashtags", YT_PLAYLIST_PAGE: "Playlist page", SOUND_PAGE: "Sound page",
      ANNOTATION: "Cards", CAMPAIGN_CARD: "Campaign cards", ADVERTISING: "Ads", SHORTS_CONTENT_LINKS: "Shorts related link",
      RELATED_VIDEO_SHORTS: "Related video (Shorts)", IMMERSIVE_LIVE: "Live" }[k] || k.replace(/_/g, " ").toLowerCase());

    put(el, h("div", { class: "up-detail-grid" },
      h("div", {},
        h("div", { class: "flabel" }, pdot("youtube"), "Audience retention", h("span", { class: "sp" }), h("span", { class: "dim" }, sections.length ? "section starts from the build" : "")),
        pts.length ? retChart : h("div", { class: "up-hint" }, icon("info"), d.retentionError || "No retention data yet (YouTube needs more views)."),
        notes.length ? h("ul", { class: "up-notes-list" }, notes.map((n) => h("li", {}, n))) : null),
      h("div", {},
        h("div", { class: "flabel" }, pdot("youtube"), "Traffic sources", h("span", { class: "sp" }),
          h("a", { class: "btn ghost xs", href: `https://studio.youtube.com/video/${id}/analytics/tab-overview/period-default`, target: "_blank", rel: "noopener" }, icon("external"), "Studio")),
        traffic.length ? h("div", { class: "bars" }, traffic.slice(0, 6).map((t) => h("div", { class: "barrow", title: `${n0(t.views)} views · ${(t.estimatedMinutesWatched / 60).toFixed(1)} h` },
          h("span", { class: "nm" }, trafficName(t.insightTrafficSourceType)),
          h("span", { class: "track" }, h("i", { style: { width: `${(t.views / tTotal) * 100}%` } })),
          h("span", { class: "num" }, pct((t.views / tTotal) * 100, 0))))) : h("div", { class: "dim" }, d.trafficError || "No traffic data yet."))));
    if (pts.length) {
      lineChart(retChart, pts.map((p) => ({ x: p.x, y: p.y, label: mmss(p.x * dur), extra: secAt(p.x * dur)?.id || "" })), {
        height: 220, xLinear: true, fmtY: (y) => `${Math.round(y)}%`, fmtX: (x) => mmss(x * dur),
        fmtTip: (pt) => `${pt.y.toFixed(1)}% watching`,
        marks: sections.map((s) => ({ x: s.start / dur, label: s.id.replace(/^s\d+-/, "") })),
      });
    }
  }
}

// ---------- a small single-series line chart with hover ----------
// pts: [{x, y, label, extra}]. x is a date string (even spacing) or, with xLinear, a 0..1 ratio.
function lineChart(root, pts, opt = {}) {
  const draw = () => {
    const W = Math.max(280, root.clientWidth || 600), H = opt.height || 200;
    const m = { l: 44, r: 12, t: opt.marks?.length ? 36 : 10, b: 24 };
    const iw = W - m.l - m.r, ih = H - m.t - m.b;
    if (!pts.length) { put(root, h("div", { class: "dim" }, "No data for this period.")); return; }
    const xs = opt.xLinear ? (p) => m.l + p.x * iw : (p, i) => m.l + (pts.length === 1 ? iw / 2 : (i / (pts.length - 1)) * iw);
    const maxY = Math.max(1, ...pts.map((p) => p.y));
    const nice = (v) => { const e = 10 ** Math.floor(Math.log10(v)); const f = v / e; return ([1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].find((s) => f <= s) || 10) * e; };
    const top = nice(maxY);
    const ys = (y) => m.t + ih - (y / top) * ih;
    const NS = "http://www.w3.org/2000/svg";
    const el = (tag, attrs, text) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); if (text != null) e.textContent = text; return e; };
    const svg = el("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, class: "lc" });
    for (let i = 0; i <= 4; i++) {
      const v = (top / 4) * i, y = ys(v);
      svg.append(el("line", { x1: m.l, x2: W - m.r, y1: y, y2: y, class: i ? "grid" : "axis" }));
      svg.append(el("text", { x: m.l - 8, y: y + 4, class: "tick", "text-anchor": "end" }, (opt.fmtY || String)(v)));
    }
    // x ticks: first, middle, last
    const tickIdx = [...new Set([0, Math.floor((pts.length - 1) / 2), pts.length - 1])];
    for (const i of tickIdx) {
      const x = xs(pts[i], i);
      svg.append(el("text", { x, y: H - 6, class: "tick", "text-anchor": i === 0 ? "start" : i === pts.length - 1 ? "end" : "middle" },
        opt.fmtX ? opt.fmtX(pts[i].x) : pts[i].label));
    }
    // Section labels on two staggered rows so neighbours don't collide
    const rowEnd = [-Infinity, -Infinity];
    for (const mk of opt.marks || []) {
      const x = m.l + mk.x * iw;
      const text = mk.label.length > 16 ? `${mk.label.slice(0, 15)}…` : mk.label;
      const w = text.length * 6.2 + 10;
      const row = x >= rowEnd[0] ? 0 : x >= rowEnd[1] ? 1 : (rowEnd[0] <= rowEnd[1] ? 0 : 1);
      rowEnd[row] = x + w;
      svg.append(el("line", { x1: x, x2: x, y1: m.t - (row ? 8 : 20), y2: m.t + ih, class: "mark" }));
      svg.append(el("text", { x: x + 3, y: m.t - (row ? 10 : 24) + 6, class: "mlabel" }, text));
    }
    const path = pts.map((p, i) => `${i ? "L" : "M"}${xs(p, i).toFixed(1)},${ys(p.y).toFixed(1)}`).join("");
    svg.append(el("path", { d: `${path}L${xs(pts[pts.length - 1], pts.length - 1).toFixed(1)},${m.t + ih}L${xs(pts[0], 0).toFixed(1)},${m.t + ih}Z`, class: "area" }));
    svg.append(el("path", { d: path, class: "line" }));
    const cross = el("line", { y1: m.t, y2: m.t + ih, class: "cross", visibility: "hidden" });
    const dot = el("circle", { r: 4, class: "dot", visibility: "hidden" });
    svg.append(cross, dot);
    const tip = h("div", { class: "lc-tip", hidden: true });
    const hit = el("rect", { x: m.l, y: m.t, width: iw, height: ih, fill: "transparent" });
    svg.append(hit);
    hit.addEventListener("mousemove", (e) => {
      const r = svg.getBoundingClientRect();
      const mx = e.clientX - r.left;
      let best = 0, bd = Infinity;
      pts.forEach((p, i) => { const d = Math.abs(xs(p, i) - mx); if (d < bd) { bd = d; best = i; } });
      const p = pts[best], x = xs(p, best), y = ys(p.y);
      cross.setAttribute("x1", x); cross.setAttribute("x2", x); cross.setAttribute("visibility", "visible");
      dot.setAttribute("cx", x); dot.setAttribute("cy", y); dot.setAttribute("visibility", "visible");
      tip.hidden = false;
      put(tip, h("b", {}, (opt.fmtTip || ((q) => q.y))(p)), h("span", {}, p.label), p.extra ? h("small", {}, p.extra) : null);
      const tw = tip.offsetWidth;
      tip.style.left = `${Math.min(W - tw - 4, Math.max(4, x - tw / 2))}px`;
      tip.style.top = `${Math.max(0, y - tip.offsetHeight - 12)}px`;
    });
    hit.addEventListener("mouseleave", () => { cross.setAttribute("visibility", "hidden"); dot.setAttribute("visibility", "hidden"); tip.hidden = true; });
    put(root, svg, tip);
  };
  draw();
  if (root._ro) root._ro.disconnect();
  let last = root.clientWidth;
  root._ro = new ResizeObserver(() => { if (Math.abs(root.clientWidth - last) > 4) { last = root.clientWidth; draw(); } });
  root._ro.observe(root);
}
