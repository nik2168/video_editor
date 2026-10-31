"""Build index.html (+ build/events.json for the sound engine) from build/words.json.

    python3 build/build.py      (from the project root), then build/audio.py

Every hit keys off the hand-checked word starts in words.json (build/align.py). One timeline
dict T is shared by the picture (anim.js) and the sound (audio.py), so a whoosh can't drift
off its move.
"""
import html, json, math, random

W = json.load(open("build/words.json"))
RIG = json.load(open("assets/img/rig.json"))
def t(i): return W[i]["start"]
def e(i): return W[i]["end"]

END = 29.2
# shots: (id, start, end) - cuts sit a beat before the first word of each line
CUTS = {"s1": (0.0, 1.42), "s2": (1.42, 5.62), "s3": (5.62, 9.55), "s4": (9.55, 16.20), "s5": (16.20, 20.32), "s6": (20.32, END)}

# ---------------------------------------------------------------- type helpers
def rise(i, text, cls="", dt=0.0, at=None):
    """a whole word that rises + un-blurs on its spoken word"""
    tt = round(at if at is not None else t(i) + dt, 3)
    return f'<span class="w {cls}" data-t="{tt}">{html.escape(text)}</span>'

def drop(i, text, cls="", span=None, at=None):
    """letters that drop in one by one across the spoken word"""
    t0 = at if at is not None else t(i)
    n = sum(1 for c in text if c != " ")
    dur = span if span is not None else min(0.42, max(0.16, (e(i) - t(i)) * 0.75))
    step = dur / max(n - 1, 1)
    out, k = [], 0
    for c in text:
        if c == " ":
            out.append('<span class="sp"></span>')
            continue
        out.append(f'<span class="lt" data-t="{round(t0 + k * step, 3)}">{html.escape(c)}</span>')
        k += 1
    return f'<span class="wd {cls}">{"".join(out)}</span>'

def line(top, size, *parts, cls="", extra="", style=""):
    return f'<div class="ln {cls}" style="top:{top}px;font-size:{size}px;{style}" {extra}>{" ".join(parts)}</div>'

def p3(x, y, z, inner, cls="", style="", rot=""):
    return f'<div class="p3 {cls}" style="left:{x}px;top:{y}px;transform:translateZ({z}px){rot};{style}">{inner}</div>'

# ---------------------------------------------------------------- bobblehead rig
def rig(pid, cx, top, width):
    k = width / RIG["body"][0]
    bh = RIG["body"][1] * k
    hx, hy = RIG["head_at"][0] * k, RIG["head_at"][1] * k
    hw, hh = RIG["head"][0] * k, RIG["head"][1] * k
    px = RIG["pivot_in_head"][0] * k
    left = cx - (hx + px)
    return (f'<div class="rig layer" id="{pid}" style="left:{left:.1f}px;top:{top}px;width:{width}px;height:{bh:.1f}px">'
            f'<img class="body" src="assets/img/body.png" alt="">'
            f'<div class="hroot" id="{pid}-h" style="left:{hx:.1f}px;top:{hy:.1f}px;width:{hw:.1f}px;height:{hh:.1f}px">'
            f'<div class="hbob" id="{pid}-hb"><img src="assets/img/head.png" alt=""></div></div>'
            f'<img class="collar" src="assets/img/collar.png" alt=""></div>')

LAMP = ('<svg class="lamp" viewBox="0 0 200 400"><line x1="100" y1="-200" x2="100" y2="250" stroke="#0d0f1c" stroke-width="5"/>'
        '<path d="M48 360 L78 250 L122 250 L152 360 Z" fill="#161a2c"/><path d="M78 250 L122 250 L116 236 L84 236 Z" fill="#23283f"/>'
        '<ellipse cx="100" cy="360" rx="52" ry="9" fill="#fff4cf"/></svg>')
PODIUM = ('<svg viewBox="0 0 560 600" width="560" height="600">'
          '<defs><linearGradient id="pd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2e3a"/><stop offset="1" stop-color="#090a0e"/></linearGradient>'
          '<linearGradient id="pt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a3f4d"/><stop offset=".5" stop-color="#6b7183"/><stop offset="1" stop-color="#3a3f4d"/></linearGradient></defs>'
          '<path d="M10 40 L550 40 L510 600 L50 600 Z" fill="url(#pd)"/><rect x="0" y="18" width="560" height="30" rx="6" fill="url(#pt)"/>'
          '<rect x="60" y="56" width="440" height="3" fill="#76b900" opacity=".85"/></svg>'
          '<img src="assets/img/nvidia-eye.svg" alt="" style="position:absolute;left:205px;top:150px;width:150px">')

def stage_set(sid, rig_top):
    """blue studio: wall, floor, hanging lamp + cone, Jensen bobblehead behind a keynote podium"""
    lamp = LAMP.replace('class="lamp"', f'class="lamp" id="{sid}-lamp"')
    return "\n".join([
        f'<div class="p3 layer" id="{sid}-bg" style="left:0;top:0;width:1080px;height:1920px;transform:translateZ(-420px)"><div class="wall-blue"></div></div>',
        f'<div class="p3" style="left:-1460px;top:2150px;width:4000px;height:1150px;transform:translateZ(-420px) rotateX(90deg);transform-origin:50% 0;'
        'background:radial-gradient(30% 40% at 50% 0%,rgba(255,255,255,.22),transparent 70%),linear-gradient(#2a3fae,#121c5a 70%)"></div>',
        p3(0, 0, -260, f'<div class="cone" id="{sid}-cone"></div>{lamp}', style="width:1080px;height:1920px"),
        p3(0, 0, -150, f'<img class="figshadow" src="assets/img/body.png" alt="" style="left:-30px;top:{rig_top + 70}px;width:860px">',
           style="width:1080px;height:1920px"),
    ])

# ---------------------------------------------------------------- scenes
def scene(sid, inner, screen=""):
    a, b = CUTS[sid]
    return (f'<div id="{sid}" class="scene clip" data-start="{a}" data-duration="{round(b - a, 3)}" data-track-index="2" '
            f'data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion>'
            f'<div class="stage" id="{sid}-st"><div class="shake" id="{sid}-sh"><div class="world" id="{sid}-w" data-layout-allow-overflow>'
            f'{inner}</div></div></div>{screen}<div class="grain"></div><div class="vig"></div></div>')

RIG_TOP = 790
S1 = scene("s1", "\n".join([
    stage_set("s1", RIG_TOP),
    p3(0, 0, -150, line(250, 88, rise(0, "EVERYONE"), rise(1, "THINKS")) +
       line(470, 156, drop(2, "JENSEN"), drop(3, "HUANG")), style="width:1080px;height:1920px"),
    p3(0, 0, 0, rig("s1r", 540, RIG_TOP, 860), style="width:1080px;height:1920px"),
    p3(260, 1610, 90, PODIUM, cls="layer", style="width:560px;height:600px"),
]))

# money tunnel: rings of radial bills at increasing depth
rnd = random.Random(11)
def tunnel(cx, cy):
    out = []
    for ring, (r, n, z) in enumerate([(585, 24, 40), (750, 30, -90), (940, 36, -230), (1150, 42, -380), (1380, 48, -540)]):
        bills = []
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (ring % 2)) / n
            x, y = r * math.cos(a), r * math.sin(a) * 1.18
            rot = math.degrees(a) + rnd.uniform(-9, 9)
            tilt = rnd.uniform(-22, 22)
            bills.append(f'<div class="p3" style="left:{x - 150:.0f}px;top:{y - 64:.0f}px;transform:rotateZ({rot:.1f}deg) rotateY({tilt:.0f}deg)">'
                         f'<div class="bill tb" data-ring="{ring}" data-k="{k}"></div></div>')
        out.append(f'<div class="p3 ring" style="left:{cx}px;top:{cy}px;transform:translateZ({z}px)">'
                   f'<div class="p3 ringrot" id="ring{ring}" style="left:0;top:0">{"".join(bills)}</div></div>')
    return "\n".join(out)

THATS = drop(11, "THAT'S", "white", span=0.12)
SIGN = ('<div class="p3" style="left:100px;top:0;width:880px;height:1130px;transform:translateZ(150px)">'
        '<div class="p3" id="signdrop" style="left:0;top:0;width:880px;height:1130px;transform-origin:440px -700px">'
        '<div class="rope" style="left:128px;top:-900px;height:1720px"></div><div class="rope" style="left:740px;top:-900px;height:1720px"></div>'
        '<div class="p3" id="signboard" style="left:0;top:800px;width:880px;height:340px;transform-origin:440px 0">'
        f'<div class="sign">{line(0, 84, THATS, drop(12, "ACTUALLY", "white", span=0.26), style="position:relative;top:auto")}'
        '<div class="ln" style="position:relative;top:auto;font-size:172px;margin-top:6px"><span class="w red" id="wrong">WRONG</span></div></div>'
        '<div class="nail" style="left:122px;top:12px"></div><div class="nail" style="left:734px;top:12px"></div></div></div></div>')
S2 = scene("s2", "\n".join([
    p3(0, 0, -560, '<div class="velvet"></div>', style="width:1080px;height:1920px"),
    tunnel(540, 950),
    p3(0, 0, 0, '<div class="frame" id="frame"><div class="bead"></div><div class="canvas">'
       '<img class="portrait" src="assets/img/j2024.png" alt=""></div><div class="shine" id="shine"></div></div>',
       style="width:1080px;height:1920px"),
    p3(0, 0, 14, '<div class="ribbon" id="ribbon" style="left:90px;top:840px;width:900px">'
       '<img class="eye" id="eye" src="assets/img/nvidia-eye.svg" alt="" style="left:60px"></div>'
       + line(858, 92, drop(6, "GEFORCE", "white", span=0.30), extra='id="gef"', style="left:170px;right:40px"),
       style="width:1080px;height:1920px"),
    p3(0, 0, 40, line(400, 118, rise(4, "GOT"), rise(5, "RICH"))
       + f'<div id="g-cards">{line(1386, 100, rise(7, "GRAPHICS", "gold"), rise(8, "CARDS", "gold"))}</div>'
       + f'<div id="g-gamers">{line(1386, 124, rise(9, "TO"), rise(10, "GAMERS", "gold"))}</div>',
       style="width:1080px;height:1920px"),
    SIGN,
]))

S3 = scene("s3", "\n".join([
    p3(0, 0, -700, '<div class="gbg"></div>', style="width:1080px;height:1920px"),
    p3(0, 0, -520, '<div class="neon layer" style="left:-380px;top:120px;width:900px;height:900px;background:radial-gradient(closest-side,rgba(255,40,160,.55),transparent);--dof:30px"></div>'
       '<div class="neon layer" style="left:620px;top:780px;width:900px;height:900px;background:radial-gradient(closest-side,rgba(40,170,255,.5),transparent);--dof:30px"></div>',
       style="width:1080px;height:1920px"),
    '<div class="p3" style="left:-1460px;top:1380px;width:4000px;height:1500px;transform:translateZ(-700px) rotateX(90deg);transform-origin:50% 0">'
    '<div class="gfloor" style="left:0;top:0;width:4000px;height:1500px"></div></div>',
    p3(130, 600, -90, '<div class="rgb layer" id="rgb" style="left:0;top:0;width:820px;height:420px;--dof:50px;opacity:.9"></div>'),
    p3(40, 680, 0, '<div id="gpuspin" class="p3" style="left:0;top:0;width:1000px;height:445px"><img src="assets/img/gpu.png" alt="" style="width:1000px"></div>'),
    p3(0, 0, 60, line(250, 112, rise(14, "LAST"), rise(15, "YEAR"))
       + '<img id="nvwm" src="assets/img/nvidia-logo-white.svg" alt="" style="position:absolute;left:310px;top:410px;width:460px;opacity:0">',
       style="width:1080px;height:1920px"),
    p3(0, 0, 90, '<div class="ln" style="top:1150px;font-size:230px"><span class="w gold" id="n16w" data-t="' + str(t(18)) + '">$<span id="n16">0</span>B</span></div>'
       + line(1400, 70, rise(19, "BILLION")) + '<div class="ln" style="top:1520px"><span class="pill" id="gpill" '
       'style="background:linear-gradient(90deg,#8a2be2,#ff2f9d);box-shadow:0 0 40px rgba(200,60,255,.7)">GAMING CHIPS</span></div>',
       style="width:1080px;height:1920px"),
]))

# data-center set: one cash brick for gaming, a tower of twelve for AI
BW, BH, BD = 340, 92, 140
def brick(bid, x, y):
    return (f'<div class="brick" id="{bid}" style="left:{x}px;top:{y}px;width:{BW}px;height:{BH}px">'
            f'<div class="f" style="width:{BW}px;height:{BH}px;transform:translateZ({BD // 2}px)"></div>'
            f'<div class="t" style="width:{BW}px;height:{BD}px;transform-origin:0 0;transform:translateZ(-{BD // 2}px) rotateX(90deg)"></div>'
            f'<div class="s" style="left:{BW}px;width:{BD}px;height:{BH}px;transform-origin:0 0;transform:translateZ({BD // 2}px) rotateY(90deg)"></div></div>')
FLOOR_Y = 1480
GX, AX = 120, 610
tower = "".join(f'<div class="p3 tb-wrap" style="left:0;top:0">{brick(f"ab{k}", AX, FLOOR_Y - BH * (k + 1))}</div>' for k in range(12))
S4 = scene("s4", "\n".join([
    p3(0, 0, -1400, '<div class="dcwall layer" style="--dof:5px"></div><div class="dcshade"></div>', style="width:1080px;height:1920px"),
    f'<div class="p3" style="left:-1460px;top:{FLOOR_Y}px;width:4000px;height:2000px;transform:translateZ(-1400px) rotateX(90deg);transform-origin:50% 0">'
    '<div class="dfloor" style="left:0;top:0;width:4000px;height:2000px"></div></div>',
    p3(0, 0, 0, brick("gb", GX, FLOOR_Y - BH) + tower
       + f'<img src="assets/img/gpu.png" alt="" style="position:absolute;left:{GX + 25}px;top:{FLOOR_Y - BH - 128}px;width:290px">',
       style="width:1080px;height:1920px"),
    p3(0, 0, 70, f'<div class="tag" style="left:{GX - 50}px;top:{FLOOR_Y - BH - 250}px;width:400px;font-size:96px"><span class="wd">$16B</span></div>'
       f'<div class="tag" style="left:{GX - 50}px;top:{FLOOR_Y + 40}px;width:400px;font-size:44px">GAMING</div>'
       f'<div class="tag" style="left:{AX - 90}px;top:{FLOOR_Y - BH * 12 - 92}px;width:520px;font-size:48px;color:#b6f56a" id="ailab">A.I. DATA CENTERS</div>'
       f'<div class="ln" style="left:{AX - 160}px;right:auto;width:620px;top:{FLOOR_Y - BH * 12 - 270}px;font-size:150px">'
       f'<span class="w green" id="n194w" data-t="{t(30)}">$<span id="n194">0</span>B</span></div>'
       f'<div class="p3" id="x12" style="left:{GX - 110}px;top:560px;width:520px;text-align:center;opacity:0">'
       f'<div class="wd gold" style="font-size:250px;line-height:1">12×</div></div>'
       f'<div class="ln" style="left:{GX - 110}px;right:auto;width:520px;top:830px;font-size:96px">{rise(40, "TIMES")}</div>'
       f'<div class="ln" style="left:{GX - 110}px;right:auto;width:520px;top:930px;font-size:96px">{rise(41, "MORE", "gold")}</div>',
       style="width:1080px;height:1920px"),
]), screen=f'<div id="sameyr">{line(200, 108, rise(26, "SAME"), rise(27, "YEAR"))}</div>')

DW, DH = 900, 392
CUT = round(DW * 0.92)
S5 = scene("s5", "\n".join([
    p3(0, 0, -700, '<div class="dbg"></div>', style="width:1080px;height:1920px"),
    p3(0, 0, -600, '<div class="rays" id="rays"></div>', style="width:1080px;height:1920px"),
    f'<div class="p3" id="dollar" style="left:90px;top:780px;width:{DW}px;height:{DH}px">'
    f'<div class="dpiece" id="dl" style="left:0;top:0;width:{CUT}px;height:{DH}px"><div class="img" style="left:0;width:{DW}px"></div>'
    f'<div class="scan" id="scan"></div>'
    f'<div class="abs" id="dclab" style="left:0;right:0;top:120px;text-align:center;font-weight:800;font-size:66px;color:#fff;opacity:0;'
    'text-shadow:0 4px 0 #2d5a04,0 10px 24px rgba(0,0,0,.8)">DATA CENTERS</div></div>'
    f'<div class="dpiece" id="dr" style="left:{CUT}px;top:0;width:{DW - CUT}px;height:{DH}px"><div class="img" style="left:-{CUT}px;width:{DW}px"></div></div>'
    f'<div class="scanedge" id="scanedge" style="left:0"></div><div class="cutline" id="cutline" style="left:{CUT - 2}px"></div></div>',
    p3(0, 0, 60, '<div class="ln" style="top:230px;font-size:240px"><span class="w gold" id="n92w" data-t="' + str(t(44)) + '"><span id="n92">0</span>¢</span></div>'
       + line(520, 108, rise(46, "OF"), rise(47, "EVERY"), rise(48, "$1", "green"))
       + line(1236, 88, rise(51, "COMES"), rise(52, "FROM"))
       + line(1340, 118, drop(53, "DATA", "green"), drop(54, "CENTERS", "green")),
       style="width:1080px;height:1920px"),
    p3(0, 0, 40, '<img id="nveye5" src="assets/img/nvidia-logo-white.svg" alt="" style="position:absolute;left:380px;top:690px;width:320px;opacity:0">',
       style="width:1080px;height:1920px"),
]))

rnd2 = random.Random(5)
RAIN = []
for k in range(30):
    RAIN.append(dict(x=rnd2.uniform(-120, 1000), z=rnd2.uniform(-260, 320), d=rnd2.uniform(0, 1.3), r=rnd2.uniform(-200, 200),
                     rx=rnd2.uniform(-60, 60), dur=rnd2.uniform(1.1, 1.7)))
rain = "".join(f'<div class="p3" style="left:{b["x"]:.0f}px;top:-260px;transform:translateZ({b["z"]:.0f}px)"><div class="fallbill" id="fb{k}"></div></div>'
               for k, b in enumerate(RAIN))
PH = '''<div class="phone" id="phone" style="left:220px;top:640px"><div class="scr"><div class="isl"></div>
<div class="sb"><span>3:43</span><span>●●● 5G</span></div><h3>Good afternoon, Jensen</h3>
<div class="acct"><div class="k">Net worth · •••• 4829</div><div class="bal">$<span id="bal">0</span></div><div class="k">Forbes estimate · Oct 2026</div></div>
<div class="btns"><span>Send</span><span>Pay bills</span><span>Deposit</span></div>
<div class="rowx" style="margin-top:26px"><span>Nvidia shares</span><span>≈ 850M</span></div>
<div class="rowx"><span>Salary</span><span>tiny</span></div><div class="rowx"><span>Gaming cards</span><span>not the reason</span></div>
<div class="rowx"><span>A.I. data centers</span><span style="color:#8fe23a">the reason</span></div></div></div>'''
S6 = scene("s6", "\n".join([
    stage_set("s6", RIG_TOP),
    p3(0, 0, 0, rig("s6r", 540, RIG_TOP, 860), style="width:1080px;height:1920px"),
    f'<div class="p3 layer" id="s6-pod" style="left:260px;top:1610px;width:560px;height:600px;transform:translateZ(90px)">{PODIUM}</div>',
    p3(0, 0, 0, rain, style="width:1080px;height:1920px"),
    p3(0, 0, 150, '<div id="gpuq" class="p3" style="left:20px;top:980px;width:440px;height:196px;opacity:0">'
       '<img src="assets/img/gpu.png" alt="" style="width:440px"></div>', style="width:1080px;height:1920px"),
    p3(0, 0, 190, PH, cls="layer", style="width:1080px;height:1920px"),
]), screen="\n".join([
    f'<div id="hW">{line(190, 100, rise(62, "WORTH"), rise(63, "NEARLY"))}{line(310, 142, drop(64, "$200", "gold", span=0.3), drop(65, "BILLION", "gold", span=0.34))}</div>',
    f'<div id="hQ">{line(200, 92, rise(70, "STILL"), rise(71, "A"), rise(72, "GAMING", "gold"))}{line(306, 156, drop(73, "COMPANY?", span=0.3))}</div>',
    '<div class="qmark gold" id="qmark" style="left:800px;top:520px;font-size:240px">?</div>',
    '<div class="chip" id="chip1" style="left:120px;top:1330px"><b>@pcgamer</b>still gaming to me</div>',
    '<div class="chip" id="chip2" style="left:300px;top:1450px"><b>@mlops</b>A.I. company now</div>',
    '<div class="cbox" id="cbox" style="top:1580px;opacity:0"><div class="av">N</div><div class="txt" style="position:relative">'
    '<span class="ph" id="ph" style="position:absolute;left:0;top:0">Add a comment…</span><span id="typed"></span></div><div class="send"></div></div>',
]))

# ---------------------------------------------------------------- timeline shared with audio.py
T = {
    "cuts": {k: list(v) for k, v in CUTS.items()}, "end": END,
    # s1
    "s1_dolly_end": 0.80, "jensen": t(2), "huang": t(3),
    # s2
    "s2_letters": t(6), "ribbon": t(7), "pull": 3.12, "rings_in": 3.16, "gamers": t(9), "sign": 4.16, "sign_land": 4.40,
    "thats": t(11), "actually": t(12), "wrong": t(13), "s2_whip": 5.45,
    # s3
    "nvidia3": t(16), "sold16": t(17), "n16": t(18), "billion16": t(19), "gaming3": t(22), "s3_out": 9.42,
    # s4
    "same": t(26), "sold194": t(29), "stack0": t(30), "stack1": t(32) - 0.02, "n194": t(30), "n194_end": t(32), "ai": t(34),
    "x12_count": t(38), "x12": t(39), "times": t(40), "more": t(41), "s4_out": 16.08,
    # s5
    "bill_in": 16.30, "dcut": CUT, "n92": t(44), "n92_end": t(45), "cents": t(45), "nv5": t(49), "comes": t(51), "dc5": t(53), "s5_out": 20.18,
    # s6
    "one": t(58), "man": t(59), "phone_up": t(60), "worth": t(62), "boost": t(64), "bal_end": t(66), "dollars": t(66),
    "q": t(67) - 0.2, "still": t(70), "gaming6": t(72), "company": t(73), "cta": t(74), "me": t(75), "comments": t(78),
}
T["rain"] = RAIN
json.dump({"T": T, "words": W}, open("build/events.json", "w"), indent=1)

css = open("build/style.css").read()
js = open("build/anim.js").read()
page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
{css}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920" data-motion-blur="on" data-motion-blur-events="on">
<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{END}" data-track-index="0" data-volume="1"></audio>
{S1}
{S2}
{S3}
{S4}
{S5}
{S6}
</div>
<script>
const T = {json.dumps(T)};
{js}
</script>
</body>
</html>
'''
open("index.html", "w").write(page)
print(f"index.html written: END {END}, {len(page) // 1024} KB")
