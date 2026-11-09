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

SAFE = (70, 260, 900, 1400)    # 9:16 text box (x0, y0, x1, y1): clear of the Shorts header, right-hand buttons and bottom title

def default_slots():
    """(left, width, top[, align]); 9:16 centres text inside SAFE above/below the subject, 16:9 runs a left-aligned column beside it"""
    if V:
        return {"top": (70, 830, 290), "top2": (70, 830, 410), "head": (70, 830, 290), "mid": (70, 830, 860),
                "bottom": (70, 830, 1180), "bottom2": (70, 830, 1290), "low": (70, 830, 1290)}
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
    if not item.get("noguard"):
        txt = re.sub(r"[*!+]", "", item.get("words") or f'{item.get("prefix", "")}{item.get("to", "")}{item.get("suffix", "")}')
        if fx == "count" and item.get("fmt") == "comma": txt += "," * (len(str(item.get("to", ""))) // 3)
        est = len(txt) * size * 0.6
        if V and est > width + 2: raise SystemExit(f"text too wide for its {width}px slot (~{est:.0f}px): {txt!r} - lower its size")
        safe_check(left, top, width, size * 1.05, txt)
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
        floor = (f'<div class="p3" style="left:{-W * o.get("floor_wx", 1.4):.0f}px;top:{floor_y}px;width:{W * (2 * o.get("floor_wx", 1.4) + 1):.0f}px;height:{o.get("floor_h", 1150)}px;transform:translateZ(-420px) rotateX(90deg);'
                 f'transform-origin:50% 0;background:radial-gradient(30% 40% at 50% 0%,rgba(255,255,255,.22),transparent 70%),linear-gradient({c3},{o.get("floor_c", "#121c5a")} 70%)"></div>')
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

def podium(logo, ctx=None, logos=None):
    """logo: one image at rest; logos: [{img, at}] stacked on the front, each popping in on its cue"""
    lg = f'<img src="{esc(logo)}" alt="" style="position:absolute;left:205px;top:150px;width:150px">' if logo else ""
    for k, l in enumerate(logos or []):
        t = ctx.sc.at(l["at"]) if l.get("at") is not None else None
        fx = f'data-fx="pop" data-t="{ctx.L(t)}"' if t is not None else ""
        if t is not None: EV.append({"t": t, "type": "pop"})
        lg += f'<img src="{esc(l["img"])}" alt="" {fx} style="position:absolute;left:{280 - l.get("w", 300) / 2:.0f}px;top:{110 + k * 120}px;width:{l.get("w", 300)}px">'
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
                     f'{podium(o.get("logo"), ctx, o.get("logos"))}</div>')
    ctx.slots["head"] = (ctx.slots["head"][0], ctx.slots["head"][1], max(SAFE[1] + 10, top - 320) if V else ctx.slots["head"][2])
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
        ctx.slots.update({"top": (70, 830, 330), "bottom": (70, 830, 1250)})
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
                               "size": round(rh * 0.73 / TS), "cls": "white", "z": 0, "noguard": True})[0]
        world.append(full(14, f'<div class="ribbon" data-fx="sweep" data-t="{ctx.L(rib_t - 0.04)}" style="left:{cx - rw / 2:.0f}px;top:{ry:.0f}px;width:{rw}px;height:{rh}px">{logo}</div>'))
        world.append(line.replace("transform:translateZ(0px)", "transform:translateZ(16px)"))
        EV.append({"t": rib_t, "type": "swish"}); EV.append({"t": rib_t + 0.12, "type": "pop"})
    return "".join(world), ""

def set_turntable(ctx, o):
    cx, cy, gw = (540, 900, 1000) if V else (W * 0.66, 520, 900)
    ctx.focal = (cx, cy)
    img = o["img"]
    gh = gw * o.get("ratio", 0.445)
    heat = ""
    if o.get("heat"):                                   # the object turns red-hot between heat.at and heat.until
        h0, h1 = ctx.sc.at(o["heat"]["at"]), ctx.sc.at(o["heat"]["until"])
        heat = (f'<img class="redhot" src="{esc(img)}" alt="" {fxa(ctx, "fadein", h0, t1=h1, to=1)} style="width:{gw}px">'
                f'<div class="hotbloom" {fxa(ctx, "fadein", h0 + (h1 - h0) * 0.4, t1=h1, to=1)}></div>')
        EV.append({"t": h0, "t1": h1, "type": "rise_long"}); EV.append({"t": h1, "type": "hiss"})
    world = [bg("neon", ctx, {"floor_y": cy + (480 if V else 330)}),
             full(-90, f'<div class="rgb layer" data-fx="spin2d" style="left:{cx - gw * 0.41:.0f}px;top:{cy - gh * 0.75:.0f}px;width:{gw * 0.82:.0f}px;height:{gh * 0.95:.0f}px;--dof:50px;opacity:.9"></div>'),
             full(0, f'<div class="p3" data-fx="turntable" style="left:{cx - gw / 2:.0f}px;top:{cy - gh / 2:.0f}px;width:{gw}px;height:{gh:.0f}px"><img src="{esc(img)}" alt="" style="width:{gw}px">{heat}</div>')]
    if V:
        ctx.slots.update({"top": (70, 830, 290), "top2": (70, 830, 410), "bottom": (70, 830, 1150), "bottom2": (70, 830, 1270), "low": (70, 830, 1290)})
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
    BH = o.get("bh", BH)                               # thinner bricks for tall towers (25 bricks)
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
        ctx.slots.update({"top": (70, 830, 290), "top2": (70, 830, 520), "mid": (70, 830, 690), "bottom": (70, 830, top + DH + 64), "bottom2": (70, 830, top + DH + 168)})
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
    floor = o.get("floor", 1500 if V else 900)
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

# ---------------------------------------------------------------- real-asset 3D sets: map / block / globe / plant
# Built for google-geothermal-v2 after the flat-SVG v1 rated 40% of jensen-myth-v2: real photos and satellite tiles
# on CSS-3D planes and cuboids, laid out on the 9:16 canvas (fit() scales them into the right of a 16:9 frame).
def fxa(ctx, fx, t, **kw):
    """data-fx attributes; t in absolute seconds; extra data-* from kw (t1 is absolute too)"""
    s = f'data-fx="{fx}" data-t="{ctx.L(t)}"'
    for k, v in kw.items():
        v = ctx.L(v) if k == "t1" else v
        s += f' data-{k.replace("_", "-")}="{esc(v if not isinstance(v, (list, dict)) else json.dumps(v))}"'
    return s

def fit(inner):
    if V: return inner
    s = H / 1920
    return (f'<div class="p3" style="left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;'
            f'transform:translateX({W * 0.63 - 540 * s:.0f}px) scale({s:.4f})">{inner}</div>')

def safe_check(x, y, w, h, what):
    if V and (x < SAFE[0] - 1 or y < SAFE[1] - 1 or x + w > SAFE[2] + 1 or y + h > SAFE[3] + 1):
        raise SystemExit(f"text outside the Shorts safe zone {SAFE}: {what!r} at x {x:.0f}-{x + w:.0f}, y {y:.0f}-{y + h:.0f}")

def tag(ctx, x, y, text, t, size=40, color="#fff", z=110):
    """a small label chip in the world, centred on x"""
    w = len(text) * size * 0.66 + 44
    safe_check(x - w / 2, y, w, size * 1.5, text)
    EV.append({"t": t, "type": "pop"})
    return p3(x - w / 2, y, z, f'<div class="chiptag" {fxa(ctx, "pop", t)} style="font-size:{size}px;color:{color};width:{w:.0f}px">{esc(text)}</div>')

def motes(n, seed, box):
    rnd = random.Random(seed); x0, y0, x1, y1 = box
    return "".join(f'<div class="p3" style="left:{rnd.uniform(x0, x1):.0f}px;top:{rnd.uniform(y0, y1):.0f}px;transform:translateZ({rnd.uniform(-400, 300):.0f}px)">'
                   f'<div class="mote" data-float="1" style="width:{rnd.uniform(3, 8):.1f}px;height:{rnd.uniform(3, 8):.1f}px;opacity:{rnd.uniform(.25, .7):.2f}"></div></div>'
                   for _ in range(n))

def stars(seed=3):
    rnd = random.Random(seed)
    dots = ",".join(f"{rnd.uniform(-1600, 2700):.0f}px {rnd.uniform(-1400, 3300):.0f}px 0 {rnd.choice((0, 0, 1)):d}px rgba(255,255,255,{rnd.uniform(.3, .9):.2f})" for _ in range(260))
    return full(-900, f'<div style="position:absolute;left:0;top:0;width:2px;height:2px;border-radius:50%;box-shadow:{dots}"></div>')

def set_map(ctx, o):
    """a real satellite zoom (maptiles.py) on a 3D plane tilted under the camera.
    opts: name, zoom [[at, level], ...] (level 0 = widest, +1 = 4x closer), tilt, cy,
          states [{name, at, lift, color}], pin {at, flag_at, logos: [img, ...]}, pins [{name, at, logos, label}],
          scribble {at, r}"""
    sc = ctx.sc
    m = json.loads((P / f"build/map-{o['name']}.json").read_text())
    S = m["size"]; M = o.get("plane", 1500); k = M / S
    cx, cy, tilt = 540, o.get("cy", 1040), o.get("tilt", 46)
    keys = [[ctx.L(sc.at(a)), p] for a, p in o.get("zoom", [[0, 0]])]
    def p_at(tl):
        if tl <= keys[0][0]: return keys[0][1]
        for (a, pa), (b, pb) in zip(keys, keys[1:]):
            if tl <= b: x = (tl - a) / max(b - a, 1e-6); return pa + (pb - pa) * x * x * (3 - 2 * x)
        return keys[-1][1]
    imgs = "".join(f'<img data-lvl="{i}" src="assets/img/map/{o["name"]}-z{z}.jpg" alt="" style="position:absolute;left:{(M - M / 4 ** i) / 2:.2f}px;top:{(M - M / 4 ** i) / 2:.2f}px;'
                   f'width:{M / 4 ** i:.3f}px;height:{M / 4 ** i:.3f}px">' for i, z in enumerate(m["levels"]))
    states = ""
    for st in o.get("states", []):
        d = m["states"][st["name"]]; c = st.get("color", "#ffd84a"); t = sc.at(st["at"])
        svg = lambda inner, extra="": f'<svg data-lvl="0" viewBox="0 0 {S} {S}" width="{M}" height="{M}" style="position:absolute;left:0;top:0;overflow:visible" {extra}>{inner}</svg>'
        if st.get("lift"):
            tlft = sc.at(st["lift"])
            for n in range(1, 9):              # the extruded slab: copies lifted to stepped heights, the top one tinted
                top = n == 8
                states += f'<div class="p3" style="left:0;top:0" {fxa(ctx, "lift", tlft, z=n * 6)}>' + svg(
                    f'<path d="{d}" fill="{c if top else "#7a5a10"}" fill-opacity="{0.32 if top else 0.1}" stroke="{c}" stroke-width="{2.2 if top else 1}"/>') + '</div>'
            EV.append({"t": tlft, "type": "thump"}); EV.append({"t": tlft, "type": "rise_long", "t1": tlft + 0.5})
        states += svg(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="3" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" {fxa(ctx, "draw", t, t1=t + 0.7)}/>'
                      f'<path d="{d}" fill="{c}" fill-opacity="0" {fxa(ctx, "fadein", t + 0.5, t1=t + 0.9, to=0.28)}/>')
        if st.get("out"):
            states = f'<div class="p3" style="left:0;top:0" {fxa(ctx, "fadeout", sc.at(st["out"]), t1=sc.at(st["out"]) + 0.35)}>{states}</div>'
        EV.append({"t": t, "type": "marker"})
    plane = [f'<div class="p3 mapz" data-zoom="{j(keys)}" data-m="{M}" style="left:0;top:0;width:{M}px;height:{M}px">{imgs}{states}</div>']
    def stand(x, y, inner, z=0):              # something standing upright on the tilted plane at plane px (x, y)
        return f'<div class="p3" style="left:{x:.0f}px;top:{y:.0f}px;transform:translateZ({z}px) rotateX({-tilt}deg);transform-origin:0 0">{inner}</div>'
    def pin_html(p, color):
        t = sc.at(p["at"]); EV.append({"t": t, "type": "thump"})
        logos = "".join(f'<img src="{esc(img)}" alt="" style="height:62px;display:block;margin:10px 0">' for img in p.get("logos", []))
        side = "right:56px" if p.get("flag_side") == "left" else "left:56px"
        flag = (f'<div class="pflag" {fxa(ctx, "pop", sc.at(p.get("flag_at", p["at"])) + 0.15)} style="{side};top:-250px">{logos}</div>') if logos else ""
        if logos: EV.append({"t": sc.at(p.get("flag_at", p["at"])) + 0.15, "type": "pop"})
        return (f'<div class="p3" {fxa(ctx, "drop", t)} style="left:0;top:0"><svg class="pin" viewBox="0 0 100 140" style="left:-50px;top:-140px;width:100px;height:140px">'
                f'<path d="M50 136 C30 100 6 76 6 46 A44 44 0 0 1 94 46 C94 76 70 100 50 136 Z" fill="{color}" stroke="#fff" stroke-width="5"/><circle cx="50" cy="46" r="17" fill="#fff"/></svg>{flag}</div>'
                f'<div class="pshadow" {fxa(ctx, "fadein", t, t1=t + 0.3, to=0.6)} style="left:-34px;top:-12px"></div>')
    if o.get("pin"):
        plane.append(stand(M / 2, M / 2, pin_html(o["pin"], o["pin"].get("color", "#e8262d"))))
    for p in o.get("pins", []):
        px, py = m["pins"][p["name"]]
        sc_ = 4 ** p_at(ctx.L(sc.at(p["at"])))
        plane.append(stand(M / 2 + (px - S / 2) * k * sc_, M / 2 + (py - S / 2) * k * sc_, pin_html(p, p.get("color", "#1fb35a"))))
    if o.get("scribble"):
        s = o["scribble"]; r = s.get("r", 120); t = sc.at(s["at"]); rnd = random.Random(9)
        pts = [(M / 2 + (r + rnd.uniform(-10, 10)) * math.cos(a / 30 * 2 * math.pi + 0.3) * 1.15, M / 2 + (r + rnd.uniform(-10, 10)) * math.sin(a / 30 * 2 * math.pi + 0.3)) for a in range(37)]
        dd = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        plane.append(f'<svg viewBox="0 0 {M} {M}" width="{M}" height="{M}" style="position:absolute;left:0;top:0;overflow:visible;transform:translateZ(4px)">'
                     f'<path d="{dd}" fill="none" stroke="#ff2d2d" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" {fxa(ctx, "draw", t, t1=t + 0.55)}/></svg>')
        EV.append({"t": t, "type": "marker"})
    world = (bg("radial-dark", ctx, {"rays": False}) + stars()
             + fit(f'<div class="p3" style="left:{cx - M / 2:.0f}px;top:{cy - M / 2:.0f}px;width:{M}px;height:{M}px;transform:rotateX({tilt}deg)">'
                   f'<div class="mapedge" style="width:{M}px;height:{M}px"></div>{"".join(plane)}</div>'))
    ctx.focal = (cx, cy)
    return world, ""

def thermo_html(ctx, x, y, h, fill):
    """a glass thermometer standing at (x, y), h tall; fill = {at, until, from, to} (0-1 of the tube)"""
    f = (f'<div class="tfill" {fxa(ctx, "fillv", ctx.sc.at(fill["at"]), t1=ctx.sc.at(fill["until"]), origin="50% 100%", **{"from": fill.get("from", 0), "to": fill.get("to", 1)})}'
         f' style="height:{h - 110}px"></div>') if fill else ""
    if fill: EV.append({"t": ctx.sc.at(fill["at"]), "t1": ctx.sc.at(fill["until"]), "type": "rise_long"})
    return (f'<div class="thermo" style="left:{x}px;top:{y}px;height:{h}px"><div class="ttube" style="height:{h - 80}px">{f}'
            + "".join(f'<i style="top:{30 + n * (h - 150) / 6:.0f}px"></i>' for n in range(7)) + '</div><div class="tbulb"></div></div>')

def toy_house(x, y, z):
    """a small toy house (CSS cuboid + roof) standing on (x, y) at depth z"""
    w, h, d = 200, 140, 170
    walls = brick("house", x, y - h, w, h, d, "solid", ("#f3e7d3", "#c9b89c"))
    roof = (f'<div class="p3" style="left:{x - 14}px;top:{y - h - 96}px;transform:translateZ({z}px)">'
            f'<div class="roof" style="width:{w + 28}px;height:{d + 20}px;transform:translateZ({d / 2 + 10:.0f}px) rotateX(48deg)"></div>'
            '</div>')
    door = f'<div class="p3" style="left:{x + w * 0.42:.0f}px;top:{y - 74}px;transform:translateZ({z + d / 2 + 1:.0f}px)"><div style="width:38px;height:74px;background:#7a4f33;border-radius:4px 4px 0 0"></div></div>'
    win = "".join(f'<div class="p3" style="left:{x + xx}px;top:{y - 112}px;transform:translateZ({z + d / 2 + 1:.0f}px)"><div style="width:40px;height:36px;background:#8fd3ff;border:5px solid #5b4636"></div></div>' for xx in (24, 136))
    return f'<div class="p3" style="left:0;top:0;transform:translateZ({z}px)">{walls}</div>{roof}{door}{win}'

def set_block(ctx, o):
    """the hero diorama: a floating 3D cuboid of desert. Satellite top (the map's last zoom), rock-strata front and
    sides, real drill-rig cutouts standing on top, wells drawn on the front face.
    opts: top, front, rig (images); a / b {at, turn, until}; tape (bool); thermo {at, until, from, to};
          crack_at, cold_at, hot_at, oven_at, cool {at, until}, rigs_at [...], house {at, until}"""
    sc = ctx.sc
    BW, BH, BD = 700, 860, 520
    X0, T = 540 - BW / 2, o.get("top_y", 700)
    ctx.focal = (540, T + BH / 2)
    top, front, rigimg = o.get("top", "assets/img/map/red-z13.jpg"), o.get("front", "assets/img/strata.jpg"), o.get("rig", "assets/img/rig.png")
    ax, bx, lat_y = BW * 0.3, BW * 0.7, BH * 0.74
    paths = {"a": f"M{ax} 0 V{lat_y - 70} Q{ax} {lat_y} {ax + 70} {lat_y} H{BW * 0.47}",
             "b": f"M{bx} 0 V{lat_y - 70} Q{bx} {lat_y} {bx - 70} {lat_y} H{BW * 0.53}"}
    up_b = f"M{BW * 0.53} {lat_y} H{bx - 70} Q{bx} {lat_y} {bx} {lat_y - 70} V0"
    svg = []
    if o.get("tape") and o.get("a"):
        a = o["a"]; t0, t1 = sc.at(a["at"]), sc.at(a.get("turn", a["until"]))
        ticks = "".join(f'<path d="M18 {y} H{40 if n % 4 else 52}" stroke="#2b2200" stroke-width="3"/>' for n, y in enumerate(range(0, int(lat_y), 26)))
        svg.append(f'<g {fxa(ctx, "fillv", t0, t1=t1, origin="50% 0%")}><rect x="10" y="0" width="52" height="{lat_y:.0f}" fill="#f7c948" stroke="#8a6a00" stroke-width="3"/>{ticks}</g>')
    for key in ("a", "b"):
        w = o.get(key)
        if not w: continue
        t0, t1 = sc.at(w["at"]), sc.at(w["until"])
        for col, sw in (("#140c08", 34), ("#c9d0dc", 9)):
            svg.append(f'<path d="{paths[key]}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" '
                       f'{fxa(ctx, "draw", t0, t1=t1, ease="none")}/>')
        EV.append({"t": t0, "t1": t1, "type": "drill"})
    for key in [k for k in ("a", "b") if not o.get(k)]:                      # a scene that starts with the wells already drilled
        if o.get("wells_done"):
            svg.append(f'<path d="{paths[key]}" fill="none" stroke="#140c08" stroke-width="34" stroke-linecap="round"/><path d="{paths[key]}" fill="none" stroke="#c9d0dc" stroke-width="9" stroke-linecap="round"/>')
    if o.get("crack_at"):
        tc = sc.at(o["crack_at"]); rnd = random.Random(5)
        for n in range(11):
            y = lat_y - 60 + n * 12
            pts = [(BW * 0.43, y + rnd.uniform(-8, 8))] + [(BW * 0.43 + s * BW * 0.028, y + rnd.uniform(-20, 20)) for s in range(1, 6)]
            dd = "M" + " L".join(f"{x:.0f} {yy:.0f}" for x, yy in pts)
            svg.append(f'<path d="{dd}" fill="none" stroke="#ffe08a" stroke-width="{6 if n % 2 else 3}" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" '
                       f'filter="url(#glowf)" {fxa(ctx, "draw", tc + n * 0.05, t1=tc + n * 0.05 + 0.3)}/>')
        EV.append({"t": tc, "type": "crack"})
    if o.get("cold_at"):
        t = sc.at(o["cold_at"])
        svg.append(f'<path d="{paths["a"]}" fill="none" stroke="#4fc3ff" stroke-width="16" stroke-linecap="round" pathLength="1" stroke-dasharray=".02 .03" opacity="0" filter="url(#glowf)" {fxa(ctx, "flow", t, speed=0.45)}/>')
        EV.append({"t": t, "type": "flow"})
    if o.get("hot_at"):
        t = sc.at(o["hot_at"])
        svg.append(f'<path d="M{BW * 0.47} {lat_y} C{BW * 0.49} {lat_y - 36} {BW * 0.51} {lat_y + 36} {BW * 0.53} {lat_y}" fill="none" stroke="#ffb03a" stroke-width="12" pathLength="1" stroke-dasharray=".12 .1" opacity="0" {fxa(ctx, "flow", t - 0.3, speed=1.4)}/>'
                   f'<path d="{up_b}" fill="none" stroke="#ff7a1a" stroke-width="16" stroke-linecap="round" pathLength="1" stroke-dasharray=".02 .03" opacity="0" filter="url(#glowf)" {fxa(ctx, "flow", t, speed=0.45)}/>')
        EV.append({"t": t, "type": "flow"})
    if o.get("house"):
        hs = o["house"]; t0, t1 = sc.at(hs["at"]), sc.at(hs["until"])
        svg.append(f'<path d="M{BW * 0.55} 0 V{BH * 0.8}" fill="none" stroke="#140c08" stroke-width="22" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" {fxa(ctx, "draw", t0, t1=t1, ease="none")}/>')
        EV.append({"t": t0, "t1": t1, "type": "drill"})
    defs = '<defs><filter id="glowf" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
    heat = f'<div class="heatglow" {fxa(ctx, "glow", sc.t, lo=0.55)}></div>'
    oven = f'<div class="ovenglow" {fxa(ctx, "fadein", sc.at(o["oven_at"]), t1=sc.at(o["oven_at"]) + 0.5, to=1)}></div>' if o.get("oven_at") else ""
    if o.get("oven_at"): EV.append({"t": sc.at(o["oven_at"]), "type": "boom_small"}); ctx.shakes.append([ctx.L(sc.at(o["oven_at"]) + 0.05), 16, 0.4])
    cool = ""
    if o.get("cool"):
        c0, c1 = sc.at(o["cool"]["at"]), sc.at(o["cool"]["until"])
        cool = f'<div class="coolglow" {fxa(ctx, "fadein", c0, t1=c1, to=1)}></div>'
        heat = f'<div class="heatglow" {fxa(ctx, "fadeout", c0, t1=c1)} style="opacity:.9"></div>'
        EV.append({"t": c0, "t1": c1, "type": "cool"})
    faceimg = lambda img, extra="": f'background-image:{extra}url({esc(img)});background-size:cover;background-position:center'
    cube = (f'<div class="p3" style="left:{X0:.0f}px;top:{T}px;width:{BW}px;height:{BH}px">'
            f'<div class="face" style="width:{BW}px;height:{BH}px;transform:translateZ({BD // 2}px);{faceimg(front, "linear-gradient(rgba(0,0,0,.05),rgba(40,10,0,.35)),")}">'
            f'{heat}{cool}{oven}<svg viewBox="0 0 {BW} {BH}" width="{BW}" height="{BH}" style="position:absolute;left:0;top:0;overflow:visible">{defs}{"".join(svg)}</svg></div>'
            f'<div class="face" style="width:{BW}px;height:{BD}px;transform-origin:0 0;transform:translateZ(-{BD // 2}px) rotateX(90deg);{faceimg(top)}"></div>'
            f'<div class="face" style="left:{BW}px;width:{BD}px;height:{BH}px;transform-origin:0 0;transform:translateZ({BD // 2}px) rotateY(90deg);{faceimg(front, "linear-gradient(rgba(0,0,0,.45),rgba(0,0,0,.6)),")}"></div>'
            f'<div class="face" style="left:0;width:{BD}px;height:{BH}px;transform-origin:0 0;transform:translateZ(-{BD // 2}px) rotateY(-90deg);{faceimg(front, "linear-gradient(rgba(0,0,0,.45),rgba(0,0,0,.6)),")}"></div>'
            '</div>')
    RH = o.get("rig_h", 360); RW = RH * 0.717
    props = []
    for key, x in (("a", ax), ("b", bx)):
        w = o.get(key)
        if w or o.get("wells_done"):
            t = sc.at(w["at"]) - 0.35 if w else sc.t
            props.append(p3(X0 + x - RW / 2, T - RH + 14, BD // 2 - 26, f'<img src="{esc(rigimg)}" alt="" style="width:{RW:.0f}px" {fxa(ctx, "drop", t)}>'))
            if w: EV.append({"t": t, "type": "thump"}); props.append(p3(X0 + x - 40, T - 30, BD // 2 - 20, f'<div class="sparks" {fxa(ctx, "glow", sc.at(w["at"]), lo=0.1)}></div>'))
    if o.get("hot_at"):
        props += [p3(X0 + bx - 40 + n * 22, T - RH * 0.9, BD // 2 - 10, f'<div class="steam" {fxa(ctx, "puff", sc.at(o["hot_at"]) + 0.25 + n * 0.2, per=1.0, h=360, dx=(n - 1) * 60, grow=2.6)}></div>') for n in range(4)]
        EV.append({"t": sc.at(o["hot_at"]) + 0.25, "type": "hiss"})
    for n, at in enumerate(o.get("rigs_at", [])):
        t = sc.at(at); x = X0 + BW * (0.14 + 0.24 * n) - RW * 0.35; z = -BD // 2 + 130 + (n % 2) * 120
        props.append(p3(x, T - RH * 0.7 + 10 - (BD // 2 - z) * 0.0, z, f'<img src="{esc(rigimg)}" alt="" style="width:{RW * 0.7:.0f}px" {fxa(ctx, "drop", t)}>'))
        EV.append({"t": t, "type": "thump"})
    if o.get("house"):
        props.append(toy_house(X0 + BW * 0.55 - 270, T + 6, BD // 2 - 140))
        props.append(p3(X0 + BW * 0.55 - RW * 0.25, T - RH * 0.5 + 10, BD // 2 - 30, f'<img src="{esc(rigimg)}" alt="" style="width:{RW * 0.5:.0f}px" {fxa(ctx, "drop", sc.at(o["house"]["at"]) - 0.3)}>'))
        EV.append({"t": sc.at(o["house"]["at"]) - 0.3, "type": "thump"})
    th = o.get("thermo")
    if th:
        props.append(full(BD // 2 + 60, thermo_html(ctx, 86, T + 120, 640, th)))
    world = (bg("radial-dark", ctx, {"rays": False}) + stars(7)
             + fit(f'<div class="p3 shadowpool" style="left:{X0 - 120:.0f}px;top:{T + BH - 40}px;width:{BW + 240}px;height:200px;transform:translateZ(-300px)"></div>'
                   + full(0, cube) + full(0, "".join(props)) + motes(22, 4, (60, 300, 1020, 1700))))
    if V: ctx.slots.update({"top": (70, 830, 290), "top2": (70, 830, 410)})
    return world, ""

def set_globe(ctx, o):
    """the real Earth (Apollo 17) on a slow turntable; its top-right quarter flies off to show crust / mantle / core.
    opts: img, open_at, labels [[text, at] x3], tag {text, at}"""
    sc = ctx.sc
    G, cx, cy = 860, 540, 900
    ctx.focal = (cx, cy)
    img = esc(o.get("img", "assets/img/earth.jpg"))
    ta = sc.at(o.get("open_at", 0.4))
    disc = lambda extra, mask="": (f'<div class="p3" style="left:{cx - G / 2}px;top:{cy - G / 2}px;width:{G}px;height:{G}px" {extra}>'
                                   f'<div class="globe" style="width:{G}px;height:{G}px;background-image:url({img});{mask}"></div></div>')
    q_hide = "-webkit-mask-image:conic-gradient(transparent 0deg 90deg,#000 90deg);mask-image:conic-gradient(transparent 0deg 90deg,#000 90deg)"
    q_show = "-webkit-mask-image:conic-gradient(#000 0deg 90deg,transparent 90deg);mask-image:conic-gradient(#000 0deg 90deg,transparent 90deg)"
    layers = (f'<div class="p3" style="left:{cx - G / 2}px;top:{cy - G / 2}px;width:{G}px;height:{G}px">'
              f'<div class="layers" style="width:{G}px;height:{G}px;{q_show}"></div>'
              f'<div class="coreglow" {fxa(ctx, "glow", ta + 0.3, lo=0.5)} style="left:{G / 2 - 170}px;top:{G / 2 - 170}px"></div></div>')
    EV.append({"t": ta, "type": "crack"}); EV.append({"t": ta + 0.05, "type": "whoosh", "dur": 0.5})
    labs = "".join(tag(ctx, cx + dx, cy + dy, txt, sc.at(a), 38) for (txt, a), (dx, dy) in zip(o.get("labels", []), ((250, -440), (215, -270), (120, -110))))
    tg = o.get("tag")
    tgh = tag(ctx, cx, cy - G / 2 - 120, tg["text"], sc.at(tg["at"]), 50, "#ffd25a") if tg else ""
    spin = fxa(ctx, "yaw", sc.t, **{"from": -16, "to": 14})
    world = (bg("radial-dark", ctx, {"rays": False}) + stars(11)
             + fit(full(-60, f'<div class="globehalo" style="left:{cx - G * 0.62:.0f}px;top:{cy - G * 0.62:.0f}px;width:{G * 1.24:.0f}px;height:{G * 1.24:.0f}px"></div>')
                   + full(0, f'<div class="p3" style="left:0;top:0" {spin}>' + layers + disc("", q_hide)
                          + disc(fxa(ctx, "flyoff", ta, dx=520, dy=-560, rot=38), q_show) + '</div>')
                   + full(40, labs + tgh)))
    return world, ""

# ---------------------------------------------------------------- loop: the binary (ORC) plant as a flat diagram (v1 look, user's pick)
# One 1000x1500 viewBox drawn as stacked SVG layers at different z for parallax; sized to sit inside SAFE on 9:16.
DGW = 0.82                                       # 9:16 diagram scale: 1000x1500 -> 820x1230 at (90, 300)
def dbox():
    return (90, 300, 1000 * DGW, 1500 * DGW) if V else (W * 0.63 - 333, 40, 667, 1000)

def svgl(z, inner, defs="", dof=0):
    x, y, w, h = dbox()
    return (f'<div class="p3 layer" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;transform:translateZ({z}px);--dof:{dof}px">'
            f'<svg class="dg" viewBox="0 0 1000 1500" width="{w:.0f}" height="{h:.0f}"><defs>{defs}</defs>{inner}</svg></div>')

def label(ctx, x, y, text, t, size=46, fill="#fff"):
    """an SVG label in diagram units, centred on x; checked against SAFE in screen units"""
    bx, by, bw, _ = dbox(); k = bw / 1000
    w = len(text) * size * 0.62 * k
    safe_check(bx + x * k - w / 2, by + (y - size) * k, w, size * 1.2 * k, text)
    EV.append({"t": t, "type": "pop"})
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="800" fill="{fill}" text-anchor="middle" class="dgt" opacity="0" '
            f'{fxa(ctx, "pop", t)}>{esc(text)}</text>')

DG_DEFS = ('<radialGradient id="steam" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#dfe8f2" stop-opacity="0"/></radialGradient>'
           '<linearGradient id="hotrock" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a3b22"/><stop offset=".6" stop-color="#b8431c"/><stop offset="1" stop-color="#ff7a1a"/></linearGradient>'
           '<linearGradient id="metal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5b6170"/><stop offset=".5" stop-color="#c4cad6"/><stop offset="1" stop-color="#4b505c"/></linearGradient>')

def set_loop(ctx, o):
    """binary (organic Rankine) power plant: hot water from the ground heats a second liquid in a heat exchanger,
    its vapour spins a turbine, the generator sparks, both loops recirculate.
    opts: boil_at, spin_at, boom_at, loop_at (numbers or phrases; "end|+1" for a cue the scene doesn't reach), labels"""
    sc = ctx.sc
    x, y, w, h = dbox()
    ctx.focal = (x + w / 2, y + h / 2)
    if not V: ctx.slots.update({k: (70, 760, yy, "left") for k, yy in (("top", 150), ("top2", 270), ("head", 150), ("mid", 470), ("bottom", 700), ("bottom2", 820), ("low", 900))})
    gy = 1260
    t0 = sc.t
    boil, spin, boom_t = sc.at(o["boil_at"]), sc.at(o["spin_at"]), sc.at(o["boom_at"])
    loop_t = sc.at(o["loop_at"]) if o.get("loop_at") else None
    bst = {"boost": ctx.L(loop_t)} if loop_t else {}
    ground = (f'<rect x="0" y="{gy}" width="1000" height="{1500 - gy}" fill="#6f4030"/><rect x="0" y="{gy + 150}" width="1000" height="90" fill="url(#hotrock)"/>'
              f'<rect x="0" y="{gy - 6}" width="1000" height="12" fill="#c9925a"/>')
    hx = '<rect x="150" y="640" width="300" height="300" rx="26" fill="#2c3240" stroke="#8b93a5" stroke-width="6"/>' \
         + "".join(f'<path d="M180 {690 + k * 48} H420" stroke="#ff8a3a" stroke-width="10" opacity=".7"/>' for k in range(5))
    hot_up, cold_dn = "M230 1500 V940", "M370 940 V1500"
    pipes = f'<path d="{hot_up}" stroke="#3a3f4b" stroke-width="40" fill="none"/><path d="{cold_dn}" stroke="#3a3f4b" stroke-width="40" fill="none"/>'
    sec = "M450 700 H620 Q720 700 720 600 V560 M720 300 V210 Q720 150 780 150 H880 Q920 150 920 200 V1030 Q920 1080 870 1080 H700 M560 1080 H500 Q450 1080 450 1020 V880"
    pipes += f'<path d="{sec}" stroke="#3a3f4b" stroke-width="34" fill="none" stroke-linejoin="round"/>'
    cond = '<rect x="560" y="1010" width="140" height="140" rx="20" fill="#24303e" stroke="#7fb4d8" stroke-width="5"/>'
    fan = (f'<g {fxa(ctx, "spinc", t0, turns=1.2)}>' + "".join(f'<path d="M630 1080 L{630 + 46 * math.cos(a):.0f} {1080 + 46 * math.sin(a):.0f}" stroke="#7fb4d8" stroke-width="12" stroke-linecap="round"/>'
                                                       for a in (0, 2.09, 4.19)) + '</g>')
    flows = (f'<path d="{hot_up}" stroke="#ff7a1a" stroke-width="16" fill="none" pathLength="1" stroke-dasharray=".05 .06" opacity="0" {fxa(ctx, "flow", t0 + 0.2, speed=0.8, **bst)}/>'
             f'<path d="{cold_dn}" stroke="#4fc3ff" stroke-width="16" fill="none" pathLength="1" stroke-dasharray=".05 .06" opacity="0" {fxa(ctx, "flow", t0 + 0.2, speed=0.8, **bst)}/>'
             f'<path d="{sec}" stroke="#5ff0c8" stroke-width="12" fill="none" pathLength="1" stroke-dasharray=".012 .018" opacity="0" {fxa(ctx, "flow", boil - 0.4, speed=0.12, **bst)}/>'
             f'<path d="M450 700 H620 Q720 700 720 600 V560" stroke="#ffffff" stroke-width="14" fill="none" pathLength="1" stroke-dasharray=".05 .05" opacity="0" {fxa(ctx, "flow", boil, speed=0.9)}/>')
    puffs = "".join(f'<circle cx="{470 + k * 70}" cy="660" r="{34 + k * 6}" fill="url(#steam)" opacity="0" {fxa(ctx, "puff", boil + k * 0.22, per=0.9, h=170, dx=40)}/>' for k in range(4))
    EV.append({"t": boil, "type": "hiss"})
    blades = "".join(f'<path d="M0 0 C 40 -30 110 -40 128 -12 C 90 -6 40 6 0 0 Z" fill="#d9dee8" stroke="#7b8190" stroke-width="3" transform="rotate({k * 45})"/>' for k in range(8))
    turbine = (f'<circle cx="720" cy="430" r="150" fill="#1f2430" stroke="url(#metal)" stroke-width="14"/>'
               f'<g transform="translate(720 430)"><g {fxa(ctx, "spinup", spin, turns=2.2)}>{blades}<circle r="24" fill="#8b93a5"/></g></g>')
    EV.append({"t": spin, "t1": sc.end, "type": "spinup"})
    gen = ('<rect x="470" y="370" width="110" height="120" rx="16" fill="#3b4150" stroke="#f2b51b" stroke-width="5"/><path d="M580 430 H600" stroke="#8b93a5" stroke-width="16"/>'
           '<path d="M525 370 V150 H300 V120" stroke="#2b2f3a" stroke-width="8" fill="none"/>')
    dc = ('<g><rect x="150" y="10" width="240" height="120" rx="12" fill="#1c2230" stroke="#4a5368" stroke-width="4"/>'
          + "".join(f'<rect x="{168 + k * 44}" y="30" width="30" height="80" rx="4" fill="#0e121a"/>' for k in range(5)) + '</g>')
    leds = (f'<g opacity="0" {fxa(ctx, "spark", boom_t)}>' + "".join(f'<circle cx="{183 + k * 44}" cy="{48 + (k % 3) * 22}" r="7" fill="#7dff8f"/>' for k in range(5))
            + '<path d="M525 368 V150 H300 V122" stroke="#ffe36a" stroke-width="8" fill="none" stroke-linejoin="round"/></g>')
    bolt = (f'<path d="M545 250 L505 330 L540 330 L500 420 L585 310 L548 310 L580 250 Z" fill="#ffe36a" stroke="#ff9d00" stroke-width="5" opacity="0" {fxa(ctx, "spark", boom_t)}/>')
    EV.append({"t": boom_t, "type": "zap"})
    if loop_t: EV.append({"t": loop_t, "type": "flow"})
    labs = ""
    if o.get("labels", True):
        labs = (label(ctx, 300, 995, "HEAT EXCHANGER", boil - 0.6, 40) + label(ctx, 720, 640, "TURBINE", spin, 44)
                + label(ctx, 270, 172, "DATA CENTER", boom_t + 0.1, 36, "#7dff8f") + label(ctx, 630, 1205, "COOL + REPEAT", (loop_t or boom_t + 0.6), 38, "#8fdcff"))
    world = (bg("radial-blue", ctx, {"rays": False})
             + svgl(-120, ground + pipes + cond, DG_DEFS)
             + svgl(-40, hx + flows + fan, DG_DEFS)
             + svgl(30, turbine + gen + dc + leds, DG_DEFS)
             + svgl(80, puffs + bolt + labs, DG_DEFS))
    if V: ctx.slots.update({"top": (70, 830, 262), "top2": (70, 830, 262)})
    return world, ""


# ---------------------------------------------------------------- museum exhibit (last-real-programmers, 2026-11-01)
def case_html(ctx, c, cx, base_y, cw=640, ch=760, cd=360):
    """one glass case on a marble plinth: specimen (bobblehead subject / image / empty), brass plaque, dust"""
    sc = ctx.sc
    pw, ph = cw + 80, 330
    plinth = (f'<div class="p3 cuboid" style="left:{cx - pw / 2:.0f}px;top:{base_y:.0f}px;width:{pw}px;height:{ph}px">'
              f'<div class="xf marble" style="width:{pw}px;height:{ph}px;transform:translateZ({cd / 2 + 40}px)"></div>'
              f'<div class="xf marble top" style="width:{pw}px;height:{cd + 80}px;transform-origin:0 0;transform:translateZ({cd / 2 + 40}px) rotateX(-90deg)"></div>'
              f'<div class="xf marble side" style="width:{cd + 80}px;height:{ph}px;left:{pw}px;transform-origin:0 0;transform:translateZ({cd / 2 + 40}px) rotateY(90deg)"></div>'
              f'<div class="xf marble side" style="width:{cd + 80}px;height:{ph}px;left:0;transform-origin:0 0;transform:translateZ({cd / 2 + 40}px) rotateY(90deg)"></div></div>')
    plaque = ""
    if c.get("plaque"):
        plaque = (f'<div class="p3 plaque" style="left:{cx - 230:.0f}px;top:{base_y + 90:.0f}px;width:460px;transform:translateZ({cd / 2 + 44}px)"'
                  + (f' data-fx="pop" data-t="{ctx.L(sc.at(c["plaque_at"]))}"' if c.get("plaque_at") is not None else "")
                  + f'><i>{esc(c["plaque"])}</i></div>')
    top = base_y - ch
    spec = ""
    if c.get("subject"):
        w = c.get("w", 470)
        rid, rig, bh = rig_html(ctx, c["subject"], cx, base_y - w * 1.25, w, c.get("head", 1.35))
        imp = [[ctx.L(sc.at(b[0]) if isinstance(b, list) else sc.at(b)), b[1] if isinstance(b, list) else 6, 2.2, 0.17] for b in c.get("bob", [])]
        if c.get("boing_at") is not None:
            imp.insert(0, [ctx.L(sc.at(c["boing_at"])), 8, 2.1, 0.16]); EV.append({"t": sc.at(c["boing_at"]), "type": "boing"})
        nod = [[ctx.L(sc.at(n)), 14] for n in c.get("nod", [])]
        ghost = f' data-fx="fadein" data-t="{ctx.L(sc.at(c["ghost_at"]))}"' if c.get("ghost_at") is not None else ""
        spec = (f'<div class="p3" style="left:0;top:0;transform:translateZ(0px);{"opacity:.0;" if ghost else ""}"{ghost}>'
                + rig.replace(f'id="{rid}"', f'id="{rid}" data-bob="{j(imp)}" data-tilt="[]" data-nod="{j(nod)}"')
                + f'<div class="cutclip" style="left:{cx - cw / 2:.0f}px;top:{base_y - 4:.0f}px;width:{cw}px;height:2000px"></div></div>')
    elif c.get("img"):
        iw = c.get("w", 420)
        spec = f'<img class="p3" src="{esc(c["img"])}" alt="" style="left:{cx - iw / 2:.0f}px;top:{base_y - c.get("h", 260):.0f}px;width:{iw}px;transform:translateZ(0)">'
    glass = (f'<div class="p3 cuboid" style="left:{cx - cw / 2:.0f}px;top:{top:.0f}px;width:{cw}px;height:{ch}px">'
             f'<div class="xf glass back" style="width:{cw}px;height:{ch}px;transform:translateZ({-cd / 2}px)"></div>'
             f'<div class="xf glass side" style="width:{cd}px;height:{ch}px;left:0;transform-origin:0 0;transform:translateZ({cd / 2}px) rotateY(90deg)"></div>'
             f'<div class="xf glass side" style="width:{cd}px;height:{ch}px;left:{cw}px;transform-origin:0 0;transform:translateZ({cd / 2}px) rotateY(90deg)"></div>'
             f'<div class="xf glass lid" style="width:{cw}px;height:{cd}px;transform-origin:0 0;transform:translateZ({cd / 2}px) rotateX(-90deg)"></div></div>')
    front = (f'<div class="p3 glass front" style="left:{cx - cw / 2:.0f}px;top:{top:.0f}px;width:{cw}px;height:{ch}px;transform:translateZ({cd / 2}px)">'
             f'<div class="streak"></div>{"<div class=dusty></div>" if c.get("dust") else ""}</div>')
    stamp = ""
    if c.get("stamp"):
        st = c["stamp"]
        stamp = (f'<div class="p3" style="left:{cx - 300:.0f}px;top:{top + ch * 0.38:.0f}px;width:600px;transform:translateZ({cd / 2 + 30}px) rotate(-9deg)">'
                 f'<div class="exstamp" data-fx="slam" data-t="{ctx.L(sc.at(st["at"]))}">{esc(st["text"])}</div></div>')
        EV.append({"t": sc.at(st["at"]), "type": "slam"})
    return plinth + spec + glass + front + plaque + stamp

def set_exhibit(ctx, o):
    """museum hall: dark gallery wall, spotlights, 1..n glass cases on marble plinths.
    opts: cases [{subject|img, x, w, head, bob, nod, boing_at, ghost_at, plaque, plaque_at, dust, stamp {text, at}}], wall, motes"""
    cases = o.get("cases", [{}])
    base_y = o.get("base_y", 760 if not V else 1260)
    floor_y = base_y + 330
    out = [bg("studio", ctx, {"floor_y": floor_y, "wall": tuple(o.get("wall", ("#2c2620", "#1d1813", "#0d0a07"))), "floor_c": "#060504", "floor_h": 3600, "floor_wx": 3.2})]
    n = len(cases)
    xs = [c.get("x", (W / 2 if n == 1 else W / 2 + (k - (n - 1) / 2) * 820)) for k, c in enumerate(cases)]
    for k, (c, x) in enumerate(zip(cases, xs)):
        lamp_y = base_y - 760 - 330
        out.append(full(-200, f'<div class="cone warm" data-fx="flicker" style="left:{x - 1000:.0f}px;top:{lamp_y - 300:.0f}px;width:2000px;height:{floor_y - lamp_y + 300:.0f}px;'
                              f'clip-path:polygon(935px 330px,1065px 330px,1500px 100%,500px 100%)"></div>' + LAMP.format(x=x - 100, y=lamp_y - 360)))
        out.append(case_html(ctx, c, x, base_y))
    if o.get("motes", True):
        out.append(motes(26, 7, (min(xs) - 500, 80, max(xs) + 500, base_y)))
    ctx.focal = (xs[o.get("focus", (n - 1) // 2)] + o.get("sign_dx", 0), base_y - o.get("sign_up", 380))
    return "".join(out), ""

SETS = {"stage": set_stage, "frame": set_frame, "turntable": set_turntable, "stack": set_stack, "split": set_split,
        "cards": set_cards, "bars": set_bars, "timeline": set_timeline, "map": set_map, "block": set_block, "globe": set_globe, "loop": set_loop, "exhibit": set_exhibit}

# ================================================================ overlays (any set)
def ov_sign(ctx, o):
    sc = ctx.sc
    sw, sh = (780, 330) if V else (760, 290)
    cx, cy = ctx.focal
    drop = sc.at(o["at"])
    land = round(drop + 0.24, 3)
    lines = "".join(text_item(ctx, dict(l, fx=l.get("fx", "drop"), x=0, w=sw, y=0, size=l.get("size", 84), screen=True, noguard=True))[1] for l in o.get("lines", []))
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
    top = (430 if V else 150)
    first = ' style="margin-top:26px"'
    rows = "".join(f'<div class="rowx"{first if k == 0 else ""}><span>{esc(a)}</span><span style="color:{c}">{esc(b)}</span></div>'
                   for k, (a, b, c) in enumerate((r + ["#c9c9cf"])[:3] for r in o.get("rows", [])))
    cnt = o["counter"]
    t0, t1 = sc.at(cnt["at"]), sc.at(cnt["until"])
    mid = cnt.get("mid")
    data = {"t0": ctx.L(t0), "t1": ctx.L(t1), "to": cnt["to"], "mid": [ctx.L(sc.at(mid[0])), mid[1]] if mid else None,
            "from": cnt.get("from", 0), "fmt": cnt.get("fmt", "comma")}
    bal_c = ' style="color:%s"' % cnt["color"] if cnt.get("color") else ""
    ph = (f'<div class="phone" data-phone="{j(dict(data, up=ctx.L(up), down=ctx.L(down) if down else None))}" style="left:{cx - 320:.0f}px;top:{top}px;transform-origin:50% 0">'
          f'<div class="scr"><div class="isl"></div><div class="sb"><span>3:43</span><span>●●● 5G</span></div><h3>{esc(o.get("title", "Good afternoon"))}</h3>'
          f'<div class="acct"><div class="k">{esc(o.get("label", "Balance"))}</div><div class="bal"{bal_c}>{esc(cnt.get("prefix", "$"))}<span class="pbal">0</span>{esc(cnt.get("suffix", ""))}</div>'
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
    x, y, s = o.get("x", W * 0.66 if V else W * 0.83), o.get("y", 520 if V else 160), o.get("size", 240)
    EV.append({"t": t, "type": "boing"}); EV.append({"t": t, "type": "pop"})
    out = f' data-out="{ctx.L(ctx.sc.at(o["out"]))}"' if o.get("out") else ""
    return "", f'<div class="qmark gold" data-fx="wobble" data-t="{ctx.L(t)}"{out} style="left:{x:.0f}px;top:{y:.0f}px;font-size:{round(s * TS)}px">?</div>'

def ov_comments(ctx, o):
    sc = ctx.sc
    t = sc.at(o["at"])
    tt = sc.at(o.get("type_at", o["at"]))
    bw = 820 if V else 980
    left = SAFE[0] + 6 if V else W * 0.06
    top = 1250 if V else 860
    chips = "".join(f'<div class="chip" data-fx="pop" data-t="{ctx.L(sc.at(c["at"]))}" style="left:{left + 10 + k * (90 if V else 220):.0f}px;top:{top - 250 + k * 120 - (0 if V else 40):.0f}px">'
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

# silent clips (e.g. 3D inserts cut into another edit) have no mix yet: leave the audio tag out
MIX = (f'<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{END}" data-track-index="0" data-volume="1"></audio>'
       if (P / "assets/mix.wav").exists() or not CFG.get("silent") else "")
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
      {MIX}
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
