"""Sound events for the AE build (mirrors ae/s*.jsx timings) -> build/events.json, then sound.py -> assets/mix.wav,
trimmed to the comp length so the bed runs right up to the loop point (no fade)."""
import json, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; REPO = P.parents[3]
DUR = 39.6
E = []
def ev(t, k, **kw): E.append({"t": round(t, 3), "type": k, **kw})
def drops(t0, t1, n): [ev(t0 + (t1 - t0) * i / max(1, n - 1), "drop") for i in range(n)]
# S1 home
ev(0.02, "cut", kind="dolly-in"); drops(0.04, 0.64, 12); drops(0.82, 1.32, 9); ev(1.29, "boom_small")
ev(0.9, "riffle", dur=0.75); ev(1.62, "cash"); ev(2.06, "rise"); ev(2.8, "whoosh"); ev(3.0, "pop"); ev(3.88, "pop")
# S2 safari
ev(4.46, "cut", kind="whip"); drops(5.5, 5.85, 7); ev(5.54, "typing", t1=6.95, n=30); ev(7.35, "rise"); ev(7.92, "pop")
for i in range(4): ev(8.0 + i * 0.08, "drop")
ev(8.72, "boom_small")
# S3 check
ev(9.65, "cut", kind="dolly-in"); drops(9.7, 10.05, 6); ev(10.4, "whoosh"); ev(10.7, "land"); ev(12.44, "pop")
ev(12.76, "reveal", **{"from": 11.9}); ev(13.4, "whoosh"); ev(14.1, "pop"); ev(14.12, "count", t1=14.62, n=12); ev(15.22, "land")
# S4 the 36%
ev(15.55, "cut", kind="whip"); ev(15.7, "whoosh"); ev(16.64, "pop"); ev(17.26, "pop"); ev(17.45, "scan", t1=17.9)
ev(17.5, "reveal", **{"from": 16.2}); ev(18.9, "tear"); ev(19.1, "fly"); ev(19.2, "rise"); ev(19.6, "sparkle")
ev(21.5, "whoosh"); ev(21.85, "card"); ev(22.35, "swish"); ev(22.96, "pop"); ev(23.6, "fly"); ev(24.13, "cash"); ev(24.92, "boom_small")
# S5 why
ev(25.3, "cut", kind="dolly-in"); ev(26.73, "boing"); ev(26.73, "thump"); drops(28.2, 28.6, 10); ev(28.28, "pop"); ev(29.05, "whoosh")
ev(29.2, "card"); ev(30.17, "sign_land"); ev(31.0, "swish")
# S6 everyone
ev(32.1, "cut", kind="whip"); ev(32.22, "pop"); ev(33.05, "ladder", t1=33.9, n=12); ev(34.3, "rise_long", t1=35.3)
for t in (34.7, 35.1, 35.5): ev(t, "thump")
drops(35.6, 36.0, 10); ev(37.07, "pop"); ev(37.98, "slam")
# END -> loop
ev(38.28, "cut"); ev(38.4, "rise_long", t1=DUR)
E.sort(key=lambda e: e["t"])
END = DUR + 0.35   # sound.py stops the bed at END-0.35 and fades after it; we trim at DUR
(P / "build/events.json").write_text(json.dumps({"end": END, "aspect": "v", "cuts": [0.0, 4.46, 9.65, 15.55, 25.3, 32.1, 38.28],
                                                 "sections": [["01-short", 0.0]], "events": E}, indent=0))
# bed tempo: DUR = 23 bars exactly, so bar 1 of the replay lands on the loop point
bpm = round(23 * 4 * 60 / DUR, 3)
(P / "build/sound.json").write_text(json.dumps({"bpm": bpm, "base": "full", "intro": False, "boost_bars": 1}))
em = json.loads((P / "build/em.json").read_text()); em["voice"] = "assets/voice/vo-pro.wav"; (P / "build/em.json").write_text(json.dumps(em, indent=1))
subprocess.run([sys.executable, str(REPO / "src/hyperframes/kits/explainatory-motion/sound.py"), str(P)], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(P / "assets/mix.wav"), "-af", f"atrim=0:{DUR}", str(P / "assets/mix-loop.wav")], check=True)
print("events", len(E), "bpm", bpm, "-> assets/mix-loop.wav")
