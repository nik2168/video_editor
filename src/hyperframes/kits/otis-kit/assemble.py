"""otis kit assembler: shot lists -> index.html (one root composition) + build/events.json.

    python3 src/hyperframes/kits/otis-kit/assemble.py <project_dir>

Project layout (see .claude/skills/otis-kit-skill/edit.md):
    build/otis.json          config: voice (path or null), lead, tail, musicVolume, vars {css var: value}
    build/words.json         word times from kits/explainatory-motion/align.py (only when there is a voice)
    build/shotlists/*.json   one file per chapter, in filename order: {"title": ..., "shots": [...]}  (+ "dur" when there is no voice)

Times. A shot's "at" is a spoken phrase (matched in words.json, searched forward from the previous shot), "phrase|+0.6", or a number
(seconds after the chapter start). A shot runs until the next one starts: every change of shot is a hard cut.
Inside a shot, "at"/"until" is a phrase, "phrase|+0.2", or a number (seconds after the shot start).

otis.json "v": 2 (new.py writes it) = the reference's measured motion, refs/MOTION.md. Without it an old project builds as it always did.

Shot types (all take "at"):
  cap     {"lines": ["up to five words", {"text": "with _thin_ and {assets/img/icon.png}", "at": ...}], "bg": "void|grad|blue-dark|blur" (grad = soft fade-up words), "punch": true (big, 1-2 words), "pace": .22 (half a spring swing), "src"/"from" for bg blur,
           "every": 1.3 (no-voice spacing), "keep": true (keep the capitals)}   each line is its own hard-cut card; a longer line is split
  float   {"src": recording or still, "from": s, "crop": [x, y, w, h] source px (the window), "w": .64 (share of frame width before the settle), "bg": "blue|blue-dark|paper|void|grad",
           "in": "settle|cut", "start": rect | "full" | "screen" (where the camera already is at the first frame),
           "cam": [{"at", "rect": [x, y, w, h] | "full" | "screen", "anchor": [.5, .5] (where in the frame the rect lands), "z": max zoom, "tilt": [rx, ry], "d": s, "free": true (may leave the stage)}],
           "spot": [{"at", "rect", "until"}]  dims the WHOLE frame but one rect (adds a 10% push when there is no cam),
           "hl": [{"at", "rect"}], "hl_zoom": 1.8 (the camera travels with the box), "hl_until",
           "over": [{"keys": "cmd + shift + h", "at", "until", "cues": [...]} | {"cap": "text", "at", "until"}]  the whole frame blurs under it}
          "full": true   a full-desktop take or camera footage filling the frame ("push": 1.06 for camera footage, "caps" lines; desktop takes: "push": 1)
          "device": "mac"   the take on a laptop screen; cam rect "screen" = the screen fills the frame, "full" = the whole laptop
  keys    {"keys": "opt + right", "bg": ..., "cues": ["option", "right"]}   each key turns white on its own spoken word
  icons   {"icons": [paths | {"src", "label", "sub", "at"}], "bg": ..., "in": "cut"}  a row;  "focus": [{"i": 0, "at": ..., "z": 1.55, "cut": true}] travels along it;
           "chain": true zooms through icon after icon (each with "at");  "hero": path = the others orbit it;  "over" works here too
  wall    {"src": image, "n": 18, "w": .34}   many copies of one thing piling up (ten windows, a wall of dialogs)
  loop    {"a": "work 25 min", "b": "5 min break", "b_at": ...}   two phrases joined by drawn arrows
  card    {"src", "w", "ar", "text"}   a photo or clip as a rounded card
  meme    {"src": clip or image, "from": s, "w": .32, "audio": true}   small and centred on the void, hard cut
  mascot  {"move": "drop|tilt|shake|nod", "text": "optional caption", "bg": ...}
  specs, bars, chip   kept so m1-air-2027 still builds. The user rejected them (2026-11-22): do not use.
"""
import os, html, json, math, re, subprocess, sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
P = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
CFG = json.loads((P / "build/otis.json").read_text())
ASPECT = CFG.get("aspect", "h")                                             # "v" = 1080x1920 Short: full-frame floats and captions; icons/keys/orbit layouts are still 16:9
W, H = (1080, 1920) if ASPECT == "v" else (1920, 1080)
V2 = CFG.get("v", 1) >= 2
VOICE = CFG.get("voice")
WORDS = json.loads((P / "build/words.json").read_text()) if VOICE else []
LEAD, TAIL = CFG.get("lead", 0.05), CFG.get("tail", 0.8)
esc = html.escape
norm = lambda s: re.sub(r"[^a-z0-9$%']", "", str(s).lower().replace("’", "'"))
WIN = [float(x) for x in os.environ["OTIS_WINDOW"].split(",")] if os.environ.get("OTIS_WINDOW") else None   # "a,b": build only that span (picture only), for rendering a long 4K film in parts
if WIN:
    WORDS = [{**w, "start": w["start"] - WIN[0], "end": w["end"] - WIN[0]} for w in WORDS]
TOK = [norm(w["text"]) for w in WORDS]
BG = {"void": "bg-void", "grad": "bg-grad", "paper": "bg-paper", "stage": "bg-stage", "stage-dark": "bg-stage dark", "blur": "bg-void", "blue": "bg-blue", "blue-dark": "bg-blue dark", "aroll": "bg-none"}
GLYPH = {"cmd": "⌘", "command": "⌘", "opt": "⌥", "option": "⌥", "alt": "⌥", "shift": "⇧", "ctrl": "⌃", "control": "⌃", "tab": "⇥", "enter": "↩", "return": "↩",
         "delete": "⌫", "backspace": "⌫", "up": "↑", "down": "↓", "left": "←", "right": "→", "tilde": "~", "esc": "esc", "space": "space", "fn": "fn"}
plain = lambda t: re.sub(r"\{[^}]*\}", " ", re.sub(r"[*_]", "", str(t)))


def find(phrase, after=0):
    toks = [t for t in (norm(x) for x in plain(phrase).split()) if t]
    for i in range(after, len(TOK) - len(toks) + 1):
        if TOK[i:i + len(toks)] == toks:
            return i
    near = " ".join(w["text"] for w in WORDS[after:after + 14])
    raise SystemExit(f"cue not found: {phrase!r}\n  searching from word {after}: {near} ...\n  (use the words as build/words.json spells them, or a number)")


CAPMAX, CAPWORDS = 30, 5                                                    # characters on one caption card: one type size for the whole video, like the refs
def chunks(text):
    """split a caption line into cards of <= CAPMAX characters at word boundaries (markup stays on its word)"""
    out, cur = [], []
    for tk in text.split():
        if cur and (len(cur) >= CAPWORDS or len(plain(" ".join(cur + [tk])).strip()) > CAPMAX):   # user 11-22: never more than 4-5 words on a line
            out.append(" ".join(cur)); cur = []
        cur.append(tk)
    return out + [" ".join(cur)]


_probe = {}
def probe(rel):
    if rel not in _probe:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,codec_name", "-of", "json", str(P / rel)],
                             capture_output=True, text=True).stdout
        try:
            s = json.loads(out)["streams"][0]
        except Exception:
            raise SystemExit(f"cannot read media: {rel}")
        still = s["codec_name"] in ("png", "mjpeg", "webp", "bmp") or Path(rel).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".svg")
        _probe[rel] = (s["width"], s["height"], not still)
    return _probe[rel]


# ================================================================ load + time the shots
files = sorted((P / "build/shotlists").glob("*.json"))
if not files:
    raise SystemExit("no build/shotlists/*.json")
shots, sections, cursor, base = [], [], 0, 0.0
for f in files:
    d = json.loads(f.read_text())
    sec = re.sub(r"[^a-z0-9]+", "-", f.stem.lower()).strip("-")
    sec = sec if sec[0].isalpha() else "c" + sec
    raw = []
    for s in d["shots"]:
        if s.get("type") == "cap":                           # one card per line, each cued by its own words; a long line is split into cards
            k = 0
            for ln in s["lines"]:
                ln = {"text": ln} if isinstance(ln, str) else dict(ln)
                for j, part in enumerate(chunks(ln["text"])):
                    at = ln["at"] if j == 0 and "at" in ln else s["at"] + k * s.get("every", 1.3) if isinstance(s.get("at"), (int, float)) else plain(part)
                    raw.append({**{a: b for a, b in s.items() if a not in ("lines", "at")}, **ln, "text": part, "at": at}); k += 1
        else:
            raw.append(s)
    first = None
    for k, s in enumerate(raw):
        at = s.get("at", 0 if k == 0 else None)
        if at is None:
            raise SystemExit(f"{f.name} shot {k}: needs \"at\"")
        if isinstance(at, (int, float)):
            t, wi = (base if first is None else first) + at, cursor
        else:
            if not VOICE:
                raise SystemExit(f"{f.name} shot {k}: phrase cue {at!r} but otis.json has no voice")
            ph, _, off = str(at).partition("|")                 # "phrase|+0.6": that long after the phrase starts
            wi = find(ph, cursor); t = WORDS[wi]["start"] - LEAD + float(off or 0); cursor = wi
            t = t if WIN else max(0.0, t)
        if not shots:
            t = -WIN[0] if WIN else 0.0
        t = round(t * 30) / 30                                  # shots start on the frame grid, so parts of a film join without drift
        first = t if first is None else first
        shots.append({"d": s, "t": round(t, 3), "wi": wi, "sec": sec, "k": k})
    sections.append({"id": sec, "title": d.get("title", sec), "t": first})
    if not VOICE:
        base = first + d["dur"]
END = round(WORDS[-1]["end"] + TAIL, 2) if VOICE else round(base, 2)
END = CFG.get("end", END)                                      # otis.json "end": cut the build short (a sample of the first N seconds)
for a, b in zip(shots, shots[1:] + [None]):
    a["end"] = b["t"] if b else END
    if V2 and a["end"] - a["t"] < 0.2 and not CFG.get("end"):
        raise SystemExit(f"{a['sec']} shot {a['k']} ({a['d'].get('type')}) is {a['end'] - a['t']:.2f} s long: cues out of order?")
if V2 and CFG.get("end"):
    shots = [s for s in shots if s["t"] < END - 0.2]
    for s in shots:
        s["end"] = min(s["end"], END)
if WIN:
    shots = [s for s in shots if -0.001 <= s["t"] < WIN[1] - WIN[0] - 0.001]
    END = round(WIN[1] - WIN[0], 4)

# ---- A-roll (otis.json "aroll"): the presenter's camera as one continuous clip that glides between full frame and a side card.
# shots carry "ar": "full" | "side" | "hide" (at the shot start) or ["full", "phrase|+0.2"] (mid-shot); the state holds until changed.
AR = CFG.get("aroll")
SMOOTH = CFG.get("smooth", False)                               # calm videos: longer camera moves, windows fade in and out instead of hard cuts
CAMD = CFG.get("camd", 0.36)
ARX = []                                                        # (t, state, glide seconds)
if AR:
    ARX.append((0.0, AR.get("start", "full"), 0))
    for s in shots:
        v = s["d"].get("ar")
        if v is None:
            continue
        st, cue = (v, None) if isinstance(v, str) else (v[0], v[1])
        t = s["t"]
        if cue is not None:
            if isinstance(cue, (int, float)):
                t = s["t"] + cue
            else:
                ph, _, off = str(cue).partition("|"); t = WORDS[find(ph, s["wi"])]["start"] - LEAD + float(off or 0)
        if st != ARX[-1][1]:
            ARX.append((round(t, 3), st, s["d"].get("ar_d", AR.get("glide", 0.85))))
    if WIN:                                                     # a part of a long film: start in the state that holds at the window's first frame
        before = [x for x in ARX if x[0] <= 0.001]
        ARX = [(0.0, before[-1][1], 0)] + [x for x in ARX if x[0] > 0.001]
ar_at = lambda t: next((st for tt, st, _ in reversed(ARX) if tt <= t + 0.001), "none") if AR else "none"
for s in shots:                                                 # lay a shot out for the side card if the card is on screen at any point of it
    s["side"] = bool(AR) and (ar_at(s["t"] + 0.05) == "side" or any(s["t"] < tt < s["end"] and st == "side" for tt, st, _ in ARX))
AREA = AR.get("area", [0, 0, 1352, 1080]) if AR else [0, 0, W, H]
BIGC = []                                                       # spans with a big caption on screen: the subtitles step aside

EV, OPS, VID = [], [], [0]
ATTR = 'data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion'


def cap_html(text, cid, t, wi, keep=False, tout=None, punch=False, pace=0.22, soft=False):
    """caption line: every word in its own mask; returns html and queues one fast rise per word, cascading from t (the line's first spoken word)."""
    toks = text.split()
    gap = 0.085
    if V2 and VOICE and len(toks) > 1:                         # words follow the line's own speech pace, held to 0.065-0.12 s so the line never trails the voice
        say = [x for x in (norm(y) for y in plain(text).split()) if x]
        k0 = next((n for n in range(len(TOK) - len(say) + 1) if TOK[n:n + len(say)] == say and abs(WORDS[n]["start"] - t) < 0.6), None)
        if k0 is not None and len(say) > 1:
            gap = min(0.12, max(0.065, (WORDS[k0 + len(say) - 1]["start"] - WORDS[k0]["start"]) / (len(say) - 1)))
    out, j, span = [], 0, ""                                   # span: "*" or "_" while a multi-word accent is open
    for i, tk in enumerate(toks):
        if tk.startswith("{") and tk.endswith("}"):
            inner = f'<img src="{esc(tk[1:-1])}" alt="">'
        else:
            mark = tk[0] if tk[0] in "*_" else span
            closes = bool(re.search(r"[*_][^\w]*$", tk))
            core = esc(re.sub(r"[*_]", "", tk))
            inner = f"<b>{core}</b>" if mark == "*" else f"<i>{core}</i>" if mark == "_" else core
            span = "" if closes else mark
        tw = t + i * gap                                     # ref (60 fps): the line cascades from its cue, 5 frames a word; it never waits for each spoken word
        if V2:
            glow = inner.startswith("<i>")
            out.append(f'<span class="w{" glow" if glow else " soft" if soft else ""}"><span class="wi" id="{cid}-w{i}">{inner}</span></span>')
            OPS.append({"k": "glow", "s": f"#{cid}-w{i}", "t": round(tw, 3), "t0": t} if glow else {"k": "soft", "s": f"#{cid}-w{i}", "t": round(tw, 3)} if soft
                       else {"k": "spring", "s": f"#{cid}-w{i}", "t": round(tw, 3), "h": pace})
            continue
        out.append(f'<span class="w"><span class="wi" id="{cid}-w{i}">{inner}</span></span>')
        OPS.append({"k": "word", "s": f"#{cid}-w{i}", "t": round(tw, 3)})
        if tout and tout - 0.16 > tw + 0.3:                       # refs: the words drop back below the baseline just before the line changes
            OPS.append({"k": "wout", "s": f"#{cid}-w{i}", "t": round(tout - 0.16 + i * 0.012, 3)})
    return f'<div class="capw"><div class="cap{" keep" if keep else ""}{"" if not V2 or re.search("[gjpqy,]", plain(text)) else " flat"}{" punch" + (" one" if len(toks) == 1 else "") if punch else ""}">{"".join(out)}</div></div>'


def keys_html(spec, kid, t):
    parts = [p.strip() for p in spec.split("+")]
    out = []
    for i, p in enumerate(parts):
        g = GLYPH.get(p.lower(), p.upper() if len(p) <= 2 else p)
        out.append(f'<div class="key"><span>{esc(g)}</span><div class="ring" id="{kid}-r{i}"></div></div>')
        OPS.append({"k": "fade", "s": f"#{kid}-r{i}", "t": round(t + 0.25 + i * 0.16, 3), "d": 0.12})
    return f'<div class="keys" id="{kid}">' + '<span class="plus">+</span>'.join(out) + "</div>"


SPOKEN = {"cmd": "command", "opt": "option", "ctrl": "control", "del": "delete", "backspace": "delete", "tilde": "tilde", "esc": "escape"}
def keys2(spec, kid, t, tu, wi, cues=None):
    """v2 keycaps: glass tiles scale in one by one; each turns white on its own spoken word (else 0.35 s apart)"""
    out, j = [], wi
    for i, p in enumerate(x.strip() for x in spec.split("+")):
        g, tl = GLYPH.get(p.lower(), p.upper() if len(p) <= 2 else p), None
        want = norm(cues[i]) if cues and i < len(cues) else SPOKEN.get(p.lower(), p.lower())
        for n in range(j, len(TOK)):
            if WORDS[n]["start"] > tu:
                break
            if TOK[n] == want and WORDS[n]["start"] >= t - 0.15:
                tl, j = WORDS[n]["start"], n + 1
                break
        tl = round(max(t + 0.3, tl if tl is not None else t + 0.35 + i * 0.35), 3)
        out.append(f'<div class="key" id="{kid}-k{i}"><span>{esc(g)}</span><div class="lit" id="{kid}-l{i}">{esc(g)}</div></div>')
        OPS.extend([{"k": "keyin", "s": f"#{kid}-k{i}", "t": round(t + i * 0.09, 3)}, {"k": "press", "s": f"#{kid}-k{i}", "l": f"#{kid}-l{i}", "t": tl}])
        EV.append({"t": tl, "type": "keys"})
    return f'<div class="keys v2" id="{kid}">{"".join(out)}</div>'


def build(sh):
    d, t0, t1 = sh["d"], sh["t"], sh["end"]
    sid, typ, dur = f"{sh['sec']}-s{sh['k']}", d["type"], round(sh["end"] - sh["t"], 3)
    bg = d.get("bg", ("blue" if V2 else "stage") if typ == "float" and not d.get("full") else "void")
    if bg not in BG:
        raise SystemExit(f"{sid}: bg {bg!r}; have {' '.join(BG)}")
    media, fg, back, stage = [], "", "", BG.get(bg)

    def at(v, default):
        if v is None:
            return default
        if isinstance(v, (int, float)):
            return round(t0 + v, 3)
        ph, _, off = str(v).partition("|")
        return round(max(t0, WORDS[find(ph, sh["wi"])]["start"] - LEAD + (float(off) if off else 0)), 3) if VOICE else t0

    def put(rel, cls, style, frm=0, audio=False):
        VID[0] += 1
        mid = f"{sid}-m{VID[0]}"
        if probe(rel)[2]:
            snd = 'data-has-audio="true"' if audio else "muted"
            media.append(f'<video id="{mid}" class="clip media {cls}" style="{style}" src="{esc(rel)}" {snd} playsinline data-start="{t0}" '
                         f'data-duration="{dur}" data-media-start="{frm}" data-track-index="{20 + VID[0] % 4}" {ATTR}></video>')
        else:
            media.append(f'<img id="{mid}" class="clip media {cls}" style="{style}" src="{esc(rel)}" alt="" data-start="{t0}" data-duration="{dur}" '
                         f'data-track-index="{20 + VID[0] % 4}" {ATTR}>')
        return mid

    def overs(body=""):                                        # v2: keycaps or a caption over anything; a veil blurs the whole frame under it
        for i, o in enumerate(d.get("over", [])):
            oid, to = f"{sid}-o{i}", at(o.get("at"), t0 + 0.5)
            tu = at(o.get("until"), round(t1 - 0.02, 3))
            ks = "keys" in o
            body += (f'<div class="veil" id="{oid}v"></div><div id="{oid}" style="position:absolute;inset:0;opacity:0">'
                     + (keys2(o["keys"], oid + "k", round(to + 0.2, 3), tu, sh["wi"], o.get("cues")) if ks else cap_html(o["cap"], oid + "c", to, sh["wi"], o.get("keep", False), tu, o.get("punch"), o.get("pace", 0.22))) + "</div>")
            OPS.extend([{"k": "veil", "s": f"#{oid}v", "t": to, "b": 34, "l": o.get("light", 0.8 if ks else 0.55)}, {"k": "set", "s": f"#{oid}", "t": to, "v": {"opacity": 1}}])
            nxt = next((x for x in sorted(at(y.get("at"), t0 + 0.5) for y in d["over"]) if x > to), None)
            if nxt and nxt - tu < 0.35:                         # another one follows at once: stay blurred until it has its own veil up
                OPS.extend([{"k": "set", "s": f"#{oid}v", "t": round(nxt + 0.36, 3), "v": {"opacity": 0}}, {"k": "out", "s": f"#{oid}", "t": round(tu - 0.1, 3), "d": 0.12}])
            elif tu < t1 - 0.1:
                OPS.extend([{"k": "unveil", "s": f"#{oid}v", "t": round(tu - 0.1, 3), "l": o.get("light", 0.8 if ks else 0.55)}, {"k": "out", "s": f"#{oid}", "t": round(tu - 0.1, 3), "d": 0.12}])
            EV.append({"t": to, "type": "keys" if ks else "cap"})
            if not ks:
                BIGC.append((to, tu))
        return body

    if typ == "ar":                                             # nothing of its own: the A-roll (full frame) carries the picture
        pass
    elif typ == "cap":
        BIGC.append((t0, t1))
        if bg == "aroll":                                       # big caption over the full-frame A-roll: the camera softens under it
            i = shots.index(sh)
            pv = shots[i - 1]["d"] if i else {}
            nx = shots[i + 1]["d"] if i + 1 < len(shots) else {}
            if not (pv.get("type") == "cap" and pv.get("bg") == "aroll"):
                OPS.append({"k": "to", "s": "#aroll", "t": round(max(0, t0 - 0.12), 3), "d": 0.4, "e": "sine.inOut", "v": {"filter": "blur(22px) brightness(0.55)"}})
            if not (nx.get("type") == "cap" and nx.get("bg") == "aroll"):
                OPS.append({"k": "to", "s": "#aroll", "t": round(t1 - 0.3, 3), "d": 0.4, "e": "sine.inOut", "v": {"filter": "blur(0px) brightness(1)"}})
        if bg == "blur":
            put(d["src"], "blurbg", f"left:0;top:0;width:{W}px;height:{H}px", d.get("from", 0))
        fg += cap_html(d["text"], sid, t0, sh["wi"], d.get("keep", False), t1, d.get("punch"), d.get("pace", 0.22), bg == "grad")

    elif typ == "float" and V2:                                # the stage, the window and every overlay move under one camera (refs/MOTION.md)
        sw, sh_, vid = probe(d["src"])
        cx, cy, cw, ch = d.get("crop", [0, 0, sw, sh_])
        G, full, dev = f".g-{sid}", d.get("full"), d.get("device")
        AX, AY, AW, AH = AREA if sh["side"] and not full and not dev else (0, 0, W, H)   # beside the A-roll card the stage centres in the area left of it
        CX, CY = AX + AW / 2, AY + AH / 2
        torg = f"transform-origin:{CX:.1f}px {CY:.1f}px"
        org = lambda l, t: f"transform-origin:{CX - l:.1f}px {CY - t:.1f}px"
        if full:
            k = max(W / sw, H / sh_); L, T, dw, dh = (W - sw * k) / 2, (H - sh_ * k) / 2, sw * k, sh_ * k
            X0, Y0, stage = L, T, "bg-void"
            put(d["src"], f"full g-{sid}", f"left:0;top:0;width:{W}px;height:{H}px", d.get("from", 0))
        else:
            if dev:
                dw = W * 0.64; k = dw / cw
                if ch * k > H * 0.74:
                    k = H * 0.74 / ch; dw = cw * k
                dh = ch * k; L, T, stage = (W - dw) / 2, (H - dh) / 2 - 30, "bg-void"
                bx = lambda cls, l, t, w, h: f'<div class="{cls} g-{sid}" style="left:{l:.1f}px;top:{t:.1f}px;width:{w:.1f}px;height:{h:.1f}px;{org(l, t)}"></div>'
                bw, hg = dw * 1.235, dw * 0.031
                back = bx("dev-lid", L - 14, T - 14, dw + 28, dh + 28) + bx("dev-base", (W - bw) / 2, T + dh + 12, bw, hg) + bx("dev-lip", (W - dw * 0.19) / 2, T + dh + 12, dw * 0.19, hg * 0.36)
                fg += bx("dev-notch", (W - dw * 0.115) / 2, T - 1, dw * 0.115, dw * 0.0185)
            else:
                dw = AW * d.get("w", 0.64); k = dw / cw
                fit = d.get("fit", CFG.get("fit", 0.8))               # share of the area height the window may fill ("fit": 1 = a whole-screen card)
                if ch * k > AH * fit:
                    k = AH * fit / ch; dw = cw * k
                dh = ch * k; L, T = AX + (AW - dw) / 2, AY + (AH - dh) / 2
                bpad = 120 if CFG.get("stageblur") else 0           # a blurred wallpaper is oversized so its edges never fade in
                back = f'<div class="stagebg g-{sid} {BG[bg]}" style="transform-origin:{CX + bpad:.1f}px {CY + bpad:.1f}px"></div><div class="winshadow g-{sid}" style="left:{L:.1f}px;top:{T:.1f}px;width:{dw:.1f}px;height:{dh:.1f}px;{org(L, T)}"></div>'
                stage = "bg-void"
            X0, Y0 = L - cx * k, T - cy * k
            clip = f"inset({cy * k:.1f}px {(sw - cx - cw) * k:.1f}px {(sh_ - cy - ch) * k:.1f}px {cx * k:.1f}px round {12 if dev else 22}px)"
            put(d["src"], f"win g-{sid}", f"left:{X0:.1f}px;top:{Y0:.1f}px;width:{sw * k:.1f}px;height:{sh_ * k:.1f}px;clip-path:{clip};{org(X0, Y0)}", d.get("from", 0))

        def view(r, c={}):                                     # camera for a source rect: x, y, zoom about the frame centre, held inside the stage unless "free"
            if r == "full":
                return {"x": 0, "y": 0, "z": 1}
            if r == "screen":
                r, fill, cap = [cx, cy, cw, ch], 1, 9
            else:
                fill, cap = 0.84, c.get("z", 3)
            z = min(AW * fill / (r[2] * k), AH * fill / (r[3] * k), cap) if r != [cx, cy, cw, ch] or not dev else max(W / dw, H / dh)
            z = max(z, 1)
            ax, ay = c.get("anchor", [0.5, 0.5])
            x, y = (ax - 0.5) * AW - z * (X0 + (r[0] + r[2] / 2) * k - CX), (ay - 0.5) * AH - z * (Y0 + (r[1] + r[3] / 2) * k - CY)
            if not dev and not c.get("free"):
                lx, ly = (z - 1) * AW / 2, (z - 1) * AH / 2
                x, y = max(-lx, min(lx, x)), max(-ly, min(ly, y))
            return {"x": round(x, 1), "y": round(y, 1), "z": round(z, 3)}

        moves = [(at(c.get("at"), t0 + 0.6), view(c["rect"], c), c) for c in d.get("cam", [])]
        hl, spots = d.get("hl", []), d.get("spot", [])
        covers = sorted(at(o.get("at"), t0 + 0.5) for o in d.get("over", []))   # a spot or box that is still lit when keys or a caption come up fades out under them
        if hl and d.get("hl_zoom"):
            moves += [(at(h.get("at"), t0 + 0.6), view(h["rect"], {"z": d["hl_zoom"], "free": True, "anchor": d.get("hl_anchor", [0.5, 0.5])}), {}) for h in hl]
        cur = {"x": 0, "y": 0, "z": 1}
        if "start" in d:
            cur = view(d["start"], {"free": d.get("free", False)})
            OPS.append({"k": "set", "s": G, "t": t0, "v": {"x": cur["x"], "y": cur["y"], "scale": cur["z"]}})
        elif not full and not dev and d.get("in", "settle") == "settle" and CFG.get("settle", True) and not any(m[0] < t0 + 0.4 for m in moves):
            OPS.append({"k": "settle", "s": G, "t": t0, **({"d": 0.75, "e": "power3.out"} if SMOOTH else {})}); cur = {"x": 0, "y": 0, "z": 1.12}
        if spots and not moves and not full:
            ts = at(spots[0].get("at"), t0 + 0.5)
            moves = [(ts, {**cur, "z": round(cur["z"] * 1.1, 3)}, {"d": 0.45})]
        for tc, o, c in sorted(moves, key=lambda m: m[0]):
            dd = c.get("d", CAMD)
            speed = (math.hypot(o["x"] - cur["x"], o["y"] - cur["y"]) + abs(o["z"] - cur["z"]) * 700) / max(dd, 0.05)
            tilt = c.get("tilt")
            OPS.append({"k": "cam2", "s": G, "t": tc, "d": dd, **o, **({"rx": tilt[0], "ry": tilt[1]} if tilt else {})})
            if speed > 1100 and dd >= 0.15:                     # ponytail: gaussian, not directional, motion blur; an SVG filter per axis if it ever reads as a focus pull
                mx, my, mz = abs(o["x"] - cur["x"]) / dd, abs(o["y"] - cur["y"]) / dd, abs(o["z"] - cur["z"])
                if mz < 0.25:                                   # a pan smears along its direction; ponytail: a zoom gets a light even blur, not a radial one
                    OPS.append({"k": "dblur", "s": f".media{G}", "t": tc, "d": dd, "bx": round(min(26, mx / 130), 1), "by": round(min(26, my / 130), 1)})
                else:
                    OPS.append({"k": "mblur", "s": f".media{G}", "t": tc, "d": dd, "b": round(min(3.5, speed / 1300), 1)})
            EV.append({"t": tc, "type": "cam"}); cur = o
        if full and not moves and vid and d.get("push", 1.06) != 1:
            OPS.append({"k": "drift", "s": G, "t": t0, "d": dur, "z": d.get("push", 1.06)})
        for i, s in enumerate(spots):
            r, ts = s["rect"], at(s.get("at"), t0 + 0.5)
            fg += (f'<div class="spot v2 g-{sid}" id="{sid}-sp{i}" style="{torg}"><div class="hole" style="left:{X0 + r[0] * k - 24:.1f}px;top:{Y0 + r[1] * k - 24:.1f}px;width:{r[2] * k + 48:.1f}px;height:{r[3] * k + 48:.1f}px"></div></div>')
            OPS.append({"k": "fade", "s": f"#{sid}-sp{i}", "t": ts, "d": 0.45})
            su = at(s["until"], t1) if "until" in s else next((o for o in covers if o > ts), None)
            if su:
                OPS.append({"k": "out", "s": f"#{sid}-sp{i}", "t": su, "d": 0.3})
            EV.append({"t": ts, "type": "spot"})
        if hl:
            pad = 24
            geo = lambda r: {"left": round(X0 + r[0] * k - pad, 1), "top": round(Y0 + r[1] * k - pad, 1), "width": round(r[2] * k + 2 * pad, 1), "height": round(r[3] * k + 2 * pad, 1)}
            g0 = geo(hl[0]["rect"])
            fg += f'<div class="spot v2 hl g-{sid}" id="{sid}-hl" style="{torg}"><div class="hole" id="{sid}-hh" style="' + ";".join(f"{a}:{v}px" for a, v in g0.items()) + '"></div></div>'
            for i, h in enumerate(hl):
                th = at(h.get("at"), t0 + 0.6)
                OPS.append({"k": "fade", "s": f"#{sid}-hl", "t": th, "d": 0.22} if i == 0 else {"k": "to", "s": f"#{sid}-hh", "t": th, "d": 0.36, "e": "sine.inOut", "v": geo(h["rect"])})
                EV.append({"t": th, "type": "spot"})
            hu = at(d["hl_until"], t1) if d.get("hl_until") else next((o for o in covers if o > at(hl[-1].get("at"), t0 + 0.6)), None)
            if hu:
                OPS.append({"k": "out", "s": f"#{sid}-hl", "t": hu})
        caps = [{**(ln if isinstance(ln, dict) else {}), "text": part, "at": ln["at"] if j == 0 and isinstance(ln, dict) and "at" in ln else plain(part)}
                for ln in d.get("caps", []) for j, part in enumerate(chunks(ln["text"] if isinstance(ln, dict) else ln))]
        if caps:                                                # a run of caption lines over one blurred stretch
            tcs = [at(c["at"], t0) for c in caps]
            te = at(d.get("caps_until"), round(t1 - 0.05, 3))
            fg += f'<div class="veil" id="{sid}-cv"></div>'
            OPS.append({"k": "veil", "s": f"#{sid}-cv", "t": max(t0, round(tcs[0] - 0.1, 3)), "b": 34, "l": 0.55})
            for i, c in enumerate(caps):
                tu = tcs[i + 1] if i + 1 < len(caps) else te
                fg += f'<div id="{sid}-c{i}" style="position:absolute;inset:0;opacity:0">{cap_html(c["text"], f"{sid}-c{i}", tcs[i], sh["wi"], tout=tu)}</div>'
                OPS.extend([{"k": "set", "s": f"#{sid}-c{i}", "t": tcs[i], "v": {"opacity": 1}}, {"k": "set", "s": f"#{sid}-c{i}", "t": tu, "v": {"opacity": 0}}])
                EV.append({"t": tcs[i], "type": "cap"})
            if te < t1 - 0.1:
                OPS.append({"k": "unveil", "s": f"#{sid}-cv", "t": round(te - 0.1, 3), "l": 0.55})
            BIGC.append((tcs[0], te))
        fg += overs()
        if SMOOTH:                                              # calm videos: a new window (or whole desktop) fades up, the old one fades out first
            sel = f".media.g-{sid}" if full else f".win.g-{sid}, .winshadow.g-{sid}"
            if "start" not in d and d.get("in", "settle") != "cut":
                OPS.append({"k": "fade", "s": sel, "t": t0, "d": 0.45})
            n = shots.index(sh) + 1
            nx = shots[n]["d"] if n < len(shots) else None
            if nx and nx["type"] == "float" and bool(nx.get("full")) == bool(full) and "start" not in nx and nx.get("in", "settle") != "cut":
                OPS.append({"k": "out", "s": sel, "t": round(t1 - 0.3, 3), "d": 0.3})

    elif typ == "float" and d.get("full"):                     # camera footage filling the frame: hard cut in, slow push, optional cam to a source rect
        sw, sh_, _ = probe(d["src"])
        s = max(W / sw, H / sh_); ox, oy = (W - sw * s) / 2, (H - sh_ * s) / 2
        put(d["src"], f"full g-{sid}", f"left:0;top:0;width:{W}px;height:{H}px;filter:blur(0px) brightness(1)", d.get("from", 0))
        G = f".g-{sid}"
        caps = [c for ln in d.get("caps", []) for c in ([{**(ln if isinstance(ln, dict) else {}), "text": part, **({} if j == 0 and isinstance(ln, dict) and "at" in ln else {"at": plain(part)})}
                for j, part in enumerate(chunks(ln["text"] if isinstance(ln, dict) else ln))])]
        tcs = [at(c["at"], t0) for c in caps]                    # caption lines over the footage: it dims and softens under them, each line cuts to the next
        for i, c in enumerate(caps):
            tu = tcs[i + 1] if i + 1 < len(caps) else at(d.get("caps_until"), round(t1 - 0.05, 3))
            fg += f'<div id="{sid}-c{i}" style="position:absolute;inset:0;opacity:0">{cap_html(c["text"], f"{sid}-c{i}", tcs[i], sh["wi"], tout=tu)}</div>'
            OPS.extend([{"k": "set", "s": f"#{sid}-c{i}", "t": tcs[i], "v": {"opacity": 1}}, {"k": "set", "s": f"#{sid}-c{i}", "t": tu, "v": {"opacity": 0}}])
            EV.append({"t": tcs[i], "type": "cap"})
        if caps:
            OPS.extend([{"k": "to", "s": G, "t": round(max(t0, tcs[0] - 0.3), 3), "d": 0.55, "e": "sine.inOut", "v": {"filter": "blur(28px) brightness(0.62)"}},   # refs: the frame goes to mush under a caption, smoothly
                        {"k": "to", "s": G, "t": round(tu - 0.1, 3), "d": 0.55, "e": "sine.inOut", "v": {"filter": "blur(0px) brightness(1)"}}])
        for c in d.get("cam", []):
            r, tc = c["rect"], at(c.get("at"), t0 + 0.6)
            if r == "full":
                o = {"x": 0, "y": 0, "z": 1}
            else:
                z = min(W / (r[2] * s), H / (r[3] * s), 3)
                px, py = (r[0] + r[2] / 2) * s + ox, (r[1] + r[3] / 2) * s + oy
                o = {"x": round(-z * (px - W / 2), 1), "y": round(-z * (py - H / 2), 1), "z": round(z, 3)}
            OPS.append({"k": "cam", "s": G, "t": tc, "d": c.get("d", 0.9), "rx": 0, "ry": 0, **o})
            EV.append({"t": tc, "type": "cam"})
        if not d.get("cam") and d.get("drift", True):
            z0 = 1.07 if caps else 1                              # blurred footage needs overscan, or its edges fade to the void
            OPS.append({"k": "drift", "s": G, "t": t0, "d": dur, "z0": z0, "z": round(z0 * d.get("push", 1.06), 3)})

    elif typ == "float":
        sw, sh_, _ = probe(d["src"])
        cx, cy, cw, ch = d.get("crop", [0, 0, sw, sh_])
        dw = W * d.get("w", 0.7); k = dw / cw
        if ch * k > H * 0.86:
            k = H * 0.86 / ch; dw = cw * k
        dh = ch * k; L, T = (W - dw) / 2, (H - dh) / 2
        box = f"left:{L:.1f}px;top:{T:.1f}px;width:{dw:.1f}px;height:{dh:.1f}px"
        # the whole take is scaled by k and clipped to the window; the shadow is its own box underneath (a clip-path would cut it off)
        clip = f"inset({cy * k:.1f}px {(sw - cx - cw) * k:.1f}px {(sh_ - cy - ch) * k:.1f}px {cx * k:.1f}px round 22px)"
        put(d["src"], f"win g-{sid}", f"left:{L - cx * k:.1f}px;top:{T - cy * k:.1f}px;width:{sw * k:.1f}px;height:{sh_ * k:.1f}px;clip-path:{clip};"
            f"transform-origin:{cx * k + dw / 2:.1f}px {cy * k + dh / 2:.1f}px;filter:blur(0px) brightness(1)", d.get("from", 0))
        back = f'<div class="winshadow g-{sid}" style="{box}"></div>'
        G = f".g-{sid}"
        if d.get("in", "rise") == "rise":
            OPS.append({"k": "rise", "s": f"{G}:not(.spot)", "t": t0, "d": 0.55})   # not the spot/hl overlays: they fade in on their own cue
        cams = d.get("cam", [])
        for c in cams:
            r, tc = c["rect"], at(c.get("at"), t0 + 0.6)
            if r == "full":
                o = {"x": 0, "y": 0, "z": 1}
            else:
                z = min(W * 0.84 / (r[2] * k), H * 0.84 / (r[3] * k), 4.5)
                px, py = (r[0] - cx + r[2] / 2) * k, (r[1] - cy + r[3] / 2) * k
                o = {"x": round(W / 2 - L - dw / 2 - z * (px - dw / 2), 1), "y": round(H / 2 - T - dh / 2 - z * (py - dh / 2), 1), "z": round(z, 3)}
            tilt = c.get("tilt", [0, 0])
            OPS.append({"k": "cam", "s": G, "t": tc, "d": c.get("d", 0.75), "rx": tilt[0], "ry": tilt[1], **o})
            EV.append({"t": tc, "type": "cam"})
        if not cams and d.get("drift", True):
            OPS.append({"k": "drift", "s": G, "t": round(t0 + 0.55, 3), "d": round(max(0.1, dur - 0.55), 3)})
        for i, s in enumerate(d.get("spot", [])):
            r, ts = s["rect"], at(s.get("at"), t0 + 0.5)
            fg += (f'<div class="spot g-{sid}" id="{sid}-sp{i}" style="{box}"><div class="hole" style="left:{(r[0] - cx) * k:.1f}px;top:{(r[1] - cy) * k:.1f}px;'
                   f'width:{r[2] * k:.1f}px;height:{r[3] * k:.1f}px"></div></div>')
            OPS.append({"k": "fade", "s": f"#{sid}-sp{i}", "t": ts})
            OPS.append({"k": "out", "s": f"#{sid}-sp{i}", "t": at(s.get("until"), round(t1 - 0.05, 3))})
            EV.append({"t": ts, "type": "spot"})
        hl = d.get("hl", [])
        if hl:
            pad = 10
            geo = lambda r: {"left": round((r[0] - cx) * k - pad, 1), "top": round((r[1] - cy) * k - pad, 1), "width": round(r[2] * k + 2 * pad, 1), "height": round(r[3] * k + 2 * pad, 1)}
            g0 = geo(hl[0]["rect"])
            fg += (f'<div class="spot hl g-{sid}" id="{sid}-hl" style="{box}"><div class="hole" id="{sid}-hh" style="left:{g0["left"]}px;top:{g0["top"]}px;'
                   f'width:{g0["width"]}px;height:{g0["height"]}px"></div></div>')
            for i, h in enumerate(hl):
                th = at(h.get("at"), t0 + 0.6)
                OPS.append({"k": "fade", "s": f"#{sid}-hl", "t": th, "d": 0.22} if i == 0 else {"k": "to", "s": f"#{sid}-hh", "t": th, "d": 0.38, "e": "power3.inOut", "v": geo(h["rect"])})
                EV.append({"t": th, "type": "spot"})
            if d.get("hl_until"):
                OPS.append({"k": "out", "s": f"#{sid}-hl", "t": at(d["hl_until"], t1)})
        for i, o in enumerate(d.get("over", [])):                 # keycaps or a caption over the recording, which blurs under it
            oid, to = f"{sid}-o{i}", at(o.get("at"), t0 + 0.5)
            tu = at(o.get("until"), round(t1 - 0.05, 3))
            body = keys_html(o["keys"], oid + "k", to) if "keys" in o else cap_html(o["cap"], oid + "c", to, sh["wi"])
            fg += f'<div id="{oid}" style="position:absolute;inset:0;opacity:0">{body}</div>'
            OPS.extend([{"k": "to", "s": G, "t": to, "d": 0.3, "v": {"filter": "blur(30px) brightness(0.45)"}}, {"k": "fade", "s": f"#{oid}", "t": to},
                    {"k": "out", "s": f"#{oid}", "t": tu}, {"k": "to", "s": G, "t": tu, "d": 0.3, "v": {"filter": "blur(0px) brightness(1)"}}])
            EV.append({"t": to, "type": "keys" if "keys" in o else "cap"})

    elif typ == "keys" and V2:
        fg += keys2(d["keys"], sid + "k", t0, t1, sh["wi"], d.get("cues"))

    elif typ == "keys":
        fg += keys_html(d["keys"], sid + "k", t0)
        OPS.append({"k": "pop", "s": f"#{sid}k .key", "t": t0, "st": 0.07})

    elif typ == "icons":
        if d.get("hero"):
            n = len(d["icons"]); R = d.get("radius", 380)
            sats = "".join(f'<div class="sat" data-x="{R * math.cos(2 * math.pi * i / n - 1.2):.1f}" data-y="{R * math.sin(2 * math.pi * i / n - 1.2):.1f}">'
                           f'<img src="{esc(p)}" alt=""></div>' for i, p in enumerate(d["icons"]))
            fg += f'<div class="orbit" id="{sid}-or">{sats}<img class="hero" src="{esc(d["hero"])}" alt=""></div>'
            if dur < 3.2:
                raise SystemExit(f"{sid}: an orbit needs >= 3.2 s (burst, drift, whirl, collapse); this one has {dur} s")
            OPS.append({"k": "orbit", "s": f"#{sid}-or", "t": t0, "d": dur})
        elif V2 and d.get("chain"):                              # zoom through: the next icon waits on the corner of this one, the camera falls into it
            its = [{"src": p} if isinstance(p, str) else p for p in d["icons"]]
            S = 478                                             # 384 px visible: app icons fill 80% of their 1024 px canvas
            imgs = "".join(f'<img src="{esc(p["src"])}" alt="" style="left:{-S / 2}px;top:{-S / 2}px;width:{S}px;height:{S}px;z-index:{len(its) - i}">' for i, p in enumerate(its))
            fg += f'<div class="chain" id="{sid}-ch">{imgs}</div>'
            ts = [at(p.get("at"), round(t0 + i * 1.2, 3)) for i, p in enumerate(its)]
            OPS.append({"k": "chain", "s": f"#{sid}-ch", "t": t0, "end": t1, "ts": ts, "gap": 1.5})
            EV.extend({"t": x, "type": "cam"} for x in ts[1:])
        else:
            its = [{"src": p} if isinstance(p, str) else p for p in d["icons"]]
            fg += f'<div class="icons{" sm" if len(its) > 3 else " one" if len(its) == 1 else ""}" id="{sid}-ic">' + "".join(
                f'<div class="ic" id="{sid}-i{i}"><img src="{esc(p["src"])}" alt="">' + (f'<span>{esc(p["label"])}</span>' if p.get("label") else "") +
                (f'<small>{esc(p["sub"])}</small>' if p.get("sub") else "") + "</div>" for i, p in enumerate(its)) + "</div>"
            if V2 and len(its) <= 3 and not any(p.get("label") for p in its):
                fg = fg.replace('class="icons', 'class="icons big', 1)
                foc, cz, cx_ = d.get("focus", []), 1, 0
                for c in foc:
                    tf, z = at(c.get("at"), t0 + 0.6), c.get("z", 1.55)
                    x = round(-(c["i"] - (len(its) - 1) / 2) * 580 * z, 1)
                    if c.get("cut"):
                        OPS.append({"k": "set", "s": f"#{sid}-ic", "t": max(t0, tf), "v": {"x": x, "scale": z}})
                    else:
                        OPS.append({"k": "pan", "s": f"#{sid}-ic", "t": tf, "x": x, "z": z, "b": round(min(7, abs(x - cx_) / 130), 1)})
                        EV.append({"t": tf, "type": "cam"})
                    cx_ = x
            if d.get("in") == "cut" and V2:
                its = []
            for i, p in enumerate(its):                              # each tile hops in on its own words, else left to right
                OPS.append({"k": "hop", "s": f"#{sid}-i{i}", "t": at(p.get("at"), round(t0 + i * d.get("stagger", 0.11), 3))})

    elif typ == "wall":                                          # n copies of one image, piling up over the frame (deterministic scatter)
        sw, sh_, _ = probe(d["src"]); n = d.get("n", 18); ww = d.get("w", 0.34) * W; hh = ww * sh_ / sw
        tiles = "".join(f'<img src="{esc(d["src"])}" alt="" style="left:{(W - ww) * ((i * 0.618034) % 1):.0f}px;top:{(H - hh) * ((i * i * 0.2731 + i * 0.43 + 0.1) % 1):.0f}px;'
                        f'width:{ww:.0f}px;transform:rotate({(i * 37) % 13 - 6}deg)">' for i in range(n))
        fg += f'<div class="wall" id="{sid}-w">{tiles}</div>'
        OPS.append({"k": "pile", "s": f"#{sid}-w img", "t": t0, "st": round(min(0.09, max(0.03, (dur - 0.6) / n)), 3)})

    elif typ == "loop":                                          # two phrases with arrows drawn between them: a -> b -> a
        def side(t, cid, tt):
            return cap_html(t, cid, tt, sh["wi"]).replace('<div class="capw">', "").rsplit("</div>", 1)[0]
        tb = at(d.get("b_at"), round(t0 + 0.7, 3))
        fg += (f'<div class="loop">{side(d["a"], sid + "a", t0)}{side(d["b"], sid + "b", tb)}'
               f'<svg viewBox="0 0 600 340"><path id="{sid}-p1" pathLength="1" d="M470 30 C 590 120, 590 220, 470 310 M470 310 l 4 -42 M470 310 l 40 -10"/>'
               f'<path id="{sid}-p2" pathLength="1" d="M130 310 C 10 220, 10 120, 130 30 M130 30 l -4 42 M130 30 l -40 10"/></svg></div>')
        OPS.extend([{"k": "set", "s": f"#{sid}-p1, #{sid}-p2", "t": t0, "v": {"strokeDashoffset": 1}},
                    {"k": "draw", "s": f"#{sid}-p1", "t": round(tb - 0.25, 3)}, {"k": "draw", "s": f"#{sid}-p2", "t": round(tb + 0.6, 3)}])

    elif typ == "specs":                                         # spec sheet: a header row of names, then rows rising one by one; "old>new" strikes old out
        cols, hi = d["cols"], d.get("hi")
        def cell(v, cid, tr):
            v = str(v)
            if ">" in v:
                old, new = (x.strip() for x in v.split(">", 1))
                OPS.extend([{"k": "word", "s": f"#{cid}o", "t": tr}, {"k": "to", "s": f"#{cid}x", "t": round(tr + 0.5, 3), "d": 0.3, "v": {"scaleX": 1}},
                            {"k": "to", "s": f"#{cid}o", "t": round(tr + 0.6, 3), "d": 0.25, "v": {"opacity": 0.35}}, {"k": "word", "s": f"#{cid}n", "t": round(tr + 0.75, 3)}])
                return (f'<span class="w was"><span class="wi" id="{cid}o">{esc(old)}</span><i class="x" id="{cid}x"></i></span>'
                        f'<span class="w"><span class="wi nw" id="{cid}n">{esc(new)}</span></span>')
            OPS.append({"k": "word", "s": f"#{cid}", "t": tr})
            return f'<span class="w"><span class="wi" id="{cid}">{esc(v)}</span></span>'
        rows, every = d["rows"], d.get("every", 0.45)
        cells = [f'<div class="h"></div>'] + [f'<div class="h{" hi" if j == hi else ""}">{cell(c, f"{sid}-h{j}", t0)}</div>' for j, c in enumerate(cols)]
        for i, r in enumerate(rows):
            r = {"cells": r} if isinstance(r, list) else r
            tr = at(r.get("at"), round(t0 + 0.35 + i * every, 3))
            cells += [f'<div class="l">{cell(r["cells"][0], f"{sid}-r{i}l", tr)}</div>'] + \
                     [f'<div class="v{" hi" if j == hi else ""}">{cell(v, f"{sid}-r{i}c{j}", round(tr + 0.05 * (j + 1), 3))}</div>' for j, v in enumerate(r["cells"][1:])]
        hcol = f'<div class="col" id="{sid}-hc" style="grid-column:{hi + 2} / {hi + 3};grid-row:1 / {len(rows) + 2}"></div>' if hi is not None else ""
        fg += f'<div class="specs" style="grid-template-columns:auto repeat({len(cols)},minmax(250px,auto))">{hcol}{"".join(cells)}</div>'
        if hi is not None:
            OPS.append({"k": "fade", "s": f"#{sid}-hc", "t": t0, "d": 0.4})

    elif typ == "bars":                                          # labelled bars that grow with an overshoot while their numbers count up
        bars, hi = d["bars"], d.get("hi")
        mx = d.get("max") or max(b[1] for b in bars)
        unit = esc(d.get("unit", ""))
        rows = ""
        for i, b in enumerate(bars):
            tb = at(b[2] if len(b) > 2 else None, round(t0 + 0.3 + i * d.get("every", 0.5), 3))
            dec = 0 if float(b[1]).is_integer() else 1
            rows += (f'<div class="row{" hi" if i == hi else ""}"><div class="lb">{esc(b[0])}</div><div class="tr"><div class="fill" id="{sid}-b{i}" style="width:{100 * b[1] / mx:.1f}%"></div></div>'
                     f'<div class="num"><span id="{sid}-n{i}" data-to="{b[1]}" data-dec="{dec}" data-pre="{esc(d.get("pre", ""))}">0</span><small>{unit}</small></div></div>')
            OPS.extend([{"k": "grow", "s": f"#{sid}-b{i}", "t": tb}, {"k": "count", "s": f"#{sid}-n{i}", "t": tb}])
        title = f'<div class="bt">{esc(d["title"])}</div>' if d.get("title") else ""
        fg += f'<div class="bars">{title}{rows}</div>'

    elif typ == "chip":                                          # separate chips slide together into one package (Apple silicon / unified memory); our own drawing
        parts = d.get("parts", ["cpu", "gpu", "memory"])
        tj = at(d.get("join_at"), round(t0 + 1.4, 3))
        slots = [(-150, -95, 280, 250), (150, -95, 280, 250), (0, 145, 580, 170)]   # centre x, centre y, w, h inside the package
        start = [(-640, -40), (0, -40), (640, -40)]                                      # where each part sits before the join (frame offsets from centre)
        boxes = ""
        for i, (p, (sx, sy, bw, bh)) in enumerate(zip(parts, slots)):
            boxes += (f'<div class="part p{i}" id="{sid}-p{i}" style="left:{sx - bw / 2}px;top:{sy - bh / 2}px;width:{bw}px;height:{bh}px" '
                      f'data-dx="{start[i][0] - sx}" data-dy="{start[i][1] - sy}"><span>{esc(p)}</span></div>')
        fg += (f'<div class="chip" id="{sid}-c"><div class="pkg" id="{sid}-k"><span class="nm">{esc(d.get("name", "M1"))}</span></div>{boxes}</div>'
               + (f'<div class="chipcap" id="{sid}-cap">{esc(d["caption"])}</div>' if d.get("caption") else ""))
        OPS.append({"k": "chip", "s": f"#{sid}-c", "t": t0, "tj": tj})
        if d.get("caption"):
            OPS.append({"k": "rise", "s": f"#{sid}-cap", "t": round(tj + 0.7, 3), "d": 0.5, "y": 40, "z": 1})
        EV.append({"t": tj, "type": "cam"})

    elif typ in ("meme", "card"):
        sw, sh_, _ = probe(d["src"])
        mw = W * d.get("w", 0.32); mh = mw / d["ar"] if d.get("ar") else mw * sh_ / sw   # "ar": crop the card to this aspect (cover)
        if mh > H * 0.6:
            mh = H * 0.6; mw = mh * sw / sh_
        mid = put(d["src"], "meme", f"left:{(W - mw) / 2:.1f}px;top:{(H - mh) / 2:.1f}px;width:{mw:.1f}px;height:{mh:.1f}px", d.get("from", 0), d.get("audio", False))
        if not (V2 and typ == "meme"):                           # refs: a meme is a hard cut, no entrance
            OPS.append({"k": "rise", "s": f"#{mid}", "t": t0, "d": 0.28, "y": 0, "z": 0.9})
        if typ == "meme":
            EV.append({"t": t0, "type": "meme"})
        if d.get("text"):
            fg += cap_html(d["text"], sid + "c", round(t0 + 0.2, 3), sh["wi"]).replace('class="capw"', 'class="capw under"')

    elif typ == "mascot":
        light = bg in ("stage", "paper")
        fg += f'<img class="mascot{" withcap" if d.get("text") else ""}" id="{sid}-m" src="assets/img/otis-mark{"" if light else "-white"}.svg" alt="">'
        M, mv = f"#{sid}-m", d.get("move", "drop")
        OPS.append({"k": "to", "s": M, "t": t0, "d": 0.001, "v": {"y": -700, "rotation": 0}})
        OPS.append({"k": "to", "s": M, "t": round(t0 + 0.02, 3), "d": 0.55, "e": "bounce.out", "v": {"y": 0}})
        tm = round(t0 + 0.7, 3)
        if mv == "tilt":
            OPS.append({"k": "to", "s": M, "t": tm, "d": 0.35, "e": "back.out(2)", "v": {"rotation": -16}})
        elif mv == "shake":
            OPS.extend([{"k": "to", "s": M, "t": round(tm + i * 0.12, 3), "d": 0.12, "v": {"rotation": a}} for i, a in enumerate((-14, 14, -10, 10, 0))])
        elif mv == "nod":
            OPS.extend([{"k": "to", "s": M, "t": round(tm + i * 0.16, 3), "d": 0.16, "v": {"y": a}} for i, a in enumerate((26, 0, 26, 0))])
        if d.get("text"):
            fg += cap_html(d["text"], sid + "c", round(t0 + 0.45, 3), sh["wi"]).replace('class="capw"', 'class="capw low"')
    else:
        raise SystemExit(f"{sid}: unknown shot type {typ!r}")

    if V2 and typ != "float" and d.get("over"):
        fg += overs()
    if V2 and typ in ("specs", "bars", "chip"):
        print(f"  {sid}: {typ!r} was rejected by the user (2026-11-22): show the real screen with \"hl\" instead")
    EV.append({"t": t0, "type": "cut", "shot": typ})
    light = ' style="color:var(--ink)"' if bg in ("stage", "paper") and not (V2 and typ == "float") else ""   # text over a v2 recording always sits on the veil: white
    a = f'<div id="{sid}" class="shot clip {stage}" data-start="{t0}" data-duration="{dur}" data-track-index="{2 + sh["k"] % 2}" {ATTR}>{back}</div>'
    fgc = "fg clip" + (" caplayer" if bg == "aroll" else "") + (" ar-side" if sh["side"] else "")
    b = f'<div id="{sid}-fg" class="{fgc}"{light} data-start="{t0}" data-duration="{dur}" data-track-index="{4 + sh["k"] % 2}" {ATTR}>{fg}</div>'
    return [a] + media + [b]


markup = [m for sh in shots for m in build(sh)]

EXTRA_CSS = ""
if AR:                                                          # one camera clip for the whole film; the card glides, it never cuts
    pos = AR.get("pos", {"full": "50% 38%", "side": "56% 50%"})
    rad = AR.get("radius", 30)
    def argeo(st):
        x, y, w, h = [0, 0, W, H] if st == "full" else AR["side"]
        return {"left": x, "top": y, "width": w, "height": h, "borderRadius": 0 if st == "full" else rad,
                "objectPosition": pos["full" if st == "full" else "side"], "opacity": 0 if st == "hide" else 1}
    g0 = argeo(ARX[0][1])
    css = ";".join(f"{re.sub('([A-Z])', lambda m: '-' + m.group(1).lower(), a)}:{v}{'px' if isinstance(v, (int, float)) and a != 'opacity' else ''}" for a, v in g0.items())
    markup.append(f'<video id="aroll" class="clip media aroll" style="{css}" src="{esc(AR["src"])}" muted playsinline data-start="0" data-duration="{END}" '
                  f'data-media-start="{round(AR.get("from", 0) + (WIN[0] if WIN else 0), 3)}" data-track-index="6" {ATTR}></video>')
    for t, st, gd in ARX[1:]:
        OPS.append({"k": "to", "s": "#aroll", "t": t, "d": gd, "e": AR.get("ease", "power3.inOut"), "v": argeo(st)})
        EV.append({"t": t, "type": "glide", "to": st})
    ax, ay, aw, ah = AREA
    EXTRA_CSS += (f".ot .fg.ar-side .capw, .ot .fg.ar-side .keys {{ left: {ax}px; width: {aw}px; right: auto; }}\n"
                  f".ot .fg.ar-side .cap {{ max-width: {aw - 120}px; }}\n")

SUBS = CFG.get("subs")                                          # otis.json "subs": a text file, one subtitle per line, in the spoken order; times come from words.json
if SUBS and VOICE:
    import difflib
    lines = [ln.strip() for ln in (P / SUBS).read_text().splitlines() if ln.strip()]
    toks, owner = [], []
    for n, ln in enumerate(lines):
        for x in ln.split():
            for y in re.split(r"[-/]", x):                      # "right-click" is two spoken words
                if norm(y):
                    toks.append(norm(y)); owner.append(n)
    m = {}
    for a, b, size in difflib.SequenceMatcher(None, toks, TOK, autojunk=False).get_matching_blocks():
        for j in range(size):
            m[a + j] = b + j
    misses = sum(1 for i in range(len(toks)) if i not in m)
    print(f"  subs: {len(lines)} lines, {misses} of {len(toks)} words not matched to the voice")
    # 3D-Shorts style (user 11-27): 2-3 words a card, hard cut, never across punctuation; each card starts on its first word
    disp, k = [], 0                                             # (line, word, tok index of its first spoken part)
    for n, ln in enumerate(lines):
        for x in ln.split():
            parts = [y for y in re.split(r"[-/]", x) if norm(y)]
            disp.append((n, x, k if parts else None)); k += len(parts)
    st = [WORDS[m[ti]]["start"] if ti is not None and ti in m else None for _, _, ti in disp]
    en = [WORDS[m[ti]]["end"] if ti is not None and ti in m else None for _, _, ti in disp]
    for i in range(len(st)):                                    # unmatched words borrow the time of the word before them
        if st[i] is None:
            st[i] = st[i - 1] + 0.18 if i else 0.0
            en[i] = st[i] + 0.25
    MAXW, MAXC = CFG.get("subwords", 3), CFG.get("subchars", 18)
    cards, cur = [], []
    for i, (n, x, _) in enumerate(disp):
        if cur and (disp[cur[0]][0] != n or len(cur) >= MAXW or len(" ".join(disp[j][1] for j in cur + [i])) > MAXC or re.search(r"[,.?!:;]$", disp[cur[-1]][1])):
            cards.append(cur); cur = []
        cur.append(i)
    cards.append(cur)
    ICON = {k.lower(): v for k, v in CFG.get("subicons", {}).items()}
    lastic = {}
    for n, c in enumerate(cards):
        t = round(max(0, st[c[0]] - 0.04), 3)
        nxt = st[cards[n + 1][0]] - 0.04 if n + 1 < len(cards) else END
        tu = round(min(nxt, max(en[c[-1]], t + 0.3) + 0.3), 3)
        if tu - t < 0.2 or any(t < y and tu > x for x, y in BIGC):   # a big caption owns that moment
            continue
        text = re.sub(r"[.,?!:;]$", "", " ".join(disp[j][1] for j in c)).replace('"', "")
        h = esc(text)
        for key, src in ICON.items():                           # a logo after its word, once per 20 s
            mm = re.search(r"\b" + re.escape(key) + r"\b", text, re.I)
            if mm and t - lastic.get(key, -99) > 20:
                lastic[key] = t
                h = h.replace(esc(mm.group(0)), f'{esc(mm.group(0))}<img src="{esc(src)}" alt="">', 1)
                break
        markup.append(f'<div id="sub{n}" class="fg caplayer clip" data-start="{t}" data-duration="{round(tu - t, 3)}" data-track-index="{34 + n % 2}" {ATTR}>'
                      f'<div class="subw"><div class="sub">{h}</div></div></div>')   # always centred on the frame (user 11-27); the A-roll card makes room
    if CFG.get("stagedim") or CFG.get("stageblur"):           # otis.json "stagedim": 0.8 = a little darker; "stageblur": px of blur
        EXTRA_CSS += (f".ot .stagebg {{ filter: brightness({CFG.get('stagedim', 1)}) blur({CFG.get('stageblur', 0)}px);"
                      + (" inset: -120px;" if CFG.get("stageblur") else "") + " }\n")
    if CFG.get("subtop"):
        EXTRA_CSS += f".ot .subw {{ top: {CFG['subtop']}px; }}\n"
    if (P / "assets/capfonts/inter-700-latin.woff2").exists():
        EXTRA_CSS += '@font-face { font-family: "Inter"; src: url("assets/capfonts/inter-700-latin.woff2"); font-weight: 700 900; }\n'



CAPS, cues = CFG.get("caps", []), []                            # otis.json "caps": the whole voice as bottom captions over the footage, no veil: {"text", "at", "punch", "sub"}
i0 = 0
for c in CAPS:
    i0 = find(c["at"], i0); cues.append(max(0, round(WORDS[i0]["start"] - LEAD, 3)))
if CAPS:
    markup.append(f'<div class="capshade clip" data-start="0" data-duration="{END}" data-track-index="30" {ATTR}></div>')
for n, (c, t) in enumerate(zip(CAPS, cues)):
    tu = cues[n + 1] if n + 1 < len(CAPS) else END
    h = cap_html(c["text"], f"bc{n}", t, 0, c.get("keep", False), tu, c.get("punch")).replace('class="capw"', 'class="capw bot"')
    if c.get("sub"):
        h = h.replace('<div class="cap ', f'<div class="capsub" id="bc{n}-s">{esc(c["sub"])}</div><div class="cap ')
        OPS.append({"k": "soft", "s": f"#bc{n}-s", "t": t})
    markup.append(f'<div id="bc{n}" class="fg caplayer clip" data-start="{t}" data-duration="{round(tu - t, 3)}" data-track-index="{31 + n % 2}" {ATTR}>{h}</div>')
    EV.append({"t": t, "type": "cap"})
if CFG.get("marks"):                                            # otis.json "marks": the two status marks (logo, MagSafe) that switch on the spoken word: [cue, "logo"|"mag"|"both", "on"|"off"|"pulse"]
    APPLE = re.search(r"<path.*?/>", (P / "assets/img/apple.svg").read_text()).group(0)
    MAG = '<path d="M3 8.2h18a2 2 0 0 1 2 2v5.6a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2v-5.6a2 2 0 0 1 2-2z" fill="none" stroke="#fff" stroke-width="1.7"/>' + "".join(f'<circle cx="{x}" cy="13" r="1.15" fill="#fff"/>' for x in (5, 8.5, 12, 15.5, 19))
    svg = lambda body, cls: f'<svg class="{cls}" viewBox="0 0 24 26">{body}</svg>'
    first = None; i0 = 0
    for ph, who, st in CFG["marks"]:
        i0 = find(ph, i0); t = round(WORDS[i0]["start"] - LEAD, 3)
        if first is None:
            first = t
            OPS.append({"k": "pop", "s": "#marks", "t": round(t - 0.3, 3), "d": 0.3})
        for w in ("logo", "mag") if who == "both" else (who,):
            m, lit = f"#mk-{w}", f"#mk-{w} .lit"
            if st == "on":
                OPS.extend([{"k": "to", "s": lit, "t": t, "d": 0.16, "e": "power2.out", "v": {"opacity": 1}}, {"k": "to", "s": m, "t": t, "d": 0.12, "e": "sine.out", "v": {"scale": 1.14, "y": 0}}, {"k": "to", "s": m, "t": round(t + 0.12, 3), "d": 0.24, "e": "sine.inOut", "v": {"scale": 1}}])
            elif st == "off" and w == "logo":                   # flickers out, like a lamp
                OPS.extend([{"k": "set", "s": lit, "t": round(t + dt, 3), "v": {"opacity": o}} for dt, o in ((0, 0.2), (0.08, 0.9), (0.15, 0.1), (0.24, 0.6), (0.3, 0))])
            elif st == "off":                                   # pulled out
                OPS.extend([{"k": "to", "s": lit, "t": t, "d": 0.14, "e": "power2.in", "v": {"opacity": 0}}, {"k": "to", "s": m, "t": t, "d": 0.2, "e": "power2.out", "v": {"y": 8, "scale": 0.92}}])
            else:
                OPS.extend([{"k": "to", "s": m, "t": t, "d": 0.14, "e": "sine.out", "v": {"scale": 1.2}}, {"k": "to", "s": m, "t": round(t + 0.14, 3), "d": 0.3, "e": "sine.inOut", "v": {"scale": 1}}])
        EV.append({"t": t, "type": "mark"})
    markup.append(f'<div class="fg caplayer clip" data-start="{round(first - 0.3, 3)}" data-duration="{round(END - first + 0.3, 3)}" data-track-index="33" {ATTR}><div id="marks">'
                  + "".join(f'<div class="mk" id="mk-{w}">{svg(b, "dim")}{svg(b, "lit")}</div>' for w, b in (("logo", f'<g fill="#fff" transform="translate(0 1)">{APPLE}</g>'), ("mag", MAG))) + "</div></div>")
CSS, JS = (KIT / "otis.css").read_text() + EXTRA_CSS, (KIT / "otis.js").read_text()
if V2:                                                          # the glow word is macOS's New York italic
    sf, dst = Path("/System/Library/Fonts/NewYorkItalic.ttf"), P / "assets/fonts/NewYorkItalic.ttf"   # copied for the local render only (git-ignored)
    if sf.exists() and not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True); dst.write_bytes(sf.read_bytes())
    if dst.exists():
        CSS = '@font-face { font-family: "OTX"; src: url("assets/fonts/NewYorkItalic.ttf"); font-weight: 400 1000; font-style: italic; }\n' + CSS
dur_of = lambda p: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)
mix = []
for rel, aid, grp, vol in ((VOICE, "vo", "voiceover", 1), ("assets/sfx/sfx.wav", "sfx", "sfx", 1), ("assets/music/bed.wav", "music", "music", CFG.get("musicVolume", 0.2))):
    if rel and (P / rel).exists() and not WIN:
        mix.append(f'      <audio id="{aid}" src="{rel}" data-start="0" data-duration="{min(dur_of(P / rel), END):.3f}" data-track-index="{10 + len(mix)}" data-volume="{vol}" data-audio-group="{grp}"></audio>')
VARS = "".join(f"{k}:{v};" for k, v in CFG.get("vars", {}).items())
NL = "\n"
(P / "index.html").write_text(f'''<!doctype html>
<html lang="en" data-resolution="{"portrait" if ASPECT == "v" else "landscape"}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #050505; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #050505; }}
{CSS}
    </style>
  </head>
  <body>
    <!-- {esc(CFG.get("title", P.name))}: otis kit (src/hyperframes/kits/otis-kit/assemble.py). Edit build/shotlists, not this file. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="{W}" data-height="{H}">
      <div class="ot{" v2" if V2 else ""}{" vert" if ASPECT == "v" else ""}" style="{VARS}">
{NL.join("        " + m for m in markup)}
      </div>
{NL.join(mix)}
    </div>
    <script>
{JS}
      window.__timelines = window.__timelines || {{}};
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        OTIS(document.getElementById("root"), tl, {json.dumps(sorted(OPS, key=lambda o: o["t"]), separators=(",", ":"), ensure_ascii=False)});
        window.__timelines["main"] = tl;
      }})();
    </script>
  </body>
</html>
''')
EV.sort(key=lambda e: e["t"])
(P / "build/events.json").write_text(json.dumps({"end": END, "aspect": ASPECT, "sections": [[s["id"], s["t"]] for s in sections], "events": EV}, indent=0))
share, memes = {}, [s["t"] for s in shots if s["d"]["type"] in ("meme", "mascot")]
for s in shots:
    share[s["d"]["type"]] = share.get(s["d"]["type"], 0) + s["end"] - s["t"]
print(f"{len(sections)} chapters, {len(shots)} shots, END {END} s, {len(shots) / END * 60:.1f} cuts/min (ref 10-15), {len(memes)} jokes" +
      (f", widest gap {max(b - a for a, b in zip([0] + memes, memes + [END])):.0f} s (ref <= 75)" if memes else ""))
print("  share: " + "  ".join(f"{k} {100 * v / END:.0f}%" for k, v in sorted(share.items(), key=lambda kv: -kv[1])))
used = {}
prev = None
for s in shots:
    src = s["d"].get("src")
    if src and not (src == prev and s["d"].get("in") == "cut"):
        used.setdefault(src, []).append(f"{s['sec']} s{s['k']}")
    prev = src
dup = [f"{Path(k).name} ({', '.join(v)})" for k, v in used.items() if len(v) > 1]
if dup:
    print("  used more than once (rule: every asset once per video): " + "; ".join(dup))
long = [f"{s['sec']} s{s['k']} {s['d']['type']} {s['end'] - s['t']:.1f}s" for s in shots if s["end"] - s["t"] > 8 and not any(s["d"].get(x) for x in ("cam", "spot", "hl", "caps", "over", "focus"))]
if long:
    print("  over 8 s with no cam/spot (ref: nothing still for more than ~4 s): " + "; ".join(long))
if V2:                                                          # the quality bar, measured on the references (refs/README.md, refs/MOTION.md)
    marks = []
    for t in sorted(e["t"] for e in EV if e["t"] <= END):
        if not marks or t - marks[-1] > 0.15:
            marks.append(t)
    live = lambda t: ar_at(t) == "full" or next((s["d"]["type"] in ("meme", "card", "orbit") or s["d"].get("hero") or (s["d"].get("full") and s["d"].get("push", 1.06) != 1) for s in reversed(shots) if s["t"] <= t + 0.001), False)
    still = sorted(((b - a, a) for a, b in zip(marks, marks[1:] + [END]) if b - a > 4 and not live(a)), reverse=True)
    cw_ = sum(len(plain(s["d"]["text"]).split()) for s in shots if s["d"]["type"] == "cap")
    cw_ += sum(len(plain(c["text"] if isinstance(c, dict) else c).split()) for s in shots for c in s["d"].get("caps", []))
    cw_ += sum(len(plain(o["cap"]).split()) for s in shots for o in s["d"].get("over", []) if "cap" in o)
    said = sum(1 for w in WORDS if w["start"] < END)
    plainf = [f"{s['sec']} s{s['k']}" for s in shots if s["d"]["type"] == "float" and not s["d"].get("full") and s["end"] - s["t"] > 2.5
              and not any(s["d"].get(x) for x in ("cam", "spot", "hl", "over", "caps"))]
    ok = lambda good: "ok  " if good else "FAIL"
    print("quality bar")
    print(f"  {ok(len(marks) / END * 60 >= 25)} changes a minute {len(marks) / END * 60:.0f} (ref 25-33)")
    print(f"  {ok(not still)} nothing still over 4 s" + (": " + ", ".join(f"{g:.1f} s from {a:.1f}" for g, a in still[:6]) if still else ""))
    if said:
        print(f"  {ok(cw_ / said <= .33)} captions carry {100 * cw_ / said:.0f}% of the words (<= 30%)")
    print(f"  {ok(not plainf)} every recording over 2.5 s has a move, spot, box or keys" + (": " + ", ".join(plainf) if plainf else ""))
    if END > 60:
        print(f"  {ok(2 <= sum(m < 40 for m in memes) <= 3)} jokes before 0:40: {sum(m < 40 for m in memes)} (2-3)")
