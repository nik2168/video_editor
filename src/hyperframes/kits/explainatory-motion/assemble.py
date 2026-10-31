"""explainatory-motion assembler: shot lists -> section sub-compositions, root index.html, build/events.json.

    python3 src/hyperframes/kits/explainatory-motion/assemble.py <project_dir>

Project layout (see .claude/skills/explainatory-motion/edit.md):
    build/em.json            config: aspect "v" (1080x1920) | "h" (1920x1080), subjects, voice, lead, tail
    build/words.json         fused word times (align.py)
    build/shotlists/*.json   one file per section, in filename order: {"title": ..., "scenes": [scene, ...]}
Writes compositions/<section>.html, index.html, build/events.json (every hit, for sound.py).

Times: a scene "cue" and every "at"/"until"/... is a spoken phrase (matched in words.json, searched forward
from the scene's cue), a number (seconds after the scene start), "end", or "<phrase>|+0.2" / "end|-0.3".
"""
import html, json, math, random, re, sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
P = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
CFG = json.loads((P / "build/em.json").read_text())
ASPECT = CFG.get("aspect", "v")
W, H = (1080, 1920) if ASPECT == "v" else (1920, 1080)
V = ASPECT == "v"
WORDS = json.loads((P / "build/words.json").read_text())
LEAD, TAIL = CFG.get("lead", 0.07), CFG.get("tail", 0.7)
END = round(WORDS[-1]["end"] + TAIL, 2)
TS = 1.0 if V else 0.8                     # type scale on 16:9
EV = []                                    # sound events, absolute seconds

# ================================================================ time resolution
def norm(s):
    return re.sub(r"[^a-z0-9$%¢']", "", str(s).lower().replace("’", "'"))
TOK = [norm(w["text"]) for w in WORDS]

def find(phrase, after=0):
    toks = [t for t in (norm(x) for x in str(phrase).split()) if t]
    for i in range(after, len(TOK) - len(toks) + 1):
        if TOK[i:i + len(toks)] == toks:
            return i
    raise SystemExit(f"cue not found (searching from word {after}, '{WORDS[min(after, len(WORDS) - 1)]['text']}'): {phrase!r}")

class Scene:
    def __init__(self, d, i_cue, t, sec):
        self.d, self.i, self.t, self.sec = d, i_cue, t, sec
        self.end = None
    def at(self, v, default=None):
        """resolve a time spec to absolute seconds"""
        if v is None:
            return default
        if isinstance(v, (int, float)):
            return round(self.t + v, 3)
        v, off = (v.split("|") + ["0"])[:2]
        off = float(off)
        if v.strip() == "end":
            return round(self.end + off, 3)
        return round(WORDS[find(v, self.i)]["start"] + off, 3)
    def idx(self, v):
        return find(v, self.i) if isinstance(v, str) and v.split("|")[0].strip() != "end" else None

# ================================================================ markup helpers
def esc(s): return html.escape(str(s))
def j(o): return esc(json.dumps(o, separators=(",", ":")))
def p3(x, y, z, inner, cls="", style="", extra="", rot=""):
    return f'<div class="p3 {cls}" style="left:{x:.0f}px;top:{y:.0f}px;transform:translateZ({z}px){rot};{style}" {extra}>{inner}</div>'
def full(z, inner, cls="", extra=""):
    return f'<div class="p3 {cls}" style="left:0;top:0;width:{W}px;height:{H}px;transform:translateZ({z}px)" {extra}>{inner}</div>'

class Ctx:
    """per-scene build state: local time base, ids, slots"""
    def __init__(self, sc, sid, base):
        self.sc, self.sid, self.base, self.n = sc, sid, base, 0
        self.slots = default_slots()
        self.focal = (W / 2, H * 0.49) if V else (W * 0.66, H / 2)
        self.legs, self.shakes, self.racks = [], [], []
        self.text_z = 90                                       # in front of set objects, behind the sign (150) and phone (190)
    def L(self, t): return round(t - self.base, 3)            # absolute -> section-local
    def id(self, tag): self.n += 1; return f"{self.sid}-{tag}{self.n}"

def default_slots():
    """(left, width, top[, align]); 9:16 centres text above/below the subject, 16:9 runs a left-aligned column beside it"""
    if V:
        return {"top": (40, W - 80, 220), "top2": (40, W - 80, 345), "head": (40, W - 80, 470), "mid": (40, W - 80, 860),
                "bottom": (40, W - 80, 1385), "bottom2": (40, W - 80, 1500), "low": (40, W - 80, 1640)}
    return {k: (90, 1000, y, "left") for k, y in (("top", 170), ("top2", 290), ("head", 170), ("mid", 470), ("bottom", 640), ("bottom2", 760), ("low", 880))}

def centred_slots():
    """16:9 sets whose subject sits mid-frame: full-width centred lines"""
    return {k: (60, W - 120, y) for k, y in (("top", 120), ("top2", 240), ("head", 120), ("mid", 470), ("bottom", 870), ("bottom2", 960), ("low", 960))}

# ---------------------------------------------------------------- 3D type
SPAN = re.compile(r"\*[^*]+\*|![^!]+!|\+[^+]+\+|\S+")
COLOR = {"*": "gold", "!": "red", "+": "green"}
def parse_words(text):
    out = []
    for m in SPAN.finditer(text):
        tok = m.group(0)
        if tok[0] in COLOR and tok[-1] == tok[0] and len(tok) > 2:
            for w in tok[1:-1].split():
                out.append((w, COLOR[tok[0]]))
        else:
            out.append((tok, ""))
    return out

def word_times(ctx, item, n_words, disp):
    """one start time per display word: matched to the spoken words after `at`, else stepped"""
    sc = ctx.sc
    if item.get("times"):
        return [sc.at(x) for x in item["times"]]
    t0 = sc.at(item.get("at", 0))
    i = sc.idx(item.get("at")) if isinstance(item.get("at"), str) else None
    out, last = [], t0
    for k, (w, _) in enumerate(disp):
        tt = None
        if i is not None:
            for d in range(0, 8):
                if i + d < len(TOK) and norm(w) and TOK[i + d] == norm(w):
                    tt, i = WORDS[i + d]["start"], i + d + 1
                    break
        if tt is None:
            tt = t0 if k == 0 else last + 0.14
            if i is not None and k == 0:
                i += 1
        out.append(round(max(tt, t0), 3)); last = out[-1]
    return out

def text_item(ctx, item):
    """{at, words, fx: rise|drop|slam|count, slot|x/y/w, size, z, screen, out, align}"""
    sc = ctx.sc
    disp = parse_words(item.get("words", ""))
    fx = item.get("fx", "rise")
    size = round(item.get("size", 110) * TS)
    sl = ctx.slots.get(item.get("slot", "top"), ctx.slots["top"])
    left, width, top = item.get("x", sl[0]), item.get("w", sl[1]), item.get("y", sl[2])
    align = item.get("align", sl[3] if len(sl) > 3 else "center")
    cls = item.get("cls", "")
    parts = []
    if fx == "count":
        t0, t1 = sc.at(item.get("at", 0)), sc.at(item.get("until"), sc.at(item.get("at", 0)) + 0.6)
        c = item.get("color", "gold")
        parts.append(f'<span class="w {c}" data-t="{ctx.L(t0)}"><span class="pre">{esc(item.get("prefix", ""))}</span>'
                     f'<span class="cnt" data-from="{item.get("from", 0)}" data-to="{item["to"]}" data-t0="{ctx.L(t0)}" data-t1="{ctx.L(t1)}" '
                     f'data-fmt="{item.get("fmt", "int")}" data-ease="{item.get("ease", "power2.out")}">{item.get("from", 0)}</span>'
                     f'{esc(item.get("suffix", ""))}</span>')
        EV.append({"t": t0, "type": "rise"}); EV.append({"t": t0, "t1": t1, "type": "count", "n": min(24, max(6, int(item["to"]) if str(item["to"]).isdigit() else 16))})
        EV.append({"t": t1, "type": "land"})
    elif fx == "slam":
        t0 = sc.at(item.get("at", 0))
        words = " ".join(esc(w) for w, _ in disp)
        color = disp[0][1] if disp else ""
        parts.append(f'<span class="w {color or "red"}" data-fx="slam" data-t="{ctx.L(t0)}">{words}</span>')
        EV.append({"t": t0, "type": "slam"})
        ctx.shakes.append([ctx.L(t0 + 0.05), item.get("shake", 24), 0.5])
    else:
        times = word_times(ctx, item, len(disp), disp)
        for (w, c), tt in zip(disp, times):
            if fx == "drop":
                k = WORDS_INDEX.get(tt)
                dur = min(0.42, max(0.16, (WORDS[k]["end"] - WORDS[k]["start"]) * 0.75)) if k is not None else 0.24
                letters = [ch for ch in w]
                step = dur / max(len(letters) - 1, 1)
                inner = "".join(f'<span class="lt" data-t="{ctx.L(tt + n * step)}">{esc(ch)}</span>' for n, ch in enumerate(letters))
                parts.append(f'<span class="wd {c}">{inner}</span>')
                for n in range(len(letters)):
                    EV.append({"t": round(tt + n * step, 3), "type": "drop"})
            else:
                parts.append(f'<span class="w {c}" data-t="{ctx.L(tt)}">{esc(w)}</span>')
                EV.append({"t": tt, "type": "rise"})
    out = f' data-out="{ctx.L(sc.at(item["out"]))}"' if item.get("out") is not None else ""
    line = (f'<div class="ln {cls}" style="left:{left}px;width:{width}px;top:{top}px;font-size:{size}px;text-align:{align}"{out}>'
            + " ".join(parts) + "</div>")
    if item.get("screen"):
        return "", line
    z = item.get("z", -150 if item.get("slot") == "head" else ctx.text_z)
    return full(z, line), ""

WORDS_INDEX = {w["start"]: k for k, w in enumerate(WORDS)}

# ---------------------------------------------------------------- props: any cutout placed in the world
def prop(ctx, p):
    sc = ctx.sc
    t = sc.at(p.get("at", 0))
    fx = p.get("fx", "pop")
    w = p.get("w", 400)
    extra = f'data-fx="{fx}" data-t="{ctx.L(t)}"'
    if p.get("out") is not None: extra += f' data-out="{ctx.L(sc.at(p["out"]))}"'
    if p.get("float"): extra += ' data-float="1"'
    if p.get("spin"): extra += f' data-spin="{p["spin"]}"'
    inner = f'<div class="p3" style="left:0;top:0;width:{w}px" {extra}><img src="{esc(p["img"])}" alt="" style="width:{w}px"></div>'
    EV.append({"t": t, "type": {"pop": "pop", "drop": "thump"}.get(fx, "fly")})
    rot = f' rotate({p["rot"]}deg)' if p.get("rot") else ""
    return p3(p.get("x", ctx.focal[0] - w / 2), p.get("y", ctx.focal[1] - w * 0.3), p.get("z", 60), inner, rot=rot)

# ================================================================ backgrounds
def bg(kind, ctx, o):
    if kind == "studio":
        floor_y = o["floor_y"]; c1, c2, c3 = o.get("wall", ("#6f86ee", "#4a64da", "#2b44bf"))
        wall = (f'<div style="position:absolute;left:{-W * 1.4:.0f}px;top:{-H * 1.2:.0f}px;width:{W * 3.8:.0f}px;height:{floor_y + H * 1.2:.0f}px;'
                f'background:linear-gradient({c1},{c2} 70%,{c3})"></div>'
                f'<div style="position:absolute;left:{-W * 1.4:.0f}px;top:{-H * 1.2:.0f}px;width:{W * 3.8:.0f}px;height:{floor_y + H * 1.2:.0f}px;'
                'background:url(assets/img/em/grain.png);opacity:.16;mix-blend-mode:soft-light"></div>')
        floor = (f'<div class="p3" style="left:{-W * 1.4:.0f}px;top:{floor_y}px;width:{W * 3.8:.0f}px;height:1150px;transform:translateZ(-420px) rotateX(90deg);'
                 f'transform-origin:50% 0;background:radial-gradient(30% 40% at 50% 0%,rgba(255,255,255,.22),transparent 70%),linear-gradient({c3},#121c5a 70%)"></div>')
        return f'<div class="p3 layer" id="{ctx.sid}-bg" style="left:0;top:0;width:{W}px;height:{H}px;transform:translateZ(-420px)">{wall}</div>' + floor
    if kind == "velvet":
        return full(-560, f'<div style="position:absolute;left:{-W * 0.7:.0f}px;top:{-H * 0.7:.0f}px;width:{W * 2.4:.0f}px;height:{H * 2.4:.0f}px;'
                          'background:url(assets/img/em/velvet.jpg) center/cover"></div>')
    if kind == "neon":
        g = (f'<div style="position:absolute;left:{-W * 1.1:.0f}px;top:{-H * 0.85:.0f}px;width:{W * 3.2:.0f}px;height:{H * 2.7:.0f}px;'
             'background:radial-gradient(40% 30% at 50% 45%,#2a0f45,#12061f 60%,#05020a)"></div>')
        blobs = (f'<div class="neon layer" style="left:{-W * 0.35:.0f}px;top:{H * 0.06:.0f}px;width:900px;height:900px;background:radial-gradient(closest-side,rgba(255,40,160,.55),transparent);--dof:30px"></div>'
                 f'<div class="neon layer" style="left:{W * 0.57:.0f}px;top:{H * 0.4:.0f}px;width:900px;height:900px;background:radial-gradient(closest-side,rgba(40,170,255,.5),transparent);--dof:30px"></div>')
        fy = o.get("floor_y", H * 0.72)
        floor = (f'<div class="p3" style="left:{-W * 1.35:.0f}px;top:{fy:.0f}px;width:{W * 3.7:.0f}px;height:1500px;transform:translateZ(-700px) rotateX(90deg);transform-origin:50% 0">'
                 '<div class="gfloor"></div></div>')
        return full(-700, g) + full(-520, blobs) + floor
    if kind == "image":
        img = o["img"]
        return full(-1400, f'<div class="layer" style="position:absolute;left:{-W * 1.6:.0f}px;top:{-H * 1.25:.0f}px;width:{W * 4.2:.0f}px;height:{H * 3.5:.0f}px;'
                           f'background:url({esc(img)}) center/cover;--dof:5px"></div>'
                           f'<div style="position:absolute;left:{-W * 1.6:.0f}px;top:{-H * 1.25:.0f}px;width:{W * 4.2:.0f}px;height:{H * 3.5:.0f}px;'
                           'background:radial-gradient(40% 30% at 50% 52%,rgba(20,60,120,.35),transparent 70%),'
                           'linear-gradient(rgba(3,8,18,.86),rgba(6,16,34,.62) 45%,rgba(2,4,8,.92) 75%)"></div>') + (
            f'<div class="p3" style="left:{-W * 1.35:.0f}px;top:{o["floor_y"]}px;width:{W * 3.7:.0f}px;height:2000px;transform:translateZ(-1400px) rotateX(90deg);transform-origin:50% 0;'
            'background:radial-gradient(40% 35% at 50% 0%,rgba(140,210,255,.28),transparent 70%),linear-gradient(#20262f,#07090c 60%)"></div>' if o.get("floor_y") else "")
    if kind.startswith("radial"):
        c = {"radial-green": ("#244a14", "#0f2009", "#040803"), "radial-blue": ("#1b2c6b", "#0b1333", "#03050d"),
             "radial-red": ("#5a1420", "#2a0710", "#0a0204"), "radial-dark": ("#2a2a30", "#121216", "#050507")}.get(kind, ("#2a2a30", "#121216", "#050507"))
        rays = (f'<div class="rays" data-fx="spin2d" style="left:{W / 2 - 1000:.0f}px;top:{H / 2 - 1000:.0f}px;width:2000px;height:2000px"></div>'
                if o.get("rays", True) else "")
        wide = o.get("wide", 1)
        return full(-700, f'<div style="position:absolute;left:{-W * 1.1:.0f}px;top:{-H * 0.85:.0f}px;width:{W * 3.2 * wide:.0f}px;height:{H * 2.7:.0f}px;'
                          f'background:{c[2]} radial-gradient({38 / wide:.0f}% 26% at {50 / wide:.0f}% 48%,{c[0]},{c[1]} {55 / wide:.0f}%,{c[2]}) no-repeat"></div>') + full(-600, rays)
    raise SystemExit(f"unknown bg {kind!r}")

# ================================================================ sets
def rig_html(ctx, name, cx, top, width, head=1.42):
    s = CFG["subjects"][name]
    rdir = s["rig"].rstrip("/")
    R = json.loads((P / rdir / "rig.json").read_text())
    k = width / R["body"][0]
    bh = R["body"][1] * k
    hx, hy = R["head_at"][0] * k, R["head_at"][1] * k
    hw, hh = R["head"][0] * k, R["head"][1] * k
    px, py = R["pivot_in_head"][0] * k, R["pivot_in_head"][1] * k
    left = cx - (hx + px)
    origin = f"{px:.1f}px {py:.1f}px"
    rid = ctx.id("rig")
    return rid, (f'<div class="rig layer" id="{rid}" style="left:{left:.1f}px;top:{top}px;width:{width}px;height:{bh:.1f}px">'
                 f'<img class="body" src="{rdir}/body.png" alt="">'
                 f'<div class="hroot" style="left:{hx:.1f}px;top:{hy:.1f}px;width:{hw:.1f}px;height:{hh:.1f}px;transform-origin:{origin};transform:scale({head})">'
                 f'<div class="hbob" id="{rid}-hb" style="transform-origin:{origin}"><img src="{rdir}/head.png" alt=""></div></div>'
                 f'<img class="collar" src="{rdir}/collar.png" alt=""></div>'), bh

LAMP = ('<svg class="lamp" data-fx="sway" viewBox="0 0 200 400" style="left:{x}px;top:{y}px;width:200px;height:400px">'
        '<line x1="100" y1="-600" x2="100" y2="250" stroke="#0d0f1c" stroke-width="5"/>'
        '<path d="M48 360 L78 250 L122 250 L152 360 Z" fill="#161a2c"/><path d="M78 250 L122 250 L116 236 L84 236 Z" fill="#23283f"/>'
        '<ellipse cx="100" cy="360" rx="52" ry="9" fill="#fff4cf"/></svg>')

def podium(logo):
    lg = f'<img src="{esc(logo)}" alt="" style="position:absolute;left:205px;top:150px;width:150px">' if logo else ""
    return ('<svg viewBox="0 0 560 600" width="560" height="600"><defs><linearGradient id="pd" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#2a2e3a"/><stop offset="1" stop-color="#090a0e"/></linearGradient>'
            '<linearGradient id="pt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a3f4d"/><stop offset=".5" stop-color="#6b7183"/>'
            '<stop offset="1" stop-color="#3a3f4d"/></linearGradient></defs><path d="M10 40 L550 40 L510 600 L50 600 Z" fill="url(#pd)"/>'
            '<rect x="0" y="18" width="560" height="30" rx="6" fill="url(#pt)"/><rect x="60" y="56" width="440" height="3" fill="#76b900" opacity=".85"/></svg>' + lg)

def bobs(ctx, o):
    sc = ctx.sc
    imp = []
    for b in o.get("bob", []):
        ph, amp = (b, 6) if not isinstance(b, list) else (b[0], b[1])
        imp.append([ctx.L(sc.at(ph)), amp, 2.2, 0.17])
        if o.get("boing"): EV.append({"t": sc.at(ph), "type": "boing"})
    tilt = [[ctx.L(sc.at(a)), ctx.L(sc.at(b)), d] for a, b, d in o.get("tilt", [])]
    for a, _, _ in o.get("tilt", []):
        EV.append({"t": sc.at(a), "type": "boing"})
    nod = [[ctx.L(sc.at(n)), 16] for n in o.get("nod", [])]
    return imp, tilt, nod

def set_stage(ctx, o):
    sc = ctx.sc
    name = o.get("subject") or next(iter(CFG["subjects"]))
    cx, top, width = (540, 790, 860) if V else (W * 0.66, 300, 780)
    cx, top, width = o.get("cx", cx), o.get("top", top), o.get("width", width)
    floor_y = top + width * 1.58
    ctx.focal = (cx, top + width * 0.3)
    walls = {"blue": ("#6f86ee", "#4a64da", "#2b44bf"), "crimson": ("#c2475a", "#96283a", "#5c1020"), "teal": ("#3fb6b2", "#1f8a88", "#0d5553"),
             "violet": ("#8a6ff0", "#6247cf", "#3a258f"), "gold": ("#e6b84c", "#c08f22", "#7c5609")}
    rid, rig, bh = rig_html(ctx, name, cx, top, width, o.get("head", 1.42))
    imp, tilt, nod = bobs(ctx, o)
    if sc.d.get("cam", [[None]])[0][0] in ("dolly-in", "rush-in", None):
        imp.insert(0, [ctx.L(sc.t + 0.42), 7, 2.1, 0.16])
    lamp_y = top - 430
    world = [bg("studio", ctx, {"floor_y": floor_y, "wall": walls.get(o.get("wall", "blue"), walls["blue"])}),
             full(-260, f'<div class="cone" data-fx="flicker" style="left:{cx - 1000:.0f}px;top:{lamp_y - 300:.0f}px;width:2000px;height:{floor_y - lamp_y + 300:.0f}px;'
                        f'clip-path:polygon(925px 330px,1075px 330px,1640px 100%,360px 100%)"></div>' + LAMP.format(x=cx - 100, y=lamp_y - 360)),
             full(-150, f'<img class="figshadow" src="{CFG["subjects"][name]["rig"].rstrip("/")}/body.png" alt="" style="left:{cx - width * 0.62:.0f}px;top:{top + 70}px;width:{width}px">'),
             full(0, rig.replace(f'id="{rid}"', f'id="{rid}" data-bob="{j(imp)}" data-tilt="{j(tilt)}" data-nod="{j(nod)}"')),
             ]
    if o.get("podium", True):
        world.append(f'<div class="p3 layer" id="{ctx.sid}-pod" style="left:{cx - 280:.0f}px;top:{top + width * 0.955:.0f}px;width:560px;height:600px;transform:translateZ(90px)">'
                     f'{podium(o.get("logo"))}</div>')
    ctx.slots["head"] = (ctx.slots["head"][0], ctx.slots["head"][1], (top - 320) if V else ctx.slots["head"][2])
    return "".join(world), ""

def set_frame(ctx, o):
    sc = ctx.sc
    fw, fh = (600, 780) if V else (420, 546)
    cx, cy = (540, 950) if V else (W / 2, 560)
    ctx.focal = (cx, cy)
    ctx.text_z = 120                                   # over the money tunnel, like the ref's "FORTUNE FROM"
    if not V:
        ctx.slots.update(centred_slots())
    else:
        ctx.slots.update({"top": (40, W - 80, 400), "bottom": (40, W - 80, 1386)})
    port = o.get("portrait") or CFG["subjects"][o.get("subject") or next(iter(CFG["subjects"]))].get("portrait")
    world = [bg(o.get("bg", "velvet"), ctx, o)]
    tun = o.get("tunnel")
    if tun:
        rnd = random.Random(11)
        t0 = sc.at(tun.get("at", 0))
        img = tun.get("img", "assets/img/em/bill.jpg")
        sc_r = 1.0 if V else 0.62
        for ring, (r, n, z) in enumerate([(585, 24, 40), (750, 30, -90), (940, 36, -230), (1150, 42, -380), (1380, 48, -540)]):
            bills = []
            for k in range(n):
                a = 2 * math.pi * (k + 0.5 * (ring % 2)) / n
                x, y = r * sc_r * math.cos(a) * (1.0 if V else 1.35), r * sc_r * math.sin(a) * (1.18 if V else 0.9)
                bt = ctx.L(t0 + ring * 0.06 + (k % 7) * 0.022)
                bills.append(f'<div class="p3" style="left:{x - 150:.0f}px;top:{y - 64:.0f}px;transform:rotateZ({math.degrees(a) + rnd.uniform(-9, 9):.1f}deg) rotateY({rnd.uniform(-22, 22):.0f}deg)">'
                             f'<div class="bill" data-fx="tunnel" data-t="{bt}" style="background-image:url({esc(img)})"></div></div>')
            world.append(f'<div class="p3" style="left:{cx}px;top:{cy}px;transform:translateZ({z}px)"><div class="p3" data-fx="ring" data-t="{ctx.L(t0)}" data-dir="{1 if ring % 2 else -1}" '
                         f'data-pulse="{ctx.L(sc.at(tun["pulse"])) if tun.get("pulse") else ""}" style="left:0;top:0">{"".join(bills)}</div></div>')
        EV.append({"t": t0, "type": "riffle", "dur": 0.75}); EV.append({"t": t0 - 0.05, "type": "whoosh_down"})
    world.append(full(0, f'<div class="frame" style="left:{cx - fw / 2:.0f}px;top:{cy - fh / 2:.0f}px;width:{fw}px;height:{fh}px"><div class="bead"></div><div class="canvas">'
                         f'<img class="portrait" src="{esc(port)}" alt=""></div><div class="shine" data-fx="shine" data-t="{ctx.L(sc.t + 0.35)}"></div></div>'))
    EV.append({"t": sc.t + 0.35, "type": "sparkle"})
    wd = o.get("word")
    if wd:
        rib_t = sc.at(wd.get("ribbon_at", wd.get("at", 0)))
        rw, rh, ry = (900, 126, cy - fh / 2 + 280) if V else (680, 96, cy - fh / 2 + 200)
        logo = f'<img class="logo" data-fx="pop" data-t="{ctx.L(rib_t + 0.12)}" src="{esc(wd["logo"])}" alt="" style="left:{rw * 0.06:.0f}px">' if wd.get("logo") else ""
        line = text_item(ctx, {"at": wd.get("at", 0), "words": wd["text"], "fx": "drop", "x": cx - rw / 2 + rw * 0.09, "w": rw * 0.86, "y": ry + rh * 0.13,
                               "size": round(rh * 0.73 / TS), "cls": "white", "z": 0})[0]
        world.append(full(14, f'<div class="ribbon" data-fx="sweep" data-t="{ctx.L(rib_t - 0.04)}" style="left:{cx - rw / 2:.0f}px;top:{ry:.0f}px;width:{rw}px;height:{rh}px">{logo}</div>'))
        world.append(line.replace("transform:translateZ(0px)", "transform:translateZ(16px)"))
        EV.append({"t": rib_t, "type": "swish"}); EV.append({"t": rib_t + 0.12, "type": "pop"})
    return "".join(world), ""

def set_turntable(ctx, o):
    cx, cy, gw = (540, 900, 1000) if V else (W * 0.66, 520, 900)
    ctx.focal = (cx, cy)
    img = o["img"]
    gh = gw * o.get("ratio", 0.445)
    world = [bg("neon", ctx, {"floor_y": cy + (480 if V else 330)}),
             full(-90, f'<div class="rgb layer" data-fx="spin2d" style="left:{cx - gw * 0.41:.0f}px;top:{cy - gh * 0.75:.0f}px;width:{gw * 0.82:.0f}px;height:{gh * 0.95:.0f}px;--dof:50px;opacity:.9"></div>'),
             full(0, f'<div class="p3" data-fx="turntable" style="left:{cx - gw / 2:.0f}px;top:{cy - gh / 2:.0f}px;width:{gw}px;height:{gh:.0f}px"><img src="{esc(img)}" alt="" style="width:{gw}px"></div>')]
    if V:
        ctx.slots.update({"top": (40, W - 80, 250), "top2": (40, W - 80, 410), "bottom": (40, W - 80, 1150), "bottom2": (40, W - 80, 1400), "low": (40, W - 80, 1520)})
    return "".join(world), ""

def brick(bid, x, y, bw, bh, bd, kind="cash", c=("#8fe23a", "#4a8710"), bill="assets/img/em/bill.jpg", extra=""):
    style = f"--c1:{c[0]};--c2:{c[1]};" if kind == "solid" else ""
    top_bg = f'style="width:{bw}px;height:{bd}px;transform-origin:0 0;transform:translateZ(-{bd // 2}px) rotateX(90deg);' + (
        f'background-image:linear-gradient(90deg,transparent 43%,#e2bf55 43%,#f7da86 50%,#d3a63a 57%,transparent 57%),url({bill})"' if kind == "cash" else '"')
    return (f'<div class="brick {kind}" id="{bid}" {extra} style="{style}left:{x:.0f}px;top:{y:.0f}px;width:{bw}px;height:{bh}px">'
            f'<div class="f" style="width:{bw}px;height:{bh}px;transform:translateZ({bd // 2}px)"></div>'
            f'<div class="t" {top_bg}></div>'
            f'<div class="s" style="left:{bw}px;width:{bd}px;height:{bh}px;transform-origin:0 0;transform:translateZ({bd // 2}px) rotateY(90deg)"></div></div>')

def set_stack(ctx, o):
    """left: a small pile, right: a tower that stacks in on cue; mult: the 12x stamp"""
    sc = ctx.sc
    if not V: ctx.slots.update(centred_slots())
    BW, BH, BD = (340, 92, 140) if V else (300, 62, 120)
    floor = 1480 if V else 930
    GX, AX = (120, 610) if V else (W / 2 - 520, W / 2 + 120)
    L, R = o.get("left", {"n": 1}), o["right"]
    kind = o.get("brick", "cash")
    bill = o.get("bill", "assets/img/em/bill.jpg")
    world = [bg("image", ctx, {"img": o.get("bg", "assets/img/dc2.jpg"), "floor_y": floor}) if o.get("bg") != "none" else ""]
    bricks = []
    for k in range(L.get("n", 1)):
        bricks.append(brick(ctx.id("gb"), GX, floor - BH * (k + 1), BW, BH, BD, kind, bill=bill))
    if L.get("img"):
        bricks.append(f'<img src="{esc(L["img"])}" alt="" style="position:absolute;left:{GX + BW * 0.07:.0f}px;top:{floor - BH * L.get("n", 1) - BW * 0.38:.0f}px;width:{BW * 0.86:.0f}px">')
    n = R.get("n", 12)
    t0, t1 = sc.at(R["from"]), sc.at(R["to"])
    hl0, hl1 = (sc.at(o["mult"]["count_from"]), sc.at(o["mult"]["at"])) if o.get("mult") else (None, None)
    for k in range(n):
        tk = t0 + k * (t1 - t0) / max(n - 1, 1)
        flash = f' data-flash="{ctx.L(hl0 + k * (hl1 - hl0) / n)}"' if hl0 is not None else ""
        bricks.append(f'<div class="p3" style="left:0;top:0">' + brick(ctx.id("ab"), AX, floor - BH * (k + 1), BW, BH, BD, kind, bill=bill,
                                                                       extra=f'data-fx="stack" data-t="{ctx.L(tk)}"{flash}') + '</div>')
        EV.append({"t": round(tk, 3), "type": "brick", "k": k})
    world.append(full(0, "".join(bricks)))
    top_y = floor - BH * n
    ctx.slots.update({"left-top": (GX - 60, BW + 120, floor - BH * L.get("n", 1) - (250 if V else 190)), "left-under": (GX - 60, BW + 120, floor + 40),
                      "right-top": (AX - 140, BW + 280, top_y - (270 if V else 190)), "right-label": (AX - 140, BW + 280, top_y - (92 if V else 70)),
                      "mult": (GX - 110, BW + 220, (560 if V else 330))})
    if o.get("mult"):
        m = o["mult"]
        mt = sc.at(m["at"])
        mx, mw, my = ctx.slots["mult"]
        world.append(full(70, f'<div class="p3" data-fx="stamp" data-t="{ctx.L(mt)}" style="left:{mx}px;top:{my}px;width:{mw}px;text-align:center;opacity:0">'
                              f'<div class="wd gold" style="font-size:{round(250 * TS)}px;line-height:1">{esc(m["text"])}</div></div>'))
        ctx.shakes.append([ctx.L(mt + 0.05), 20, 0.45])
        EV.append({"t": hl0, "t1": mt, "type": "ladder", "n": n}); EV.append({"t": mt, "type": "boom_small"})
    ctx.stack = {"t0": t0, "t1": t1, "h": BH * n}
    return "".join(world), ""

def set_split(ctx, o):
    sc = ctx.sc
    DW = o.get("w", 900 if V else 860)
    DH = round(DW / o.get("ratio", 2.296))
    cx, top = (W / 2, o.get("y", 780)) if V else (W * 0.64, o.get("y", 330))
    ctx.focal = (cx, top + DH / 2)
    cut = round(DW * o.get("pct", 92) / 100)
    img = esc(o["img"])
    scan0, scan1 = sc.at(o["scan"]["at"]), sc.at(o["scan"]["until"])
    tear = sc.at(o["tear_at"]) if o.get("tear_at") else None
    lab = o.get("label")
    labh = (f'<div class="abs" data-fx="pop" data-t="{ctx.L(sc.at(lab["at"]))}" style="left:0;right:0;top:{DH * 0.31:.0f}px;text-align:center;font-weight:800;font-size:{DH * 0.17:.0f}px;'
            f'color:#fff;opacity:0;text-shadow:0 4px 0 #2d5a04,0 10px 24px rgba(0,0,0,.8)">{esc(lab["text"])}</div>') if lab else ""
    body = (f'<div class="p3" data-fx="flipin" data-t="{ctx.L(sc.at(o.get("in", 0.1)))}" data-tilt-until="{ctx.L(tear or sc.end)}" style="left:{cx - DW / 2:.0f}px;top:{top}px;width:{DW}px;height:{DH}px">'
            f'<div class="dpiece" data-fx="{"grow" if tear else "none"}" data-t="{ctx.L((tear or 0) + 0.1)}" style="left:0;top:0;width:{cut}px;height:{DH}px"><div class="img" style="left:0;width:{DW}px;background-image:url({img})"></div>'
            f'<div class="scan" data-fx="scan" data-t0="{ctx.L(scan0)}" data-t1="{ctx.L(scan1)}"></div>{labh}</div>'
            f'<div class="dpiece" data-fx="{"tear" if tear else "none"}" data-t="{ctx.L(tear or 0)}" style="left:{cut}px;top:0;width:{DW - cut}px;height:{DH}px"><div class="img" style="left:-{cut}px;width:{DW}px;background-image:url({img})"></div></div>'
            f'<div class="scanedge" data-fx="scanedge" data-t0="{ctx.L(scan0)}" data-t1="{ctx.L(scan1)}" data-x="{cut}" style="left:0"></div>'
            f'<div class="cutline" data-fx="cutline" data-t="{ctx.L(sc.at(o["cut_at"])) if o.get("cut_at") else -1}" data-out="{ctx.L(tear) if tear else ""}" style="left:{cut - 2}px"></div></div>')
    EV.append({"t": sc.at(o.get("in", 0.1)), "type": "flip"}); EV.append({"t": scan0, "t1": scan1, "type": "scan"})
    if o.get("cut_at"): EV.append({"t": sc.at(o["cut_at"]), "type": "snip"})
    if tear: EV.append({"t": tear, "type": "tear"})
    if lab: EV.append({"t": sc.at(lab["at"]), "type": "sparkle"})
    if V:
        ctx.slots.update({"top": (40, W - 80, 230), "top2": (40, W - 80, 520), "mid": (40, W - 80, 690), "bottom": (40, W - 80, top + DH + 64), "bottom2": (40, W - 80, top + DH + 168)})
    return bg(o.get("bg", "radial-green"), ctx, o) + full(0, body), ""

def set_cards(ctx, o):
    """real evidence (screenshots, posts) as cards floating in depth; the camera flies card to card"""
    sc = ctx.sc
    if not V: ctx.slots.update(centred_slots())
    world = [bg(o.get("bg", "radial-dark"), ctx, o)]
    for k, c in enumerate(o["items"]):
        w = c.get("w", 760 if V else 820)
        x = c.get("x", W / 2 - w / 2 + (k % 2 * 2 - 1) * (120 if V else 260))
        y = c.get("y", (360 + k * 520) if V else (140 + (k % 2) * 260))
        z = c.get("z", -k * 220)
        t = sc.at(c.get("at", 0))
        hls = "".join(f'<div class="hl" data-fx="hl" data-t="{ctx.L(sc.at(h["at"]))}" style="left:{h["x"]}%;top:{h["y"]}%;width:{h["w"]}%;height:{h["h"]}%"></div>'
                      for h in c.get("hl", []))
        world.append(p3(x, y, z, f'<div class="card" data-fx="{c.get("fx", "cardin")}" data-t="{ctx.L(t)}" style="position:relative;width:{w}px;opacity:0">'
                                 f'<img src="{esc(c["img"])}" alt="">{hls}</div>', rot=f' rotateZ({c.get("rot", (k % 2 * 2 - 1) * 2.5)}deg)'))
        EV.append({"t": t, "type": "card"})
        for h in c.get("hl", []): EV.append({"t": sc.at(h["at"]), "type": "marker"})
        if not ctx.sc.d.get("cam"):
            ctx.legs.append(["fly", ctx.L(t - 0.1), {"x": round(W / 2 - (x + w / 2)), "y": round(H / 2 - (y + w * 0.3)), "z": round(-z + (90 if V else 60)),
                                                     "ry": (k % 2 * 2 - 1) * -4, "dur": 0.8}])
    return "".join(world), ""

def set_bars(ctx, o):
    sc = ctx.sc
    if not V: ctx.slots.update(centred_slots())
    items = o["items"]
    n = len(items)
    floor = 1500 if V else 900
    maxh = o.get("max_h", 1000 if V else 640)
    bw = min(220, (W * 0.8) / n * 0.62) if V else min(200, (W * 0.5) / n * 0.62)
    x0 = (W * 0.1) if V else (W * 0.42)
    span = (W * 0.8) if V else (W * 0.5)
    world = [bg(o.get("bg", "radial-blue"), ctx, o)]
    for k, it in enumerate(items):
        h = max(8, maxh * it["v"] / max(i["v"] for i in items))
        x = x0 + span * (k + 0.5) / n - bw / 2
        t = sc.at(it.get("at", 0))
        c = it.get("c", ["#8fa2ff", "#3d4aa8"])
        world.append(full(0, brick(ctx.id("bar"), x, floor - h, round(bw), round(h), round(bw * 0.6), "solid", c, extra=f'data-fx="bar" data-t="{ctx.L(t)}"')
                             + f'<div class="tag" data-fx="pop" data-t="{ctx.L(t + 0.2)}" style="left:{x - 60:.0f}px;width:{bw + 120:.0f}px;top:{floor - h - 90:.0f}px;font-size:{round(56 * TS)}px;opacity:0">{esc(it.get("value", ""))}</div>'
                             + f'<div class="tag" style="left:{x - 60:.0f}px;width:{bw + 120:.0f}px;top:{floor + 26}px;font-size:{round(40 * TS)}px">{esc(it.get("label", ""))}</div>'))
        EV.append({"t": t, "type": "rise_tone"})
    return "".join(world), ""

def set_timeline(ctx, o):
    sc = ctx.sc
    if not V: ctx.slots.update(centred_slots())
    items = o["items"]
    gap = o.get("gap", 760 if V else 900)
    y = H * 0.55
    x0 = W / 2
    world = [bg(o.get("bg", "radial-blue"), ctx, dict(o, wide=max(1, len(items) * gap / W))),
             full(0, f'<div class="rail" style="left:{x0 - 400:.0f}px;top:{y:.0f}px;width:{gap * (len(items) - 1) + 800:.0f}px"></div>')]
    for k, it in enumerate(items):
        x = x0 + k * gap
        t = sc.at(it.get("at", 0))
        img = f'<img data-fx="pop" data-t="{ctx.L(t + 0.15)}" src="{esc(it["img"])}" alt="" style="position:absolute;left:{x - 220:.0f}px;top:{y - 640:.0f}px;width:440px;opacity:0">' if it.get("img") else ""
        world.append(full(0, f'<div class="tick" data-fx="pop" data-t="{ctx.L(t)}" style="left:{x:.0f}px;top:{y - 8:.0f}px;opacity:0"></div>'
                             f'<div class="year" data-fx="pop" data-t="{ctx.L(t)}" style="left:{x - 300:.0f}px;width:600px;top:{y + 50:.0f}px;font-size:{round(150 * TS)}px;opacity:0">{esc(it["year"])}</div>'
                             f'<div class="tag" data-fx="pop" data-t="{ctx.L(t + 0.1)}" style="left:{x - 400:.0f}px;width:800px;top:{y + 230:.0f}px;font-size:{round(50 * TS)}px;opacity:0">{esc(it.get("label", ""))}</div>{img}'))
        EV.append({"t": t, "type": "pop"})
        if not ctx.sc.d.get("cam"):
            ctx.legs.append(["fly", ctx.L(t - 0.25), {"x": round(-(x - x0)), "y": 0, "z": 0, "ry": -6 if k % 2 else 6, "dur": 0.7}])
    return "".join(world), ""

SETS = {"stage": set_stage, "frame": set_frame, "turntable": set_turntable, "stack": set_stack, "split": set_split,
        "cards": set_cards, "bars": set_bars, "timeline": set_timeline}

# ================================================================ overlays (any set)
def ov_sign(ctx, o):
    sc = ctx.sc
    sw, sh = (880, 340) if V else (760, 290)
    cx, cy = ctx.focal
    drop = sc.at(o["at"])
    land = round(drop + 0.24, 3)
    lines = "".join(text_item(ctx, dict(l, fx=l.get("fx", "drop"), x=0, w=sw, y=0, size=l.get("size", 84), screen=True))[1] for l in o.get("lines", []))
    slam = ""
    kicks = [[ctx.L(land), 2.4, -6]]
    if o.get("slam"):
        s = o["slam"]
        st = sc.at(s["at"])
        slam = f'<div class="ln" style="position:relative;font-size:{round(172 * TS)}px;margin-top:6px"><span class="w {s.get("cls", "red")}" data-fx="slam" data-t="{ctx.L(st)}">{esc(s["word"])}</span></div>'
        kicks.append([ctx.L(st), -2.6, 7.5])
        ctx.shakes.append([ctx.L(st + 0.05), 24, 0.5])
        EV.append({"t": st, "type": "slam"})
    for l in o.get("lines", []):
        kicks.append([ctx.L(sc.at(l.get("at", 0))), 0, 1.5])
    data = {"drop": ctx.L(drop), "land": ctx.L(land), "kicks": kicks}
    EV.append({"t": drop, "type": "sign"}); EV.append({"t": land, "type": "sign_land"})
    return full(150, f'<div class="p3" data-sign="{j(data)}" style="left:{cx - sw / 2:.0f}px;top:0;width:{sw}px;height:{cy + sh / 2:.0f}px;transform-origin:{sw / 2:.0f}px -700px">'
                     f'<div class="rope" style="left:{sw * 0.145:.0f}px;top:-900px;height:{cy - sh / 2 + 920:.0f}px"></div><div class="rope" style="left:{sw * 0.84:.0f}px;top:-900px;height:{cy - sh / 2 + 920:.0f}px"></div>'
                     f'<div class="p3 signboard" style="left:0;top:{cy - sh / 2:.0f}px;width:{sw}px;height:{sh}px;transform-origin:{sw / 2:.0f}px 0">'
                     f'<div class="sign">{lines}{slam}</div><div class="nail" style="left:{sw * 0.139:.0f}px;top:12px"></div><div class="nail" style="left:{sw * 0.834:.0f}px;top:12px"></div></div></div>'), ""

def ov_rain(ctx, o):
    sc = ctx.sc
    rnd = random.Random(o.get("seed", 5))
    t0 = sc.at(o["at"])
    img = esc(o.get("img", "assets/img/em/bill.jpg"))
    out = []
    for k in range(o.get("n", 30)):
        out.append(f'<div class="p3" style="left:{rnd.uniform(-120, W - 80):.0f}px;top:-260px;transform:translateZ({rnd.uniform(-260, 320):.0f}px)">'
                   f'<div class="fall" data-fx="fall" data-t="{ctx.L(t0 + rnd.uniform(0, 1.2))}" data-dur="{rnd.uniform(1.1, 1.7):.2f}" '
                   f'data-r="{rnd.uniform(-200, 200):.0f}" data-rx="{rnd.uniform(-60, 60):.0f}" data-dy="{H + 500}" style="background-image:url({img})"></div></div>')
    EV.append({"t": t0, "type": "rain"})
    return full(0, "".join(out)), ""

def ov_phone(ctx, o):
    sc = ctx.sc
    up, down = sc.at(o["at"]), sc.at(o["out"]) if o.get("out") else None
    cx = ctx.focal[0]
    scale = 1 if V else 0.66
    top = (640 if V else 150)
    first = ' style="margin-top:26px"'
    rows = "".join(f'<div class="rowx"{first if k == 0 else ""}><span>{esc(a)}</span><span style="color:{c}">{esc(b)}</span></div>'
                   for k, (a, b, c) in enumerate((r + ["#c9c9cf"])[:3] for r in o.get("rows", [])))
    cnt = o["counter"]
    t0, t1 = sc.at(cnt["at"]), sc.at(cnt["until"])
    mid = cnt.get("mid")
    data = {"t0": ctx.L(t0), "t1": ctx.L(t1), "to": cnt["to"], "mid": [ctx.L(sc.at(mid[0])), mid[1]] if mid else None}
    ph = (f'<div class="phone" data-phone="{j(dict(data, up=ctx.L(up), down=ctx.L(down) if down else None))}" style="left:{cx - 320:.0f}px;top:{top}px;transform-origin:50% 0">'
          f'<div class="scr"><div class="isl"></div><div class="sb"><span>3:43</span><span>●●● 5G</span></div><h3>{esc(o.get("title", "Good afternoon"))}</h3>'
          f'<div class="acct"><div class="k">{esc(o.get("label", "Balance"))}</div><div class="bal">{esc(cnt.get("prefix", "$"))}<span class="pbal">0</span></div>'
          f'<div class="k">{esc(o.get("sub", ""))}</div></div><div class="btns"><span>Send</span><span>Pay bills</span><span>Deposit</span></div>{rows}</div></div>')
    if scale != 1:
        ph = f'<div class="p3" style="left:0;top:0;width:{W}px;height:{H}px;transform:scale({scale});transform-origin:{cx:.0f}px 0">{ph}</div>'
    EV.append({"t": up, "type": "phone_up"}); EV.append({"t": t0, "t1": t1, "type": "ticks", "mid": sc.at(mid[0]) if mid else None})
    EV.append({"t": t1, "type": "cash"})
    if down: EV.append({"t": down, "type": "phone_down"})
    if o.get("dof", True):
        ctx.racks.append([ctx.L(up), "rack-out", 8])
        if down: ctx.racks.append([ctx.L(down), "rack-out", 0])
    return full(o.get("z", 190), f'<div class="keep">{ph}</div>'), ""

def ov_question(ctx, o):
    t = ctx.sc.at(o["at"])
    x, y, s = o.get("x", W * 0.74 if V else W * 0.83), o.get("y", 520 if V else 160), o.get("size", 240)
    EV.append({"t": t, "type": "boing"}); EV.append({"t": t, "type": "pop"})
    out = f' data-out="{ctx.L(ctx.sc.at(o["out"]))}"' if o.get("out") else ""
    return "", f'<div class="qmark gold" data-fx="wobble" data-t="{ctx.L(t)}"{out} style="left:{x:.0f}px;top:{y:.0f}px;font-size:{round(s * TS)}px">?</div>'

def ov_comments(ctx, o):
    sc = ctx.sc
    t = sc.at(o["at"])
    tt = sc.at(o.get("type_at", o["at"]))
    bw = 900 if V else 980
    left = (W - bw) / 2 if V else W * 0.06
    top = 1580 if V else 860
    chips = "".join(f'<div class="chip" data-fx="pop" data-t="{ctx.L(sc.at(c["at"]))}" style="left:{left + 30 + k * (180 if V else 220):.0f}px;top:{top - 250 + k * 120 - (0 if V else 40):.0f}px">'
                    f'<b>{esc(c["user"])}</b>{esc(c["text"])}</div>' for k, c in enumerate(o.get("chips", [])))
    for c in o.get("chips", []): EV.append({"t": sc.at(c["at"]), "type": "pop"})
    msg = o.get("text", "")
    EV.append({"t": t, "type": "cta"}); EV.append({"t": tt, "t1": END - 0.35, "type": "typing", "n": len(msg)})
    return "", (chips + f'<div class="cbox" data-fx="cta" data-t="{ctx.L(t)}" style="left:{left:.0f}px;top:{top}px;width:{bw}px"><div class="av">{esc(o.get("avatar", "N"))}</div>'
                        f'<div class="txt"><span class="ph" data-fx="hide" data-t="{ctx.L(tt)}">Add a comment…</span><span data-fx="type" data-t0="{ctx.L(tt)}" data-t1="{ctx.L(END - 0.35 if sc.end >= END - 0.01 else sc.end - 0.2)}" '
                        f'data-text="{esc(msg)}"></span></div><div class="send"></div></div>')

OVERLAYS = {"sign": ov_sign, "rain": ov_rain, "phone": ov_phone, "question": ov_question, "comments": ov_comments}

# ================================================================ default camera per set
def default_cam(sc, ctx):
    s = sc.d["set"]
    if s == "stage": return [["dolly-in", 0, {"blur": sc.t < 0.05}], ["push", 0.8]]
    if s == "frame":
        legs = [["rush-in", 0], ["push", 0.72]]
        tun = sc.d.get("opts", {}).get("tunnel")
        if tun: legs.append(["pull-back", sc.at(tun.get("at", 0)) - sc.t - 0.04])
        return legs
    if s == "stack":
        o = sc.d["opts"]
        legs = [["fly", 0, {"from": {"x": 330, "y": -40, "z": 560, "rx": -4, "ry": 12}, "x": 120, "y": 40, "z": -180, "ry": 4, "dur": 0.9}],
                ["truck", sc.at(o["right"]["from"]) - sc.t - 0.33, {"x": -170, "z": -120, "ry": -3}],
                ["crane", sc.at(o["right"]["from"]) - sc.t, {"y": ctx.stack["h"] * (0.55 if V else 0.5), "dur": ctx.stack["t1"] - ctx.stack["t0"] + 0.2}],
                ["orbit", sc.at(o["right"]["to"]) - sc.t + 0.2, {"x": 0, "y": ctx.stack["h"] * 0.3, "z": -420, "ry": 9, "dur": 1.2}]]
        if o.get("mult"):
            legs.append(["orbit", sc.at(o["mult"]["count_from"]) - sc.t - 0.16, {"x": 60, "y": ctx.stack["h"] * 0.22, "z": -560, "ry": -16, "dur": 0.6}])
        return legs
    if s in ("cards", "timeline"): return [["drift", 0]]
    return [["whip-in", 0, {"dir": "r"}], ["drift", 0.34]]

# ================================================================ build
def resolve_cam(sc, ctx):
    legs = []
    for leg in sc.d.get("cam") or default_cam(sc, ctx):
        kind, at, prm = (leg + [{}])[:3] if isinstance(leg, list) else (leg, 0, {})
        t = sc.at(at) if isinstance(at, str) else sc.t + at
        legs.append([kind, ctx.L(t), prm])
    exit_kind = sc.d.get("exit")
    if exit_kind:
        d = {"zoom-through": 0.14, "whip-out": 0.17, "rise-out": 0.12}.get(exit_kind.split()[0] if " " in exit_kind else exit_kind, 0.15)
        legs.append([exit_kind, ctx.L(sc.end - d), {"dur": d}])
        EV.append({"t": sc.end - d - 0.1, "type": "whoosh", "dur": d + 0.25})
    return sorted(legs + ctx.legs, key=lambda x: x[1])

sections = sorted((P / "build/shotlists").glob("*.json"))
all_scenes, cursor = [], 0
for f in sections:
    data = json.loads(f.read_text())
    for d in data["scenes"]:
        if d.get("cue", 0) in (0, "0") and not all_scenes:
            i, t = 0, 0.0
        else:
            i = find(d["cue"], cursor)
            t = round(max(0.0, WORDS[i]["start"] - LEAD), 3)
        cursor = i
        all_scenes.append(Scene(d, i, t, f.stem))
for k, sc in enumerate(all_scenes):
    sc.end = all_scenes[k + 1].t if k + 1 < len(all_scenes) else END

css = (KIT / "em.css").read_text()
js = (KIT / "em.js").read_text()
(P / "compositions").mkdir(exist_ok=True)
hosts = []
EV.append({"t": 0.0, "type": "open"})
for si, f in enumerate(sections):
    secid = "em-" + re.sub(r"[^a-z0-9-]", "-", f.stem.lower())     # ids must not start with a digit (querySelector)
    scs = [s for s in all_scenes if s.sec == f.stem]
    base, send = scs[0].t, scs[-1].end
    dur = round(send - base, 3)
    markup, specs = [], []
    for k, sc in enumerate(scs):
        sid = f"{secid}-s{k + 1}"
        ctx = Ctx(sc, sid, base)
        o = sc.d.get("opts", {})
        if sc.d["set"] not in SETS: raise SystemExit(f"unknown set {sc.d['set']!r} in {f.name}")
        world, screen = SETS[sc.d["set"]](ctx, o)
        for ov in sc.d.get("overlays", []):
            w2, s2 = OVERLAYS[ov["type"]](ctx, ov)
            world += w2; screen += s2
        for p in sc.d.get("props", []):
            world += prop(ctx, p)
        for it in sc.d.get("text", []):
            w2, s2 = text_item(ctx, it)
            world += w2; screen += s2
        for sh in sc.d.get("shake", []):
            ctx.shakes.append([ctx.L(sc.at(sh[0]) + 0.04), sh[1] if len(sh) > 1 else 20, sh[2] if len(sh) > 2 else 0.45])
        legs = resolve_cam(sc, ctx)
        first = legs[0][0] if legs else "cut"
        if sc.t > 0:
            EV.append({"t": sc.t, "type": "cut", "kind": first})
        rv = sc.d.get("reveal")
        if rv:
            rv = rv if isinstance(rv, dict) else {"at": rv}
            EV.append({"t": sc.at(rv["at"]), "from": sc.at(rv.get("from", 0)), "type": "reveal"})
        mus = sc.d.get("music")
        for style, at in ([[mus, 0]] if isinstance(mus, str) else (mus or [])):   # "full" at the scene start, or [["low", "so"], ["boost", "tell"]]
            EV.append({"t": sc.at(at), "type": "music", "style": style})
        markup.append(f'<div id="{sid}" class="scene clip" data-start="{ctx.L(sc.t)}" data-duration="{round(sc.end - sc.t, 3)}" data-track-index="{2 + k % 2}" '
                      f'data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion>'
                      f'<div class="stage" id="{sid}-st"><div class="shake" id="{sid}-sh"><div class="world" id="{sid}-w" data-layout-allow-overflow>{world}</div></div></div>'
                      f'{screen}<div class="grain" data-layout-ignore></div><div class="vig" data-layout-ignore></div></div>')
        specs.append({"id": sid, "t": ctx.L(sc.t), "end": ctx.L(sc.end), "set": sc.d["set"], "cam": legs, "shakes": ctx.shakes, "racks": ctx.racks})
    page = f'''<!DOCTYPE html>
<html>
  <head><meta charset="UTF-8"></head>
  <body>
    <template>
      <style>
{css}
      </style>
      <div id="{secid}-root" data-composition-id="{secid}" data-width="{W}" data-height="{H}" data-duration="{dur}">
        <div class="em {ASPECT}">
{chr(10).join(markup)}
        </div>
      </div>
      <script>
{js}
        (function () {{
          const root = document.getElementById("{secid}-root");
          const tl = gsap.timeline({{ paused: true }});
          EM(root, tl, {json.dumps(specs)});
          window.__timelines["{secid}"] = tl;
        }})();
      </script>
    </template>
  </body>
</html>
'''
    (P / "compositions" / f"{secid}.html").write_text(page)
    hosts.append(f'      <div id="el-{secid}" data-composition-id="{secid}" data-composition-src="compositions/{secid}.html" '
                 f'data-start="{base:.3f}" data-duration="{dur}" data-track-index="{1 + si % 2}" data-width="{W}" data-height="{H}"></div>')

title = esc(CFG.get("title", P.name))
(P / "index.html").write_text(f'''<!doctype html>
<html lang="en" data-resolution="{"portrait" if V else "landscape"}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; }}
      [data-composition-id="main"] > div[data-composition-src] {{ position: absolute; inset: 0; }}
    </style>
  </head>
  <body>
    <!-- {title}: explainatory-motion (src/hyperframes/kits/explainatory-motion/assemble.py). Edit build/shotlists, not this file. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="{W}" data-height="{H}" data-motion-blur="on" data-motion-blur-events="on">
{chr(10).join(hosts)}
      <audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{END}" data-track-index="0" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
''')
EV.sort(key=lambda e: e["t"])
json.dump({"end": END, "aspect": ASPECT, "cuts": [s.t for s in all_scenes],
           "sections": [[s.sec, s.t] for k, s in enumerate(all_scenes) if k == 0 or all_scenes[k - 1].sec != s.sec],
           "events": EV}, open(P / "build/events.json", "w"), indent=0)
print(f"{len(sections)} sections, {len(all_scenes)} scenes, {len(EV)} events, END {END} s, aspect {ASPECT} ({W}x{H})")
