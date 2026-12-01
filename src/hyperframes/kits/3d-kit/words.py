# word times: whisper word ENDS (vw.json: DTW if present, else token offsets) + silence snap -> words.json (id = sentence)
# usage: python3 words.py vw.json words.json voice.wav   (vw.json = whisper-cli -ojf on a 16 kHz copy)
import json, re, subprocess, sys
S, OUT, WAV = sys.argv[1:4]
d = json.load(open(S)); tk = []
for s in d["transcription"]:
    for t in s["tokens"]:
        if t["text"].startswith("["): continue
        x = t["text"]; e = t["t_dtw"] / 100 if t.get("t_dtw", -1) >= 0 else t["offsets"]["to"] / 1000
        if x.startswith(" ") and re.match(r" [\w]", x): tk.append([x.strip(), e])
        elif tk: tk[-1][0] += x.strip(); tk[-1][1] = e if re.match(r"\w|'", x.strip()) or x.strip() in ("000",) else tk[-1][1]
o = subprocess.run(["ffmpeg", "-hide_banner", "-i", WAV, "-af", "silencedetect=noise=-38dB:d=0.2", "-f", "null", "-"], capture_output=True, text=True).stderr
SE = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", o)]
w, i, prev, new = [], 0, 0.0, True
for x, e in tk:
    a = prev; q = [k for k in SE if prev - .25 < k < e]; a = max([a] + q); a = min(a, e - .06)
    w.append({"id": i, "text": x, "start": round(a, 2), "end": round(e, 2)}); prev = e
    if x[-1] in ".?": i += 1
json.dump(w, open(OUT, "w")); print(len(w), " ".join(f"{k['text']}@{k['start']}" for k in w))
