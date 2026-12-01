"""paper kit assembler: shot lists -> section sub-compositions, root index.html, build/events.json.

    python3 src/hyperframes/kits/paper/assemble.py <project_dir>

Project layout (see .claude/skills/paper-mode/edit.md):
    build/paper.json         config: aspect "h" (1920x1080) | "v" (1080x1920), voice (path or null), lead, tail, badge, accent
    build/words.json         word times from explainatory-motion/align.py (only when there is a voice)
    build/shotlists/*.json   one file per chapter, in filename order: {"title": ..., "shots": [shot, ...]}  (+ "dur" when there is no voice)
Writes compositions/<chapter>.html, index.html, build/events.json (every cut and reveal, for the sound pass).

Times. A shot's "at" is a spoken phrase (matched in words.json, searched forward from the previous shot) or a number
(seconds after the chapter start). A shot runs until the next shot starts: every change of shot is a hard cut.
Inside a shot, "at"/"until" is a phrase (searched forward from the shot's cue), "phrase|+0.2", or a number (seconds after the shot start).
"""
import html, json, re, subprocess, sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
P = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
CFG = json.loads((P / "build/paper.json").read_text())
ASPECT = CFG.get("aspect", "h")
V = ASPECT == "v"
W, H = (1080, 1920) if V else (1920, 1080)
VOICE = CFG.get("voice")
WORDS = json.loads((P / "build/words.json").read_text()) if VOICE else []
LEAD, TAIL = CFG.get("lead", 0.05), CFG.get("tail", 0.8)
ACCENT = CFG.get("accent", "#6d70f6")
VARS = CFG.get("vars", {})                       # extra CSS variables on .pm, per video (e.g. one accent for every colour)
CAMI = CFG.get("camIntro", False)                # every ui shot: full frame ~0.5 s, then a quick ease-out zoom to its first cam rect
CLEAN = CFG.get("theme") == "clean"
DESK = CFG.get("desktop")                     # clean theme: real desktop screenshot behind "win" shots
WIN = (160, 72, 1600, 900, 40)                   # Mac window content box x, y, w, h (16:9 like the takes) + title bar height
MIN_PHRASE, PHRASE_W, MAX_WORDS = 1.4, 1700, 5                # clean theme: a phrase card holds >= 1.4 s and fits one line
def text_w(t, px=88):                           # Tinos = Times New Roman metrics; rough per-glyph widths in em
    w = sum(.72 if c.isupper() else .5 if c.isdigit() else .25 if c == " " else .33 if c in ".,:;'!-()" else .49 for c in t)
    return w * px * 1.012
COLORS = {"red": "var(--red)", "blue": "var(--blue)", "green": "var(--green)", "accent": "var(--accent)", "ink": "var(--ink)"}
esc = html.escape
norm = lambda s: re.sub(r"[^a-z0-9$%']", "", str(s).lower().replace("’", "'"))
TOK = [norm(w["text"]) for w in WORDS]


def find(phrase, after=0):
    toks = [t for t in (norm(x) for x in re.sub(r"[*]", "", str(phrase)).split()) if t]
    for i in range(after, len(TOK) - len(toks) + 1):
        if TOK[i:i + len(toks)] == toks:
            return i
    near = " ".join(w["text"] for w in WORDS[after:after + 14])
    raise SystemExit(f"cue not found: {phrase!r}\n  searching from word {after}: {near} ...\n  (use the words as build/words.json spells them, or a number)")


def mark(text):
    """*word* -> accent"""
    return re.sub(r"\*(.+?)\*", r"<b>\1</b>", esc(text))


def probe(rel):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,codec_name:format=duration", "-of", "json", str(P / rel)],
                         capture_output=True, text=True).stdout
    try:
        j = json.loads(out); s = j["streams"][0]
    except Exception:
        raise SystemExit(f"cannot read media: {rel}")
    still = s["codec_name"] in ("png", "mjpeg", "webp", "gif", "bmp") or Path(rel).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
    return s["width"], s["height"], not still, float(j.get("format", {}).get("duration") or 0)


def icon(name):
    if "/" in name or "." in name:
        return f'<img src="{esc(name)}" alt="">'
    f = KIT / "icons" / f"{name}.svg"
    if not f.exists():
        raise SystemExit(f"no icon {name!r}; have: {' '.join(sorted(p.stem for p in (KIT / 'icons').glob('*.svg')))}")
    svg = re.sub(r"<!--.*?-->", "", f.read_text(), flags=re.S)
    svg = re.sub(r'\s(class|width|height)="[^"]*"', "", svg, count=3)
    return f'<span class="svg">{" ".join(svg.split())}</span>'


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
        if s.get("type") == "phrases":                       # a run of phrase cards, each cued by its own words
            for ln in s["lines"]:
                ln = {"text": ln} if isinstance(ln, str) else dict(ln)
                raw.append({"type": "phrase", "color": s.get("color", "red"), "at": ln.get("at", ln["text"]), **ln})
        else:
            raw.append(s)
    first = None
    for k, s in enumerate(raw):
        at = s.get("at", 0 if k == 0 else None)
        if s.get("after") and VOICE:                          # "after": "phrase|+0.2" -> starts when that phrase has been said
            ph, _, off = str(s["after"]).partition("|")
            wi = find(ph, cursor); n = len([t for t in (norm(x) for x in ph.split()) if t])
            t = WORDS[wi + n - 1]["end"] + float(off or 0.1); cursor = wi
            if first is None:
                first = t
            shots.append({"d": s, "t": round(t, 3), "wi": wi, "sec": sec, "k": k})
            continue
        if at is None:
            raise SystemExit(f"{f.name} shot {k}: needs \"at\"")
        if isinstance(at, (int, float)):
            t, wi = (base if first is None else first) + at, cursor
        else:
            if not VOICE:
                raise SystemExit(f"{f.name} shot {k}: phrase cue {at!r} but paper.json has no voice")
            wi = find(at, cursor); t = max(0.0, WORDS[wi]["start"] - LEAD); cursor = wi
        if not shots:
            t = 0.0
        if first is None:
            first = t
        shots.append({"d": s, "t": round(t, 3), "wi": wi, "sec": sec, "k": k})
    app = d.get("app")
    if app:                                                   # chapter app badge: cued on a phrase (or seconds after the chapter start)
        a = app.get("at", 0)
        app = {**app, "t": round(first + a, 3) if isinstance(a, (int, float)) else
               round(max(first, WORDS[find(a, shots[[x["sec"] for x in shots].index(sec)]["wi"])]["start"] - LEAD), 3)}
    sections.append({"id": sec, "title": d.get("title", sec), "t": first, "file": f.name, "app": app})
    if not VOICE:
        base = first + d["dur"]
END = round(WORDS[-1]["end"] + TAIL, 2) if VOICE else round(base, 2)
for a, b in zip(shots, shots[1:] + [None]):
    a["end"] = b["t"] if b else END
    if a["end"] - a["t"] < 0.2:
        raise SystemExit(f"{a['sec']} shot {a['k']} ({a['d'].get('type')}) is {a['end'] - a['t']:.2f} s long: cues out of order?")
for a, b in zip(sections, sections[1:] + [None]):
    a["end"] = b["t"] if b else END

EV, VID = [], [0]
ERR = []                                         # clean-theme rule breaks, reported together at the end
USED = {}                                        # clean theme: src -> [(from, to, sid)], no recording range shown twice


def ledger(src, frm, dur, sid):
    if not CLEAN or not probe(src)[2]:
        return
    for a, b, o in USED.get(src, []):
        if frm < b - 0.05 and a < frm + dur - 0.05:
            ERR.append(f"{sid}: {src} {frm:.1f}-{frm + dur:.1f} s repeats {o} ({a:.1f}-{b:.1f} s)")
    USED.setdefault(src, []).append((frm, frm + dur, sid))


def build(sh):
    """one shot -> (wrapper html, sibling <video> html, ops). Times in ops are absolute; made chapter-local later."""
    d, t0, t1 = sh["d"], sh["t"], sh["end"]
    sid = f"{sh['sec']}-s{sh['k']}"
    ops, vids, typ = [], [], d["type"]

    def at(v, default):
        if v is None:
            return default
        if isinstance(v, (int, float)):
            return round(t0 + v, 3)
        ph, _, off = str(v).partition("|")
        return round(max(t0, WORDS[find(ph, sh["wi"])]["start"] - LEAD + (float(off) if off else 0)), 3) if VOICE else t0

    def op(k, s, t, **kw):
        ops.append({"k": k, "s": s, "t": t, **kw}); return t

    def video(rel, cls, style, frm=0, vid=""):
        VID[0] += 1
        ledger(rel, frm, t1 - t0, sid)
        vids.append(f'<video id="{sid}-v{vid}" class="clip media {cls}" style="{style}" src="{esc(rel)}" muted playsinline data-start="@{t0}@" '
                    f'data-duration="{round(t1 - t0, 3)}" data-media-start="{frm}" data-track-index="{20 + VID[0] % 4}"></video>')

    def cover(rel, bx=0, by=0, bw=W, bh=H):
        sw, sh_, isv, _ = probe(rel)
        s0 = max(bw / sw, bh / sh_)
        return sw, sh_, isv, s0, bx + (bw - sw * s0) / 2, by + (bh - sh_ * s0) / 2

    inner, cls, style = "", typ, ""
    lines = None
    JOIN = {"with", "and", "but", "so", "that", "because", "of", "to", "for", "in", "on", "while", "than", "which", "the", "a"}
    if typ == "phrase" and d.get("auto"):                 # clean theme: the caption IS the spoken words, verbatim, from the cue,
        blue = {norm(b) for b in d.get("blue", [])}       # in one-line chunks that slide up as the voice reaches them (user 11-11)
        lines, cur, j = [], [], sh["wi"]
        while j < len(WORDS) and WORDS[j]["start"] < t1 - 0.08:
            w = WORDS[j]["text"]
            if cur and text_w(" ".join(cur + [w])) > PHRASE_W:       # full: break before a natural joining word, not mid-phrase
                cut = next((i for i in range(len(cur) - 1, 2, -1) if norm(cur[i]) in JOIN and len(cur) - i <= 5), len(cur))
                lines.append(cur[:cut]); cur = cur[cut:]
            elif cur and len(cur) >= MAX_WORDS:                       # user 11-11: at most 5 words on screen at a time
                cut = next((i for i in range(len(cur) - 1, 1, -1) if norm(cur[i]) in JOIN and len(cur) - i <= 2), len(cur))
                lines.append(cur[:cut]); cur = cur[cut:]
            elif cur and (len(cur) >= 3 and cur[-1][-1] in ".?!;:" or len(cur) >= 4 and cur[-1][-1] == ","):
                lines.append(cur); cur = []
            cur.append(w); j += 1
        if cur:
            lines.append(cur)
        # start time of each line = its first word
        starts, k = [], sh["wi"]
        for ln in lines:
            starts.append(max(t0, WORDS[k]["start"] - LEAD)); k += len(ln)
        fmt = lambda ln: " ".join(f"*{w}*" if norm(w) in blue else w for w in ln[:-1] + [ln[-1].rstrip(".,;:")])
        lines = [(round(st, 3), fmt(ln)) for st, ln in zip(starts, lines)]
        d = {**d, "text": lines[0][1]}
    if typ == "phrase":
        cls = "phrase" + (" mute" if d.get("mute") else "") + (" row" if d.get("iconSide") == "left" else "")
        style = f"--c:{COLORS.get(d.get('color', 'red'), d.get('color'))}"
        ics = d.get("icons") or ([d["icon"]] if d.get("icon") else [])
        if ics:
            if all(isinstance(i, dict) for i in ics):         # numbered step cards: name on top, logo under it
                inner += '<div class="ic steps">' + "".join(
                    f'<div class="st"><i class="n">{i.get("step", k + 1)}</i><span class="lb">{esc(i.get("label", ""))}</span><img src="{esc(i["src"])}" alt=""></div>'
                    for k, i in enumerate(ics)) + "</div>"
            else:
                inner += '<div class="ic">' + "".join(icon(i) if "/" not in i and "." not in i else
                                                      f'<img src="{esc(i)}"{" class=glyph" if i.endswith(".svg") else ""} alt="">' for i in ics) + "</div>"
            if len(ics) > 1:
                op("pop", f"#{sid} .ic > *", at(d.get("iconsAt"), t0 + 0.05), st=d.get("stagger", 0.18))
        def tx(text):
            h = mark(text)
            if CLEAN and (P / "assets/img/icons/apple.svg").exists():   # user 11-11: the Apple logo next to "Mac"
                h = re.sub(r"\b(Mac(?:Book)?)\b", r'<img class="inl" src="assets/img/icons/apple.svg" alt="">\1', h)
            return h
        if lines and len(lines) > 1:                      # several lines in one card: stacked in one slot, each slides up in turn
            inner += '<div class="txs">' + "".join(f'<div class="tx tl{k}">{tx(t)}</div>' for k, (_, t) in enumerate(lines)) + "</div>"
            for k, (st, _) in enumerate(lines[1:], 1):
                op("to", f"#{sid} .tl{k - 1}", st, v={"opacity": 0, "y": -40}, d=0.16)
                op("rise", f"#{sid} .tl{k}", st, y=46, d=0.22)
        else:
            inner += f'<div class="tx">{tx(d["text"])}</div>'
        if t0 > 0 and d.get("fade", True):                  # the ref's cards cut hard but the line itself comes up in a few frames
            op("rise", f"#{sid} " + (".tl0" if lines and len(lines) > 1 else ".tx"), t0, y=46 if CLEAN else 10, d=0.22 if CLEAN else 0.14)   # only line 1: the others wait for their words   # clean: each new line slides up
        if CLEAN:
            plain = max((re.sub(r"[*]", "", t) for _, t in lines), key=text_w) if lines else re.sub(r"[*]", "", d["text"])
            said = [norm(w) for w in re.sub(r"[*]", "", lines[0][1] if lines else d["text"]).split()[:2]]
            if VOICE and isinstance(d.get("at"), str) and TOK[sh["wi"]:sh["wi"] + len(said)] != said:
                ERR.append(f"{sid}: phrase \"{plain}\" starts before its words are said (cue {d['at']!r}): cue it at its own first words")
            if "\n" in plain or text_w(plain) > PHRASE_W:
                ERR.append(f"{sid}: phrase \"{plain}\" is ~{text_w(plain):.0f} px, wider than one line ({PHRASE_W})")
            if t1 - t0 < MIN_PHRASE:
                ERR.append(f"{sid}: phrase \"{plain}\" holds only {t1 - t0:.2f} s (min {MIN_PHRASE})")
        if t1 - t0 > 3.2:
            print(f"  ! {sid}: phrase card holds {t1 - t0:.1f} s (\"{d['text']}\") - a card should not outlast its phrase")

    elif typ == "ui":
        win = d.get("win")
        if win:                                             # a Mac window on the real desktop: the recording fills the content box
            if not DESK:
                raise SystemExit(f"{sid}: \"win\" needs paper.json \"desktop\"")
            wx, wy, ww, wh, tb = WIN
            sw, sh_, isv, s0, ox, oy = cover(d["src"], wx, wy + tb, ww, wh)
            dark = " dark" if d.get("winDark") else ""
            vids.append(f'<div id="{sid}-desk" class="clip deskwin" data-start="@{t0}@" data-duration="{round(t1 - t0, 3)}" data-track-index="19">'
                        f'<img class="desk" src="{esc(DESK)}" alt=""><div class="win" style="left:{wx}px;top:{wy}px;width:{ww}px;height:{wh + tb}px">'
                        f'<div class="tb{dark}" style="height:{tb}px"><span class="tl"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i>'
                        f'<i style="background:#28c840"></i></span>{esc(win)}</div></div></div>')
        elif d.get("frame"):                                # the whole recording as one rounded widget on the paper
            sw, sh_, isv, s0, ox, oy = cover(d["src"], 60, 34, W - 120, H - 68)
        else:
            sw, sh_, isv, s0, ox, oy = cover(d["src"])
        box = f"left:{ox:.1f}px;top:{oy:.1f}px;width:{sw * s0:.1f}px;height:{sh_ * s0:.1f}px"
        fr = lambda r: (ox + r[0] * s0, oy + r[1] * s0, r[2] * s0, r[3] * s0)      # source px -> frame px
        spots = ""
        for j, sp in enumerate(d.get("spot", [])):
            x, y, w, h = fr(sp["rect"])
            spots += f'<div class="spot" id="{sid}-sp{j}" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;--dim:{sp.get("dim", .85)};border-radius:{sp.get("r", 14)}px"></div>'
            ta = at(sp.get("at"), t0)
            if CAMI and d.get("cam"):
                ta = max(ta, round(t0 + 0.85, 3))                # after the intro zoom has landed
            op("fade", f"#{sid}-sp{j}", ta, d=0.35)
            EV.append({"t": ta, "type": "spot"})
            if sp.get("until") is not None:
                op("out", f"#{sid}-sp{j}", at(sp["until"], t1))
        if isv:
            video(d["src"], "inwin" if win else "framed" if d.get("frame") else "", f"{box};transform-origin:{-ox:.1f}px {-oy:.1f}px", d.get("from", 0))
            inner = f'<div class="camo" id="{sid}-cam">{spots}</div>'
        else:
            cls += " still" + (" inwin" if win or d.get("frame") else "")
            inner = f'<div class="camo" id="{sid}-cam"><img class="media{" framed" if d.get("frame") else ""}" src="{esc(d["src"])}" style="{box}" alt="">{spots}</div>'
        fc = d.get("focus")
        if fc:                                              # one row cut out, enlarged and centred over a blurred copy of the frame
            if isv:
                raise SystemExit(f"{sid}: \"focus\" works on a still: grab the frame (ffmpeg -ss T -frames:v 1) and use the png")
            x, y, w, h = fr(fc["rect"]); k = min(fc.get("width", 1500) / w, H * .5 / h)
            inner += (f'<div class="focus" id="{sid}-fc"><img class="fbg" src="{esc(d["src"])}" style="{box}" alt="">'
                      f'<div class="fwin" id="{sid}-fw" style="left:{(W - w * k) / 2:.1f}px;top:{(H - h * k) / 2:.1f}px;width:{w * k:.1f}px;height:{h * k:.1f}px">'
                      f'<img src="{esc(d["src"])}" style="left:{-(x - ox) * k:.1f}px;top:{-(y - oy) * k:.1f}px;width:{sw * s0 * k:.1f}px;height:{sh_ * s0 * k:.1f}px" alt=""></div></div>')
            tf = at(fc.get("at"), t0)
            op("fade", f"#{sid}-fc", tf, d=0.3); op("pop", f"#{sid}-fw", tf, d=0.45); EV.append({"t": tf, "type": "focus"})
        for j, leg in enumerate(d.get("cam", [])):
            if leg.get("rect", "full") == "full":
                z, tx, ty = 1, 0, 0
            else:
                x, y, w, h = fr(leg["rect"]); pad = leg.get("pad", 1.5)
                z = leg.get("zoom") or max(1, min(W / (w * pad), H / (h * pad), 4))
                tx = min(0, max(W - W * z, W / 2 - (x + w / 2) * z)); ty = min(0, max(H - H * z, H / 2 - (y + h / 2) * z))
            ta = at(leg.get("at"), t0)
            if CAMI and j == 0 and leg.get("rect", "full") != "full":
                ta = max(ta, round(t0 + d.get("hold", 0.5), 3))  # the full screen first, then the zoom
            sel = f"#{sid}-cam" + (f", #{sid}-v" if isv else "") + (f", #{sid}-desk" if win else "")
            if ta <= t0 + 0.01:
                op("camset", sel, t0, x=round(tx, 1), y=round(ty, 1), z=round(z, 4))
            else:
                op("cam", sel, ta, x=round(tx, 1), y=round(ty, 1), z=round(z, 4), d=leg.get("dur", 0.35 if CAMI else 0.7),
                   **({"e": "power2.out"} if CAMI else {})); EV.append({"t": ta, "type": "cam"})

    elif typ == "proof":
        sw, sh_, isv, s0, ox, oy = cover(d["src"])
        if d.get("fit") == "contain" and isv:              # a cropped recording on the paper (e.g. one panel of a screen take)
            cls += " fit fitv"; s1 = min(W * .86 / sw, H * .84 / sh_)
            video(d["src"], "fitv", f"left:{(W - sw * s1) / 2:.1f}px;top:{(H - sh_ * s1) / 2:.1f}px;width:{sw * s1:.1f}px;height:{sh_ * s1:.1f}px", d.get("from", 0))
        elif d.get("fit") == "contain" and not isv:
            cls += " fit"; s1 = min(W * .86 / sw, H * .84 / sh_)
            inner = f'<img class="media" src="{esc(d["src"])}" style="left:{(W - sw * s1) / 2:.1f}px;top:{(H - sh_ * s1) / 2:.1f}px;width:{sw * s1:.1f}px;height:{sh_ * s1:.1f}px" alt="">'
        else:
            box = f"left:{ox:.1f}px;top:{oy:.1f}px;width:{sw * s0:.1f}px;height:{sh_ * s0:.1f}px"
            if isv:
                video(d["src"], "pf", box, d.get("from", 0))       # pf: the per-video grade (paper.json vars --proof-filter)
            else:
                cls += " still"; inner = f'<img class="media pf" src="{esc(d["src"])}" style="{box}" alt="">'
            if d.get("push", 1.05) != 1:
                op("push", f"#{sid}-v" if isv else f"#{sid} img.media", t0, z=d.get("push", 1.05), d=round(t1 - t0, 3))

    elif typ == "appcard":                                  # end of an app's chapter: icon, name, price pill, "link in description"
        cls = "appcard"
        inner = (f'<div class="acard" id="{sid}-ac"><img class="ai" src="{esc(d["icon"])}" alt=""><div class="an">{esc(d["name"])}</div>'
                 + (f'<div class="ap" id="{sid}-ap">{esc(d["price"])}</div>' if d.get("price") else "")
                 + f'<div class="al" id="{sid}-al">{icon("link")}{esc(d.get("sub", "link in description"))}</div></div>')
        EV.append({"t": op("rise", f"#{sid}-ac", t0, y=30, d=0.4), "type": "reveal"})
        if d.get("price"):
            op("pop", f"#{sid}-ap", t0 + 0.25)
        op("rise", f"#{sid}-al", t0 + 0.4, y=14, d=0.35)

    elif typ == "bars":                                     # SMPTE colour bars, the "there is no such option" gag
        rows = [(0, 67, ["#c0c0c0", "#c0c000", "#00c0c0", "#00c000", "#c000c0", "#c00000", "#0000c0"]),
                (67, 8, ["#0000c0", "#131313", "#c000c0", "#131313", "#00c0c0", "#131313", "#c0c0c0"]),
                (75, 25, ["#00214c", "#ffffff", "#32006a", "#131313", "#090909", "#1d1d1d"])]
        for top, hh, cols in rows:
            inner += "".join(f'<i style="left:{100 * j / len(cols):.3f}%;top:{top}%;width:{100 / len(cols) + .05:.3f}%;height:{hh}%;background:{c}"></i>' for j, c in enumerate(cols))

    elif typ == "panel":
        cls = "pshot" + (" ref" if d.get("ref") else ""); inner = '<div class="curve"></div>'
        badge = d.get("badge", CFG.get("badge"))
        if badge:
            inner += (f'<div class="badge{"" if badge.get("img") else " noimg"}">' + (f'<img src="{esc(badge["img"])}" alt="">' if badge.get("img") else "") + f'{esc(badge["name"])}</div>')
        else:
            cls += " nobadge"
        tile = d.get("tile")
        if tile:
            if V and len(d.get("cards", [])) > 1:
                raise SystemExit(f"{sid}: in 9:16 a panel with a tile holds one card (two do not fit above the tile); drop the tile or a card")
            cls += " tiled"; isv = probe(tile["src"])[2]
            inner += f'<div class="tile{" v" if isv else ""}" id="{sid}-tile">' + ("" if isv else f'<img src="{esc(tile["src"])}" alt="">') + "</div>"
            if isv:
                x, y, w, h = (W / 2 - 260, H - 850, 520, 350) if V else (W - 450, H / 2 - 250, 390, 560)
                video(tile["src"], "tilev", f"left:{x}px;top:{y}px;width:{w}px;height:{h}px", tile.get("from", 0))
            op("rise", f"#{sid}-tile" + (f", #{sid}-v" if isv else ""), at(tile.get("at"), t0 + 0.1), d=0.5)
        cards = ""
        op("rise", f"#{sid} .panel", t0, y=22, d=0.4)
        cl = d.get("cards", [])
        if any(c["kind"] == "video" for c in cl):              # card geometry for the video card (a sibling <video> laid over it)
            if V or tile:
                raise SystemExit(f"{sid}: a video card needs 16:9 and no tile")
            px0, py0, pw, ph, gap = (84, 196, W - 168, H - 296, 34) if d.get("ref") else (60, 60, W - 120, H - 120, 40)
            gs = [c.get("grow", 1) for c in cl]; unit = (pw - gap * (len(cl) - 1)) / sum(gs)
            xs = [px0 + sum(gs[:i]) * unit + gap * i for i in range(len(cl))]
        for ci, c in enumerate(d.get("cards", [])):
            cid = f"{sid}-c{ci}"; kind = c["kind"]; ct = at(c.get("at"), t0 + 0.12 + ci * 0.14)
            body = ""
            head = (f'<div class="lb">{esc(c["label"])}</div>' if c.get("label") else "") + (f'<h3>{mark(c["title"])}</h3>' if c.get("title") else "")
            if kind == "option":
                for ri, r in enumerate(c.get("rows", [])):
                    body += f'<div class="rw" id="{cid}-r{ri}"><span class="ch">{icon(r.get("icon", "check"))}</span>{mark(r["text"])}</div>'
                    EV.append({"t": op("rise", f"#{cid}-r{ri}", at(r.get("at"), ct + 0.3 + ri * 0.13), y=16, d=0.35), "type": "row"})
                op("rise", f"#{cid}", ct)
            elif kind == "pills":
                rows = c["rows"]
                for ri, r in enumerate(rows):
                    r = {"text": r} if isinstance(r, str) else r
                    body += f'<div class="pl" id="{cid}-r{ri}"><span class="dot">{icon(r.get("icon", "arrow-right"))}</span><span class="t">{mark(r["text"])}</span></div>'
                    rt = op("rise", f"#{cid}-r{ri}", at(r.get("at"), ct + ri * 0.16), y=20, d=0.4); EV.append({"t": rt, "type": "row"})
                    if c.get("payoff", True) and ri == len(rows) - 1:           # the last pill fills with the accent: the answer
                        pt = at(r.get("payAt"), rt + 0.45)
                        PAY = "#141210" if CLEAN else ACCENT
                        op("to", f"#{cid}-r{ri}", pt, v={"backgroundColor": PAY, "color": "#ffffff"}, d=0.3)
                        op("to", f"#{cid}-r{ri} .dot", pt, v={"backgroundColor": "#ffffff", "color": PAY}, d=0.3); EV.append({"t": pt, "type": "reveal"})
                head = ""
            elif kind == "verdict":
                g = c["good"]
                lg = (f'<div class="lg">' + (f'<img src="{esc(g["logo"])}" alt="">' if g.get("logo") else "") + f'{esc(g.get("logoText", ""))}</div>') if g.get("logo") or g.get("logoText") else ""
                body = f'<div class="vg" id="{cid}-g"><span class="mk ok">{icon("check")}</span><div class="vt">{mark(g["text"])}</div>{lg}</div><div class="vcol">'
                gt = op("rise", f"#{cid}-g", at(g.get("at"), ct)); op("pop", f"#{cid}-g .mk", gt + 0.12); EV.append({"t": gt, "type": "reveal"})
                for bi, b in enumerate(c.get("bad", [])):
                    b = {"text": b} if isinstance(b, str) else b
                    ok = b.get("ok")
                    body += f'<div class="vb" id="{cid}-b{bi}"><span class="mk {"ok sm" if ok else "no"}">{icon("check" if ok else "x")}</span><div class="vt">{mark(b["text"])}</div></div>'
                    bt = op("rise", f"#{cid}-b{bi}", at(b.get("at"), ct + 0.5 + bi * 0.25)); op("pop", f"#{cid}-b{bi} .mk", bt + 0.1); EV.append({"t": bt, "type": "row"})
                body += "</div>"; head = ""
            elif kind == "stat":
                body = f'<div class="num" id="{cid}-n"></div>' + (f'<div class="sub">{esc(c["sub"])}</div>' if c.get("sub") else "")
                nt = at(c.get("countAt"), ct + 0.3)
                op("count", f"#{cid}-n", nt, to=c["value"], pre=c.get("pre", ""), suf=c.get("suf", ""), dp=c.get("dp", 0), **({"from": c["from"]} if "from" in c else {}))
                EV.append({"t": nt, "type": "count"})
                if c.get("bars"):
                    mx = max(c["bars"])
                    body += '<div class="bars2">' + "".join(f'<i style="height:{100 * b / mx:.1f}%"></i>' for b in c["bars"]) + "</div>"
                    op("bars", f"#{cid} .bars2 i", nt)
                if c.get("chip"):
                    body += f'<div class="chip" id="{cid}-ch">{mark(c["chip"])}</div>'; op("rise", f"#{cid}-ch", at(c.get("chipAt"), nt + 0.9), y=14)
                op("rise", f"#{cid}", ct)
            elif kind == "reveal":
                lg = (f'<div class="lg" id="{cid}-lg">' + (f'<img src="{esc(c["logo"])}" alt="">' if c.get("logo") else "") + f'{esc(c.get("logoText", ""))}</div>') if c.get("logo") or c.get("logoText") else ""
                ws = c["text"].split()
                body = lg + '<div class="hl">' + "".join(f"<span>{esc(w)}{' ' if i < len(ws) - 1 else ''}</span>" for i, w in enumerate(ws)) + "</div>"
                if lg:
                    op("rise", f"#{cid}-lg", ct)
                EV.append({"t": op("words", f"#{cid} .hl span", at(c.get("textAt"), ct + 0.25), st=c.get("stagger", 0.1)), "type": "reveal"}); head = ""
            elif kind == "model":                                # a model/app card: big logo, name, one line under it
                body = (f'<div class="lg"><img src="{esc(c["logo"])}" alt=""></div>' if c.get("logo") else "") + \
                       f'<div class="nm">{mark(c["name"])}</div>' + (f'<div class="sb">{mark(c["sub"])}</div>' if c.get("sub") else "")
                EV.append({"t": op("rise", f"#{cid}", ct, y=26, d=0.45), "type": "row"}); head = ""
            elif kind == "video":                                # a recording filling a big card
                head = ""
                video(c["src"], "cardv", f"left:{xs[ci]:.1f}px;top:{py0}px;width:{gs[ci] * unit:.1f}px;height:{ph}px", c.get("from", 0), ci)
                EV.append({"t": op("rise", f"#{cid}, #{sid}-v{ci}", ct, y=26, d=0.45), "type": "row"})
            elif kind == "image":                                # a picture filling the card, slow push
                body = f'<img class="fill" src="{esc(c["src"])}" alt="">'; head = ""
                EV.append({"t": op("rise", f"#{cid}", ct, y=26, d=0.45), "type": "row"})
                op("push", f"#{cid} img.fill", ct, z=c.get("push", 1.08), d=round(t1 - ct, 3))
            else:
                raise SystemExit(f"{sid}: unknown card kind {kind!r}")
            grow = f' style="flex-grow:{c["grow"]}"' if c.get("grow") else ""
            cards += f'<div class="card {kind}{" stack" if c.get("stack") else ""}" id="{cid}"{grow}>{head}{body}</div>'
        inner += f'<div class="panel">{cards}</div>'
    elif typ == "term":                                     # an animated Claude Code session in a Mac window: no recording, every row is HTML
        # d.panes = [{title, lines:[{k, text, at, sub, d}], status:[{at, html}]}] (or the pane's keys on d itself for one window).
        # k: type (user prompt, typed out) | tool (● Name(arg) + ⎿ sub) | out (● answer) | spin (✻ orange) | note (dim) | raw (html, monospace)
        panes = d.get("panes") or [d]
        cls = "term"; gap = 44; n = len(panes)
        pw = (W - 2 * 90 - gap * (n - 1)) / n
        TT = 124; ph = H - TT - 46                     # top leaves room for the chapter corner badge
        for pi, pn in enumerate(panes):
            pid = f"{sid}-p{pi}"; rows = ""; auto = t0 + 0.25
            for li, ln in enumerate(pn.get("lines", [])):
                lid, k, tx = f"{pid}-l{li}", ln.get("k", "out"), ln.get("text", "")
                if k == "type":
                    body = f'<span class="pr">&gt;</span><span class="tt" data-full="{esc(tx)}"></span>'
                elif k == "tool":
                    nm, _, arg = tx.partition("(")
                    body = f'<span class="dot g">●</span><b>{esc(nm)}</b>' + (f'<span class="arg">({esc(arg)}</span>' if arg else "")
                    if ln.get("sub"):
                        body += f'<div class="sub">⎿&nbsp; {esc(ln["sub"])}</div>'
                elif k == "out":
                    body = f'<span class="dot w">●</span><span>{mark(tx)}</span>'
                elif k == "spin":
                    body = f'<span class="sp">✻</span><span>{esc(tx)}</span>'
                elif k == "raw":
                    body = tx
                else:
                    body = esc(tx)
                rows += f'<div class="tr {k}" id="{lid}">{body}</div>'
                ta = at(ln.get("at"), auto)
                if k == "type":
                    dd = ln.get("d", min(1.6, 0.035 * len(tx) + 0.2))
                    op("fade", f"#{lid}", ta, d=0.01); op("type", f"#{lid} .tt", ta, d=dd)
                    EV.append({"t": ta, "type": "typing", "d": dd}); auto = ta + dd + 0.35
                else:
                    op("rise", f"#{lid}", ta, y=12, d=0.25); auto = ta + 0.45
            st = pn.get("status") or []
            st = [{"html": st}] if isinstance(st, str) else st
            stat = "".join(f'<div class="ts" id="{pid}-s{j}">{s["html"]}</div>' for j, s in enumerate(st))
            for j, s in enumerate(st):
                ts = at(s.get("at"), t0)
                if ts > t0 + 0.01:
                    op("fade", f"#{pid}-s{j}", ts, d=0.2)
                    if j:
                        op("out", f"#{pid}-s{j - 1}", ts, d=0.15)
                else:
                    op("fade", f"#{pid}-s{j}", t0, d=0.01)
            inner += (f'<div class="twin" id="{pid}" style="left:{90 + pi * (pw + gap):.0f}px;top:{TT}px;width:{pw:.0f}px;height:{ph}px">'
                      f'<div class="ttb"><span class="tlt"><i></i><i></i><i></i></span>{esc(pn.get("title", "claude — ~/my-app"))}</div>'
                      f'<div class="tbody">{rows}</div><div class="tin"><span class="pr">&gt;</span><i class="cur"></i></div><div class="tst">{stat}</div></div>')
            if n > 1:
                op("rise", f"#{pid}", t0 + 0.12 * pi, y=40, d=0.4)
        if d.get("zoom"):                                   # push in on one pane / the status bar: {"at": cue, "to": "status"|"body", "z": 1.8}
            zm = d["zoom"]; z = zm.get("z", 1.8)
            tx_ = 80 - 90 * z if zm.get("to") == "status" else W / 2 - (90 + pw / 2) * z; ty_ = H / 2 - (TT + (ph - 40 if zm.get("to") == "status" else ph / 2)) * z
            op("cam", f"#{sid} .twins", at(zm.get("at"), t0 + 1), x=round(tx_, 1), y=round(ty_, 1), z=z, d=0.6, e="power2.inOut")
            EV.append({"t": at(zm.get("at"), t0 + 1), "type": "cam"})
        inner = f'<div class="twins n{n}">{inner}</div>'

    elif typ == "mock":                                     # a hand-built HTML fragment (browser, phone, emulator mock) + cued ops on its parts
        cls = "mock"; inner = (P / d["src"]).read_text()
        for o in d.get("ops", []):
            kw = {k: v for k, v in o.items() if k not in ("k", "s", "at")}
            ta = at(o.get("at"), t0)
            op(o["k"], f"#{sid} {o['s']}", ta, **kw)
            if o.get("ev"):
                EV.append({"t": ta, "type": o["ev"]})

    else:
        raise SystemExit(f"{sid}: unknown shot type {typ!r}")

    for oi, o in enumerate(d.get("over", [])):               # overlays: keycaps, a logo pill, a caption
        oid = f"{sid}-o{oi}"
        if "keys" in o:
            inner += f'<div class="keys" id="{oid}">{esc(o["keys"])}</div>'
        elif "tag" in o:                                     # small white model tag, top left
            inner += f'<div class="mtag{" r" if o.get("side") == "right" else ""}{" inwin" if d.get("win") else ""}" id="{oid}">' + (f'<img src="{esc(o["logo"])}" alt="">' if o.get("logo") else "") + f'{esc(o["tag"])}</div>'
        elif "emoji" in o:                                   # a big emoji at x,y (frame px, its centre), e.g. a pointing finger
            inner += (f'<div class="emo" id="{oid}" style="left:{o["x"]}px;top:{o["y"]}px;font-size:{o.get("size", 140)}px;'
                      f'transform:translate(-50%,-50%) rotate({o.get("rot", 0)}deg)">{esc(o["emoji"])}</div>')
        elif "pill" in o:
            inner += f'<div class="lpill" id="{oid}">' + (f'<img src="{esc(o["logo"])}" alt="">' if o.get("logo") else "") + f'{esc(o["pill"])}</div>'
        else:
            inner += f'<div class="cap" id="{oid}">{esc(o["cap"])}</div>'
        op("fade", f"#{oid}", at(o.get("at"), t0), d=0.25)
        if o.get("until") is not None:
            op("out", f"#{oid}", at(o["until"], t1))
    EV.append({"t": t0, "type": "cut", "shot": typ})
    wrap = (f'<div id="{sid}" class="shot clip {cls}"{f" style={chr(34)}{style}{chr(34)}" if style else ""} data-start="@{t0}@" data-duration="{round(t1 - t0, 3)}" '
            f'data-track-index="{2 + sh["k"] % 2}" data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion>{inner}</div>')
    return wrap, vids, ops


# ================================================================ write the chapters + the root
CSS, JS = (KIT / "paper.css").read_text(), (KIT / "paper.js").read_text()
(P / "compositions").mkdir(exist_ok=True)
hosts = []
for si, sec in enumerate(sections):
    markup, ops = [], []
    for sh in (s for s in shots if s["sec"] == sec["id"]):
        w, v, o = build(sh)
        markup += v + [w]; ops += o
    app = sec.get("app")
    if app:                                                   # intro badge (bottom centre) on the name, then the corner badge to the chapter end
        b = f'<img src="{esc(app["icon"])}" alt=""><span>{esc(app["name"])}</span>'
        bi = (f'<img src="{esc(app["icon"])}" alt=""><span class="tx"><span>{esc(app["name"])}</span><span class="sz">{esc(app["size"])}</span></span>'
              if app.get("size") else b)                     # the intro badge can carry a second line (the app's size)
        markup += [f'<div class="appbw" id="{sec["id"]}-abw"><div class="appb intro" id="{sec["id"]}-abi">{bi}</div></div>',
                   f'<div class="appb corner" id="{sec["id"]}-abc">{b}</div>']
        t2 = round(app["t"] + app.get("hold", 2.5), 3)
        if app.get("intro") is False:                         # small corner badge only, on its cue (no big bottom-centre intro)
            markup = [m for m in markup if 'class="appbw"' not in m]; t2 = app["t"]
            ops += [{"k": "rise", "s": f'#{sec["id"]}-abc', "t": t2, "y": -18, "d": 0.35}]
            EV.append({"t": t2, "type": "badge"})
        else:
          ops += [{"k": "rise", "s": f'#{sec["id"]}-abi', "t": app["t"], "y": 40, "d": 0.4},
                {"k": "out", "s": f'#{sec["id"]}-abi', "t": t2, "d": 0.18},
                {"k": "rise", "s": f'#{sec["id"]}-abc', "t": t2, "y": -18, "d": 0.35}]
          EV.extend([{"t": app["t"], "type": "badge"}, {"t": t2, "type": "badge"}])
        end = next((s["t"] for s in shots if s["sec"] == sec["id"] and s["d"]["type"] == "appcard"), None)
        if end is not None:                                   # the end card says it all: the corner badge leaves with a hard cut
            ops.append({"k": "out", "s": f'#{sec["id"]}-abc', "t": end, "d": 0.01})
    L = lambda t: round(t - sec["t"], 3)
    body = re.sub(r"@([\d.]+)@", lambda m: str(L(float(m.group(1)))), "\n".join(markup))
    for o in ops:
        o["t"] = L(o["t"])
    dur = round(sec["end"] - sec["t"], 3)
    (P / "compositions" / f"{sec['id']}.html").write_text(f'''<!DOCTYPE html>
<html>
  <head><meta charset="UTF-8"></head>
  <body>
    <template>
      <style>
{CSS}
      </style>
      <div id="{sec['id']}-root" data-composition-id="{sec['id']}" data-width="{W}" data-height="{H}" data-duration="{dur}">
        <div class="pm {ASPECT}{" clean" if CLEAN else ""}" style="--accent:{ACCENT}{"".join(f";{k}:{v}" for k, v in VARS.items())}">
{body}
        </div>
      </div>
      <script>
{JS}
        (function () {{
          const root = document.getElementById("{sec['id']}-root");
          const tl = gsap.timeline({{ paused: true }});
          PAPER(root, tl, {json.dumps(ops, separators=(",", ":"))});
          window.__timelines["{sec['id']}"] = tl;
        }})();
      </script>
    </template>
  </body>
</html>
''')
    hosts.append(f'      <div id="el-{sec["id"]}" data-composition-id="{sec["id"]}" data-composition-src="compositions/{sec["id"]}.html" '
                 f'data-start="{sec["t"]:.3f}" data-duration="{dur}" data-track-index="{1 + si % 2}" data-width="{W}" data-height="{H}"></div>')

dur_of = lambda p: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)
mix = []
for rel, aid, grp, vol in ((VOICE, "vo", "voiceover", 1), ("assets/sfx/sfx.wav", "sfx", "sfx", 1), ("assets/music/bed.wav", "music", "music", CFG.get("musicVolume", 0.25))):
    if rel and (P / rel).exists():
        mix.append(f'      <audio id="{aid}" src="{rel}" data-start="0" data-duration="{min(dur_of(P / rel), END):.3f}" data-track-index="{10 + len(mix)}" data-volume="{vol}" data-audio-group="{grp}"></audio>')
(P / "index.html").write_text(f'''<!doctype html>
<html lang="en" data-resolution="{"portrait" if V else "landscape"}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #ebe2d9; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #ebe2d9; }}
      [data-composition-id="main"] > div[data-composition-src] {{ position: absolute; inset: 0; }}
    </style>
  </head>
  <body>
    <!-- {esc(CFG.get("title", P.name))}: paper kit (src/hyperframes/kits/paper/assemble.py). Edit build/shotlists, not this file. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
{chr(10).join(mix)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
''')
if ERR:
    raise SystemExit("\n".join(ERR) + f"\n{len(ERR)} clean-theme problems")
EV.sort(key=lambda e: e["t"])
(P / "build/events.json").write_text(json.dumps({"end": END, "aspect": ASPECT, "sections": [[s["id"], s["t"]] for s in sections], "events": EV}, indent=0))
cuts = len(shots)
share = {}
for s in shots:
    share[s["d"]["type"]] = share.get(s["d"]["type"], 0) + s["end"] - s["t"]
print(f"{len(sections)} chapters, {cuts} shots, END {END} s, {cuts / END * 60:.1f} cuts/min, aspect {ASPECT} ({W}x{H})")
print("  share: " + "  ".join(f"{k} {100 * v / END:.0f}%" for k, v in sorted(share.items(), key=lambda kv: -kv[1])))
