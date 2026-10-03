"""Place each phrase of the ElevenLabs take at the phrase onsets the scenes are already timed to.

v2 (fixes the two glitches of v1): phrases are cut at the quietest point BETWEEN neighbours
(never inside a word), consecutive segments touch without overlap, and every edge is faded.
Writes: conformed wav + words-eleven.json (conformed time of every spoken word).
No network: reads the cached ElevenLabs take + its character alignment only."""
import array, json, math, re, subprocess, sys

IN = sys.argv[1]            # audio-brian.mp3
AL = sys.argv[2]            # alignment-brian.json
OUT = sys.argv[3]           # conformed wav
WORDS = sys.argv[4]         # words json
TOTAL = 34.48
SR = 48000
LEAD_WORD = 0.03            # first word of each phrase lands at onset + 0.03 (same as v1, so captions/cues stay valid)

text = open('/Users/nikhilkoshal/Documents/video_editor/input/claude-mods-short/script.txt').read().strip()
al = json.load(open(AL))
cs, ce = al['character_start_times_seconds'], al['character_end_times_seconds']
assert ''.join(al['characters']) == text, 'alignment text differs from script'

PH = [
    ('Claude Code just got mods.', 0.07),
    ('A mod is a tiny TypeScript file that hooks into Claude Code,', 2.21),
    ('a bit like a browser extension.', 6.35),
    ('It can rewrite your prompt,', 8.79),
    ('block a dangerous command,', 10.45),
    ('hide secrets from the output,', 12.50),
    ('or even change how Claude Code looks.', 14.49),
    ('For example,', 17.21),
    ('this mod stops Claude from ever editing your dot-env file.', 18.28),
    ('Even slash diff is now built as a mod.', 22.03),
    ('One warning:', 24.89),
    ('mods run with full access to your machine,', 26.04),
    ('so only install ones you trust.', 28.72),
    ('Which mod would you build?', 31.34),
    ('Comment below.', 33.15),
]

# raw take, decoded once, to find the quietest point at every phrase boundary
b = subprocess.run(['ffmpeg', '-v', 'error', '-i', IN, '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                   capture_output=True, check=True).stdout
raw = array.array('h'); raw.frombytes(b)

def db_at(t, half=0.0025):
    a, z = max(0, int((t - half) * SR)), min(len(raw), int((t + half) * SR))
    seg = raw[a:z]
    r = math.sqrt(sum(x * x for x in seg) / max(1, len(seg)))
    return 20 * math.log10(max(r, 1) / 32768)

low = text.lower()
pos = 0
idx = []
for p, _ in PH:
    i = low.find(p.lower(), pos)
    assert i >= 0, p
    idx.append((i, i + len(p)))
    pos = i + len(p)

# valley between phrase k-1 and k
valley = {}
for k in range(1, len(PH)):
    t0 = ce[idx[k - 1][1] - 1] - 0.04
    t1 = cs[idx[k][0]] + 0.04
    if t1 < t0:
        t0, t1 = t1, t0
    grid = [t0 + i * 0.001 for i in range(int((t1 - t0) / 0.001) + 1)]
    levels = [db_at(t) for t in grid]
    # longest run below -60 dBFS -> its midpoint; else the minimum
    best, run = None, None
    for i, lv in enumerate(levels + [0]):
        if lv < -60 and run is None:
            run = i
        elif lv >= -60 and run is not None:
            if best is None or (i - run) > (best[1] - best[0]):
                best = (run, i)
            run = None
    if best:
        q0, q1 = grid[best[0]], grid[best[1] - 1]
        mid = (q0 + q1) / 2
        # keep ~40 ms of natural silence on each side, never cut into sound
        end_prev, start_next = min(q0 + 0.04, mid), max(q1 - 0.04, mid)
        kind = f'quiet run {1000 * (q1 - q0):.0f} ms'
    else:
        j = min(range(len(levels)), key=lambda i: levels[i])
        end_prev = start_next = grid[j]
        kind = 'minimum (continuous speech, no pause)'
    valley[k] = (end_prev, start_next)
    print(f'boundary {k - 1:2d}|{k:2d}  prev ends {end_prev:6.3f}s ({db_at(end_prev):6.1f} dBFS)  next starts {start_next:6.3f}s ({db_at(start_next):6.1f} dBFS)  [{kind}]')

segs = []
for k, ((a, bb), (p, onset)) in enumerate(zip(idx, PH)):
    first = cs[a]
    start = max(0.0, first - 0.03) if k == 0 else valley[k][1]
    end = (ce[bb - 1] + 0.05) if k == len(PH) - 1 else valley[k + 1][0]
    segs.append(dict(k=k, a=a, b=bb, start=start, end=end, first=first, onset=onset, p=p))

# placement + tempo (only if a phrase would overrun the next one)
for k, g in enumerate(segs):
    g['tempo'] = 1.0
for k, g in enumerate(segs):
    dur = g['end'] - g['start']
    lead = g['first'] - g['start']
    g['delay'] = g['onset'] + LEAD_WORD - lead
    if k + 1 < len(segs):
        n = segs[k + 1]
        n_delay = n['onset'] + LEAD_WORD - (n['first'] - n['start'])
        avail = n_delay - g['delay'] - 0.005
        if dur > avail:
            g['tempo'] = dur / avail
            g['delay'] = g['onset'] + LEAD_WORD - lead / g['tempo']
    else:
        avail = TOTAL - g['delay']
        if dur > avail:
            g['tempo'] = dur / avail
            g['delay'] = g['onset'] + LEAD_WORD - lead / g['tempo']
    assert g['delay'] >= 0, g
    assert g['tempo'] <= 1.25, g
    g['placed_end'] = g['delay'] + dur / g['tempo']

for k, g in enumerate(segs):
    nxt = segs[k + 1]['delay'] if k + 1 < len(segs) else TOTAL
    print(f"{k:2d} placed {g['delay']:6.3f}-{g['placed_end']:6.3f}  next starts {nxt:6.3f}  gap {nxt - g['placed_end']:+.3f}  tempo {g['tempo']:.3f}  {g['p'][:34]}")
    assert g['placed_end'] <= nxt + 0.002, 'overlap'

fc = []
for g in segs:
    dur_out = (g['end'] - g['start']) / g['tempo']
    ms = int(round(g['delay'] * 1000))
    fc.append(f"[0:a]atrim=start={g['start']:.4f}:end={g['end']:.4f},asetpts=PTS-STARTPTS"
              + (f",atempo={g['tempo']:.4f}" if g['tempo'] > 1.0001 else '')
              + f",afade=t=in:st=0:d=0.006,afade=t=out:st={max(0, dur_out - 0.012):.4f}:d=0.012"
              + f",adelay={ms}|{ms}[p{g['k']}]")
fc.append(''.join(f"[p{g['k']}]" for g in segs) + f"amix=inputs={len(segs)}:normalize=0:duration=longest[o]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', IN, '-filter_complex', ';'.join(fc), '-map', '[o]',
                '-t', str(TOTAL), '-ar', '48000', '-ac', '1', OUT], check=True)

words = []
for m in re.finditer(r'\S+', text):
    g = next((g for g in segs if g['a'] <= m.start() < g['b']), None)
    if g is None:
        continue
    t = g['onset'] + LEAD_WORD + (cs[m.start()] - g['first']) / g['tempo']
    words.append([m.group(), round(t, 3)])
json.dump(words, open(WORDS, 'w'))
print(len(words), 'words ->', WORDS)
