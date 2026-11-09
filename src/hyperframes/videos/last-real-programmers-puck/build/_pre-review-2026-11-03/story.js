/* Shared story renderer (src/hyperframes/kits/story), inlined into every section as @STORY_JS by build/assemble.py.
   const ST = STORY(root, tl, D, WORDS, VO); ST.run(SHOTS)
   SHOTS come from the section's <!--@SHOTS [...] --> block, cue phrases already resolved to local seconds by assemble.py:
     {t, end, type, ...opts}, and every nested {at} is a number.
   Base types: cap, ev, tw, pc, mm, stat, date, chap, bars, code, duo (story look C, recovered from the php2shell backup).
   Story mode (stage class "sm", .claude/skills/story-mode/edit.md §6):
     blank (nothing; extras only)  evs {items:[ev opts + at]}  ident {date}  qc {clip, name, role, q, punch, punchOrigin} (video from assemble.py, audio on)
     ych {items:[{y, v, p}], max, partAt, pvals, dim, suffix, step}  lgs {items:[{img, n, lab, at}]}  jd {title, lines:[{x, strikeAt, nx, nxAt}]}  end {t, p}
   Extras on any shot: tags [{text, small, cls, x, y, rot, at, out}] (cls lab|stamp|px|ntag|box|bub + modifiers; none = yellow tag),
     co [{img, x, y, w, from, at, out, rot, flip}] (cutout from an edge), pt {e, steps:[{x, y, at}]}, arw [{x, y, w, rot, cls, at}],
     stk, xx, ring, push [s0, s1], src, bv (muted b-roll), gv {src, at, dur, full, x, y, w, rot, cap, lab, labCls, labX, labY, logos:[{img,x,y,w}]} (silent meme clip + its labels);
     ev {point: [{p, at}]} = a 👉 that slides to each phrase; pt {e, size, steps, pop, stay} slides in from the right and out at the shot end.
   Added 2026-10-28 (ai-bubble-pop): dia {nodes:[{id, label, sub, x, y, w, h, c, e, at}], edges:[{a, b, label, at, c, dash, off}], dim:[{ids, at, undo}],
     coins:[{edge, at, n}], loop {at}, snap:[{edge, at}]} = a money-flow diagram built on cue (c = grn|pur|cyn|org|red|gry; edge id = "a>b");
     extras lg [{img, x, y, w, rot, at, out}] = logos stamped onto any shot (footage included); glitch: true|{dur} = RGB-tear cut into the shot.
   Added 2026-11-01 (last-real-programmers): bh [{rig, x, y, w, from, at, out, flip, head, boing, sway, bob:[{at, a}], nod:[{at, a}], tilt:[{at, until, d}]}]
     = a bobblehead from an explainatory-motion rig (assets/img/rigs/<rig>, rig.json inlined by assemble.py as R/dir), head on a spring. */
window.STORY = window.STORY || function (root, tl, D, WORDS, VO) {
  const ir = { immediateRender: false };
  const mk = (cls, html, style) => { const d = document.createElement("div"); d.className = cls; if (html != null) d.innerHTML = html; if (style) Object.assign(d.style, style); return d; };
  const px = (o) => { const s = {}; for (const k of ["left", "top", "right", "bottom", "width", "height"]) if (o[k] != null) s[k] = typeof o[k] === "number" ? o[k] + "px" : o[k]; return s; };
  const norm = (w) => String(w).toLowerCase().replace(/[’']/g, "'").replace(/[^a-z0-9.%']/g, "").replace(/\.$/, "");
  const words = WORDS.map((w) => ({ t: w.start + VO, e: w.end + VO, x: w.text }));
  const stage = root.querySelector(".st");
  const FIX = { ai: "AI", "a.i.": "AI", "a.i": "AI", api: "API", "a.p.i.": "API", github: "GitHub", andre: "Andrej", karpathy: "Karpathy", stack: "Stack", overflow: "Overflow", python: "Python" };

  function show(el, a, b, whip) {
    if (a <= 0.001) gsap.set(el, { opacity: 1 });
    else {
      tl.set(el, { opacity: 1 }, a);
      if (whip) tl.fromTo(el, { x: 140, filter: "blur(10px)" }, Object.assign({ x: 0, filter: "blur(0px)", duration: 0.18, ease: "power3.out" }, ir), a);
    }
    if (b < D) tl.set(el, { opacity: 0 }, b);
  }
  const pop = (el, t, rot) => tl.fromTo(el, { opacity: 0, scale: 0.4, rotate: (rot || 0) * 2 }, Object.assign({ opacity: 1, scale: 1, rotate: rot || 0, duration: 0.3, ease: "back.out(2.2)" }, ir), t);
  const rise = (el, t, dy) => tl.fromTo(el, { opacity: 0, y: dy == null ? 40 : dy }, Object.assign({ opacity: 1, y: 0, duration: 0.34, ease: "power3.out" }, ir), t);
  const slam = (el, t) => {
    tl.fromTo(el, { scale: 1.7, opacity: 0 }, Object.assign({ scale: 1, opacity: 1, duration: 0.3, ease: "expo.out" }, ir), t - 0.15);
    tl.to(el, { keyframes: [{ x: -14, y: 8 }, { x: 11, y: -6 }, { x: -4, y: 2 }, { x: 0, y: 0 }], duration: 0.13, ease: "none" }, t + 0.12);
  };
  const ev = (el, t) => tl.fromTo(el, { opacity: 0, y: 90, filter: "blur(26px)" }, Object.assign({ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.27, ease: "power3.out" }, ir), t);

  // ---- captions: group the shot's words into short lines, each line replaces the last, words pop in on their own time
  function cap(cam, s) {
    const ws = words.filter((w) => w.t >= s.t - 0.01 && w.t < s.end - 0.05);
    const max = s.max || 6, lines = [];
    // phrases break on punctuation or a pause; a long phrase is cut into even chunks (no one-word orphans)
    const phrases = [];
    let cur = [];
    ws.forEach((w, i) => {
      const prev = ws[i - 1];
      if (cur.length && (/[.?!,:;]$/.test(prev.x) || w.t - prev.e > 0.38)) { phrases.push(cur); cur = []; }
      cur.push(w);
    });
    if (cur.length) phrases.push(cur);
    phrases.forEach((ph) => {
      const k = Math.ceil(ph.length / max), n = Math.ceil(ph.length / k);
      for (let i = 0; i < ph.length; i += n) lines.push(ph.slice(i, i + n));
    });
    cur = [];
    const emph = s.emph || {}, emo = s.emo || {}, emoAt = {}, F = Object.assign({}, FIX, s.fix || {});
    ws.forEach((w, i) => { if (emo[norm(w.x)]) emoAt[norm(w.x)] = i; });
    if (s.img) cam.appendChild(Object.assign(document.createElement("img"), { className: "capimg", src: s.img }));
    lines.forEach((ln, li) => {
      const a = li ? ln[0].t - 0.04 : s.t, b = li + 1 < lines.length ? lines[li + 1][0].t - 0.04 : s.end;
      const el = mk("cap" + (s.lo ? " lo" : ""), ln.map((w) => {
        const n = norm(w.x);
        let txt = F[n] ? w.x.replace(/[A-Za-z.']+/, F[n]) : w.x;
        if (w === ln[0]) txt = txt.charAt(0).toUpperCase() + txt.slice(1);
        return `<span class="w ${emph[n] || ""}">${txt}${emo[n] && emoAt[n] === ws.indexOf(w) ? `<span class="e">${emo[n]}</span>` : ""}</span>`;
      }).join(" "));
      cam.appendChild(el);
      gsap.set(el, { opacity: 0 });
      tl.set(el, { opacity: 1 }, Math.max(0, a));
      tl.fromTo(el, { scale: 1.05 }, Object.assign({ scale: 1, duration: 0.18, ease: "power2.out" }, ir), Math.max(0, a));
      if (b < D) tl.set(el, { opacity: 0 }, b);
      [...el.querySelectorAll(".w")].forEach((sp, k) => tl.fromTo(sp, { opacity: 0, y: 14, scale: 0.92 },
        Object.assign({ opacity: 1, y: 0, scale: 1, duration: 0.12, ease: "power2.out" }, ir), Math.max(a, ln[k].t - 0.03)));
    });
  }

  const MM_TOP = 60, MM_H = 760;  // meme card area: above the lower caption, fully on screen
  const mmBox = (ar, w) => { let W = Math.min(w || 1500, MM_H * ar), H = W / ar; return [Math.round(W), Math.round(H)]; };
  const T = {
    cap,
    blank() {},
    dia(cam, s) {  // money-flow diagram: boxes pop, labelled arrows draw, older parts dim, coins travel, a loop ring closes it
      const ns = "http://www.w3.org/2000/svg", N = {}, E = {};
      const svg = document.createElementNS(ns, "svg"); svg.setAttribute("class", "dia"); svg.setAttribute("viewBox", "0 0 1920 1080");
      svg.innerHTML = '<defs>' + ["grn", "pur", "cyn", "org", "red", "gry", "ink"].map((c) => `<marker id="dh-${c}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="dm ${c}"/></marker>`).join("") + "</defs>";
      cam.appendChild(svg);
      s.nodes.forEach((n) => {
        const w = n.w || 300, h = n.h || 130, el = mk("dn " + (n.c || "grn") + (n.e ? " em" : ""), n.e ? n.e : `${n.label}${n.sub ? `<small>${n.sub}</small>` : ""}`, px({ left: n.x - w / 2, top: n.y - h / 2, width: w, height: h }));
        cam.appendChild(el); N[n.id] = Object.assign({ el, w, h }, n); pop(el, n.at != null ? n.at : s.t + 0.05, 0);
      });
      const clip = (A, B) => {  // where the A->B centre line leaves A's box
        const dx = B.x - A.x, dy = B.y - A.y, k = Math.min(Math.abs((A.w / 2 + 14) / (dx || 1e-6)), Math.abs((A.h / 2 + 14) / (dy || 1e-6)));
        return [A.x + dx * k, A.y + dy * k];
      };
      (s.edges || []).forEach((g) => {
        const A = N[g.a], B = N[g.b], c = g.c || "ink", id = g.a + ">" + g.b;
        let [x1, y1] = clip(A, B), [x2, y2] = clip(B, A);
        const L = Math.hypot(x2 - x1, y2 - y1), ox = g.off ? (-(y2 - y1) / L) * g.off : 0, oy = g.off ? ((x2 - x1) / L) * g.off : 0;
        x1 += ox; y1 += oy; x2 += ox; y2 += oy;
        const path = document.createElementNS(ns, "path");
        path.setAttribute("d", `M${x1} ${y1}L${x2} ${y2}`); path.setAttribute("class", "de " + c + (g.dash ? " dash" : ""));
        path.setAttribute("pathLength", "1"); if (!g.dash) { path.style.strokeDasharray = "1"; path.style.strokeDashoffset = "1"; } else gsap.set(path, { opacity: 0 });
        svg.appendChild(path);
        const at = g.at != null ? g.at : s.t + 0.2;
        if (g.dash) tl.to(path, { opacity: 1, duration: 0.3 }, at); else tl.to(path, { strokeDashoffset: 0, duration: 0.4, ease: "power2.out" }, at);
        tl.set(path, { attr: { "marker-end": "url(#dh-" + c + ")" } }, at + (g.dash ? 0.05 : 0.38));  // the arrowhead lands when the line arrives
        let lab = null;
        if (g.label) {
          const ang = Math.atan2(y2 - y1, x2 - x1) * 180 / Math.PI, flip = ang > 90 || ang < -90, nx = -(y2 - y1) / L, ny = (x2 - x1) / L, side = g.side || -1;
          lab = mk("dl " + c, g.label, { left: (x1 + x2) / 2 + nx * 30 * side + "px", top: (y1 + y2) / 2 + ny * 30 * side + "px", transform: `translate(-50%,-50%) rotate(${flip ? ang + 180 : ang}deg)` });
          cam.appendChild(lab); tl.fromTo(lab, { opacity: 0 }, Object.assign({ opacity: 1, duration: 0.25 }, ir), at + 0.2);
        }
        E[id] = { path, lab, p: [x1, y1, x2, y2] };
      });
      (s.dim || []).forEach((d) => d.ids.forEach((id) => {
        const els = N[id] ? [N[id].el] : E[id] ? [E[id].path, E[id].lab].filter(Boolean) : [];
        els.forEach((el) => { tl.to(el, { opacity: 0.22, duration: 0.25 }, d.at); if (d.undo != null) tl.to(el, { opacity: 1, duration: 0.25 }, d.undo); });
      }));
      (s.coins || []).forEach((c) => {  // "$" chips sliding along an edge, staggered
        const [x1, y1, x2, y2] = E[c.edge].p;
        for (let i = 0; i < (c.n || 3); i++) {
          const el = mk("dc", "$", px({ left: x1 - 26, top: y1 - 26 })); cam.appendChild(el);
          tl.fromTo(el, { x: 0, y: 0, opacity: 1 }, Object.assign({ x: x2 - x1, y: y2 - y1, duration: 0.9, ease: "power1.inOut" }, ir), c.at + i * 0.22);
          tl.set(el, { opacity: 0 }, c.at + i * 0.22 + 0.9);
        }
      });
      (s.snap || []).forEach((g) => {  // the edge breaks: turns red and drops
        const e = E[g.edge]; tl.set(e.path, { attr: { class: "de red" } }, g.at);
        tl.to([e.path, e.lab].filter(Boolean), { y: 60, rotate: 6, opacity: 0.35, duration: 0.4, ease: "power2.in" }, g.at + 0.15);
      });
      if (s.loop) {  // a dashed ring around everything, drawn clockwise
        const r = s.loop.r || 470, cx = s.loop.x || 960, cy = s.loop.y || 540, c = document.createElementNS(ns, "path");
        c.setAttribute("d", `M${cx} ${cy - r}A${r} ${r * 0.82} 0 1 1 ${cx - 1} ${cy - r}`); c.setAttribute("class", "dloop"); c.setAttribute("pathLength", "1");
        c.style.strokeDasharray = "1"; c.style.strokeDashoffset = "1"; svg.appendChild(c);
        tl.to(c, { strokeDashoffset: 0, duration: 1.1, ease: "power2.inOut" }, s.loop.at);
      }
    },
    evs(cam, s) { s.items.forEach((x) => T.ev(cam, Object.assign({}, x, { t: x.at != null ? x.at : s.t }))); },  // several crops stacked/tilted, each in on its own cue
    ident(cam, s) {  // calm title card: soft fade in, title types in, red underline draws, date fades up
      const title = s.title || "The Tech Report", el = mk("idt", `<div class="t">${[...title].map((c) => `<span>${c}</span>`).join("")}</div><div class="u"></div><div class="d">${s.date || ""}</div>`);
      cam.appendChild(el);
      tl.fromTo(el, { opacity: 0 }, Object.assign({ opacity: 1, duration: 0.45, ease: "power1.out" }, ir), s.t);
      el.querySelectorAll(".t span").forEach((c, i) => tl.set(c, { opacity: 1 }, s.t + 0.35 + i * 0.065));
      const u0 = s.t + 0.35 + title.length * 0.065 + 0.05;
      tl.to(el.querySelector(".u"), { scaleX: 1, duration: 0.6, ease: "power2.inOut" }, u0);
      tl.fromTo(el.querySelector(".d"), { opacity: 0, y: 14 }, Object.assign({ opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, ir), u0 + 0.45);
      if (s.end < D) tl.to(el, { opacity: 0, duration: 0.35, ease: "power1.in" }, s.end - 0.35);
    },
    qc(cam, s) {  // the clip itself is a <video class="qc"> from assemble.py; here: their verbatim line, name tag, source pill (run adds src)
      if (s.q) { cam.appendChild(mk("qscrim")); const q = mk("qq", `“${s.q}”`); cam.appendChild(q); rise(q, s.t + 0.25, 20); }
      if (!s.name) return;  // a montage clip carries no name tag
      const n = mk("ntag", `${s.name}${s.role ? `<small>${s.role}</small>` : ""}`, { left: "70px", bottom: "110px" });
      cam.appendChild(n); tl.fromTo(n, { opacity: 0, x: -60 }, Object.assign({ opacity: 1, x: 0, duration: 0.3, ease: "power3.out" }, ir), s.t + 0.15);
    },
    ych(cam, s) {  // our own data: one bar per year, total rises; the red part (p) grows in at partAt; dimAt greys every bar but the last
      const max = s.max || Math.max(...s.items.map((b) => b.v)), H = 560;
      const el = mk("ych", s.items.map((b) => `<div class="yb"><div class="tot" style="height:${(b.v / max) * H}px"><div class="prt" style="height:${((b.p || 0) / b.v) * 100}%"></div>
        <div class="v" style="bottom:calc(100% + 10px)">${b.v}${s.suffix || ""}</div>${b.p != null ? `<div class="v pv" style="bottom:4px">${b.p}</div>` : ""}</div><div class="yl">${b.y}</div></div>`).join(""));
      if (s.dim) el.classList.add("dt");  // grey totals: the red part is the story
      cam.appendChild(el);
      [...el.children].forEach((bar, i) => {
        const at = (s.at != null ? s.at : s.t + 0.1) + i * (s.step || 0.09), tot = bar.querySelector(".tot");
        tl.to(tot, { scaleY: 1, duration: 0.45, ease: "power3.out" }, at);
        tl.fromTo(tot.querySelector(".v"), { opacity: 0 }, Object.assign({ opacity: 1, duration: 0.2 }, ir), at + 0.3);
        if (s.partAt != null) {
          tl.to(tot.querySelector(".prt"), { scaleY: 1, duration: 0.45, ease: "power3.out" }, s.partAt + i * 0.06);
          const pv = tot.querySelector(".pv"); if (pv && s.pvals) tl.fromTo(pv, { opacity: 0 }, Object.assign({ opacity: 1, duration: 0.2 }, ir), s.partAt + 0.3 + i * 0.06);
        }
      });
    },
    lgs(cam, s) {  // logo tiles that pop as they are read, each with a red count chip
      const el = mk("lgs", s.items.map((g) => `<div class="li"><img src="${g.img}">${g.n != null ? `<b class="${g.n === 0 ? "z" : ""}">${g.n}</b>` : ""}${g.lab ? `<em>${g.lab}</em>` : ""}</div>`).join(""));
      if (s.y != null) el.style.top = s.y + "px";
      cam.appendChild(el);
      s.items.forEach((g, i) => pop(el.children[i], g.at != null ? g.at : s.t + 0.1 + i * 0.12, 0));
    },
    jd(cam, s) {  // a job-description card: old lines struck out, new lines written in
      const el = mk("jd", `<h4>${s.title}</h4>` + s.lines.map((l) => `<p>${l.x}<i></i></p>${l.nx ? `<p class="n">${l.nx}</p>` : ""}`).join(""));
      cam.appendChild(el); ev(el, s.t + 0.02);
      s.lines.forEach((l) => {
        const p = [...el.querySelectorAll("p:not(.n)")].find((q) => q.textContent === l.x);
        if (l.strikeAt != null) tl.to(p.querySelector("i"), { scaleX: 1, duration: 0.3, ease: "power2.out" }, l.strikeAt);
        if (l.nx) rise(p.nextElementSibling, l.nxAt != null ? l.nxAt : (l.strikeAt || s.t) + 0.3, 16);
      });
    },
    end(cam, s) {
      const el = mk("endc", `<div class="t">${s.title || "The Tech Report"}</div><div class="u"></div><div class="p">${s.p || "👇 Sources below"}</div>`);
      cam.appendChild(el);
      tl.fromTo(el, { opacity: 0 }, Object.assign({ opacity: 1, duration: 0.5 }, ir), s.t);
    },
    ev(cam, s) {  // real capture + its phrase boxes (capture.cjs HL= -> <img>.json), framed from phrase `from` to `to`
      const meta = window.EVMETA[s.img], el = mk("ev" + (s.dark ? " dk" : ""), `<img src="assets/img/${s.img}.png">`), img = el.firstChild;
      const sc = s.w / meta.w, pad = s.pad == null ? 14 : s.pad;
      const box = (p) => { if (!meta.hl[p]) throw new Error(s.img + ": no phrase box " + p); return meta.hl[p]; };
      const y0 = s.from ? Math.max(0, Math.min(...box(s.from).map((r) => r[1])) - pad) : 0;
      const y1 = s.to ? Math.min(meta.h, Math.max(...box(s.to).map((r) => r[1] + r[3])) + pad) : meta.h;
      const h = (y1 - y0) * sc;
      Object.assign(el.style, { width: s.w + "px", height: h + "px", left: (s.x != null ? s.x : (1920 - s.w) / 2) + "px", top: (s.y != null ? s.y : Math.max(70, (1080 - h) / 2 - 20)) + "px", transform: `rotate(${s.rot || 0}deg)` });
      Object.assign(img.style, { position: "absolute", left: "0px", top: -y0 * sc + "px", width: s.w + "px" });
      if (s.focus) {  // put this phrase's centre at (fx, fy) of the frame
        const r = box(s.focus), cx = (Math.min(...r.map((q) => q[0])) + Math.max(...r.map((q) => q[0] + q[2]))) / 2 * sc, cy = ((Math.min(...r.map((q) => q[1])) + Math.max(...r.map((q) => q[1] + q[3]))) / 2 - y0) * sc;
        const cl = (v, size, full) => (size > full ? Math.max(full - 60 - size, Math.min(60, v)) : v);  // a crop wider/taller than the frame never shows its edge
        if (s.w > 1840) el.style.left = cl((s.fx || 960) - cx, s.w, 1920) + "px";  // a column that fits stays centred; only wide crops slide
        el.style.top = cl((s.fy || 520) - cy, h, 1080) + "px";
      }
      cam.appendChild(el);
      ev(el, s.t + 0.02);
      if (s.point && s.point.length) {  // 👉 at the left of each phrase box, in order; slides in, steps, slides out
        const X0 = parseFloat(el.style.left), Y0 = parseFloat(el.style.top), P = s.point.map((q) => { const r = box(q.p)[0]; return { x: X0 + r[0] * sc - 150, y: Y0 + (r[1] - y0 + r[3] / 2) * sc - 62, at: q.at }; });
        const f = mk("pt", "👉", px({ left: P[0].x, top: P[0].y })); f.style.zIndex = 33; cam.appendChild(f);
        tl.fromTo(f, { opacity: 1, x: -700 }, Object.assign({ opacity: 1, x: 0, duration: 0.3, ease: "power3.out" }, ir), P[0].at);
        P.slice(1).forEach((q) => tl.to(f, { x: q.x - P[0].x, y: q.y - P[0].y, duration: 0.25, ease: "power2.inOut" }, q.at - 0.12));
        if (s.end < D) tl.to(f, { x: "-=800", duration: 0.22, ease: "power2.in" }, s.end - 0.24);
      }
      (s.hl || []).forEach((h) => box(h.p).forEach((r, i) => {
        const d = mk("hl" + (s.dark ? " scr" : ""), null, { left: r[0] * sc - 5 + "px", top: (r[1] - y0) * sc - 1 + "px", width: r[2] * sc + 10 + "px", height: r[3] * sc + 2 + "px" });
        el.appendChild(d);
        tl.to(d, { scaleX: 1, duration: 0.35, ease: "power2.out" }, h.at + i * 0.25);
      }));
      return el;
    },
    tw(cam, s) {
      const el = mk("tw", `<div class="who"><div class="av">${s.av ? `<img src="${s.av}">` : (s.name || "?")[0]}</div><div><div class="nm">${s.name}</div><div class="hd">${s.handle || ""}</div></div></div>
        <div class="tx">${s.text}</div><div class="dt">${s.date || ""}</div>`, { left: (s.x != null ? s.x : 340) + "px", top: (s.y != null ? s.y : 200) + "px", transform: `rotate(${s.rot || -1.5}deg)` });
      cam.appendChild(el);
      ev(el, s.t + 0.02);
      (s.u || []).forEach((u, i) => { const sp = el.querySelectorAll(".u")[i]; if (sp) tl.to(sp, { backgroundSize: "100% 100%", duration: 0.4, ease: "power2.out" }, u.at); });
      return el;
    },
    pc(cam, s) {
      const el = mk("pc", `<img src="${s.img}">${s.cap ? `<div class="pcap">${s.cap}</div>` : ""}`, Object.assign({ transform: `rotate(${s.rot || 0}deg)` },
        px({ left: s.x != null ? s.x : (1920 - (s.w || 1100)) / 2, top: s.y != null ? s.y : (1080 - (s.h || 700)) / 2, width: s.w || 1100, height: s.h || 700 })));
      cam.appendChild(el);
      tl.fromTo(el, { opacity: 0, scale: 1.12, rotate: (s.rot || 0) * 2.5 }, Object.assign({ opacity: 1, scale: 1, rotate: s.rot || 0, duration: 0.24, ease: "power3.out" }, ir), s.t);
      return el;
    },
    mm(cam, s) {  // meme beat: one big centred card for the whole sentence (still = s.img, clip = s.gv via assemble.py), the spoken line as a lower caption
      if (s.img) {
        const [W, H] = mmBox(s.ar || 1.4, s.w);
        const el = mk("pc mm", `<img src="${s.img}">`, Object.assign({ transform: `rotate(${s.rot == null ? -1.5 : s.rot}deg)` }, px({ left: (1920 - W) / 2, top: MM_TOP + (MM_H - H) / 2, width: W, height: H })));
        cam.appendChild(el);
        pop(el, s.t + 0.02, s.rot == null ? -1.5 : s.rot);
      }
      if (s.cap !== false) cap(cam, Object.assign({}, s, { lo: true, img: null, max: s.max || 7 }));
    },
    stat(cam, s) {
      const n = mk("stat " + (s.cls || ""), s.v, { top: (s.y || 260) + "px" }), l = mk("slab", s.lab || "", { top: (s.y || 260) + 330 + "px" });
      cam.append(n, l);
      slam(n, s.at != null ? s.at : s.t + 0.1); rise(l, (s.labAt != null ? s.labAt : s.t + 0.35));
    },
    word(cam, s) { T.date(cam, s); },
    date(cam, s) {
      const el = mk("date", `<b>${s.b}</b>${s.s ? `<small>${s.s}</small>` : ""}`);
      cam.appendChild(el);
      [...el.children].forEach((c, i) => rise(c, s.t + 0.04 + i * 0.12, 30));
    },
    chap(cam, s) {
      const el = mk("chap", `<div class="k">${s.k}</div><div class="t">${s.title}</div>`);
      cam.appendChild(el);
      tl.fromTo(el.children[0], { opacity: 0, y: 20 }, Object.assign({ opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, ir), s.t + 0.05);
      tl.fromTo(el.children[1], { opacity: 0, y: 40, scale: 1.04 }, Object.assign({ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "power3.out" }, ir), s.t + 0.15);
    },
    bars(cam, s) {
      const el = mk("bars", s.items.map((b) => `<div class="bar"><i style="height:${b.h}px;background:${b.c || "var(--sub)"}"></i><b style="bottom:${b.h + 20}px">${b.v}</b><em>${b.lab}</em></div>`).join(""));
      cam.appendChild(el);
      s.items.forEach((b, i) => {
        const bar = el.children[i], at = b.at != null ? b.at : s.t + 0.15 + i * 0.3;
        tl.to(bar.querySelector("i"), { scaleY: 1, duration: 0.5, ease: "power3.out" }, at);
        rise(bar.querySelector("b"), at + 0.3, 20);
      });
    },
    code(cam, s) {
      const el = mk("code", s.html, px({ left: s.x != null ? s.x : 260, top: s.y != null ? s.y : 330 }));
      cam.appendChild(el);
      ev(el, s.t + 0.02);
    },
    duo(cam, s) {
      [s.l, s.r].forEach((d, i) => {
        const el = mk("duo", `<div class="pc"><img src="${d.img}"></div><h3>${d.h}</h3>`, { left: (i ? 1040 : 120) + "px", transform: `rotate(${i ? 2 : -2}deg)` });
        cam.appendChild(el);
        gsap.set(el, { opacity: 0 });
        tl.fromTo(el, { opacity: 0, y: 60 }, Object.assign({ opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }, ir), d.at);
        rise(el.querySelector("h3"), d.at + 0.2, 20);
      });
    },
  };

  // kit extensions (e.g. kits/cutaway): window.STORY_EXT(api) returns extra shot types, merged into T. No-op when absent.
  if (window.STORY_EXT) Object.assign(T, window.STORY_EXT({ tl, D, root, stage, words, mk, px, pop, rise, ir }));
  const EXX = T.__extra; delete T.__extra;  // a kit's extra-on-any-shot hook (e.g. cutaway memes)

  function extras(cam, s) {
    if (EXX) EXX(cam, s);
    const LAB = ["lab", "stamp", "px", "ntag", "box", "bub"];
    (s.tags || []).forEach((g) => {
      const cls = g.cls || "", el = mk(LAB.includes(cls.split(" ")[0]) ? cls : "tag " + cls, g.text + (g.small ? `<small>${g.small}</small>` : ""), px({ left: g.x, top: g.y }));
      cam.appendChild(el);
      if (cls.startsWith("stamp")) { tl.fromTo(el, { opacity: 0, scale: 2.2, rotate: g.rot || -8 }, Object.assign({ opacity: 1, scale: 1, rotate: g.rot || -8, duration: 0.22, ease: "power4.in" }, ir), g.at); }
      else pop(el, g.at, g.rot || 0);
      if (g.out != null) tl.set(el, { opacity: 0 }, g.out);
    });
    (s.co || []).forEach((g) => {  // frameless cutout entering from a frame edge (r, l or b), cropped by the frame
      const el = mk("co", `<img src="${g.img}">`, px({ left: g.x, top: g.y, width: g.w || 600 }));
      cam.appendChild(el);
      gsap.set(el, { scaleX: g.flip ? -1 : 1, rotate: g.rot || 0 });
      const f = g.from || "r", d = { x: f === "r" ? 520 : f === "l" ? -520 : 0, y: f === "b" ? 520 : 0 };
      tl.fromTo(el, Object.assign({ opacity: 1 }, d), Object.assign({ opacity: 1, x: 0, y: 0, duration: 0.32, ease: "power3.out" }, ir), g.at);
      if (g.out != null) tl.to(el, Object.assign({ duration: 0.22, ease: "power2.in" }, { x: d.x, y: d.y }), g.out - 0.22);
    });
    (s.bh || []).forEach((g) => {  // bobblehead (explainatory-motion rig.py output) sliding in from an edge, head on a spring
      const R = g.R, w = g.w || 560, k = w / R.body[0], H = R.body[1] * k, dir = g.dir;
      const [hx, hy, hw, hh, pX, pY] = [R.head_at[0], R.head_at[1], R.head[0], R.head[1], R.pivot_in_head[0], R.pivot_in_head[1]].map((v) => v * k);
      const o = `transform-origin:${pX}px ${pY}px`;
      const el = mk("bh", `<img class="body" src="${dir}/body.png"><div class="hroot" style="left:${hx}px;top:${hy}px;width:${hw}px;height:${hh}px;${o};transform:scale(${g.head || 1.3})">` +
        `<div class="hbob" style="${o}"><img src="${dir}/head.png"></div></div><img class="collar" src="${dir}/collar.png">`, px({ left: g.x, top: g.y, width: w, height: H }));
      cam.appendChild(el);
      const hb = el.querySelector(".hbob"), a0 = g.at == null ? s.t : g.at, b0 = g.out != null ? g.out : s.end;
      gsap.set(el, { scaleX: g.flip ? -1 : 1 });
      const f = g.from || "r", d = { x: f === "r" ? 700 : f === "l" ? -700 : 0, y: f === "b" ? 700 : 0 };
      tl.fromTo(el, Object.assign({ opacity: 1 }, d), Object.assign({ opacity: 1, x: 0, y: 0, duration: 0.34, ease: "power3.out" }, ir), a0);
      if (g.out != null) tl.to(el, { x: d.x, y: d.y, duration: 0.22, ease: "power2.in" }, g.out - 0.22);
      // [t0, amplitude deg, hz, damping]: entry boing + bobs (side to side), nods (up/down), tilts held between at and until
      const imp = [[a0 + 0.22, g.boing == null ? 7 : g.boing, 2.1, 0.16]].concat((g.bob || []).map((b) => [b.at, b.a || 6, 2.2, 0.17]));
      const nods = (g.nod || []).map((b) => [b.at, b.a || 6, 2.6, 0.18]), tilts = g.tilt || [];
      const spring = (t, L) => L.reduce((acc, [t0, A, hz, z]) => { const x = t - t0; return x > 0 ? acc + A * Math.exp(-z * 2 * Math.PI * hz * x) * Math.sin(2 * Math.PI * hz * x) : acc; }, 0);
      const sm = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
      const sway = g.sway == null ? 1.2 : g.sway, ph = (g.x || 0) * 0.01;
      const drive = (t) => {
        const r = spring(t, imp) + sway * Math.sin(2 * Math.PI * 0.45 * t + ph);
        let tt = 0;
        for (const q of tilts) tt += (q.d || 8) * sm(q.at - 0.1, q.at + 0.25, t) * (1 - sm((q.until || q.at + 1.5) - 0.15, (q.until || q.at + 1.5) + 0.15, t));
        const n = spring(t, nods);
        hb.style.transform = `rotate(${r + tt}deg) translateY(${Math.abs(n) * 0.9 - Math.abs(r) * 0.7}px) scaleY(${1 - Math.abs(n) * 0.004})`;
      };
      const ob = { p: 0 };
      drive(a0);
      tl.to(ob, { p: 1, duration: Math.max(0.01, b0 - a0), ease: "none", onUpdate() { drive(a0 + ob.p * (b0 - a0)); } }, a0);
    });
    if (s.pt) {  // a pointer emoji that walks from step to step
      const st = s.pt.steps, el = mk("pt", s.pt.e || "👉", Object.assign(px({ left: st[0].x, top: st[0].y }), s.pt.size ? { fontSize: s.pt.size + "px" } : {}));
      cam.appendChild(el);
      if (s.pt.pop) pop(el, st[0].at, 0);
      else tl.fromTo(el, { opacity: 1, x: 900 }, Object.assign({ opacity: 1, x: 0, duration: 0.32, ease: "power3.out" }, ir), st[0].at);
      st.slice(1).forEach((p) => tl.to(el, { x: p.x - st[0].x, y: p.y - st[0].y, duration: 0.22, ease: "power2.inOut" }, p.at - 0.1));
      if (s.end < D && !s.pt.stay) tl.to(el, { x: "+=1100", duration: 0.24, ease: "power2.in" }, s.end - 0.26);
    }
    (s.arw || []).forEach((g) => {  // marker arrow: red with a white outline (cls "c" = cream), pointing along +x before rotation
      const ns = "http://www.w3.org/2000/svg", w = g.w || 260, svg = document.createElementNS(ns, "svg");
      svg.setAttribute("class", "arw"); svg.setAttribute("viewBox", `0 -40 ${w} 80`);
      Object.assign(svg.style, px({ left: g.x, top: g.y - 40, width: w, height: 80 }), { transform: `rotate(${g.rot || 0}deg)` });
      const col = g.cls === "c" ? "#F7F1D7" : "#EC213F", d = `M 8 0 L ${w - 46} 0 M ${w - 70} -30 L ${w - 12} 0 L ${w - 70} 30`;
      svg.innerHTML = `<path d="${d}" fill="none" stroke="#fff" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" fill="none" stroke="${col}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>`;
      cam.appendChild(svg);
      tl.fromTo(svg, { opacity: 0, scale: 0.3 }, Object.assign({ opacity: 1, scale: 1, duration: 0.22, ease: "back.out(2)" }, ir), g.at);
    });
    (s.lg || []).forEach((g) => {  // a logo stamped onto the shot (footage included), slams in slightly tilted
      const el = mk("glogo", `<img src="${g.img}">`, Object.assign(px({ left: g.x, top: g.y, width: g.w || 220 }), { zIndex: 28 })); cam.appendChild(el);
      slam(el, g.at); gsap.set(el, { rotate: g.rot || 0 }); if (g.out != null) tl.set(el, { opacity: 0 }, g.out);
    });
    (s.stk || []).forEach((g) => { const el = mk("stk", g.e, px({ left: g.x, top: g.y })); cam.appendChild(el); pop(el, g.at, g.rot || 0); });
    (s.xx || []).forEach((g) => {
      const el = mk("xx", "✕", px({ left: g.x, top: g.y })); el.setAttribute("data-layout-allow-overlap", ""); cam.appendChild(el);
      tl.fromTo(el, { scale: 0 }, Object.assign({ scale: 1, duration: 0.22, ease: "back.out(3)" }, ir), g.at);
    });
    (s.ring || []).forEach((g) => {  // hand-drawn ellipse around a box
      const ns = "http://www.w3.org/2000/svg", svg = document.createElementNS(ns, "svg"), p = document.createElementNS(ns, "path");
      svg.setAttribute("class", "ink"); Object.assign(svg.style, px({ left: g.x - 30, top: g.y - 26, width: g.w + 60, height: g.h + 52 }));
      const W = g.w + 60, H = g.h + 52;
      p.setAttribute("d", `M ${W * 0.55} 6 C ${W * 0.95} 4, ${W - 4} ${H * 0.3}, ${W - 6} ${H * 0.55} C ${W - 10} ${H - 4}, ${W * 0.2} ${H - 2}, 8 ${H * 0.6} C 2 ${H * 0.3}, ${W * 0.25} 8, ${W * 0.62} 14`);
      p.setAttribute("pathLength", "1"); p.style.strokeDasharray = "1"; p.style.strokeDashoffset = "1";
      svg.appendChild(p); cam.appendChild(svg);
      tl.to(p, { strokeDashoffset: 0, duration: 0.45, ease: "power2.inOut" }, g.at);
    });
  }

  return {
    run(SHOTS) {
      SHOTS.forEach((s, i) => {
        const shot = mk("shot"), cam = mk("cam");
        shot.appendChild(cam);
        stage.insertBefore(shot, stage.querySelector(".mark"));
        T[s.type](cam, s);
        extras(cam, s);
        if (s.src) shot.appendChild(mk("src", s.src));
        if (s.bv) {  // the b-roll clip is a static <video> (framework-decoded); give it a slow push and a vignette on the caption shot
          const v = root.querySelector('video.bv[data-shot="' + i + '"]');
          if (v) tl.fromTo(v, { scale: 1.0 }, Object.assign({ scale: 1.08, duration: Math.max(0.1, s.end - s.t), ease: "none" }, ir), s.t);
          const g = mk("bvv"); cam.prepend(g); gsap.set(g, { opacity: 1 });
          shot.style.background = "transparent";
        }
        if (s.type === "qc") {  // the subject's own clip (audio on): full frame under this shot's overlays
          const v = root.querySelector('video.qc[data-shot="' + i + '"]');
          if (v && s.punch != null) {  // a hard punch-in on the key words: slow push, cut tighter, slow push
            tl.fromTo(v, { scale: 1.0 }, Object.assign({ scale: 1.03, duration: Math.max(0.1, s.punch - s.t), ease: "none" }, ir), s.t);
            tl.fromTo(v, { scale: 1.18, transformOrigin: s.punchOrigin || "50% 40%" }, Object.assign({ scale: 1.21, duration: Math.max(0.1, s.end - s.punch), ease: "none" }, ir), s.punch);
          } else if (v) tl.fromTo(v, { scale: 1.0 }, Object.assign({ scale: s.zoom || 1.04, duration: Math.max(0.1, s.end - s.t), ease: "none" }, ir), s.t);
        }
        const gvLabels = (v, g, a, b) => {  // labels must sit in the clip's layer (the clip is outside the shot's stacking context)
          const ar = +v.dataset.ar || 1.6, full = !!g.full, w = full ? 1920 : (g.w || 760), x = full ? 0 : (g.x != null ? g.x : (1920 - w) / 2), y = full ? 0 : (g.y != null ? g.y : 190), h = full ? 1080 : w / ar;
          const add = (el) => { el.style.zIndex = 31; stage.insertBefore(el, stage.querySelector(".mark")); gsap.set(el, { opacity: 0 }); tl.set(el, { opacity: 1 }, a + 0.05); tl.set(el, { opacity: 0 }, b); };
          if (g.cap) add(mk("gcap", g.cap, px({ left: x, top: full ? 40 : y - 96, width: full ? null : w })));
          if (g.lab) add(mk("lab " + (g.labCls || ""), g.lab, px({ left: g.labX != null ? g.labX : x + 30, top: g.labY != null ? g.labY : y + h - 150 })));
          (g.logos || []).forEach((l) => add(mk("glogo", `<img src="${l.img}">`, px({ left: l.x, top: l.y, width: l.w || 120 }))));
        };
        if (s.gv && s.gv.full) {  // story mode: silent meme clip full-bleed (≤ 3 s), over the shot
          const v = root.querySelector('video.gv[data-shot="' + i + '"]'), a = s.gv.at != null ? s.gv.at : s.t;
          if (v) { v.classList.add("full"); gsap.set(v, { left: 0, top: 0, width: "1920px", height: "1080px", opacity: 0 }); tl.set(v, { opacity: 1 }, a); tl.set(v, { opacity: 0 }, Math.min(s.end, a + (s.gv.dur || 3))); gvLabels(v, s.gv, a, Math.min(s.end, a + (s.gv.dur || 3))); }
        } else if (s.gv) {  // meme clip card: a static <video> from assemble.py, framed white and popped in above the shot
          const v = root.querySelector('video.gv[data-shot="' + i + '"]'), g = s.gv, a = g.at != null ? g.at : s.t;
          if (v && s.type === "mm") {  // centred and big, for the whole shot
            const [W, H] = mmBox(+v.dataset.ar || 1.6, s.w);
            gsap.set(v, { left: (1920 - W) / 2 + "px", top: MM_TOP + (MM_H - H) / 2 + "px", width: W + "px", height: H + "px", opacity: 0 });
            pop(v, a, g.rot == null ? -1.5 : g.rot);
            tl.set(v, { opacity: 0 }, s.end);
          } else if (v) {
            const w = g.w || 760;
            gsap.set(v, { left: (g.x != null ? g.x : (1920 - w) / 2) + "px", top: (g.y != null ? g.y : 190) + "px", width: w + "px", opacity: 0 });
            pop(v, a, g.rot == null ? -3 : g.rot);
            tl.set(v, { opacity: 0 }, Math.min(s.end, a + (g.dur || 3)));
            gvLabels(v, g, a, Math.min(s.end, a + (g.dur || 3)));
          }
        }
        show(shot, s.t, s.end, s.type !== "cap" && s.type !== "chap" && s.whip !== false && !s.glitch);
        if (s.glitch) {  // RGB-tear cut: torn colour bands + a jittered, colour-shifted frame for ~0.3 s (deterministic bands)
          const d = s.glitch.dur || 0.32, g = mk("glx", [0, 1, 2, 3, 4, 5, 6].map((k) => `<i style="top:${(k * 157 + 61) % 1000}px;height:${18 + (k * 37) % 70}px"></i>`).join(""));
          shot.appendChild(g); gsap.set(g, { opacity: 0 });
          const vids = [...root.querySelectorAll('video[data-shot="' + i + '"]')], tgt = [cam, ...vids];
          tl.set(g, { opacity: 1 }, s.t); tl.set(g, { opacity: 0 }, s.t + d);
          [...g.children].forEach((b, k) => tl.fromTo(b, { x: (k % 2 ? 1 : -1) * (120 + k * 40) }, Object.assign({ x: (k % 2 ? -1 : 1) * 60, duration: d, ease: "steps(4)" }, ir), s.t));
          tl.fromTo(tgt, { x: -38, filter: "hue-rotate(80deg) saturate(2.4) contrast(1.4)" }, Object.assign({ keyframes: [{ x: 26 }, { x: -12 }, { x: 0, filter: "none" }], duration: d, ease: "none" }, ir), s.t);
        }
        const [a, b] = s.push || (s.type === "cap" ? [1, 1.025] : [1, 1.06]);
        if (s.origin) gsap.set(cam, { transformOrigin: s.origin });
        tl.fromTo(cam, { scale: a }, Object.assign({ scale: b, duration: Math.max(0.1, s.end - s.t), ease: "none" }, ir), s.t);
      });
    },
  };
};

