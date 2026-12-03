# two-words preview/final mix -> src/hyperframes/videos/two-words/assets/voice/vo.wav (voice + Heartbreaking piano + soft real SFX), -14 LUFS
import subprocess, json
R = "/Users/nikhilkoshal/Documents/video_editor"; SX = R + "/src/assets/sfx/"; DUR = 71
ins = [(R + "/videos/two-words/assets/voice/voice.wav", 0, 1.0), (R + "/videos/two-words/assets/music/Heartbreaking.mp3", 0, None),
       (SX + "notification.mp3", 0.25, 0.35), (SX + "notification.mp3", 21.1, 0.4), (SX + "whoosh-cinematic.mp3", 29.3, 0.35), (SX + "air-swell.wav", 33.0, 0.25)]
keys = [9.96 + i * 0.13 for i in range(7)] + [48.4 + i * 0.19 for i in range(27)] + [53.85]
ins += [(SX + "key-soft.wav", k, 0.18) for k in keys]
# sad "shock" on "Even though he still waits..." (56.94 s): reversed air swell into a deep low-passed impact + sub, soft echo tail (user 11-30)
SHOCK = 56.94
fx = [(SX + "air-swell.wav", SHOCK - 1.1, 0.4, "areverse,lowpass=f=3200"), (SX + "impact-bass-2.mp3", SHOCK, 0.45, "lowpass=f=900,aecho=0.8:0.6:140|300:0.3|0.18"), (SX + "sub-hit.wav", SHOCK, 0.3, "lowpass=f=400")]
beds = [(SX + "ambience-sunny.wav", 30.0, 43.0, 0.28), (SX + "rain-bed.wav", 58.6, DUR, 0.3)]
args, fl, lab = [], [], []
for i, (f, at, g) in enumerate(ins):
    args += ["-i", f]
    if g is None:   # piano: quiet bed, swells on "two words" and the last line, fades out
        v = "(0.2+0.16*between(t,21.5,28.8)*min(1,(t-21.5)/1.2)+0.2*between(t,61.8,71)*min(1,(t-61.8)/2))*(1-0.88*max(0,min(1,(t-56.45)/0.35))*(1-max(0,min(1,(t-57.1)/1.6))))"   # dips to near silence into the shock at 56.94
        fl.append(f"[{i}:a]atrim=0:{DUR},asetpts=PTS-STARTPTS,volume='{v}':eval=frame,afade=t=out:st={DUR-2.2}:d=2.2,aresample=48000[a{i}]")
    else: fl.append(f"[{i}:a]volume={g},adelay={int(at*1000)}:all=1,aresample=48000[a{i}]")
    lab.append(f"[a{i}]")
for f, at, g, chain in fx:
    k = len(lab); args += ["-i", f]; fl.append(f"[{k}:a]{chain},volume={g},adelay={int(at*1000)}:all=1,aresample=48000[a{k}]"); lab.append(f"[a{k}]")
n = len(lab)
for j, (f, a, b, g) in enumerate(beds):
    k = n + j; args += ["-stream_loop", "-1", "-i", f]
    fl.append(f"[{k}:a]atrim=0:{b-a},asetpts=PTS-STARTPTS,volume={g},afade=t=in:d=0.8,afade=t=out:st={b-a-1}:d=1,adelay={int(a*1000)}:all=1,aresample=48000[a{k}]"); lab.append(f"[a{k}]")
# voice stays OUT of any auto-gain (v2's dynamic loudnorm ducked it ~11 dB under the shock): bed/SFX bus is limited alone, then voice added at a fixed gain
GAIN = float(__import__("os").environ.get("GAIN", "3.15"))   # fixed make-up gain -> about -14 LUFS (measured with ebur128)
fl.append("".join(lab[1:]) + f"amix=inputs={len(lab)-1}:normalize=0,volume={GAIN},alimiter=limit=0.5:attack=2:release=80:level=0:latency=1[bus]")
fl.append(f"[a0]volume={GAIN},alimiter=limit=0.75:attack=1:release=40:level=0:latency=1[vox]")   # the voice's own peak control, never driven by SFX
fl.append(f"[vox][bus]amix=inputs=2:normalize=0,atrim=0:{DUR},alimiter=limit=0.95:attack=1:release=40:level=0:latency=1[out]")
out = R + "/src/hyperframes/videos/two-words/assets/voice/vo.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fl), "-map", "[out]", "-ar", "48000", "-ac", "2", out], check=True)
print(out)
