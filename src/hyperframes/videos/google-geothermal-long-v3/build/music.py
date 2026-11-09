"""Music bed: "Impact Andante" by Kevin MacLeod (incompetech.com), CC BY 4.0, looped under the whole video at bed level
(-31 LUFS before the voice carve in assemble.py). It lifts a little into each chapter card (the section's "pre"
seconds), like the ref's music rising into its title cards, and ducks out under the ident, which has its own beat.
usage: python3 build/music.py   (after build/assemble.py has written build/sections.timeline.json)  ->  assets/music/bed-full.wav
then run build/assemble.py again so index.html picks the bed up."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACK = ROOT.parents[3] / "src/assets/music/Impact Andante.mp3"
rows = [r for r in json.loads((ROOT / "build/sections.timeline.json").read_text()) if r["duration"]]
pre = {s["id"]: s.get("pre", 0.4) for s in json.loads((ROOT / "build/sections.json").read_text())}
total = rows[-1]["start"] + rows[-1]["duration"]
out = ROOT / "assets/music/bed-full.wav"
out.parent.mkdir(parents=True, exist_ok=True)

# volume envelope (linear gain) as one ffmpeg expression: 1 = bed level
terms = []
ident = next((r for r in rows if r["id"] == "ident"), None)
if ident:  # out over 0.35 s before the ident, silent under it, back in over 1.2 s after
    a, b = ident["start"], ident["start"] + ident["duration"]
    terms.append(f"if(between(t,{a - 0.35:.3f},{a:.3f}),({a:.3f}-t)/0.35,1)")
    terms.append(f"if(between(t,{a:.3f},{b:.3f}),0,1)")
    terms.append(f"if(between(t,{b:.3f},{b + 1.2:.3f}),(t-{b:.3f})/1.2,1)")
for r in rows[1:]:  # a +4 dB swell over each chapter card, easing back as the voice starts
    a, p = r["start"], pre.get(r["id"], 0)  # the ident is in the timeline but is not a section
    if p >= 1.0:
        terms.append(f"if(between(t,{a:.3f},{a + p + 0.8:.3f}),1+0.58*sin(PI*(t-{a:.3f})/{p + 0.8:.3f}),1)")
vol = "*".join(terms) or "1"
f = (f"[0]aloop=loop=-1:size=2e9,atrim=0:{total + 1:.2f},asetpts=PTS-STARTPTS,loudnorm=I=-31:TP=-3:LRA=11,aresample=48000,"
     f"volume='{vol}':eval=frame,afade=t=in:d=0.8,afade=t=out:st={total - 2.5:.2f}:d=2.5,atrim=0:{total:.3f}")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(TRACK), "-filter_complex", f, "-ac", "2", str(out)], check=True)
print(f"bed {total:.1f} s · {len(rows) - 1} chapter swells" + (" · ident hole" if ident else ""))
