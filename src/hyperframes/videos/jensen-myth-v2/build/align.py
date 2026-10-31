"""Fuse three ASR timings (whisper medium.en, small.en, parakeet) into build/words.json.

Per word: median of the available starts, then any word right after a real pause
(ffmpeg silencedetect) snaps to the pause end - ASR models smear starts into silence.
    python3 build/align.py
"""
import json, re, statistics, subprocess

M = json.load(open("build/transcript.medium.json"))
S = json.load(open("build/transcript.small.json"))
P = json.load(open("build/transcript.parakeet.json"))
assert len(M) == len(S) == 79 and len(P) == 77
# parakeet merged "sixteen billion dollars" -> "$16 billion" and "194 billion dollars" -> "$194 billion"
pmap, j = [], 0
for i, w in enumerate(M):
    if i in (20, 32):          # the two "dollars" parakeet folded into "$N billion"
        pmap.append(None)
        continue
    pmap.append(j); j += 1
assert j == 77

err = subprocess.run(["ffmpeg", "-hide_banner", "-i", "assets/voice/vo-pro.wav", "-af", "silencedetect=noise=-38dB:d=0.08",
                      "-f", "null", "-"], capture_output=True, text=True).stderr
sil = list(zip(map(float, re.findall(r"silence_start: ([\d.]+)", err)), map(float, re.findall(r"silence_end: ([\d.]+)", err))))

words = []
for i, w in enumerate(M):
    c = [w["start"], S[i]["start"]] + ([P[pmap[i]]["start"]] if pmap[i] is not None else [])
    words.append({"text": re.sub(r"[^\w'$¢?]", "", w["text"]).lower(), "start": round(statistics.median(c), 3)})
for a, b in sil:                      # snap the first word after each pause
    k = min(range(len(words)), key=lambda k: abs(words[k]["start"] - b) if words[k]["start"] > a - 0.35 else 99)
    words[k]["start"] = round(b + 0.01, 3)
# checked by hand against the voice (sibilant onsets, closures, pauses): the ASR models disagree
# by up to 0.6 s here, and every visual hit keys off these
OVERRIDE = {0: 0.06, 1: 0.48, 2: 0.82, 6: 2.00, 7: 2.33, 8: 2.81, 9: 3.20, 10: 3.29, 11: 4.33, 12: 4.53, 13: 4.92,
            14: 5.83, 15: 6.08, 16: 6.77, 17: 7.25, 18: 7.53, 19: 8.00, 20: 8.30, 21: 8.60, 22: 8.73, 23: 9.12,
            24: 9.62, 25: 9.70, 26: 9.82, 27: 10.03, 28: 10.44, 29: 10.55, 30: 10.88, 31: 11.66, 32: 12.32,
            33: 12.92, 34: 13.14, 35: 13.47, 36: 13.70, 37: 14.04, 38: 14.76, 39: 15.00, 40: 15.35, 41: 15.68,
            42: 16.32, 43: 16.56, 44: 16.80, 45: 17.22, 55: 20.43, 56: 20.56, 57: 20.86, 58: 21.04, 59: 21.33,
            60: 21.68, 61: 21.92, 62: 22.16, 63: 22.48, 64: 22.91, 65: 23.36, 66: 23.84, 67: 24.83, 68: 25.00,
            69: 25.26, 70: 25.85, 71: 26.16, 72: 26.30, 73: 26.74, 74: 27.64, 75: 27.82, 76: 27.92, 77: 28.00, 78: 28.08}
for k, v in OVERRIDE.items():
    words[k]["start"] = v
for k in range(len(words) - 1):        # keep order, then ends = next start (or pause start)
    words[k + 1]["start"] = max(words[k + 1]["start"], words[k]["start"] + 0.06)
for k, w in enumerate(words):
    nxt = words[k + 1]["start"] if k + 1 < len(words) else 28.56
    pause = [a for a, b in sil if w["start"] < a < nxt]
    w["end"] = round(min(pause) if pause else nxt, 3)
json.dump(words, open("build/words.json", "w"), indent=0)
for k, w in enumerate(words):
    print(f'{k:2d} {w["text"]:10s} {w["start"]:6.2f}-{w["end"]:6.2f}')
