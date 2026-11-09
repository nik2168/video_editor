"""Music bed: "Impact Andante" by Kevin MacLeod (incompetech.com), CC BY 4.0, looped under the whole video at bed level
(-31 LUFS before the voice carve in assemble.py). It ducks out under the CODE; intro (the intro has its own score) and
lifts a little into each chapter card (the section's "pre" seconds), like the ref's music rising into its title cards.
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
first = rows[0]
intro_a = first["start"] + first["duration"]  # the intro starts where s1 ends (assemble.py INTRO_AFTER)
intro_b = rows[1]["start"] if len(rows) > 1 else intro_a
if intro_b > intro_a + 0.1:
    # out over 0.35 s before the intro, silent under it, back in over 1.2 s after
    terms.append(f"if(between(t,{intro_a - 0.35:.3f},{intro_a:.3f}),({intro_a:.3f}-t)/0.35,1)")
    terms.append(f"if(between(t,{intro_a:.3f},{intro_b:.3f}),0,1)")
    terms.append(f"if(between(t,{intro_b:.3f},{intro_b + 1.2:.3f}),(t-{intro_b:.3f})/1.2,1)")
for r in rows[1:]:  # a +4 dB swell over each chapter card, easing back as the voice starts
    a, p = r["start"], pre[r["id"]]
    if p >= 1.0:
        terms.append(f"if(between(t,{a:.3f},{a + p + 0.8:.3f}),1+0.58*sin(PI*(t-{a:.3f})/{p + 0.8:.3f}),1)")
vol = "*".join(terms) or "1"
f = (f"[0]aloop=loop=-1:size=2e9,atrim=0:{total + 1:.2f},asetpts=PTS-STARTPTS,loudnorm=I=-31:TP=-3:LRA=11,aresample=48000,"
     f"volume='{vol}':eval=frame,afade=t=in:d=0.8,afade=t=out:st={total - 2.5:.2f}:d=2.5,atrim=0:{total:.3f}")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(TRACK), "-filter_complex", f, "-ac", "2", str(out)], check=True)
print(f"bed {total:.1f} s · intro hole {intro_a:.1f}-{intro_b:.1f} s · {len(rows) - 1} chapter swells")
